"""Berechnet alle Indikatoren und aggregiert zum Integritaets-Index.

Verwendung:
    python scripts/scoring/compute_scores.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

import pandas as pd

from scripts.scoring.config_loader import load_scoring_config
from scripts.scoring.indicators import (
    assign_temporal_cohort,
    compute_contract_amendments,
    compute_contract_splitting,
    compute_price_anomaly,
    compute_procedure_transparency,
    compute_repeat_winner,
    compute_short_deadline,
    compute_single_bidder,
)
from scripts.scoring.resolve_entities import resolve_scoring_entities

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
CLEAN_PATH = PROJECT_ROOT / "data" / "processed" / "ted_cpv45_de_2018_2023_clean.parquet"
SCORES_PATH = PROJECT_ROOT / "data" / "processed" / "integrity_scores.parquet"

INDICATOR_COLUMNS = [
    "ind_1_single_bidder",
    "ind_2_short_deadline",
    "ind_3_procedure_transparency",
    "ind_4_repeat_winner",
    "ind_5_price_anomaly",
    "ind_6_contract_splitting",
    "ind_8_contract_amendments",
]


def aggregate_to_notice_level(df: pd.DataFrame) -> pd.DataFrame:
    """Aggregiert Lot-Ebene auf Notice-Ebene.

    Regeln:
    - Modifications (ID_TYPE=6) werden separat gehalten (fuer Indikator 8)
    - Bei Multi-Lot: konservativster Wert (Minimum NUMBER_OFFERS, Maximum VALUE_EURO)
    - Erste Verfahrensart (TOP_TYPE) wird uebernommen
    """
    # Nur CANs (ID_TYPE=3) fuer Hauptaggregation
    cans = df[df["ID_TYPE"] == 3].copy()

    if len(cans) == 0:
        return df.drop_duplicates(subset=["ID_NOTICE_CAN"])

    agg_rules = {
        "NUMBER_OFFERS": "min",  # Konservativ: wenigste Bieter
        "VALUE_EURO": "sum",  # Gesamt-Auftragswert
        "TOP_TYPE": "first",  # Verfahrensart der Notice
        "CPV": "first",
        "CAE_NAME": "first",
        "WIN_NAME": "first",
        "DT_DISPATCH": "first",
        "DT_AWARD": "first",
        "YEAR": "first",
        "ID_TYPE": "first",
        "data_source": "first",
    }

    # Nur vorhandene Spalten aggregieren
    agg_rules = {k: v for k, v in agg_rules.items() if k in cans.columns}

    result = cans.groupby("ID_NOTICE_CAN", as_index=False).agg(agg_rules)
    return result


def compute_all_indicators(
    df: pd.DataFrame,
    df_full: pd.DataFrame,
    min_value_eur: float = 0.0,
) -> pd.DataFrame:
    """Berechnet alle 7 Indikatoren (v1.2: mit Platzhalter-Filter).

    Args:
        df: Auf Notice-Ebene aggregierter DataFrame (nur CANs)
        df_full: Vollstaendiger DataFrame (inkl. Modifications fuer Indikator 8)
        min_value_eur: Mindestwert fuer VALUE_EURO (an Ind 5/6 weitergereicht)

    Returns:
        DataFrame mit ID_NOTICE_CAN + 7 Indikator-Spalten
    """
    result = df[["ID_NOTICE_CAN"]].copy()

    result["ind_1_single_bidder"] = compute_single_bidder(df, use_temporal=True).values
    result["ind_2_short_deadline"] = compute_short_deadline(df, use_temporal=True).values
    result["ind_3_procedure_transparency"] = compute_procedure_transparency(df).values
    result["ind_5_price_anomaly"] = compute_price_anomaly(
        df,
        use_temporal=True,
        min_value_eur=min_value_eur,
    ).values

    # Ind 4, 6, 8: nutze resolved-Spalten wenn vorhanden
    buyer_col = "CAE_NAME_RESOLVED" if "CAE_NAME_RESOLVED" in df.columns else "CAE_NAME"
    winner_col = "WIN_NAME_RESOLVED" if "WIN_NAME_RESOLVED" in df.columns else "WIN_NAME"

    # Ind 4: Repeat Winner — mit resolved Entity-Namen
    df_resolved = df.copy()
    if buyer_col != "CAE_NAME":
        df_resolved["CAE_NAME"] = df[buyer_col].fillna(df["CAE_NAME"])
    if winner_col != "WIN_NAME":
        df_resolved["WIN_NAME"] = df[winner_col].fillna(df["WIN_NAME"])
    result["ind_4_repeat_winner"] = compute_repeat_winner(df_resolved, use_temporal=True).values

    # Ind 6: Contract Splitting — mit resolved Buyer-Namen
    result["ind_6_contract_splitting"] = compute_contract_splitting(
        df_resolved,
        min_value_eur=min_value_eur,
    ).values

    # Indikator 8: braucht vollstaendigen DataFrame (mit Modifications)
    buyer_col_full = "CAE_NAME_RESOLVED" if "CAE_NAME_RESOLVED" in df_full.columns else "CAE_NAME"
    df_full_resolved = df_full.copy()
    if buyer_col_full != "CAE_NAME":
        df_full_resolved["CAE_NAME"] = df_full[buyer_col_full].fillna(df_full["CAE_NAME"])
    amendments = compute_contract_amendments(df_full_resolved)
    result = result.merge(
        amendments.rename(columns={"score": "ind_8_contract_amendments"}),
        on="ID_NOTICE_CAN",
        how="left",
    )
    result["ind_8_contract_amendments"] = result["ind_8_contract_amendments"].fillna(0.0)

    return result


def compute_composite_score(scores_df: pd.DataFrame) -> pd.DataFrame:
    """Berechnet Integritaets-Index (Gleichgewichtung) + Coverage.

    Coverage = Anteil der 7 Indikatoren die nicht NaN sind.
    Score mit Coverage < 50% wird als "nicht belastbar" markiert.
    """
    result = scores_df.copy()
    ind_cols = [c for c in INDICATOR_COLUMNS if c in scores_df.columns]

    # Coverage: Anteil nicht-NaN Indikatoren
    result["coverage"] = scores_df[ind_cols].notna().mean(axis=1)

    # Gleichgewichteter Durchschnitt (nur ueber vorhandene Indikatoren)
    result["integrity_index"] = scores_df[ind_cols].mean(axis=1)

    # Belastbarkeits-Flag
    result["reliable"] = result["coverage"] >= 0.5

    return result


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(
        description="Compute the seven integrity indicators and the composite score."
    )
    parser.add_argument(
        "--config",
        type=Path,
        default=None,
        help="Scoring config YAML (default: config/scoring_v1.2.yaml; "
        "use config/scoring_v1.1.yaml to reproduce the unfiltered v1.1 scores)",
    )
    parser.add_argument(
        "--exclude-placeholders",
        action="store_true",
        help="Remove records with VALUE_EURO < 100 EUR before scoring and apply the "
        "full-data entity mapping (recomputed pipeline of the placeholder-removal "
        "comparison, Table 11; requires entity_mapping_*.parquet)",
    )
    parser.add_argument(
        "--entity-mapping",
        action="store_true",
        help="Resolve buyer/supplier names via the precomputed full-data mapping "
        "(data/processed/entity_mapping_*.parquet) instead of re-clustering",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=SCORES_PATH,
        help="Output parquet (default: data/processed/integrity_scores.parquet)",
    )
    args = parser.parse_args()
    SCORES_PATH = args.output
    config = load_scoring_config(args.config) if args.config else load_scoring_config()
    print(f"Scoring-Config: v{config.version}, {len(config.indicators)} Indikatoren")

    print(f"\nLade {CLEAN_PATH}...")
    df_full = pd.read_parquet(CLEAN_PATH)
    print(f"Records geladen: {len(df_full):,}")
    if args.exclude_placeholders:
        keep = df_full["VALUE_EURO"].notna() & (df_full["VALUE_EURO"] >= 100.0)
        df_full = df_full[keep].copy().reset_index(drop=True)
        n_left = len(df_full)
        print(f"Platzhalter-Records (VALUE_EURO < 100 EUR oder null) entfernt; {n_left:,} bleiben")

    print("Aggregiere auf Notice-Ebene...")
    df_notices = aggregate_to_notice_level(df_full)
    print(f"Notices: {len(df_notices):,}")

    if args.exclude_placeholders or args.entity_mapping:
        # Entity-Mapping des Gesamtdatensatzes anwenden (Cluster fest halten), damit der
        # Vergleich mit/ohne Platzhalter nicht durch Re-Clustering auf der Teilmenge verzerrt wird.
        from scripts.analysis.deepdive import apply_entity_mapping

        buyer_map = CLEAN_PATH.parent / "entity_mapping_buyers.parquet"
        supplier_map = CLEAN_PATH.parent / "entity_mapping_suppliers.parquet"
        if not (buyer_map.exists() and supplier_map.exists()):
            raise SystemExit(
                "Entity-Mappings fehlen; zuerst python -m scripts.etl.resolve_entities ausfuehren."
            )
        print("Entity Resolution (Mapping des Gesamtdatensatzes)...")
        df_notices = apply_entity_mapping(df_notices, str(buyer_map), str(supplier_map))
        df_full = apply_entity_mapping(df_full, str(buyer_map), str(supplier_map))
    else:
        print("Entity Resolution...")
        df_notices = resolve_scoring_entities(df_notices, threshold=85)
        df_full = resolve_scoring_entities(df_full, threshold=85)
    print("  Resolved-Spalten hinzugefuegt")

    print(f"Berechne Indikatoren (min_value_eur={config.min_value_eur})...")
    scores = compute_all_indicators(
        df_notices,
        df_full,
        min_value_eur=config.min_value_eur,
    )

    # COVID-Flag hinzufuegen
    dt = pd.to_datetime(df_notices["DT_DISPATCH"], dayfirst=True, errors="coerce")
    _, covid = assign_temporal_cohort(dt, return_covid=True)
    scores["is_covid"] = covid.values

    print("Berechne Composite Score...")
    scores = compute_composite_score(scores)

    # Statistiken
    for col in INDICATOR_COLUMNS:
        if col in scores.columns:
            coverage = scores[col].notna().mean()
            mean_score = scores[col].mean()
            print(f"  {col}: Coverage {coverage:.1%}, Mean {mean_score:.3f}")

    print(f"\nIntegrity Index: Mean {scores['integrity_index'].mean():.3f}")
    print(f"Coverage: Mean {scores['coverage'].mean():.1%}")
    print(f"Reliable (>=50% Coverage): {scores['reliable'].mean():.1%}")

    SCORES_PATH.parent.mkdir(parents=True, exist_ok=True)
    scores.to_parquet(SCORES_PATH, index=False)
    print(f"\nGespeichert: {SCORES_PATH}")
