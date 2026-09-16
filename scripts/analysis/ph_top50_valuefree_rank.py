"""B1.1 -- Perzentil-Test der Alternativhypothese (revision analysis).

Alternativhypothese: Die 46 Platzhalter-Records unter den Top-50 Open-Procedure-Records
(Scoring v1.1, Section 4.6 des Papers) verdienten Aufmerksamkeit allein aus Prozessgruenden --
ind_5 (Preisanomalie) habe nur Rauschen addiert. Das ist eine testbare Alternativ-
hypothese: Wenn die 46 Records auch OHNE den Wertkanal (ind_5 UND ind_6, beide nutzen
in v1.1 den Platzhalterwert -- interner Review-Befund e) hoch ranken, haelt die Alternativlesart.

Vorgehen (Plan docs/plans/2026-09-09-minor-revision-r2-plan.md, Cluster B, B1.1):
1. Original-Top-50 (Open Procedure, v1.1-integrity_index) via
   top50_indicator_breakdown.select_top_n_open_procedure. Muss 46/50 Platzhalter
   reproduzieren (STOPP sonst -- assert_46_ph_reproduction im Runner).
2. Wertfreier 5-Indikator-Score: Mittel (skipna) ueber ind_1, ind_2, ind_3, ind_4, ind_8 --
   OHNE ind_5 UND OHNE ind_6 (= INDICATOR_COLS minus VALUE_DEPENDENT).
3. Zum Vergleich der 6-Indikator-Score (nur ind_5 entfernt, wie
   leave_out_ind5_recompute) -- enthaelt noch ind_6, das ebenfalls den Platzhalterwert
   nutzt.
4. Rang (1 = auffaelligster Record) + Rang-Perzentil (100 = Spitze des OPE-Universums,
   Ties: average) fuer beide Scores ueber ALLE OPE-Records (identisches Universum wie
   Paper Z.182).
5. Fuer die 46 PH-Records: Perzentil-/Rang-Verteilung + Zaehlung in Inspektionsbudgets
   (Top-50, Top-100, Top-500, Top-1%, Top-5%, Top-10%).
6. Referenz: gleiche Statistik fuer die 4 Nicht-PH-Records der Original-Top-50.
7. Sanity: der 6er-Score muss "1 von 46 bleibt in Top-50" reproduzieren (Paper Z.184).
   Der Sanity-Wert wird mit der PAPER-Methode berechnet (leave_out_ind5_recompute:
   sort + head(50) mit ID-Tiebreak), nicht ueber rank <= 50, damit der Vergleich mit
   Z.184 methodisch identisch ist. Abweichung wird gemeldet, nicht angepasst.

Datenquelle: integrity_scores_v1.1.parquet (pre-filter, reproduziert 46/50) +
ted_cpv45_de_2018_2023_clean.parquet. Platzhalter = VALUE_EURO < 100 UND notna (NULL
ist eigener Bucket, KEIN Platzhalter). Open Procedure = TOP_TYPE == 'OPE'.
"""

from __future__ import annotations

import pandas as pd

from scripts.analysis.top50_indicator_breakdown import (
    INDICATOR_COLS,
    VALUE_DEPENDENT,
    deduplicate_clean,
    is_placeholder,
    join_scores_with_metadata,
    leave_out_ind5_recompute,
    select_top_n_open_procedure,
)

# Wertfreier 5er-Score: INDICATOR_COLS ohne die wertabhaengigen ind_5 + ind_6.
VALUEFREE_COLS = [c for c in INDICATOR_COLS if c not in VALUE_DEPENDENT]

# 6er-Score wie leave_out_ind5_recompute: nur ind_5 entfernt, ind_6 bleibt drin.
SIX_COLS = [c for c in INDICATOR_COLS if c != "ind_5_price_anomaly"]

SCORE_5_COL = "score_5_valuefree"
SCORE_6_COL = "score_6_wo_ind5"
SCORE_COLS = (SCORE_5_COL, SCORE_6_COL)

# Inspektionsbudgets: absolute (Top-50/100/500) + relative (Top-1/5/10%) Grenzen.
BUDGET_ABSOLUTE = {"top_50": 50, "top_100": 100, "top_500": 500}
BUDGET_PERCENTS = {"top_1pct": 1.0, "top_5pct": 5.0, "top_10pct": 10.0}

# Paper-Referenzwerte (Section 4.6, Z.182 + Z.184).
EXPECTED_PH_IN_TOP50 = 46
EXPECTED_PH_REMAINING_SIX_SCORE = 1

ID_COL = "ID_NOTICE_CAN"


def compute_valuefree_scores(ope: pd.DataFrame) -> pd.DataFrame:
    """Fuegt die zwei Vergleichs-Scores (5er wertfrei, 6er ohne ind_5) hinzu.

    Mittel ueber die verfuegbaren (non-NaN) Indikatoren, konsistent mit dem v1.1-
    Composite und mit leave_out_ind5_recompute.

    Args:
        ope: Open-Procedure-Teilmenge mit allen INDICATOR_COLS-Spalten

    Returns:
        Kopie von ope mit den zwei neuen Score-Spalten

    Raises:
        KeyError: wenn Indikator-Spalten fehlen (keine stille Teilberechnung)
    """
    missing = [c for c in INDICATOR_COLS if c not in ope.columns]
    if missing:
        raise KeyError(f"Indikator-Spalten fehlen: {missing}")
    out = ope.copy()
    out[SCORE_5_COL] = out[VALUEFREE_COLS].mean(axis=1, skipna=True)
    out[SCORE_6_COL] = out[SIX_COLS].mean(axis=1, skipna=True)
    return out


def rank_and_percentile(ope: pd.DataFrame, score_col: str) -> pd.DataFrame:
    """Fuegt Rang (1 = hoechster Score) + Rang-Perzentil (100 = Spitze) hinzu.

    Ties: average (pandas rank(method='average')). Perzentil = (n + 1 - rank) / n * 100,
    d.h. Anteil des Universums, dessen Score <= dem eigenen liegt (Ties gemittelt).
    Konvention wie Plan §5 Unsicherheit 1 ("im Median im 98. Perzentil" = weit oben).

    Args:
        ope: DataFrame mit score_col; score_col darf keine NaN enthalten
        score_col: Spaltenname des Scores (hoeher = auffaelliger)

    Returns:
        Kopie mit zwei neuen Spalten: '{score_col}_rank', '{score_col}_percentile'

    Raises:
        ValueError: wenn score_col NaN enthaelt (Rang waere undefiniert)
    """
    if ope[score_col].isna().any():
        raise ValueError(f"{score_col} enthaelt NaN -- Rang/Perzentil nicht definiert")
    out = ope.copy()
    n = len(out)
    rank_col = f"{score_col}_rank"
    pct_col = f"{score_col}_percentile"
    out[rank_col] = out[score_col].rank(method="average", ascending=False)
    out[pct_col] = (n + 1 - out[rank_col]) / n * 100
    return out


def budget_thresholds(n: int) -> dict[str, int]:
    """Baut die Rang-Schwellenwerte (inklusiv) fuer alle sechs Inspektionsbudgets.

    Absolute Budgets (Top-50/100/500) sind fixe Rang-Grenzen. Relative Budgets
    (Top-1/5/10%) werden aus n abgerundet (floor, mind. 1) -- ein Budget von x% umfasst
    hoechstens x% der Records.

    Args:
        n: Groesse des Open-Procedure-Universums

    Returns:
        dict Budget-Name -> Rang-Obergrenze (inklusiv, rank <= threshold)
    """
    if n < 1:
        raise ValueError("Universum ist leer")
    thresholds: dict[str, int] = dict(BUDGET_ABSOLUTE)
    for name, pct in BUDGET_PERCENTS.items():
        thresholds[name] = max(1, int(n * pct / 100))
    return thresholds


def count_within_budgets(ranks: pd.Series, thresholds: dict[str, int]) -> dict[str, int]:
    """Zaehlt, wie viele Raenge innerhalb jedes Budgets liegen (rank <= Schwelle).

    Args:
        ranks: Raenge der Teilmenge (z.B. der 46 PH-Records)
        thresholds: Budget-Name -> Rang-Obergrenze (siehe budget_thresholds)

    Returns:
        dict Budget-Name -> Anzahl Records mit rank <= Schwelle
    """
    return {name: int((ranks <= thresh).sum()) for name, thresh in thresholds.items()}


def percentile_distribution(values: pd.Series) -> dict[str, float]:
    """Verteilungs-Kennzahlen (min, p25, median, p75, max) einer Serie.

    Args:
        values: Rang-Perzentile (100 = Spitze) oder Raenge einer Teilmenge

    Returns:
        dict mit min/p25/median/p75/max, gerundet auf 4 Nachkommastellen
    """
    if values.empty:
        raise ValueError("Verteilung ueber leere Teilmenge nicht definiert")
    quantiles = values.quantile([0.0, 0.25, 0.5, 0.75, 1.0])
    return {
        "min": round(float(quantiles.loc[0.0]), 4),
        "p25": round(float(quantiles.loc[0.25]), 4),
        "median": round(float(quantiles.loc[0.5]), 4),
        "p75": round(float(quantiles.loc[0.75]), 4),
        "max": round(float(quantiles.loc[1.0]), 4),
    }


def tie_sensitivity(
    ope: pd.DataFrame, score_col: str, subset_ids: pd.Series, thresholds: dict[str, int]
) -> dict[str, dict[str, int]]:
    """Budget-Zaehlung unter den Rangmethoden 'min' (optimistisch) und 'max' (pessimistisch).

    Diagnose fuer die Tie-Struktur: Weichen die Zaehlungen von der Average-Methode ab,
    haengt das Ergebnis an Score-Bindungen. Bei den v1.1-Daten sind Bindungen selten
    (66.252 eindeutige 5er-Werte bei 93.619 OPE-Records), die Diagnose belegt das.
    """
    indexed = ope.set_index(ID_COL)[score_col]
    out: dict[str, dict[str, int]] = {}
    for method in ("min", "max"):
        ranks = indexed.rank(method=method, ascending=False)
        out[method] = count_within_budgets(ranks.loc[subset_ids], thresholds)
    return out


def subset_stats(
    ope: pd.DataFrame, score_col: str, subset_ids: pd.Series, thresholds: dict[str, int]
) -> dict[str, object]:
    """Perzentil-/Rang-Verteilung + Budget-Zaehlung einer ID-Teilmenge fuer einen Score."""
    indexed = ope.set_index(ID_COL)
    rank_col = f"{score_col}_rank"
    pct_col = f"{score_col}_percentile"
    subset = indexed.loc[subset_ids]
    return {
        "n": int(len(subset)),
        "percentile_distribution": percentile_distribution(subset[pct_col]),
        "rank_distribution": percentile_distribution(subset[rank_col]),
        "budget_counts": count_within_budgets(subset[rank_col], thresholds),
        "tie_sensitivity": tie_sensitivity(ope, score_col, subset_ids, thresholds),
    }


def value_channel_diagnostics(ope: pd.DataFrame, ph_ids: pd.Series) -> dict[str, object]:
    """Belegt, warum 5er- und 6er-Score bei den PH-Records auseinanderlaufen.

    ind_6 nutzt in v1.1 den Platzhalterwert. Richtung je Record: liegt der 6er-Score unter
    dem 5er-Score, verduennt ind_6 (Wert unter dem Prozess-Mittel); liegt er darueber, hebt
    ind_6. Die Kreuzzaehlung zeigt, wie viele PH-Records NUR im 6er innerhalb des
    Top-1%-Budgets liegen.

    Args:
        ope: OPE-Universum mit Scores, Raengen (rank_and_percentile fuer beide Scores)
        ph_ids: IDs der PH-Records aus der Original-Top-N

    Returns:
        dict mit indicator_means (7 Indikatoren ueber die PH-Records), n_ind6_dilutes
        (6er < 5er), n_ind6_lifts (6er > 5er), n_ind6_neutral (gleich), n_ind6_nan,
        n_outside_5er_top1pct, n_outside_5er_top1pct_inside_6er_top1pct
    """
    subset = ope.set_index(ID_COL).loc[ph_ids]
    top1 = budget_thresholds(len(ope))["top_1pct"]
    outside_5 = subset[f"{SCORE_5_COL}_rank"] > top1
    inside_6 = subset[f"{SCORE_6_COL}_rank"] <= top1
    six, five = subset[SCORE_6_COL], subset[SCORE_5_COL]
    ind6 = subset["ind_6_contract_splitting"]
    outside_ind6 = ind6[outside_5]
    return {
        "indicator_means": {c: round(float(subset[c].mean()), 4) for c in INDICATOR_COLS},
        # Referenz fuer die relative Wirkung von ind_6: typisches ind_6 im OPE-Universum.
        "ope_ind6_mean": round(float(ope["ind_6_contract_splitting"].mean()), 4),
        "n_ind6_dilutes": int((six < five).sum()),
        "n_ind6_lifts": int((six > five).sum()),
        "n_ind6_neutral": int((six == five).sum()),
        "n_ind6_nan": int(ind6.isna().sum()),
        "n_outside_5er_top1pct": int(outside_5.sum()),
        "n_outside_5er_top1pct_inside_6er_top1pct": int((outside_5 & inside_6).sum()),
        "outside_5er_top1pct_ind6_min": (
            round(float(outside_ind6.min()), 4) if not outside_ind6.empty else None
        ),
        "outside_5er_top1pct_ind6_max": (
            round(float(outside_ind6.max()), 4) if not outside_ind6.empty else None
        ),
    }


def build_valuefree_rank(
    scores: pd.DataFrame, clean: pd.DataFrame, n_orig: int = 50
) -> dict[str, object]:
    """Vollstaendige B1.1-Analyse. Aggregiert alle Teilergebnisse in ein dict.

    Wirft KEINE Assertion bei abweichenden Sanity-Zahlen (46/50, 1/46) -- das ist
    Aufgabe der aufrufenden Stelle (siehe assert_46_ph_reproduction und
    check_six_score_sanity), damit Abweichungen gemeldet statt hier verschluckt werden.

    Args:
        scores: integrity_scores_v1.1 (Notice-Level)
        clean: TED-clean (wird intern dedupliziert)
        n_orig: Groesse der Original-Top-N (Referenz-Selektion, Default 50)

    Returns:
        dict mit n_orig, n_ph_orig, n_nonph_orig, n_null_orig, n_ope, n_clean_rows,
        n_clean_notices, budget_thresholds, score_definitions, je Score-Spalte
        {placeholder, non_placeholder} (subset_stats), value_channel_diagnostics,
        sanity_six_score_top50 (Paper-Methode) und sanity_six_score_top50_rank_method
        (rank <= 50, Average)
    """
    merged = join_scores_with_metadata(scores, clean)
    orig_top = select_top_n_open_procedure(merged, n=n_orig)

    ph_mask = is_placeholder(orig_top["VALUE_EURO"])
    ph_ids = orig_top.loc[ph_mask, ID_COL].reset_index(drop=True)
    nonph_ids = orig_top.loc[~ph_mask, ID_COL].reset_index(drop=True)
    if nonph_ids.empty:
        raise ValueError("Original-Top-N enthaelt keine Nicht-Platzhalter -- Referenz leer")

    ope = merged[merged["TOP_TYPE"] == "OPE"].copy()
    ope = compute_valuefree_scores(ope)
    for score_col in SCORE_COLS:
        ope = rank_and_percentile(ope, score_col)

    n_ope = len(ope)
    thresholds = budget_thresholds(n_ope)

    result: dict[str, object] = {
        "n_orig": int(n_orig),
        "n_ph_orig": int(ph_mask.sum()),
        "n_nonph_orig": int((~ph_mask).sum()),
        "n_null_orig": int(orig_top["VALUE_EURO"].isna().sum()),
        "n_ope": int(n_ope),
        "n_scores": int(len(scores)),
        "n_clean_rows": int(len(clean)),
        "n_clean_notices": int(len(deduplicate_clean(clean))),
        "budget_thresholds": thresholds,
        "rank_convention": (
            "rank 1 = highest score; ties: average; percentile = (n + 1 - rank) / n * 100 "
            "(100 = top of the open-procedure universe); budgets count rank <= threshold; "
            "relative budgets floor(n * pct / 100)"
        ),
        "score_definitions": {
            SCORE_5_COL: f"mean over {VALUEFREE_COLS} (skipna); excludes ind_5 AND ind_6",
            SCORE_6_COL: f"mean over {SIX_COLS} (skipna); excludes ind_5 only "
            "(ind_6 still value-dependent in v1.1)",
        },
    }

    ph_stats = {col: subset_stats(ope, col, ph_ids, thresholds) for col in SCORE_COLS}
    nonph_stats = {col: subset_stats(ope, col, nonph_ids, thresholds) for col in SCORE_COLS}
    for score_col in SCORE_COLS:
        result[score_col] = {
            "placeholder": ph_stats[score_col],
            "non_placeholder": nonph_stats[score_col],
        }

    result["value_channel_diagnostics"] = value_channel_diagnostics(ope, ph_ids)

    # Sanity 1/46 (Paper Z.184) mit der Paper-Methode: sort + head(n) mit ID-Tiebreak.
    leave_out = leave_out_ind5_recompute(merged, orig_top[ID_COL].tolist(), n=n_orig)
    result["sanity_six_score_top50"] = int(leave_out["ph_in_top50_without_ind5"])
    # Vergleichswert ueber rank <= 50 (Average-Ties); Differenz zur Paper-Methode = Tie-Effekt.
    six_ranks = ope.set_index(ID_COL).loc[ph_ids, f"{SCORE_6_COL}_rank"]
    result["sanity_six_score_top50_rank_method"] = count_within_budgets(six_ranks, thresholds)[
        "top_50"
    ]

    return result


def assert_46_ph_reproduction(n_ph_orig: int) -> None:
    """STOPP-Bedingung: Original-Top-50 muss exakt 46 Platzhalter enthalten (Paper Z.182).

    Wirft hart (STOPP) -- ohne diese Basis ist die gesamte nachgelagerte B1.1-Analyse
    nicht auf den im Paper zitierten Befund bezogen.
    """
    if n_ph_orig != EXPECTED_PH_IN_TOP50:
        raise AssertionError(
            f"Erwartet {EXPECTED_PH_IN_TOP50} Platzhalter in Original-Top-50, gefunden "
            f"{n_ph_orig} -- Datenwahl oder Dedup-Logik pruefen, nicht anpassen."
        )


def check_six_score_sanity(sanity_value: int) -> dict[str, object]:
    """Prueft den 6er-Score-Sanity-Wert gegen den Paper-Befund (Z.184: 1 von 46).

    Wirft NICHT hart -- laut Plan (§5 Unsicherheit 1) ist eine Abweichung ein moegliches
    empirisches Ergebnis und soll gemeldet, nicht durch einen Absturz verschluckt werden.
    Der Aufrufer entscheidet anhand des Rueckgabewerts, wie prominent die Abweichung im
    Report erscheint.

    Returns:
        dict mit 'ok' (bool), 'expected' (int), 'found' (int) und 'message' (str)
    """
    ok = sanity_value == EXPECTED_PH_REMAINING_SIX_SCORE
    if ok:
        message = (
            f"6er-Score reproduziert {EXPECTED_PH_REMAINING_SIX_SCORE}/{EXPECTED_PH_IN_TOP50} "
            "(Paper Z.184)."
        )
    else:
        message = (
            f"ABWEICHUNG von Paper Z.184 ('{EXPECTED_PH_REMAINING_SIX_SCORE} von "
            f"{EXPECTED_PH_IN_TOP50} bleibt in Top-50 ohne ind_5'): gefunden {sanity_value}. "
            "Nicht angepasst, nur gemeldet."
        )
    return {
        "ok": ok,
        "expected": EXPECTED_PH_REMAINING_SIX_SCORE,
        "found": int(sanity_value),
        "message": message,
    }
