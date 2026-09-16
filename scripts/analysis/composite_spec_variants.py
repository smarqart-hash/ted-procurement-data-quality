"""B1.2 -- Composite-Spezifikationsvarianten auf sauberen v1.2-Daten (revision analysis).

Die Revision fragt, ob ind_5 (Preisanomalie, z-Score des log-Vertragswerts) in den
gleichgewichteten 7-Indikator-Composite gehoert und ob Gleichgewichtung angemessen ist,
wenn ein Indikator mechanisch am Rohwert haengt. Dieses Modul vergleicht vier
Composite-Spezifikationen auf dem v1.2-Stand (Platzhalter bereits gefiltert):

    (a) 7 gleichgewichtet          -- publizierte Referenz, muss integrity_index reproduzieren
    (b) 6 ohne ind_5
    (c) 5 wertfrei                 -- ohne ind_5 und ind_6
    (d) zweistufig                 -- Prozess = Mittel(ind_1, ind_2, ind_3, ind_4, ind_8),
                                      Wert = Mittel(ind_5, ind_6), Composite = 0.5/0.5;
                                      fehlt eine Dimension, zaehlt nur die andere

Composite ist jeweils das Mittel (skipna) der berechenbaren Indikatoren -- die publizierte
Regel. Da damit die effektiven Gewichte je Record variieren (Nebeneffekt der Mittelung ueber verfuegbare Indikatoren), werden zwei
Populationen unterschieden:

    P1 Complete-Case: alle 7 Indikatoren non-NaN (Gewichte identisch, echter Gewichtungstest)
    P2 Vollpopulation reliable == True mit expliziter Missingness-Regel (skipna) und
       dokumentierten effektiven Gewichten

Metriken je Variante gegen (a): Spearman rho, Kendall tau, Top-50/Top-1%/Top-5%-Overlap,
Anteil Dezil-Wechsler. Zusatz: Spearman zwischen ind_5 und dem Prozess-Composite (c) unter
Nicht-Platzhalter-Records in P1, sowie ein Dominanz-Mass (Anteil der Top-1 % von (a), bei
denen ind_5 der hoechste Einzelindikator ist).

Die bestehenden Funktionen in rank_impact.py (Spearman/Kendall/Top-50/Dezil-Wechsler)
arbeiten auf zwei getrennten DataFrames mit `integrity_index`; hier liegen alle Varianten
als Spalten in EINEM DataFrame vor, daher eine eigene, gleich aufgebaute Vergleichsfunktion.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from scipy import stats

from scripts.analysis.top50_indicator_breakdown import INDICATOR_COLS, is_placeholder

# Prozess-Dimension (wertfrei) und Wert-Dimension (nutzen VALUE_EURO direkt).
PROCESS_COLS = [
    "ind_1_single_bidder",
    "ind_2_short_deadline",
    "ind_3_procedure_transparency",
    "ind_4_repeat_winner",
    "ind_8_contract_amendments",
]
VALUE_COLS = ["ind_5_price_anomaly", "ind_6_contract_splitting"]

IND5_COL = "ind_5_price_anomaly"
IND6_COL = "ind_6_contract_splitting"

# Spezifikationen (a)-(c): Mittel (skipna) ueber die genannten Spalten.
# (d) ist zweistufig und wird gesondert berechnet.
SPEC_A = "spec_a_7_equal"
SPEC_B = "spec_b_6_wo_ind5"
SPEC_C = "spec_c_5_valuefree"
SPEC_D = "spec_d_two_stage"

MEAN_SPECS: dict[str, list[str]] = {
    SPEC_A: list(INDICATOR_COLS),
    SPEC_B: [c for c in INDICATOR_COLS if c != IND5_COL],
    SPEC_C: list(PROCESS_COLS),
}
ALL_SPECS = [SPEC_A, SPEC_B, SPEC_C, SPEC_D]
ALTERNATIVE_SPECS = [SPEC_B, SPEC_C, SPEC_D]

SPEC_LABELS = {
    SPEC_A: "(a) 7 gleichgewichtet (Referenz)",
    SPEC_B: "(b) 6 ohne ind_5",
    SPEC_C: "(c) 5 wertfrei (ohne ind_5, ind_6)",
    SPEC_D: "(d) zweistufig Prozess/Wert 50:50",
}

PROCESS_DIM_COL = "dim_process"
VALUE_DIM_COL = "dim_value"

TOP_N_ABSOLUTE = [50]
TOP_PERCENTS = {"top_1pct": 1.0, "top_5pct": 5.0}

# Toleranz fuer die Reproduktion des publizierten integrity_index durch (a).
REFERENCE_TOLERANCE = 1e-9


def _require_columns(df: pd.DataFrame, cols: list[str]) -> None:
    """Bricht mit klarer Meldung ab, wenn Pflichtspalten fehlen."""
    missing = [c for c in cols if c not in df.columns]
    if missing:
        raise KeyError(f"Fehlende Spalten: {missing}")


def two_stage_composite(scores: pd.DataFrame) -> pd.DataFrame:
    """Zweistufiger Composite (d): Prozess- und Wert-Dimension getrennt, dann 50:50.

    Prozess = Mittel (skipna) ueber PROCESS_COLS, Wert = Mittel (skipna) ueber VALUE_COLS.
    Ist die Wert-Dimension NaN (kein berechenbarer Wert-Indikator), zaehlt nur Prozess;
    ist die Prozess-Dimension NaN, zaehlt nur Wert. Sind beide NaN, bleibt NaN.

    Returns:
        DataFrame mit dim_process, dim_value, spec_d_two_stage (Index wie scores)
    """
    _require_columns(scores, PROCESS_COLS + VALUE_COLS)
    process = scores[PROCESS_COLS].mean(axis=1)
    value = scores[VALUE_COLS].mean(axis=1)

    both = process.notna() & value.notna()
    composite = pd.Series(np.nan, index=scores.index, dtype="float64")
    composite[both] = 0.5 * process[both] + 0.5 * value[both]
    composite[process.notna() & value.isna()] = process[process.notna() & value.isna()]
    composite[process.isna() & value.notna()] = value[process.isna() & value.notna()]

    return pd.DataFrame(
        {PROCESS_DIM_COL: process, VALUE_DIM_COL: value, SPEC_D: composite},
        index=scores.index,
    )


def compute_variants(scores: pd.DataFrame) -> pd.DataFrame:
    """Fuegt die vier Composite-Varianten (a)-(d) als Spalten hinzu.

    (a)-(c): Mittel (skipna) der jeweiligen Indikator-Spalten -- die publizierte Regel
    "Composite = Mittel der berechenbaren Indikatoren". (d) via two_stage_composite.

    Returns:
        Kopie von scores mit Spalten SPEC_A..SPEC_D, dim_process, dim_value
    """
    _require_columns(scores, INDICATOR_COLS)
    result = scores.copy()
    for spec, cols in MEAN_SPECS.items():
        result[spec] = scores[cols].mean(axis=1)
    result = result.join(two_stage_composite(scores))
    return result


def verify_reference(variants: pd.DataFrame) -> dict[str, float | int]:
    """Prueft, ob (a) den publizierten integrity_index reproduziert.

    Returns:
        Dict mit max_abs_deviation, n_compared, n_exceeding_tolerance
    """
    _require_columns(variants, [SPEC_A, "integrity_index"])
    both = variants[[SPEC_A, "integrity_index"]].dropna()
    deviation = (both[SPEC_A] - both["integrity_index"]).abs()
    n_nan_mismatch = int(
        (variants[SPEC_A].isna() != variants["integrity_index"].isna()).sum()
    )
    return {
        "max_abs_deviation": float(deviation.max()) if len(deviation) else 0.0,
        "n_compared": int(len(both)),
        "n_exceeding_tolerance": int((deviation > REFERENCE_TOLERANCE).sum()),
        "n_nan_mismatch": n_nan_mismatch,
    }


def select_complete_case(scores: pd.DataFrame) -> pd.DataFrame:
    """P1: Records, bei denen alle 7 Indikatoren berechenbar (non-NaN) sind."""
    _require_columns(scores, INDICATOR_COLS)
    mask = scores[INDICATOR_COLS].notna().all(axis=1)
    return scores.loc[mask].copy()


def select_reliable(scores: pd.DataFrame) -> pd.DataFrame:
    """P2: Vollpopulation mit reliable == True (Coverage >= 50 %)."""
    _require_columns(scores, ["reliable"])
    return scores.loc[scores["reliable"].astype(bool)].copy()


def attach_placeholder_flag(scores: pd.DataFrame, clean_dedup: pd.DataFrame) -> pd.DataFrame:
    """Haengt is_placeholder (VALUE_EURO < 100 & notna) und value_is_null an die Scores.

    Args:
        scores: Notice-Level-Scores mit ID_NOTICE_CAN
        clean_dedup: clean-Datensatz, dedupliziert auf ID_NOTICE_CAN, mit VALUE_EURO

    Raises:
        ValueError: wenn nicht jede Score-Zeile genau einen clean-Partner findet
    """
    _require_columns(scores, ["ID_NOTICE_CAN"])
    _require_columns(clean_dedup, ["ID_NOTICE_CAN", "VALUE_EURO"])
    if not clean_dedup["ID_NOTICE_CAN"].is_unique:
        raise ValueError("clean_dedup ist nicht eindeutig auf ID_NOTICE_CAN")

    merged = scores.merge(
        clean_dedup[["ID_NOTICE_CAN", "VALUE_EURO"]],
        on="ID_NOTICE_CAN",
        how="left",
        indicator=True,
    )
    unmatched = int((merged["_merge"] != "both").sum())
    if unmatched:
        raise ValueError(f"{unmatched} Score-Records ohne clean-Partner")
    merged = merged.drop(columns="_merge")
    merged["is_placeholder"] = is_placeholder(merged["VALUE_EURO"])
    merged["value_is_null"] = merged["VALUE_EURO"].isna()
    return merged


def selection_statistics(full: pd.DataFrame, subset: pd.DataFrame) -> dict[str, float | int]:
    """Selektionsstatistik einer Teilpopulation gegen die Gesamtpopulation.

    Berichtet n, Anteil an Gesamt, Platzhalter-Anteil und reliable-Anteil in beiden.
    """
    _require_columns(full, ["is_placeholder", "reliable"])
    _require_columns(subset, ["is_placeholder", "reliable"])
    return {
        "n_total": int(len(full)),
        "n_subset": int(len(subset)),
        "share_of_total": float(len(subset) / len(full)) if len(full) else 0.0,
        "placeholder_share_total": float(full["is_placeholder"].mean()),
        "placeholder_share_subset": float(subset["is_placeholder"].mean()) if len(subset) else 0.0,
        "reliable_share_total": float(full["reliable"].mean()),
        "reliable_share_subset": float(subset["reliable"].mean()) if len(subset) else 0.0,
    }


def effective_weight_distribution(scores: pd.DataFrame, cols: list[str]) -> dict[str, float]:
    """Anteil der Records je Anzahl berechenbarer Indikatoren aus `cols`.

    Bei skipna-Mittel ist das effektive Gewicht je Indikator 1/k mit k = Anzahl
    berechenbarer Indikatoren; die Verteilung von k dokumentiert die Gewichtsvariation.

    Returns:
        Dict {"k=<n>": Anteil}, aufsteigend nach k
    """
    _require_columns(scores, cols)
    counts = scores[cols].notna().sum(axis=1).value_counts(normalize=True).sort_index()
    return {f"k={int(k)}": float(v) for k, v in counts.items()}


def _top_index(series: pd.Series, n: int) -> set:
    """Index-Menge der n groessten Werte (deterministisch bei Ties via nlargest keep='first')."""
    return set(series.nlargest(n, keep="first").index)


def compare_rankings(
    variants: pd.DataFrame,
    reference: str,
    alternative: str,
    top_ns: list[int] | None = None,
    top_percents: dict[str, float] | None = None,
) -> dict[str, float | int]:
    """Rang-Vergleich einer Alternative gegen die Referenz auf gemeinsamen non-NaN-Records.

    Spearman rho, Kendall tau, Top-N-Overlap (absolut und relativ), Anteil Dezil-Wechsler
    (pd.qcut mit duplicates='drop', wie in rank_impact.py).

    Returns:
        Dict mit n_matched, spearman_rho, kendall_tau, top_<n>_overlap, top_<pct>_overlap,
        top_<pct>_n, n_dezil_changers, pct_dezil_changers
    """
    if top_ns is None:
        top_ns = TOP_N_ABSOLUTE
    if top_percents is None:
        top_percents = TOP_PERCENTS
    _require_columns(variants, [reference, alternative])

    valid = variants[[reference, alternative]].dropna()
    n_matched = int(len(valid))
    result: dict[str, float | int] = {"n_matched": n_matched}

    if n_matched < 3:
        result.update({"spearman_rho": np.nan, "kendall_tau": np.nan})
        for n_val in top_ns:
            result[f"top_{n_val}_overlap"] = np.nan
        for key in top_percents:
            result[f"{key}_overlap"] = np.nan
            result[f"{key}_n"] = 0
        result.update({"n_dezil_changers": 0, "pct_dezil_changers": np.nan})
        return result

    rho, _ = stats.spearmanr(valid[reference], valid[alternative])
    tau, _ = stats.kendalltau(valid[reference], valid[alternative])
    result["spearman_rho"] = float(rho)
    result["kendall_tau"] = float(tau)

    for n_val in top_ns:
        n_eff = min(n_val, n_matched)
        overlap = _top_index(valid[reference], n_eff) & _top_index(valid[alternative], n_eff)
        result[f"top_{n_val}_overlap"] = float(len(overlap) / n_eff)

    for key, pct in top_percents.items():
        n_eff = max(1, int(np.floor(n_matched * pct / 100.0)))
        overlap = _top_index(valid[reference], n_eff) & _top_index(valid[alternative], n_eff)
        result[f"{key}_overlap"] = float(len(overlap) / n_eff)
        result[f"{key}_n"] = n_eff

    dez_ref = pd.qcut(valid[reference], 10, labels=False, duplicates="drop")
    dez_alt = pd.qcut(valid[alternative], 10, labels=False, duplicates="drop")
    vmask = dez_ref.notna() & dez_alt.notna()
    n_changers = int((dez_ref[vmask] != dez_alt[vmask]).sum())
    result["n_dezil_changers"] = n_changers
    result["pct_dezil_changers"] = float(n_changers / n_matched)
    return result


def compare_all_variants(variants: pd.DataFrame) -> dict[str, dict[str, float | int]]:
    """Alle Alternativen (b)-(d) gegen die Referenz (a)."""
    return {spec: compare_rankings(variants, SPEC_A, spec) for spec in ALTERNATIVE_SPECS}


def ind5_process_correlation(variants: pd.DataFrame) -> dict[str, float | int]:
    """Spearman zwischen ind_5 und dem Prozess-Composite (c) -- orthogonal oder redundant?

    Erwartet eine bereits auf die Zielpopulation (z. B. P1 ohne Platzhalter) gefilterte
    Tabelle; filtert selbst nur NaN in den beiden Spalten.
    """
    _require_columns(variants, [IND5_COL, SPEC_C])
    valid = variants[[IND5_COL, SPEC_C]].dropna()
    if len(valid) < 3:
        return {"n": int(len(valid)), "spearman_rho": np.nan, "p_value": np.nan}
    rho, p_value = stats.spearmanr(valid[IND5_COL], valid[SPEC_C])
    return {"n": int(len(valid)), "spearman_rho": float(rho), "p_value": float(p_value)}


def ind5_dominance_top_percent(
    variants: pd.DataFrame, percent: float = 1.0
) -> dict[str, float | int]:
    """Dominanz-Mass: Anteil der Top-p % von (a), bei denen ind_5 der hoechste Einzelindikator ist.

    'Hoechster Einzelindikator' = ind_5 strikt groesser als jeder andere berechenbare
    Indikator. Ties (ind_5 gleich dem Maximum der uebrigen) werden separat gezaehlt.
    Zum Vergleich: derselbe Anteil ueber die gesamte Population.
    """
    _require_columns(variants, INDICATOR_COLS + [SPEC_A])
    ranked = variants.dropna(subset=[SPEC_A])
    n_top = max(1, int(np.floor(len(ranked) * percent / 100.0)))
    top = ranked.loc[list(_top_index(ranked[SPEC_A], n_top))]

    def _dominance(df: pd.DataFrame) -> tuple[int, int]:
        others = df[[c for c in INDICATOR_COLS if c != IND5_COL]].max(axis=1)
        ind5 = df[IND5_COL]
        strict = int((ind5 > others).sum())
        ties = int((ind5 == others).sum())
        return strict, ties

    top_strict, top_ties = _dominance(top)
    all_strict, all_ties = _dominance(ranked)
    return {
        "percent": float(percent),
        "n_top": int(len(top)),
        "n_ind5_max_strict": top_strict,
        "n_ind5_tied_max": top_ties,
        "share_ind5_max_strict": float(top_strict / len(top)) if len(top) else np.nan,
        "share_ind5_max_incl_ties": (
            float((top_strict + top_ties) / len(top)) if len(top) else np.nan
        ),
        "n_population": int(len(ranked)),
        "share_ind5_max_strict_population": (
            float(all_strict / len(ranked)) if len(ranked) else np.nan
        ),
    }


def run_population(variants: pd.DataFrame) -> dict[str, object]:
    """Fuehrt Rangvergleich und effektive-Gewichts-Dokumentation fuer eine Population aus."""
    weights = {
        spec: effective_weight_distribution(variants, cols) for spec, cols in MEAN_SPECS.items()
    }
    weights[SPEC_D] = {
        "process_" + k: v for k, v in effective_weight_distribution(variants, PROCESS_COLS).items()
    }
    weights[SPEC_D].update(
        {"value_" + k: v for k, v in effective_weight_distribution(variants, VALUE_COLS).items()}
    )
    return {
        "n": int(len(variants)),
        "comparisons": compare_all_variants(variants),
        "effective_weights": weights,
        "dominance_top_1pct": ind5_dominance_top_percent(variants, percent=1.0),
    }
