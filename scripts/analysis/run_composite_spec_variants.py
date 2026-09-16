"""B1.2-Runner: Composite-Spezifikationsvarianten auf sauberen v1.2-Daten (revision analysis).

Vergleicht die Varianten (a) 7 gleichgewichtet, (b) 6 ohne ind_5, (c) 5 wertfrei,
(d) zweistufig Prozess/Wert auf zwei Populationen:

    P1 Complete-Case (alle 7 Indikatoren berechenbar) -- echter Gewichtungstest
    P2 Vollpopulation reliable == True -- skipna-Mittel, effektive Gewichte dokumentiert

Vorab: v1.2-Stand verifizieren (Platzhalter-Records muessen ind_5 = NaN haben) und
pruefen, dass (a) den publizierten integrity_index reproduziert.

Usage:
    python -m scripts.analysis.run_composite_spec_variants
"""

from __future__ import annotations

import json
from datetime import date
from pathlib import Path

import pandas as pd

from scripts.analysis.composite_spec_variants import (
    ALTERNATIVE_SPECS,
    IND5_COL,
    REFERENCE_TOLERANCE,
    SPEC_A,
    SPEC_D,
    SPEC_LABELS,
    attach_placeholder_flag,
    compute_variants,
    ind5_process_correlation,
    run_population,
    select_complete_case,
    select_reliable,
    selection_statistics,
    verify_reference,
)
from scripts.analysis.top50_indicator_breakdown import deduplicate_clean

ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT / "data" / "processed"
SCORES_PATH = DATA_DIR / "integrity_scores.parquet"
CLEAN_PATH = DATA_DIR / "ted_cpv45_de_2018_2023_clean.parquet"
CONFIG_PATH = ROOT / "config" / "scoring_v1.2.yaml"
OUT_DIR = ROOT / "runs" / "P1-R2-measurements-2026-09-09"
OUT_JSON = OUT_DIR / "b12_composite_variants.json"
OUT_MD = OUT_DIR / "b12_composite_variants.md"

METRIC_COLUMNS = [
    ("spearman_rho", "Spearman rho"),
    ("kendall_tau", "Kendall tau"),
    ("top_50_overlap", "Top-50 Overlap"),
    ("top_1pct_overlap", "Top-1% Overlap"),
    ("top_5pct_overlap", "Top-5% Overlap"),
    ("pct_dezil_changers", "Dezil-Wechsler"),
]


def verify_v12_state(scores_flagged: pd.DataFrame) -> dict[str, float | int | bool]:
    """Belegt den v1.2-Stand ueber die Platzhalter-Behandlung (ind_5 NaN, ind_6 = 0).

    Raises:
        RuntimeError: wenn Platzhalter-Records ein berechnetes ind_5 tragen (= nicht v1.2)
    """
    ph = scores_flagged["is_placeholder"]
    n_ph = int(ph.sum())
    ph_ind5_nan = int(scores_flagged.loc[ph, IND5_COL].isna().sum())
    ph_ind6_zero = int((scores_flagged.loc[ph, "ind_6_contract_splitting"] == 0).sum())
    with_ind5 = scores_flagged.loc[scores_flagged[IND5_COL].notna(), "VALUE_EURO"]
    min_value_with_ind5 = float(with_ind5.min()) if len(with_ind5) else float("nan")
    nonph_value = ~ph & scores_flagged["value_is_null"].eq(False)
    nonph_ind5_nan = int(scores_flagged.loc[nonph_value, IND5_COL].isna().sum())

    if ph_ind5_nan != n_ph:
        raise RuntimeError(
            f"Kein v1.2-Stand: {n_ph - ph_ind5_nan} Platzhalter-Records tragen "
            "ein berechnetes ind_5"
        )
    return {
        "n_records": int(len(scores_flagged)),
        "n_placeholder": n_ph,
        "placeholder_share": float(ph.mean()),
        "placeholder_ind5_nan": ph_ind5_nan,
        "placeholder_ind6_zero": ph_ind6_zero,
        "n_value_null": int(scores_flagged["value_is_null"].sum()),
        "min_value_eur_with_ind5": min_value_with_ind5,
        "nonplaceholder_with_value_ind5_nan": nonph_ind5_nan,
        "v12_confirmed": True,
    }


def _fmt(value: object, digits: int = 4) -> str:
    """Formatiert Zahlen fuer die Markdown-Tabelle; NaN wird als 'n/a' ausgegeben."""
    if isinstance(value, float):
        if value != value:  # NaN
            return "n/a"
        return f"{value:.{digits}f}"
    return str(value)


def _metric_table(comparisons: dict[str, dict[str, float | int]]) -> list[str]:
    header = "| Variante | n | " + " | ".join(label for _, label in METRIC_COLUMNS) + " |"
    sep = "|---|---:|" + "|".join("---:" for _ in METRIC_COLUMNS) + "|"
    rows = [header, sep]
    for spec in ALTERNATIVE_SPECS:
        comp = comparisons[spec]
        cells = [_fmt(comp[key]) for key, _ in METRIC_COLUMNS]
        rows.append(f"| {SPEC_LABELS[spec]} | {comp['n_matched']:,} | " + " | ".join(cells) + " |")
    return rows


def _weights_table(weights: dict[str, dict[str, float]]) -> list[str]:
    rows = ["| Variante | Anzahl berechenbarer Indikatoren k : Anteil |", "|---|---|"]
    for spec, dist in weights.items():
        parts = ", ".join(f"{k}: {v:.3f}" for k, v in dist.items())
        rows.append(f"| {SPEC_LABELS[spec]} | {parts} |")
    return rows


def build_interpretation(results: dict[str, object]) -> list[str]:
    """Nuechterne, zahlengetriebene Einordnung ohne Werturteil (3-4 Saetze)."""
    p1 = results["populations"]["P1_complete_case"]
    p2 = results["populations"]["P2_reliable_skipna"]
    comp_b = p1["comparisons"]["spec_b_6_wo_ind5"]
    comp_c = p1["comparisons"]["spec_c_5_valuefree"]
    comp_d = p1["comparisons"]["spec_d_two_stage"]
    dom = p1["dominance_top_1pct"]
    corr = results["ind5_vs_process_composite_P1_nonplaceholder"]
    sel = results["selection_P1_vs_total"]
    ver = results["data_verification"]
    n_ind5_missing = ver["n_placeholder"] + ver["n_value_null"]

    sentences = [
        (
            f"Auf der Complete-Case-Population (n = {sel['n_subset']:,}, "
            f"{sel['share_of_total']:.1%} aller Notices, per Konstruktion 0 % Platzhalter) "
            f"liegt Spearman rho gegen (a) bei {comp_b['spearman_rho']:.3f} ohne ind_5, "
            f"{comp_c['spearman_rho']:.3f} wertfrei und {comp_d['spearman_rho']:.3f} zweistufig; "
            f"die Top-1%-Ueberlappung betraegt {comp_b['top_1pct_overlap']:.1%}, "
            f"{comp_c['top_1pct_overlap']:.1%} bzw. {comp_d['top_1pct_overlap']:.1%}."
        ),
        (
            f"In den Top-1 % von (a) ist ind_5 bei {dom['share_ind5_max_strict']:.1%} der Records "
            f"der strikt hoechste Einzelindikator (Gesamtpopulation P1: "
            f"{dom['share_ind5_max_strict_population']:.1%}); ind_5 korreliert mit dem "
            f"Prozess-Composite (c) unter Nicht-Platzhalter-Records mit "
            f"rho = {corr['spearman_rho']:.3f} (n = {corr['n']:,})."
        ),
        (
            f"Auf der Vollpopulation P2 (n = {p2['n']:,}, skipna-Mittel) ergeben sich "
            f"rho = {p2['comparisons']['spec_b_6_wo_ind5']['spearman_rho']:.3f} (b), "
            f"{p2['comparisons']['spec_c_5_valuefree']['spearman_rho']:.3f} (c), "
            f"{p2['comparisons']['spec_d_two_stage']['spearman_rho']:.3f} (d); dort variieren "
            f"die effektiven Gewichte, weil ind_5 bei "
            f"{n_ind5_missing:,} "
            f"Records (Platzhalter und NULL-Werte) nicht berechenbar ist."
        ),
        (
            "Ob diese Groessenordnungen als Dominanz von ind_5 zu lesen sind, ist eine "
            "Interpretationsfrage fuer den Manuskripttext; die Kennzahlen selbst enthalten "
            "kein Urteil ueber die Angemessenheit der Gleichgewichtung."
        ),
    ]
    return sentences


def write_markdown(results: dict[str, object]) -> str:
    ver = results["data_verification"]
    ref = results["reference_check"]
    sel = results["selection_P1_vs_total"]
    corr = results["ind5_vs_process_composite_P1_nonplaceholder"]
    lines: list[str] = [
        "# B1.2 -- Composite-Spezifikationsvarianten auf sauberen v1.2-Daten",
        "",
        f"Stand: {results['run_date']} | Daten: "
        "`data/processed/integrity_scores.parquet` (v1.2) + "
        "`ted_cpv45_de_2018_2023_clean.parquet` | Skript: "
        "`python -m scripts.analysis.run_composite_spec_variants`",
        "",
        "## Datenverifikation (v1.2-Stand)",
        "",
        f"- Notices: {ver['n_records']:,}; Platzhalter (VALUE_EURO < 100 & notna): "
        f"{ver['n_placeholder']:,} ({ver['placeholder_share']:.1%}); "
        f"VALUE NULL: {ver['n_value_null']:,}",
        f"- Platzhalter mit ind_5 = NaN: "
        f"{ver['placeholder_ind5_nan']:,}/{ver['n_placeholder']:,}; "
        f"mit ind_6 = 0: {ver['placeholder_ind6_zero']:,}/{ver['n_placeholder']:,}",
        f"- Kleinster VALUE_EURO mit berechnetem ind_5: {ver['min_value_eur_with_ind5']:.2f} "
        "(= min_value_eur aus `config/scoring_v1.2.yaml`)",
        f"- Nicht-Platzhalter mit Wert >= 100, aber ind_5 = NaN: "
        f"{ver['nonplaceholder_with_value_ind5_nan']:,} "
        "(Kohorten-/CPV-Bedingung, nicht Platzhalter)",
        f"- Referenz (a) vs. publizierter integrity_index: max. Abweichung "
        f"{ref['max_abs_deviation']:.2e}, {ref['n_exceeding_tolerance']} Records ueber Toleranz "
        f"{REFERENCE_TOLERANCE:.0e}, NaN-Mismatch {ref['n_nan_mismatch']}",
        "",
        "## Spezifikationen",
        "",
        "Composite = Mittel (skipna) der berechenbaren Indikatoren (publizierte Regel).",
        "",
    ]
    for spec in [SPEC_A, *ALTERNATIVE_SPECS]:
        lines.append(f"- {SPEC_LABELS[spec]}")
    lines += [
        "",
        f"{SPEC_LABELS[SPEC_D]}: Prozess = Mittel(ind_1, ind_2, ind_3, ind_4, ind_8), "
        "Wert = Mittel(ind_5, ind_6), Composite = 0.5 Prozess + 0.5 Wert; "
        "fehlt die Wert-Dimension, zaehlt nur Prozess.",
        "",
        "## Selektionsstatistik P1 (Complete-Case) vs. Gesamt",
        "",
        "| Kennzahl | Gesamt | P1 Complete-Case |",
        "|---|---:|---:|",
        f"| n | {sel['n_total']:,} | {sel['n_subset']:,} ({sel['share_of_total']:.1%}) |",
        f"| Platzhalter-Anteil | {sel['placeholder_share_total']:.1%} | "
        f"{sel['placeholder_share_subset']:.1%} |",
        f"| reliable-Anteil | {sel['reliable_share_total']:.1%} | "
        f"{sel['reliable_share_subset']:.1%} |",
        "",
        "Platzhalter-Records haben in v1.2 ind_5 = NaN und fallen daher per Konstruktion aus P1 "
        "heraus; ebenso Records mit VALUE_EURO NULL. P1 ist somit die platzhalterfreie "
        "Teilpopulation mit vollstaendigen Inputs.",
        "",
    ]
    for key, title in [
        ("P1_complete_case", "P1 Complete-Case (alle 7 Indikatoren berechenbar)"),
        ("P2_reliable_skipna", "P2 Vollpopulation reliable == True (skipna-Mittel)"),
    ]:
        pop = results["populations"][key]
        dom = pop["dominance_top_1pct"]
        lines += [f"## {title} -- n = {pop['n']:,}", "", "### Metriken gegen (a)", ""]
        lines += _metric_table(pop["comparisons"])
        top1 = pop["comparisons"][ALTERNATIVE_SPECS[0]]["top_1pct_n"]
        top5 = pop["comparisons"][ALTERNATIVE_SPECS[0]]["top_5pct_n"]
        lines += [
            "",
            f"Top-1 % = {top1:,} Records, Top-5 % = {top5:,} Records.",
            "",
            "### Effektive Gewichte (Anteil Records je Anzahl berechenbarer Indikatoren)",
            "",
        ]
        lines += _weights_table(pop["effective_weights"])
        lines += [
            "",
            "### Dominanz-Mass ind_5 in den Top-1 % von (a)",
            "",
            f"- Top-1 %: n = {dom['n_top']:,}; ind_5 strikt hoechster Einzelindikator bei "
            f"{dom['n_ind5_max_strict']:,} Records ({dom['share_ind5_max_strict']:.1%}); "
            f"Ties mit dem Maximum der uebrigen: {dom['n_ind5_tied_max']:,} "
            f"(inkl. Ties {dom['share_ind5_max_incl_ties']:.1%})",
            f"- Gesamtpopulation dieser Population: ind_5 strikt hoechster Einzelindikator bei "
            f"{dom['share_ind5_max_strict_population']:.1%} der Records",
            "",
        ]
    lines += [
        "## ind_5 vs. Prozess-Composite (c) -- P1, Nicht-Platzhalter",
        "",
        f"Spearman rho = {corr['spearman_rho']:.4f} "
        f"(n = {corr['n']:,}, p = {corr['p_value']:.2e})",
        "",
        "## Einordnung",
        "",
    ]
    lines += build_interpretation(results)
    lines.append("")
    return "\n".join(lines)


def main() -> None:
    print("=== B1.2: Composite-Spezifikationsvarianten (v1.2) ===\n")
    scores = pd.read_parquet(SCORES_PATH)
    clean = pd.read_parquet(CLEAN_PATH, columns=["ID_NOTICE_CAN", "VALUE_EURO"])
    print(f"Scores: {len(scores):,} Notices | Clean: {len(clean):,} Lot-Zeilen")

    flagged = attach_placeholder_flag(scores, deduplicate_clean(clean))
    verification = verify_v12_state(flagged)
    print(
        f"v1.2 verifiziert: {verification['placeholder_ind5_nan']:,}/"
        f"{verification['n_placeholder']:,} Platzhalter mit ind_5 = NaN; "
        f"min VALUE mit ind_5 = {verification['min_value_eur_with_ind5']:.2f}"
    )

    variants = compute_variants(flagged)
    reference = verify_reference(variants)
    print(
        f"Referenz (a) vs integrity_index: max. Abw. {reference['max_abs_deviation']:.2e}, "
        f"{reference['n_exceeding_tolerance']} ueber Toleranz"
    )
    if reference["n_exceeding_tolerance"] or reference["n_nan_mismatch"]:
        raise RuntimeError("Variante (a) reproduziert den publizierten integrity_index nicht")

    p1 = select_complete_case(variants)
    p2 = select_reliable(variants)
    selection = selection_statistics(variants, p1)
    print(
        f"P1 Complete-Case: n = {selection['n_subset']:,} ({selection['share_of_total']:.1%}), "
        f"Platzhalter {selection['placeholder_share_subset']:.1%}, "
        f"reliable {selection['reliable_share_subset']:.1%}"
    )
    print(f"P2 reliable: n = {len(p2):,}\n")

    results: dict[str, object] = {
        "test": "b12_composite_spec_variants",
        "run_date": date.today().isoformat(),
        "scoring_config": str(CONFIG_PATH.relative_to(ROOT)),
        "data_verification": verification,
        "reference_check": reference,
        "selection_P1_vs_total": selection,
        "populations": {
            "P1_complete_case": run_population(p1),
            "P2_reliable_skipna": run_population(p2),
        },
        "ind5_vs_process_composite_P1_nonplaceholder": ind5_process_correlation(
            p1.loc[~p1["is_placeholder"]]
        ),
    }

    for key, pop in results["populations"].items():
        print(f"--- {key} (n = {pop['n']:,}) ---")
        for spec, comp in pop["comparisons"].items():
            print(
                f"  {SPEC_LABELS[spec]}: rho={comp['spearman_rho']:.4f} "
                f"tau={comp['kendall_tau']:.4f} "
                f"top50={comp['top_50_overlap']:.3f} top1%={comp['top_1pct_overlap']:.3f} "
                f"top5%={comp['top_5pct_overlap']:.3f} dezil={comp['pct_dezil_changers']:.3f}"
            )
        dom = pop["dominance_top_1pct"]
        print(
            f"  Dominanz Top-1%: ind_5 strikt max bei {dom['share_ind5_max_strict']:.1%} "
            f"(Population {dom['share_ind5_max_strict_population']:.1%})"
        )
    corr = results["ind5_vs_process_composite_P1_nonplaceholder"]
    print(f"\nind_5 vs (c) in P1 non-PH: rho={corr['spearman_rho']:.4f} (n={corr['n']:,})")

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
    OUT_MD.write_text(write_markdown(results), encoding="utf-8")
    print(f"\nGespeichert: {OUT_JSON.relative_to(ROOT)}\n             {OUT_MD.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
