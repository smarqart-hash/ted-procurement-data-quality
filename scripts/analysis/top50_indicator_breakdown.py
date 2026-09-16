"""D1 — Per-Indikator-Aufschluesselung der Top-50 Open-Procedure-Records.

Beantwortet die Frage der Revision nach der Indikator-Zerlegung: Das 92%-Finding (46 von 50 hoechst-
bewerteten Open-Procedure-Records sind Platzhalter) wird per Indikator aufgeschluesselt.

Kern-Frage R4: single-bidder / short-deadline / procedure-transparency sind NICHT
value-abhaengig — wie treiben Platzhalter sie? Antwort empirisch zeigen:
- Welche Indikatoren haben in den Top-50 hohe Mittelwerte?
- Leave-one-out (ohne ind_5): bleiben die Platzhalter-Records oben? (kausaler Beitrag)
- Conditioning-Baselines: ind_1/ind_4 sind GLOBAL nicht PH-assoziiert (Table 8: d~0),
  aber die PH-Records, die ind_5 in die Top-50 hebt, sind zusaetzlich prozessauffaellig
  = Conditioning-on-the-top-tail, KEIN Widerspruch zu Table 8.

Datenwahl (verifiziert 2026-06-04): integrity_scores_v1.1.parquet (7 Indikatoren nach
ind3/7-Merge, VOR dem v1.2-Platzhalter-Filter). Das 92%-Finding stammt laut Paper
(Section 4.6) aus der explorativen Vor-Filter-Analyse. v1.2 (post-filter) ergibt 0/50,
weil Platzhalter dort auf NaN/0 gefiltert sind — v1.1 reproduziert 46/50 exakt.

Platzhalter-Definition: VALUE_EURO < 100 UND nicht NULL. NULL ist ein DRITTER Bucket
(legale Wert-Zurueckhaltung, §39(6) VgV) und zaehlt NICHT als Platzhalter.
"""

from __future__ import annotations

import pandas as pd

# 7-Indikator-Set (v1.1, nach ind3/7-Merge). ind_7 existiert nicht separat.
INDICATOR_COLS = [
    "ind_1_single_bidder",
    "ind_2_short_deadline",
    "ind_3_procedure_transparency",
    "ind_4_repeat_winner",
    "ind_5_price_anomaly",
    "ind_6_contract_splitting",
    "ind_8_contract_amendments",
]

# Value-abhaengige Indikatoren: nutzen VALUE_EURO direkt → vom Platzhalter kontaminiert.
VALUE_DEPENDENT = {"ind_5_price_anomaly", "ind_6_contract_splitting"}

PLACEHOLDER_CUTOFF = 100  # EUR; VALUE_EURO < 100 & notna = Platzhalter


def deduplicate_clean(clean: pd.DataFrame) -> pd.DataFrame:
    """Dedupliziert den clean-Datensatz deterministisch auf ID_NOTICE_CAN.

    clean enthaelt Lot-Level-Duplikate (mehrere Lose pro Notice). Fuer den Join mit
    Notice-Level-Scores wird pro ID_NOTICE_CAN genau eine Zeile behalten. Deterministisch
    via stabilem Sort (mergesort) + keep='first' — kind='mergesort' garantiert gleiche
    Reihenfolge ueber Environments/Pandas-Versionen. Es gibt keine Lot-Hierarchie-Info in
    clean, daher 'first' (jede Lot-Zeile traegt dieselben Notice-Level-Felder TOP_TYPE/VALUE_EURO).

    Args:
        clean: TED-clean-DataFrame mit ID_NOTICE_CAN, TOP_TYPE, VALUE_EURO

    Returns:
        Deduplizierter DataFrame, eine Zeile pro ID_NOTICE_CAN
    """
    return (
        clean.sort_values("ID_NOTICE_CAN", kind="mergesort")
        .drop_duplicates("ID_NOTICE_CAN", keep="first")
        .reset_index(drop=True)
    )


def join_scores_with_metadata(
    scores: pd.DataFrame, clean: pd.DataFrame
) -> pd.DataFrame:
    """Verbindet Notice-Level-Scores mit TOP_TYPE + VALUE_EURO aus clean.

    Args:
        scores: integrity_scores_v1.1 (Notice-Level, ID_NOTICE_CAN unique)
        clean: TED-clean (wird intern dedupliziert)

    Returns:
        Merge auf scores-Basis (how='left'); Zeilenzahl == len(scores)

    Raises:
        ValueError: wenn scores duplizierte ID_NOTICE_CAN hat (Annahme verletzt)
    """
    if scores["ID_NOTICE_CAN"].duplicated().any():
        raise ValueError("scores hat duplizierte ID_NOTICE_CAN — Notice-Level-Annahme verletzt")

    clean_dedup = deduplicate_clean(clean)
    merged = scores.merge(
        clean_dedup[["ID_NOTICE_CAN", "TOP_TYPE", "VALUE_EURO"]],
        on="ID_NOTICE_CAN",
        how="left",
    )
    if len(merged) != len(scores):
        raise ValueError(
            f"Join hat Zeilenzahl veraendert ({len(scores)} -> {len(merged)}); "
            "clean-Dedup fehlgeschlagen"
        )
    return merged


def is_placeholder(value_euro: pd.Series) -> pd.Series:
    """Platzhalter-Maske: VALUE_EURO < 100 UND nicht NULL.

    NULL ist ein dritter Bucket und KEIN Platzhalter (Handover-Lehre).
    """
    return (value_euro < PLACEHOLDER_CUTOFF) & value_euro.notna()


def select_top_n_open_procedure(
    merged: pd.DataFrame, n: int = 50, score_col: str = "integrity_index"
) -> pd.DataFrame:
    """Waehlt die n hoechst-bewerteten Open-Procedure-Records (TOP_TYPE == 'OPE').

    Deterministisch: nlargest mit stabilem Tiebreak auf ID_NOTICE_CAN, damit bei
    Score-Bindungen reproduzierbar dieselben Records gewaehlt werden.
    """
    ope = merged[merged["TOP_TYPE"] == "OPE"].copy()
    ope = ope.sort_values(
        [score_col, "ID_NOTICE_CAN"], ascending=[False, True], kind="mergesort"
    )
    return ope.head(n).reset_index(drop=True)


def per_indicator_stats(top: pd.DataFrame) -> pd.DataFrame:
    """Per-Indikator-Statistik (mean/median/nonzero/nan) ueber die Top-Records.

    Returns:
        DataFrame mit Spalten: indicator, mean, median, n_nonzero, n_nan, value_dependent
    """
    rows = []
    for col in INDICATOR_COLS:
        series = top[col]
        rows.append(
            {
                "indicator": col,
                "mean": round(float(series.mean()), 4),
                "median": round(float(series.median()), 4),
                "n_nonzero": int((series.fillna(0) > 0).sum()),
                "n_nan": int(series.isna().sum()),
                "value_dependent": col in VALUE_DEPENDENT,
            }
        )
    return pd.DataFrame(rows)


def placeholder_value_counts(top: pd.DataFrame) -> dict[float, int]:
    """Value-Counts der Platzhalter-Records in den Top-N (zur 46/50-Verifikation)."""
    ph = top[is_placeholder(top["VALUE_EURO"])]
    return {round(float(k), 2): int(v) for k, v in ph["VALUE_EURO"].round(2).value_counts().items()}


def conditioning_baselines(merged: pd.DataFrame, top: pd.DataFrame) -> pd.DataFrame:
    """Conditioning-Baselines fuer ind_1 + ind_4 ueber vier Gruppen.

    Beweist: ind_1/ind_4 sind GLOBAL nicht PH-assoziiert, aber in den Top-50 (durch ind_5
    hochgehoben) zusaetzlich prozessauffaellig — Conditioning-on-the-top-tail, kein
    Widerspruch zu Table 8 (global d~0).

    Scope: Vergleichsbasis ist Open-Procedure (TOP_TYPE == 'OPE'), konsistent mit den Top-50
    (die ebenfalls OPE sind). NULL-Records bilden einen dritten Bucket und sind in keiner
    "ope_*"-Gruppe — sie werden separat als n_null_excluded ausgewiesen.

    Returns:
        DataFrame: group, n, mean_ind_1, mean_ind_4
    """
    ope = merged[merged["TOP_TYPE"] == "OPE"]
    ph_mask = is_placeholder(ope["VALUE_EURO"])
    notnull = ope["VALUE_EURO"].notna()
    top_ph_mask = is_placeholder(top["VALUE_EURO"])

    groups = {
        "ope_placeholder": ope[ph_mask],
        "ope_non_placeholder": ope[~ph_mask & notnull],
        "top50_placeholder": top[top_ph_mask],
        "top50_non_placeholder": top[~top_ph_mask],
    }
    rows = []
    for name, g in groups.items():
        rows.append(
            {
                "group": name,
                "n": int(len(g)),
                "mean_ind_1": round(float(g["ind_1_single_bidder"].mean()), 4),
                "mean_ind_4": round(float(g["ind_4_repeat_winner"].mean()), 4),
            }
        )
    return pd.DataFrame(rows)


def leave_out_ind5_recompute(
    merged: pd.DataFrame, top_ids: list, n: int = 50
) -> dict:
    """Leave-one-out: composite OHNE ind_5 neu, neue Top-N, kausaler ind_5-Beitrag.

    Der composite-Score ist der Mittelwert der verfuegbaren Indikatoren (Coverage-gewichtet
    wie v1.1: mean ueber non-NaN Indikatoren). Hier wird ind_5 entfernt und der Mittelwert
    ueber die verbleibenden 6 Indikatoren gebildet, dann erneut Top-N OPE bestimmt.

    Args:
        merged: vollstaendiger gejointer DataFrame
        top_ids: ID_NOTICE_CAN der urspruenglichen Top-N (mit ind_5)
        n: Top-Groesse

    Returns:
        dict mit:
          - score_definition: wie der composite ohne ind_5 gebildet wird
          - ph_in_top50_without_ind5: wie viele der urspruenglichen PH-Top-Records bleiben
          - n_original_ph_in_top: Referenz (PH unter den urspruenglichen Top-N)
          - overlap_original_topN: Anzahl Records die in beiden Top-N sind
    """
    cols_wo_ind5 = [c for c in INDICATOR_COLS if c != "ind_5_price_anomaly"]
    ope = merged[merged["TOP_TYPE"] == "OPE"].copy()
    # composite ohne ind_5: Mittelwert ueber verfuegbare (non-NaN) der 6 Indikatoren
    ope["score_wo_ind5"] = ope[cols_wo_ind5].mean(axis=1, skipna=True)
    ope_sorted = ope.sort_values(
        ["score_wo_ind5", "ID_NOTICE_CAN"], ascending=[False, True], kind="mergesort"
    )
    new_top = ope_sorted.head(n)
    new_top_ids = set(new_top["ID_NOTICE_CAN"])

    orig_top = merged[merged["ID_NOTICE_CAN"].isin(top_ids)]
    orig_ph_ids = set(orig_top[is_placeholder(orig_top["VALUE_EURO"])]["ID_NOTICE_CAN"])

    ph_still_in = len(orig_ph_ids & new_top_ids)
    overlap = len(set(top_ids) & new_top_ids)

    return {
        "score_definition": "mean over 6 indicators (ind_5 removed), skipna=True; "
        "approximates v1.2 treatment where placeholder ind_5 -> NaN",
        "n_original_ph_in_top": int(len(orig_ph_ids)),
        "ph_in_top50_without_ind5": int(ph_still_in),
        "overlap_original_topN": int(overlap),
        "new_topN_size": int(len(new_top)),
    }


def build_breakdown(scores: pd.DataFrame, clean: pd.DataFrame, n: int = 50) -> dict:
    """Vollstaendige D1-Analyse. Aggregiert alle Teilergebnisse in ein dict.

    Raises:
        AssertionError: wenn die 46/50-Reproduktion nicht stimmt (STOPP-Bedingung).
    """
    merged = join_scores_with_metadata(scores, clean)
    top = select_top_n_open_procedure(merged, n=n)

    n_ph = int(is_placeholder(top["VALUE_EURO"]).sum())
    n_null = int(top["VALUE_EURO"].isna().sum())
    vc = placeholder_value_counts(top)

    stats = per_indicator_stats(top)
    baselines = conditioning_baselines(merged, top)
    leave_out = leave_out_ind5_recompute(merged, top["ID_NOTICE_CAN"].tolist(), n=n)

    ope = merged[merged["TOP_TYPE"] == "OPE"]
    n_ope_null = int(ope["VALUE_EURO"].isna().sum())

    return {
        "n_top": n,
        "n_open_procedure_scored": int((merged["TOP_TYPE"] == "OPE").sum()),
        "n_ope_null_excluded_from_baselines": n_ope_null,
        "n_placeholder_in_top": n_ph,
        "n_null_in_top": n_null,
        "placeholder_value_counts": vc,
        "per_indicator": stats.to_dict(orient="records"),
        "conditioning_baselines": baselines.to_dict(orient="records"),
        "leave_out_ind5": leave_out,
        "indicator_cols": INDICATOR_COLS,
        "value_dependent": sorted(VALUE_DEPENDENT),
        "data_source": "integrity_scores_v1.1.parquet (pre-filter diagnostic)",
    }


def assert_92pct_reproduction(result: dict) -> None:
    """STOPP-Bedingung: exakte Reproduktion des Paper-Befunds (46/50, value-counts).

    Wenn diese Assertion bricht, ist die Datenwahl oder Dedup-Logik falsch — KEINE
    Tabelle ins Paper, erst Diskrepanz klaeren (Sprint-Plan Risiken).
    """
    assert result["n_placeholder_in_top"] == 46, (
        f"Erwartet 46 Platzhalter in Top-50, gefunden {result['n_placeholder_in_top']}"
    )
    expected_vc = {0.01: 44, 0.1: 1, 1.0: 1}
    assert result["placeholder_value_counts"] == expected_vc, (
        f"Value-Counts weichen ab: {result['placeholder_value_counts']} != {expected_vc}"
    )
