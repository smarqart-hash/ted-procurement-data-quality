"""Rank-Impact-Analyse: Veraendern Platzhalter das Ranking oder nur die Score-Werte?

Kern-Modul fuer Paper v2. Berechnet Rank-Stabilitaet (Spearman, Kendall),
Dezil-Migration, Indikator-Sensitivitaet, stetige Threshold-Kurve und
Within-Buyer CRI-Vergleich (Fixed Effects).
"""

from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

from scripts.analysis.cri_proxy import compute_cri_proxy
from scripts.analysis.deepdive import apply_entity_mapping
from scripts.scoring.compute_scores import (
    INDICATOR_COLUMNS,
    aggregate_to_notice_level,
    compute_all_indicators,
    compute_composite_score,
)
from scripts.scoring.indicators import compute_no_publication, compute_procedure_type
from scripts.scoring.resolve_entities import resolve_scoring_entities


def compute_scores_without_placeholders(
    df_clean: pd.DataFrame,
    df_full: pd.DataFrame,
    threshold: float = 100.0,
    min_value_eur: float = 100.0,
) -> pd.DataFrame:
    """Berechnet Integritaets-Scores OHNE Platzhalter-Records.

    Entfernt Records mit VALUE_EURO < threshold komplett aus dem Datensatz,
    dann durchlaeuft die Standard-Scoring-Pipeline (Aggregation, ER, Indikatoren).

    Args:
        df_clean: Bereinigter TED-Datensatz (Lot-Ebene)
        df_full: Vollstaendiger Datensatz (inkl. Modifications)
        threshold: VALUE_EURO-Schwelle fuer PH-Definition
        min_value_eur: Weitergereicht an compute_all_indicators (Ind 5/6 Filter)

    Returns:
        Score-DataFrame (gleiche Spalten wie integrity_scores.parquet)
    """
    # PH-Records komplett entfernen
    mask = df_clean["VALUE_EURO"].notna() & (df_clean["VALUE_EURO"] >= threshold)
    df_filtered = df_clean[mask].copy().reset_index(drop=True)

    mask_full = df_full["VALUE_EURO"].notna() & (df_full["VALUE_EURO"] >= threshold)
    df_full_filtered = df_full[mask_full].copy().reset_index(drop=True)

    # Standard-Pipeline: Aggregation → ER → Indikatoren → Composite
    df_notices = aggregate_to_notice_level(df_filtered)

    # Entity Resolution
    df_notices = resolve_scoring_entities(df_notices, threshold=85)
    df_full_filtered = resolve_scoring_entities(df_full_filtered, threshold=85)

    # Indikatoren berechnen
    scores = compute_all_indicators(df_notices, df_full_filtered, min_value_eur=min_value_eur)

    # Composite Score
    scores = compute_composite_score(scores)

    return scores


def compare_rank_stability(
    scores_with: pd.DataFrame,
    scores_without: pd.DataFrame,
    top_ns: list[int] | None = None,
) -> dict:
    """Vergleicht Ranking-Stabilitaet zwischen zwei Score-Datensaetzen.

    Inner-Join auf ID_NOTICE_CAN, dann Spearman/Kendall auf integrity_index,
    Dezil-Migration-Matrix und Top-N-Overlap.

    Args:
        scores_with: Scores mit PH-Records (Original)
        scores_without: Scores ohne PH-Records
        top_ns: Liste von N-Werten fuer Top-N-Overlap (Default: [10, 50, 100, 500])

    Returns:
        Dict mit spearman_rho, kendall_tau, top_n_overlap, dezil_migration_matrix,
        n_dezil_changers, pct_dezil_changers, n_matched
    """
    if top_ns is None:
        top_ns = [10, 50, 100, 500]

    # Inner-Join: nur gemeinsame Records
    merged = scores_with[["ID_NOTICE_CAN", "integrity_index"]].merge(
        scores_without[["ID_NOTICE_CAN", "integrity_index"]],
        on="ID_NOTICE_CAN",
        how="inner",
        suffixes=("_with", "_without"),
    )

    n_matched = len(merged)

    if n_matched < 3:
        return {
            "spearman_rho": np.nan,
            "kendall_tau": np.nan,
            "top_n_overlap": {n: np.nan for n in top_ns},
            "dezil_migration_matrix": np.zeros((10, 10), dtype=int),
            "n_dezil_changers": 0,
            "pct_dezil_changers": 0.0,
            "n_matched": n_matched,
        }

    idx_with = merged["integrity_index_with"]
    idx_without = merged["integrity_index_without"]

    # Rank-Korrelationen
    spearman_rho, _ = stats.spearmanr(idx_with, idx_without)
    kendall_tau, _ = stats.kendalltau(idx_with, idx_without)

    # Dezil-Zuordnung (0-9)
    dezil_with = pd.qcut(idx_with, 10, labels=False, duplicates="drop")
    dezil_without = pd.qcut(idx_without, 10, labels=False, duplicates="drop")

    # Migration-Matrix (10x10)
    n_dezils_with = dezil_with.max() + 1 if len(dezil_with) > 0 else 10
    n_dezils_without = dezil_without.max() + 1 if len(dezil_without) > 0 else 10
    n_bins = max(int(n_dezils_with), int(n_dezils_without), 10)

    migration = np.zeros((10, 10), dtype=int)
    for dw, dwo in zip(dezil_with, dezil_without):
        if pd.notna(dw) and pd.notna(dwo):
            row = min(int(dw), 9)
            col = min(int(dwo), 9)
            migration[row, col] += 1

    # Dezil-Wechsler
    valid_mask = dezil_with.notna() & dezil_without.notna()
    n_dezil_changers = int((dezil_with[valid_mask] != dezil_without[valid_mask]).sum())
    pct_dezil_changers = n_dezil_changers / n_matched if n_matched > 0 else 0.0

    # Top-N Overlap (Jaccard)
    top_n_overlap = {}
    for n_val in top_ns:
        if n_val > n_matched:
            top_n_overlap[n_val] = np.nan
            continue
        top_with = set(
            merged.nlargest(n_val, "integrity_index_with")["ID_NOTICE_CAN"]
        )
        top_without = set(
            merged.nlargest(n_val, "integrity_index_without")["ID_NOTICE_CAN"]
        )
        intersection = len(top_with & top_without)
        top_n_overlap[n_val] = intersection / n_val  # Overlap-Anteil

    return {
        "spearman_rho": float(spearman_rho),
        "kendall_tau": float(kendall_tau),
        "top_n_overlap": top_n_overlap,
        "dezil_migration_matrix": migration,
        "n_dezil_changers": n_dezil_changers,
        "pct_dezil_changers": float(pct_dezil_changers),
        "n_matched": n_matched,
    }


def compute_indicator_rank_sensitivity(
    scores_with: pd.DataFrame,
    scores_without: pd.DataFrame,
) -> pd.DataFrame:
    """Pro Indikator: wie stark aendert sich das Ranking?

    Berechnet Spearman-Rho, mittlere absolute Rank-Differenz und
    Top-Dezil-Stabilitaet fuer jeden der 7 Indikatoren.

    Args:
        scores_with: Scores mit PH-Records
        scores_without: Scores ohne PH-Records

    Returns:
        DataFrame(indicator, spearman_rho, mean_abs_rank_delta, pct_top_decile_stable)
    """
    # Inner-Join
    common_ids = set(scores_with["ID_NOTICE_CAN"]) & set(scores_without["ID_NOTICE_CAN"])

    sw = scores_with[scores_with["ID_NOTICE_CAN"].isin(common_ids)].set_index("ID_NOTICE_CAN")
    swo = scores_without[scores_without["ID_NOTICE_CAN"].isin(common_ids)].set_index("ID_NOTICE_CAN")

    # Gleiche Reihenfolge sicherstellen
    swo = swo.reindex(sw.index)

    rows = []
    for col in INDICATOR_COLUMNS:
        if col not in sw.columns or col not in swo.columns:
            continue

        vals_with = sw[col]
        vals_without = swo[col]

        # Nur nicht-NaN Paare
        valid = vals_with.notna() & vals_without.notna()
        vw = vals_with[valid]
        vwo = vals_without[valid]

        if len(vw) < 3:
            rows.append({
                "indicator": col,
                "spearman_rho": np.nan,
                "mean_abs_rank_delta": np.nan,
                "pct_top_decile_stable": np.nan,
            })
            continue

        # Spearman-Rho
        rho, _ = stats.spearmanr(vw, vwo)

        # Rank-Differenzen
        ranks_with = vw.rank(method="average")
        ranks_without = vwo.rank(method="average")
        abs_rank_delta = (ranks_with - ranks_without).abs()
        mean_abs_delta = float(abs_rank_delta.mean())

        # Top-Dezil-Stabilitaet
        top_cutoff_with = vw.quantile(0.9)
        top_cutoff_without = vwo.quantile(0.9)
        top_with = set(vw[vw >= top_cutoff_with].index)
        top_without = set(vwo[vwo >= top_cutoff_without].index)
        if len(top_with) > 0:
            pct_stable = len(top_with & top_without) / len(top_with)
        else:
            pct_stable = np.nan

        rows.append({
            "indicator": col,
            "spearman_rho": float(rho),
            "mean_abs_rank_delta": mean_abs_delta,
            "pct_top_decile_stable": float(pct_stable),
        })

    return pd.DataFrame(rows)


def compute_continuous_threshold_curve(
    df_clean: pd.DataFrame,
    df_full: pd.DataFrame,
    thresholds: list[int] | None = None,
    min_value_eur: float = 100.0,
) -> pd.DataFrame:
    """Stetige Kurve: Rank-Stabilitaet ueber verschiedene PH-Schwellenwerte.

    Fuer jeden Threshold: entferne PH-Records, berechne Scores, vergleiche
    Ranking mit Referenz-Scores (threshold=0, d.h. alle Records).

    ACHTUNG: Mehrere Scoring-Durchlaeufe — Laufzeit proportional zu len(thresholds).

    Args:
        df_clean: Bereinigter TED-Datensatz
        df_full: Vollstaendiger Datensatz
        thresholds: Schwellenwerte in EUR (Default: [1, 5, 10, ..., 200] in 5er-Schritten)
        min_value_eur: Weitergereicht an compute_all_indicators

    Returns:
        DataFrame(threshold, spearman_rho, n_removed, pct_removed)
    """
    if thresholds is None:
        thresholds = list(range(1, 201, 5))

    total = len(df_clean)

    # Referenz-Scores: ALLE Records (threshold=0)
    scores_ref = compute_scores_without_placeholders(
        df_clean, df_full, threshold=0.0, min_value_eur=min_value_eur,
    )

    rows = []
    for i, threshold in enumerate(thresholds):
        # Records unter Threshold zaehlen
        n_removed = int((df_clean["VALUE_EURO"] < threshold).sum())
        pct_removed = n_removed / total if total > 0 else 0.0

        if n_removed == 0:
            # Keine Records entfernt → perfekte Korrelation
            rows.append({
                "threshold": threshold,
                "spearman_rho": 1.0,
                "n_removed": 0,
                "pct_removed": 0.0,
            })
            continue

        # Scores ohne PH berechnen
        scores_filtered = compute_scores_without_placeholders(
            df_clean, df_full, threshold=float(threshold), min_value_eur=min_value_eur,
        )

        # Rank-Stabilitaet (nur Spearman fuer Performance)
        stability = compare_rank_stability(scores_ref, scores_filtered)

        rows.append({
            "threshold": threshold,
            "spearman_rho": stability["spearman_rho"],
            "n_removed": n_removed,
            "pct_removed": pct_removed,
        })

    return pd.DataFrame(rows)


def compute_buyer_fixed_effects_cri(
    df: pd.DataFrame,
    threshold: float = 100.0,
    min_contracts_per_buyer: int = 10,
    min_ph_contracts: int = 3,
    buyer_col: str = "CAE_NAME",
) -> dict:
    """Within-Buyer CRI-Vergleich: PH vs Non-PH Records DESSELBEN Buyers.

    Adressiert Adversarial Finding #2 (CRI-Zirkularitaet): Wenn der CRI-Unterschied
    zwischen PH- und Non-PH-Records nur durch Buyer-Heterogenitaet getrieben ist
    (bestimmte Buyer nutzen Direktvergabe UND melden keine Werte), verschwindet
    der Effekt im Within-Buyer-Design.

    Methode:
    1. CRI fuer ALLE Records berechnen
    2. Pro Buyer: nur Buyer mit >= min_contracts und >= min_ph_contracts PH-Records
    3. Pro Buyer: Delta = mean(CRI_ph) - mean(CRI_non_ph)
    4. Gepaarter t-Test auf mean(Delta) != 0

    Args:
        df: TED-Datensatz
        threshold: PH-Definition (VALUE_EURO < threshold)
        min_contracts_per_buyer: Mindest-Auftraege pro Buyer
        min_ph_contracts: Mindest-PH-Records pro Buyer
        buyer_col: Spalte fuer Buyer-Identifikation

    Returns:
        Dict(mean_delta, median_delta, t_stat, p_value, n_buyers, cohens_d)
    """
    # CRI fuer alle Records berechnen
    cri_df = compute_cri_proxy(df)
    cri_df[buyer_col] = df[buyer_col].values
    cri_df["VALUE_EURO"] = df["VALUE_EURO"].values

    # Nur valide CRI-Werte
    valid = cri_df[cri_df["cri_composite"].notna()].copy()
    valid["is_ph"] = valid["VALUE_EURO"] < threshold

    # Pro Buyer: Filtern nach Mindest-Auftraegen
    buyer_counts = valid.groupby(buyer_col).size()
    buyer_ph_counts = valid[valid["is_ph"]].groupby(buyer_col).size()
    buyer_nonph_counts = valid[~valid["is_ph"]].groupby(buyer_col).size()

    # Buyer die SOWOHL PH- als auch Non-PH-Records haben
    qualified_buyers = set(buyer_counts[buyer_counts >= min_contracts_per_buyer].index)
    qualified_buyers &= set(buyer_ph_counts[buyer_ph_counts >= min_ph_contracts].index)
    qualified_buyers &= set(buyer_nonph_counts.index)  # Muss Non-PH-Records haben

    if len(qualified_buyers) == 0:
        return {
            "mean_delta": np.nan,
            "median_delta": np.nan,
            "t_stat": np.nan,
            "p_value": np.nan,
            "n_buyers": 0,
            "cohens_d": np.nan,
        }

    # Within-Buyer Deltas berechnen
    deltas = []
    for buyer in qualified_buyers:
        buyer_data = valid[valid[buyer_col] == buyer]
        mean_ph = buyer_data.loc[buyer_data["is_ph"], "cri_composite"].mean()
        mean_non_ph = buyer_data.loc[~buyer_data["is_ph"], "cri_composite"].mean()
        deltas.append(mean_ph - mean_non_ph)

    deltas = np.array(deltas)
    n_buyers = len(deltas)

    if n_buyers < 2:
        return {
            "mean_delta": float(deltas[0]) if n_buyers == 1 else np.nan,
            "median_delta": float(deltas[0]) if n_buyers == 1 else np.nan,
            "t_stat": np.nan,
            "p_value": np.nan,
            "n_buyers": n_buyers,
            "cohens_d": np.nan,
        }

    # Gepaarter t-Test: H0: mean(delta) = 0
    t_stat, p_value = stats.ttest_1samp(deltas, 0.0)

    # Cohen's d fuer gepaarten Test
    cohens_d = float(deltas.mean() / deltas.std(ddof=1)) if deltas.std(ddof=1) > 0 else 0.0

    return {
        "mean_delta": float(deltas.mean()),
        "median_delta": float(np.median(deltas)),
        "t_stat": float(t_stat),
        "p_value": float(p_value),
        "n_buyers": n_buyers,
        "cohens_d": cohens_d,
    }


def compute_random_removal_benchmark(
    scores_with: pd.DataFrame,
    scores_without: pd.DataFrame,
    n_iterations: int = 50,
    seed: int = 42,
) -> dict:
    """Kontrollexperiment: Rank-Stabilitaet bei ZUFAELLIGEM Record-Removal.

    Entfernt dieselbe Anzahl Records wie im PH-Counterfactual, aber zufaellig
    statt gezielt. Vergleicht Spearman rho und ind_4-Stabilitaet gegen das
    tatsaechliche PH-Removal — wenn Random-Removal aehnliche Instabilitaet
    zeigt, ist ind_4 generell fragil bei Sample-Aenderungen, nicht
    PH-spezifisch.

    Args:
        scores_with: Scores mit PH-Records (Original, voller Datensatz)
        scores_without: Scores ohne PH-Records (Counterfactual)
        n_iterations: Anzahl Zufalls-Durchlaeufe
        seed: Seed fuer Reproduzierbarkeit

    Returns:
        Dict mit:
        - n_removed: Anzahl entfernter Records pro Iteration
        - composite_rho_ph: Spearman rho des tatsaechlichen PH-Removals
        - composite_rho_random_mean: Mittelwert rho ueber Zufalls-Iterationen
        - composite_rho_random_std: StdDev der Zufalls-rhos
        - ind4_rho_ph: ind_4-Spearman rho des PH-Removals
        - ind4_rho_random_mean: Mittelwert ind_4-rho ueber Zufalls-Iterationen
        - ind4_rho_random_std: StdDev der ind_4-rhos
        - composite_rhos: Liste aller Zufalls-rhos
        - ind4_rhos: Liste aller Zufalls-ind_4-rhos
        - n_iterations: Anzahl Durchlaeufe
    """
    rng = np.random.default_rng(seed)

    # Wie viele Records wurden beim PH-Removal entfernt?
    common_ids = set(scores_with["ID_NOTICE_CAN"]) & set(scores_without["ID_NOTICE_CAN"])
    removed_ids = set(scores_with["ID_NOTICE_CAN"]) - common_ids
    n_removed = len(removed_ids)

    # PH-Removal Metriken (Referenz)
    stability_ph = compare_rank_stability(scores_with, scores_without)
    composite_rho_ph = stability_ph["spearman_rho"]

    # ind_4-Rho des PH-Removals
    ind4_sensitivity_ph = compute_indicator_rank_sensitivity(scores_with, scores_without)
    ind4_row = ind4_sensitivity_ph[ind4_sensitivity_ph["indicator"] == "ind_4_repeat_winner"]
    ind4_rho_ph = float(ind4_row["spearman_rho"].iloc[0]) if len(ind4_row) > 0 else np.nan

    # Random-Removal: N Records zufaellig entfernen (aus scores_with)
    all_ids = list(scores_with["ID_NOTICE_CAN"])
    composite_rhos = []
    ind4_rhos = []

    for i in range(n_iterations):
        # Zufaellige IDs zum Entfernen waehlen
        remove_idx = rng.choice(len(all_ids), size=n_removed, replace=False)
        remove_set = {all_ids[j] for j in remove_idx}
        keep_mask = ~scores_with["ID_NOTICE_CAN"].isin(remove_set)
        scores_random = scores_with[keep_mask].copy()

        # Composite rho
        stab = compare_rank_stability(scores_with, scores_random)
        composite_rhos.append(stab["spearman_rho"])

        # ind_4 rho
        ind4_sens = compute_indicator_rank_sensitivity(scores_with, scores_random)
        ind4_r = ind4_sens[ind4_sens["indicator"] == "ind_4_repeat_winner"]
        if len(ind4_r) > 0:
            ind4_rhos.append(float(ind4_r["spearman_rho"].iloc[0]))
        else:
            ind4_rhos.append(np.nan)

    return {
        "n_removed": n_removed,
        "composite_rho_ph": float(composite_rho_ph),
        "composite_rho_random_mean": float(np.nanmean(composite_rhos)),
        "composite_rho_random_std": float(np.nanstd(composite_rhos)),
        "ind4_rho_ph": float(ind4_rho_ph),
        "ind4_rho_random_mean": float(np.nanmean(ind4_rhos)),
        "ind4_rho_random_std": float(np.nanstd(ind4_rhos)),
        "composite_rhos": [float(r) for r in composite_rhos],
        "ind4_rhos": [float(r) for r in ind4_rhos],
        "n_iterations": n_iterations,
    }


def _score_from_lot_subset(
    df_lots: pd.DataFrame,
    buyer_mapping_path: str,
    supplier_mapping_path: str,
    min_value_eur: float = 100.0,
) -> pd.DataFrame:
    """Schnelle Score-Pipeline auf einem Lot-Record-Subset (mit voller Neuberechnung).

    Nutzt apply_entity_mapping (Lookup, deterministisch) statt resolve_scoring_entities
    (Fuzzy-Matching, langsam) — gleiche kanonische Namen wie integrity_scores_without_ph.parquet.
    Durchlaeuft Aggregation → ER-Mapping → Indikatoren → Composite.

    Args:
        df_lots: TED-Datensatz auf Lot-Ebene (Subset)
        buyer_mapping_path: Pfad zu entity_mapping_buyers.parquet
        supplier_mapping_path: Pfad zu entity_mapping_suppliers.parquet
        min_value_eur: Weitergereicht an compute_all_indicators (Ind 5/6 Filter)

    Returns:
        Score-DataFrame (ID_NOTICE_CAN + 7 Indikatoren + integrity_index)
    """
    df_notices = aggregate_to_notice_level(df_lots)
    df_notices = apply_entity_mapping(
        df_notices,
        buyer_mapping_path=buyer_mapping_path,
        supplier_mapping_path=supplier_mapping_path,
    )
    df_lots_resolved = apply_entity_mapping(
        df_lots,
        buyer_mapping_path=buyer_mapping_path,
        supplier_mapping_path=supplier_mapping_path,
    )
    scores = compute_all_indicators(df_notices, df_lots_resolved, min_value_eur=min_value_eur)
    scores = compute_composite_score(scores)
    return scores


def compute_random_removal_recompute(
    df_clean: pd.DataFrame,
    scores_with: pd.DataFrame,
    n_removed_lots: int,
    data_dir: str,
    n_iterations: int = 100,
    seed: int = 42,
    min_value_eur: float = 100.0,
    progress: bool = True,
) -> dict:
    """M0-Test: Random-Removal MIT voller Score-Neuberechnung.

    Der entscheidende Kontrollexperiment fuer Paper 1 (Robustness-Section) und
    Paper 2 (Block 1). Im Gegensatz zu compute_random_removal_benchmark (das nur
    ein Score-Subset bildet → trivial rho=1.0) wird hier pro Iteration die GANZE
    Scoring-Pipeline neu durchlaufen: zufaellige Lot-Records entfernen, dann
    aggregieren + ER + Indikatoren + Composite neu berechnen.

    Frage: Kollabiert ind_4 (repeat winner) auch bei ZUFAELLIGEM Record-Removal
    derselben Groessenordnung? Wenn ja → ind_4 ist generisch fragil gegen
    Sample-Aenderung, der Placeholder-Befund ist NICHT placeholder-spezifisch.
    Wenn nein (random-rho deutlich hoeher als PH-rho) → placeholder-spezifisch.

    Args:
        df_clean: Vollstaendiger bereinigter TED-Datensatz (Lot-Ebene)
        scores_with: Original-Scores (alle Records), Referenz fuer rho
        n_removed_lots: Anzahl Lot-Records pro Iteration zufaellig entfernen
            (= Anzahl die das PH-Removal auf Lot-Ebene entfernt, fuer fairen Kontrast)
        data_dir: Verzeichnis mit entity_mapping_*.parquet
        n_iterations: Anzahl Zufalls-Durchlaeufe
        seed: Seed fuer Reproduzierbarkeit
        min_value_eur: Ind 5/6 Filter (im Random-Fall bleibt der Score-interne
            Platzhalter-Filter aktiv, nur das Record-Removal ist zufaellig)
        progress: Fortschritt nach jeder Iteration ausgeben

    Returns:
        Dict mit composite_rhos, ind4_rhos (Listen), deren mean/std/min/max,
        n_removed_lots, n_iterations, seed.
    """
    buyer_map = str(Path(data_dir) / "entity_mapping_buyers.parquet")
    supplier_map = str(Path(data_dir) / "entity_mapping_suppliers.parquet")

    rng = np.random.default_rng(seed)
    n_total = len(df_clean)

    composite_rhos: list[float] = []
    ind4_rhos: list[float] = []

    for i in range(n_iterations):
        # n_removed_lots zufaellige Lot-Records entfernen
        remove_idx = rng.choice(n_total, size=n_removed_lots, replace=False)
        keep_mask = np.ones(n_total, dtype=bool)
        keep_mask[remove_idx] = False
        df_subset = df_clean.iloc[keep_mask].copy().reset_index(drop=True)

        # Volle Neuberechnung
        scores_random = _score_from_lot_subset(
            df_subset, buyer_map, supplier_map, min_value_eur=min_value_eur,
        )

        # Composite-rho gegen Original
        stab = compare_rank_stability(scores_with, scores_random)
        composite_rhos.append(stab["spearman_rho"])

        # ind_4-rho
        sens = compute_indicator_rank_sensitivity(scores_with, scores_random)
        ind4_row = sens[sens["indicator"] == "ind_4_repeat_winner"]
        ind4_rhos.append(
            float(ind4_row["spearman_rho"].iloc[0]) if len(ind4_row) > 0 else np.nan
        )

        if progress:
            print(
                f"  [{i + 1}/{n_iterations}] "
                f"composite_rho={composite_rhos[-1]:.4f} "
                f"ind4_rho={ind4_rhos[-1]:.4f}",
                flush=True,
            )

    comp = np.array(composite_rhos, dtype=float)
    ind4 = np.array(ind4_rhos, dtype=float)

    return {
        "n_removed_lots": n_removed_lots,
        "n_iterations": n_iterations,
        "seed": seed,
        "composite_rhos": [float(r) for r in composite_rhos],
        "ind4_rhos": [float(r) for r in ind4_rhos],
        "composite_rho_mean": float(np.nanmean(comp)),
        "composite_rho_std": float(np.nanstd(comp)),
        "composite_rho_min": float(np.nanmin(comp)),
        "composite_rho_max": float(np.nanmax(comp)),
        "ind4_rho_mean": float(np.nanmean(ind4)),
        "ind4_rho_std": float(np.nanstd(ind4)),
        "ind4_rho_min": float(np.nanmin(ind4)),
        "ind4_rho_max": float(np.nanmax(ind4)),
    }


def compute_indicator_spec_sensitivity(
    scores_7spec: pd.DataFrame,
    df_notices: pd.DataFrame,
) -> dict:
    """Spec-Sensitivitaet: Aendert der ind_3/ind_7-Merge das Ranking? (7- vs 8-Indikator-Spec)

    Das publizierte Framework merged ind_3 (Verfahrenstyp) und ind_7 (keine
    Bekanntmachung) zu procedure_transparency = max(ind_3, ind_7), um Doppelzaehlung
    bei NOC/AWP zu vermeiden (r=0.840 Redundanz). Eine Revisionsfrage lautet, ob diese
    Design-Entscheidung das Ranking beeinflusst.

    Diese Funktion rekonstruiert den 8-Indikator-Composite (ind_3 und ind_7 als
    zwei separate, gleichgewichtete Indikatoren) auf demselben Notice-Level-df und
    vergleicht das Ranking mit dem publizierten 7-Spec-Composite via Spearman.

    Args:
        scores_7spec: Publizierte Scores (integrity_scores.parquet), enthaelt
            ID_NOTICE_CAN + integrity_index (7-Spec, gemerged)
        df_notices: Auf Notice-Ebene aggregierter df MIT TOP_TYPE (fuer ind_3/ind_7)
            und den uebrigen Indikator-Inputs. Muss ID_NOTICE_CAN enthalten.

    Returns:
        Dict mit spearman_rho, kendall_tau, n_matched, n_dezil_changers,
        pct_dezil_changers, top_50_overlap.
    """
    # 8-Spec: ind_3 (Verfahrenstyp) und ind_7 (keine Bekanntmachung) getrennt.
    # Die uebrigen 6 Indikator-Werte werden aus dem 7-Spec uebernommen (identisch),
    # nur der gemergte ind_3 wird durch zwei separate Indikatoren ersetzt.
    proc_type = compute_procedure_type(df_notices).values
    no_pub = compute_no_publication(df_notices).values

    spec8 = pd.DataFrame({
        "ID_NOTICE_CAN": df_notices["ID_NOTICE_CAN"].values,
        "ind_3_procedure_type": proc_type,
        "ind_7_no_publication": no_pub,
    })

    # 7-Spec liefert die uebrigen 6 Indikatoren (alles ausser dem gemergten ind_3)
    other_cols = [c for c in INDICATOR_COLUMNS if c != "ind_3_procedure_transparency"]
    merged = scores_7spec[["ID_NOTICE_CAN", "integrity_index", *other_cols]].merge(
        spec8, on="ID_NOTICE_CAN", how="inner",
    )

    # 8-Spec-Composite: gleichgewichteter Mittelwert ueber die 8 Indikatoren
    # (6 uebrige + ind_3_procedure_type + ind_7_no_publication), NaN-tolerant
    spec8_cols = [*other_cols, "ind_3_procedure_type", "ind_7_no_publication"]
    merged["integrity_index_8spec"] = merged[spec8_cols].mean(axis=1)

    valid = merged[["integrity_index", "integrity_index_8spec"]].dropna()
    n_matched = len(valid)
    if n_matched < 3:
        return {
            "spearman_rho": np.nan, "kendall_tau": np.nan, "n_matched": n_matched,
            "n_dezil_changers": 0, "pct_dezil_changers": 0.0, "top_50_overlap": np.nan,
        }

    rho, _ = stats.spearmanr(valid["integrity_index"], valid["integrity_index_8spec"])
    tau, _ = stats.kendalltau(valid["integrity_index"], valid["integrity_index_8spec"])

    d7 = pd.qcut(valid["integrity_index"], 10, labels=False, duplicates="drop")
    d8 = pd.qcut(valid["integrity_index_8spec"], 10, labels=False, duplicates="drop")
    vmask = d7.notna() & d8.notna()
    n_changers = int((d7[vmask] != d8[vmask]).sum())

    top50_7 = set(valid.nlargest(min(50, n_matched), "integrity_index").index)
    top50_8 = set(valid.nlargest(min(50, n_matched), "integrity_index_8spec").index)
    top50_overlap = len(top50_7 & top50_8) / min(50, n_matched)

    return {
        "spearman_rho": float(rho),
        "kendall_tau": float(tau),
        "n_matched": n_matched,
        "n_dezil_changers": n_changers,
        "pct_dezil_changers": float(n_changers / n_matched),
        "top_50_overlap": float(top50_overlap),
    }


def _cpv_division(cpv: pd.Series) -> pd.Series:
    """CPV-Division (erste 4 Stellen) als Matching-Key, z.B. 45262320 -> 4526."""
    return cpv.astype(str).str.replace(r"\D", "", regex=True).str[:4]


def sample_matched_nonph_lots(
    df_clean: pd.DataFrame,
    rng: np.random.Generator,
    threshold: float = 100.0,
    match_cols: tuple[str, ...] = ("CAE_NAME", "YEAR", "_cpv_div", "TOP_TYPE"),
) -> tuple[np.ndarray, dict]:
    """Waehlt pro PH-Lot ein gematchtes Non-PH-Lot (gleicher Buyer/Jahr/CPV/Verfahren).

    Adressiert den kritischen internen Review-Befund 1: unstratifiziertes Random loescht aus anderer
    Verteilung als PH. Matched-Removal entfernt strukturell vergleichbare Non-PH-Records
    -> sauberer Kontrast. Wenn ind_4 dann NICHT kollabiert, ist der Kollaps eine
    Placeholder-Eigenschaft; kollabiert er weiter, ist er reine Deletion-Sensitivitaet.

    Matching mit progressivem Key-Fallback (volle Keys -> ohne TOP_TYPE -> ohne CPV ->
    ohne YEAR -> globaler Non-PH-Pool), Sampling ohne Replacement.

    Args:
        df_clean: TED-Datensatz (Lot-Ebene)
        rng: Numpy-Generator (Reproduzierbarkeit)
        threshold: PH-Definition (VALUE_EURO < threshold ODER NaN = PH)
        match_cols: Matching-Keys (Reihenfolge = Strenge, von hinten gelockert)

    Returns:
        (positional_indices der zu entfernenden Non-PH-Lots, match_quality-Dict)
    """
    df = df_clean.reset_index(drop=True).copy()
    df["_pos"] = np.arange(len(df))
    df["_cpv_div"] = _cpv_division(df["CPV"]) if "CPV" in df.columns else ""

    is_ph = ~(df["VALUE_EURO"].notna() & (df["VALUE_EURO"] >= threshold))
    ph = df[is_ph]
    nonph = df[~is_ph].copy()

    used: set[int] = set()
    chosen: list[int] = []
    quality = {"exact": 0, "fallback": 0, "no_match": 0}

    # Progressive Key-Stufen (von streng nach locker)
    keys = list(match_cols)
    key_levels = [keys[: len(keys) - i] for i in range(len(keys))]  # voll -> ... -> [CAE_NAME]

    # Vorgruppieren je Key-Level fuer Performance: positional-index-Listen
    pools: list[dict] = []
    for lvl in key_levels:
        if not lvl:
            pools.append({})
            continue
        grp = nonph.groupby(list(lvl))["_pos"].apply(list).to_dict()
        pools.append(grp)
    global_pool = nonph["_pos"].tolist()

    # PH-Records in zufaelliger Reihenfolge abarbeiten (faire Pool-Konkurrenz)
    ph_order = rng.permutation(len(ph))
    ph_records = ph.reset_index(drop=True)

    for oi in ph_order:
        row = ph_records.iloc[oi]
        matched = None
        for li, lvl in enumerate(key_levels):
            if not lvl:
                break
            key = tuple(row[c] for c in lvl) if len(lvl) > 1 else row[lvl[0]]
            candidates = pools[li].get(key, [])
            avail = [p for p in candidates if p not in used]
            if avail:
                matched = avail[rng.integers(len(avail))]
                quality["exact" if li == 0 else "fallback"] += 1
                break
        if matched is None:
            avail = [p for p in global_pool if p not in used]
            if avail:
                matched = avail[rng.integers(len(avail))]
                quality["fallback"] += 1
            else:
                quality["no_match"] += 1
                continue
        used.add(matched)
        chosen.append(matched)

    return np.array(chosen, dtype=int), quality


def compute_matched_removal_recompute(
    df_clean: pd.DataFrame,
    scores_with: pd.DataFrame,
    data_dir: str,
    n_iterations: int = 20,
    seed: int = 42,
    threshold: float = 100.0,
    min_value_eur: float = 100.0,
    progress: bool = True,
) -> dict:
    """Matched Non-PH Removal MIT voller Neuberechnung (kritischer interner Review-Befund 1).

    Entfernt pro Iteration fuer jedes PH-Lot ein strukturell gematchtes Non-PH-Lot
    (gleicher Buyer/Jahr/CPV/Verfahren), dann volle Score-Neuberechnung. Sauberster
    Kontrast zur Placeholder-Spezifitaet: gleiche Sample-Struktur, nur PH-Eigenschaft
    fehlt. Weniger Iterationen noetig (Matching-Streuung kleiner als reines Random).

    Returns:
        Analog zu compute_random_removal_recompute, plus match_quality.
    """
    buyer_map = str(Path(data_dir) / "entity_mapping_buyers.parquet")
    supplier_map = str(Path(data_dir) / "entity_mapping_suppliers.parquet")

    df = df_clean.reset_index(drop=True)
    n_total = len(df)
    rng = np.random.default_rng(seed)

    composite_rhos: list[float] = []
    ind4_rhos: list[float] = []
    qualities: list[dict] = []

    for i in range(n_iterations):
        remove_pos, quality = sample_matched_nonph_lots(df, rng, threshold=threshold)
        qualities.append(quality)
        keep_mask = np.ones(n_total, dtype=bool)
        keep_mask[remove_pos] = False
        df_subset = df.iloc[keep_mask].copy().reset_index(drop=True)

        scores_matched = _score_from_lot_subset(
            df_subset, buyer_map, supplier_map, min_value_eur=min_value_eur,
        )

        stab = compare_rank_stability(scores_with, scores_matched)
        composite_rhos.append(stab["spearman_rho"])
        sens = compute_indicator_rank_sensitivity(scores_with, scores_matched)
        ind4_row = sens[sens["indicator"] == "ind_4_repeat_winner"]
        ind4_rhos.append(
            float(ind4_row["spearman_rho"].iloc[0]) if len(ind4_row) > 0 else np.nan
        )

        if progress:
            print(
                f"  [matched {i + 1}/{n_iterations}] "
                f"composite_rho={composite_rhos[-1]:.4f} "
                f"ind4_rho={ind4_rhos[-1]:.4f} "
                f"(exact={quality['exact']}, fb={quality['fallback']}, "
                f"none={quality['no_match']})",
                flush=True,
            )

    comp = np.array(composite_rhos, dtype=float)
    ind4 = np.array(ind4_rhos, dtype=float)
    n_removed = len(sample_matched_nonph_lots(df, np.random.default_rng(seed), threshold)[0])

    return {
        "n_removed_lots": n_removed,
        "n_iterations": n_iterations,
        "seed": seed,
        "match_quality_first": qualities[0] if qualities else {},
        "composite_rhos": [float(r) for r in composite_rhos],
        "ind4_rhos": [float(r) for r in ind4_rhos],
        "composite_rho_mean": float(np.nanmean(comp)),
        "composite_rho_std": float(np.nanstd(comp)),
        "composite_rho_min": float(np.nanmin(comp)),
        "composite_rho_max": float(np.nanmax(comp)),
        "ind4_rho_mean": float(np.nanmean(ind4)),
        "ind4_rho_std": float(np.nanstd(ind4)),
        "ind4_rho_min": float(np.nanmin(ind4)),
        "ind4_rho_max": float(np.nanmax(ind4)),
    }
