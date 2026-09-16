"""C1: Konvergenz-Analyse CRI-Proxy vs. 7-Indikator-Framework (revision analysis).

Quantifiziert auf denselben DE-Notices, wie stark der CRI-Proxy (4 Kern-Komponenten
nach Fazekas/Kocsis 2020, `cri_proxy.py`) mit (i) dem 7er-Composite, (ii) dem
Prozess-Composite und (iii) dem 3-Kern-Composite rangkorreliert, und zerlegt die
Divergenz entlang der kumulativen Erweiterungssequenz Kern(3) -> +ind_8 -> +ind_4
-> +ind_6 -> +ind_5.

WICHTIG (Grenze, interner Review-Befund b): Diese Messung ist KEINE Validierung. Die Konvergenz
ist konstruktionsbedingt, weil Proxy und Framework dieselben Kern-Komponenten teilen.
Sie liefert keine Evidenz fuer Validitaet und beantwortet "improves/replicates/degrades"
nicht. Sie zeigt nur, welcher Anteil der Divergenz aus welcher Erweiterung stammt.

Bekannter Spezifikationsunterschied der Kern-Komponenten (Fakt, keine Erklaerung):
`compute_cri_proxy` ruft compute_single_bidder/compute_short_deadline mit
use_temporal=False auf, das v1.2-Framework (integrity_scores.parquet) mit
use_temporal=True (Halbjahres-Kohorten). ind_3 ist max(procedure_type, no_call).
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from scipy import stats

from scripts.analysis.cri_proxy import compute_cri_proxy

CRI_COMPOSITE_COL = "cri_composite"
INTEGRITY_INDEX_COL = "integrity_index"

CORE_COLS = [
    "ind_1_single_bidder",
    "ind_2_short_deadline",
    "ind_3_procedure_transparency",
]
PROCESS_COLS = [*CORE_COLS, "ind_4_repeat_winner", "ind_8_contract_amendments"]
SEVEN_COLS = [*PROCESS_COLS, "ind_6_contract_splitting", "ind_5_price_anomaly"]

# Kumulative Sequenz: welche Erweiterung erzeugt wie viel Divergenz zum CRI-Kern?
CUMULATIVE_SEQUENCE: list[tuple[str, list[str]]] = [
    ("core_3", list(CORE_COLS)),
    ("+ind_8", [*CORE_COLS, "ind_8_contract_amendments"]),
    ("+ind_4", [*CORE_COLS, "ind_8_contract_amendments", "ind_4_repeat_winner"]),
    ("+ind_6", [*PROCESS_COLS, "ind_6_contract_splitting"]),
    ("+ind_5", list(SEVEN_COLS)),
]

# Komponentenpaare: CRI-Komponente <-> Framework-Indikator
COMPONENT_PAIRS: list[tuple[str, str, str]] = [
    ("single_bidder", "cri_single_bidder", "ind_1_single_bidder"),
    ("decision_period", "cri_decision_period", "ind_2_short_deadline"),
    ("procedure_transparency", "cri_procedure_max", "ind_3_procedure_transparency"),
]

TOP_FRACTIONS: tuple[float, ...] = (0.01, 0.05)
IDENTICAL_TOLERANCE = 1e-9


def compute_cri_on_notices(df_notices: pd.DataFrame) -> pd.DataFrame:
    """Berechnet den CRI-Proxy auf einem Notice-Level-DataFrame.

    Ergaenzt `cri_procedure_max` = max(cri_procedure_type, cri_no_call), das
    Gegenstueck zum gemergten ind_3 des Frameworks.

    Args:
        df_notices: Notice-Level-df (eine Zeile pro ID_NOTICE_CAN) mit den
            Inputspalten fuer compute_cri_proxy.

    Returns:
        DataFrame mit ID_NOTICE_CAN, CRI-Komponenten, cri_procedure_max, cri_composite.

    Raises:
        ValueError: wenn ID_NOTICE_CAN nicht eindeutig ist.
    """
    if df_notices["ID_NOTICE_CAN"].duplicated().any():
        raise ValueError("df_notices hat duplizierte ID_NOTICE_CAN — Notice-Level erwartet")

    cri = compute_cri_proxy(df_notices)
    cri["cri_procedure_max"] = cri[["cri_procedure_type", "cri_no_call"]].max(axis=1)
    return cri.reset_index(drop=True)


def join_cri_with_scores(
    cri: pd.DataFrame, scores: pd.DataFrame, reliable_only: bool = True
) -> pd.DataFrame:
    """Inner Join CRI-Proxy x Framework-Scores ueber ID_NOTICE_CAN.

    Args:
        cri: Ausgabe von compute_cri_on_notices.
        scores: integrity_scores.parquet (Notice-Level, v1.2).
        reliable_only: Nur Notices mit reliable == True behalten.

    Returns:
        Gejointer DataFrame (Inner Join).

    Raises:
        ValueError: bei duplizierten ID_NOTICE_CAN in scores oder fehlenden Spalten.
    """
    if scores["ID_NOTICE_CAN"].duplicated().any():
        raise ValueError("scores hat duplizierte ID_NOTICE_CAN — Notice-Level-Annahme verletzt")

    required = [INTEGRITY_INDEX_COL, *SEVEN_COLS]
    missing = [c for c in required if c not in scores.columns]
    if missing:
        raise ValueError(f"scores fehlen Spalten: {missing}")

    score_cols = ["ID_NOTICE_CAN", *required]
    if reliable_only:
        if "reliable" not in scores.columns:
            raise ValueError("scores hat keine Spalte 'reliable'")
        scores = scores[scores["reliable"].astype(bool)]

    return cri.merge(scores[score_cols], on="ID_NOTICE_CAN", how="inner").reset_index(drop=True)


def mean_composite(df: pd.DataFrame, cols: list[str]) -> pd.Series:
    """Gleichgewichtetes Mittel (skipna) ueber die angegebenen Indikatorspalten.

    Zeilen ohne einen einzigen berechenbaren Indikator werden NaN (pandas-Default).
    """
    return df[list(cols)].mean(axis=1, skipna=True)


def top_overlap(a: pd.Series, b: pd.Series, fraction: float) -> tuple[float, int]:
    """Anteil gemeinsamer Notices in den Top-`fraction` beider Rankings.

    k = round(fraction * n), mindestens 1. Bei Bindungen an der Grenze entscheidet
    die Reihenfolge (keep='first'), daher deterministisch bei stabiler Eingabe.

    Returns:
        (overlap_share, k)
    """
    n = len(a)
    k = max(1, int(round(fraction * n)))
    top_a = set(a.nlargest(k, keep="first").index)
    top_b = set(b.nlargest(k, keep="first").index)
    return len(top_a & top_b) / k, k


def rank_metrics(a: pd.Series, b: pd.Series) -> dict:
    """Spearman rho, Kendall tau und Top-1%/5%-Overlap fuer zwei Score-Reihen.

    Paare mit NaN in a oder b werden ausgeschlossen (pairwise); n_pairs wird berichtet.
    Bei n_pairs < 3 werden die Korrelationen als NaN ausgegeben.
    """
    valid = pd.concat([a.rename("a"), b.rename("b")], axis=1).dropna()
    n_pairs = int(len(valid))
    result: dict = {"n_pairs": n_pairs}

    if n_pairs < 3:
        result["spearman_rho"] = float("nan")
        result["kendall_tau"] = float("nan")
        for frac in TOP_FRACTIONS:
            result[f"top_{_frac_label(frac)}_overlap"] = float("nan")
            result[f"top_{_frac_label(frac)}_k"] = 0
        return result

    rho, _ = stats.spearmanr(valid["a"], valid["b"])
    tau, _ = stats.kendalltau(valid["a"], valid["b"])
    result["spearman_rho"] = float(rho)
    result["kendall_tau"] = float(tau)
    for frac in TOP_FRACTIONS:
        share, k = top_overlap(valid["a"], valid["b"], frac)
        result[f"top_{_frac_label(frac)}_overlap"] = float(share)
        result[f"top_{_frac_label(frac)}_k"] = int(k)
    return result


def _frac_label(fraction: float) -> str:
    """0.01 -> '1pct', 0.05 -> '5pct'."""
    return f"{int(round(fraction * 100))}pct"


def component_pair_correlations(merged: pd.DataFrame) -> list[dict]:
    """Spearman je Kernkomponentenpaar plus Anteil exakt identischer Werte.

    Zeigt, ob die Kernkomponenten des Frameworks identisch reimplementiert sind
    (rho = 1, share_identical = 1) oder nur denselben Rohinput teilen.
    """
    rows: list[dict] = []
    for label, cri_col, ind_col in COMPONENT_PAIRS:
        valid = merged[[cri_col, ind_col]].dropna()
        n_pairs = int(len(valid))
        if n_pairs >= 3:
            rho, _ = stats.spearmanr(valid[cri_col], valid[ind_col])
            rho_value = float(rho)
            identical = float(
                (np.abs(valid[cri_col] - valid[ind_col]) < IDENTICAL_TOLERANCE).mean()
            )
        else:
            rho_value = float("nan")
            identical = float("nan")
        rows.append(
            {
                "pair": label,
                "cri_component": cri_col,
                "framework_indicator": ind_col,
                "n_pairs": n_pairs,
                "spearman_rho": rho_value,
                "share_identical": identical,
            }
        )
    return rows


def composite_comparisons(merged: pd.DataFrame) -> list[dict]:
    """CRI-Composite vs (i) integrity_index, (ii) Prozess-Composite, (iii) 3-Kern-Composite."""
    cri = merged[CRI_COMPOSITE_COL]
    targets: list[tuple[str, pd.Series, str]] = [
        (
            "integrity_index_7",
            merged[INTEGRITY_INDEX_COL],
            "integrity_index aus integrity_scores.parquet (v1.2, 7 Indikatoren)",
        ),
        (
            "process_composite_5",
            mean_composite(merged, PROCESS_COLS),
            "mean skipna(ind_1, ind_2, ind_3, ind_4, ind_8)",
        ),
        (
            "core_composite_3",
            mean_composite(merged, CORE_COLS),
            "mean skipna(ind_1, ind_2, ind_3) — Konstruktions-Check",
        ),
    ]
    rows: list[dict] = []
    for name, series, definition in targets:
        rows.append({"composite": name, "definition": definition, **rank_metrics(cri, series)})
    return rows


def cumulative_sequence(merged: pd.DataFrame) -> list[dict]:
    """Spearman(CRI, Composite) entlang Kern(3) -> +ind_8 -> +ind_4 -> +ind_6 -> +ind_5.

    delta_rho_vs_previous zeigt, welche Erweiterung wie viel Divergenz erzeugt.
    """
    cri = merged[CRI_COMPOSITE_COL]
    rows: list[dict] = []
    previous_rho: float | None = None
    for step, cols in CUMULATIVE_SEQUENCE:
        metrics = rank_metrics(cri, mean_composite(merged, cols))
        rho = metrics["spearman_rho"]
        delta = float("nan") if previous_rho is None else float(rho - previous_rho)
        rows.append(
            {
                "step": step,
                "columns": list(cols),
                "n_indicators": len(cols),
                "delta_rho_vs_previous": delta,
                **metrics,
            }
        )
        previous_rho = rho
    return rows


def run_convergence(merged: pd.DataFrame) -> dict:
    """Vollstaendige C1-Messung fuer eine Population (gejointer df)."""
    return {
        "n_notices": int(len(merged)),
        "n_cri_composite_available": int(merged[CRI_COMPOSITE_COL].notna().sum()),
        "component_pairs": component_pair_correlations(merged),
        "composites": composite_comparisons(merged),
        "cumulative_sequence": cumulative_sequence(merged),
    }


def run_both_populations(merged: pd.DataFrame, placeholder_mask: pd.Series) -> dict:
    """C1 auf allen reliable Notices und nur auf Nicht-Platzhalter-Notices.

    Args:
        merged: Gejointer df (compute_cri_on_notices x scores).
        placeholder_mask: Boolesche Maske, index-aligniert zu merged
            (True = Notice traegt Platzhalterwert).

    Raises:
        ValueError: wenn die Maske nicht zur Zeilenzahl passt.
    """
    if len(placeholder_mask) != len(merged):
        raise ValueError(
            f"placeholder_mask hat {len(placeholder_mask)} Eintraege, merged {len(merged)}"
        )
    mask = placeholder_mask.to_numpy(dtype=bool)
    non_ph = merged.loc[~mask].reset_index(drop=True)
    return {
        "all_reliable": run_convergence(merged),
        "non_placeholder": {
            "n_placeholder_removed": int(mask.sum()),
            **run_convergence(non_ph),
        },
    }
