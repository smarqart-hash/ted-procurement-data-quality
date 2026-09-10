"""C1b-Runner: Shapley-Attribution der C1-Zerlegung (Reihenfolgeabhaengigkeit, R3.2c).

Datenpfad identisch zu run_cri_convergence (C1): aggregate_to_notice_level ->
apply_entity_mapping -> compute_cri_proxy -> Inner Join integrity_scores.parquet
(v1.2, reliable == True) -> Platzhalter-Maske nach B1-Konvention. Die C1-Sequenz wird
gegen c1_cri_convergence.json rueckgeprueft (muss bis auf Float-Rauschen identisch sein).

Schreibt runs/P1-R2-measurements-2026-09-09/c1b_shapley.{json,md}.

Usage:
    python -m scripts.analysis.run_cri_convergence_shapley
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.analysis.cri_convergence import compute_cri_on_notices, join_cri_with_scores
from scripts.analysis.cri_convergence_shapley import (
    C1_ORDER,
    EXTENSION_LABELS,
    REVERSED_ORDER,
    run_both_populations_shapley,
)
from scripts.analysis.deepdive import apply_entity_mapping
from scripts.analysis.top50_indicator_breakdown import deduplicate_clean, is_placeholder
from scripts.scoring.compute_scores import aggregate_to_notice_level

ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT / "data" / "processed"
OUT_DIR = ROOT / "runs" / "P1-R2-measurements-2026-09-09"
OUT_STEM = "c1b_shapley"
C1_JSON = OUT_DIR / "c1_cri_convergence.json"
C1_MATCH_TOLERANCE = 1e-6  # Float-Rauschen (BLAS-Summation in spearmanr) liegt bei ~1e-9


def _fmt(value: float | None, digits: int = 4) -> str:
    """Zahl fuer Markdown formatieren; NaN als 'n/a' (konsolensicher)."""
    if value is None or (isinstance(value, float) and np.isnan(value)):
        return "n/a"
    return f"{value:.{digits}f}"


def _signed(value: float, digits: int = 4) -> str:
    """Vorzeichenbehaftete Formatierung fuer Deltas/Shapley-Werte."""
    if isinstance(value, float) and np.isnan(value):
        return "n/a"
    return f"{value:+.{digits}f}"


def _subset_table(rows: list[dict]) -> str:
    lines = [
        "| Teilmenge | #Ind | Spearman rho | Kendall tau | Top-1% (C1) | Top-1% (rank-min) | "
        "Top-5% (C1) | Top-5% (rank-min) | Tie-Diff Top-5% |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for r in rows:
        lines.append(
            f"| {r['key']} | {r['n_indicators']} | {_fmt(r['spearman_rho'])} | "
            f"{_fmt(r['kendall_tau'])} | {_fmt(r['top_1pct_overlap'], 3)} | "
            f"{_fmt(r['top_1pct_overlap_rankmin'], 3)} | {_fmt(r['top_5pct_overlap'], 3)} | "
            f"{_fmt(r['top_5pct_overlap_rankmin'], 3)} | {_signed(r['top_5pct_tie_diff'])} |"
        )
    return "\n".join(lines)


def _shapley_table(shapley: dict, metric_rho: str, metric_top: str, top_label: str) -> str:
    rho = shapley[metric_rho]
    top = shapley[metric_top]
    lines = [
        "| Erweiterung | Shapley rho | min rho (Vorgaenger) | max rho (Vorgaenger) | "
        f"Spanne rho | Shapley {top_label} | min {top_label} (Vorgaenger) | "
        f"max {top_label} (Vorgaenger) | Spanne {top_label} |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for label in EXTENSION_LABELS:
        r = rho["per_extension"][label]
        t = top["per_extension"][label]
        lines.append(
            f"| {label} | {_signed(r['shapley'])} | {_signed(r['min_marginal'])} "
            f"({r['min_preceding']}) | {_signed(r['max_marginal'])} ({r['max_preceding']}) | "
            f"{_fmt(r['range_marginal'])} | {_signed(t['shapley'], 3)} | "
            f"{_signed(t['min_marginal'], 3)} ({t['min_preceding']}) | "
            f"{_signed(t['max_marginal'], 3)} ({t['max_preceding']}) | "
            f"{_fmt(t['range_marginal'], 3)} |"
        )
    lines.append(
        f"| **Summe** | {_signed(rho['sum_shapley'])} | | | | "
        f"{_signed(top['sum_shapley'], 3)} | | | |"
    )
    lines.append(
        f"| Kern -> Voll | {_signed(rho['total_difference'])} | | | | "
        f"{_signed(top['total_difference'], 3)} | | | |"
    )
    return "\n".join(lines)


def _secondary_shapley_table(shapley: dict) -> str:
    """Kompakte Shapley-Tabelle fuer tau, Top-1% und rank-min-Varianten."""
    metrics = [
        ("kendall_tau", "tau", 4),
        ("top_1pct_overlap", "Top-1% (C1)", 3),
        ("top_1pct_overlap_rankmin", "Top-1% (rank-min)", 3),
        ("top_5pct_overlap_rankmin", "Top-5% (rank-min)", 3),
    ]
    header_cells = " | ".join(f"Shapley {lbl} [min; max]" for _, lbl, _ in metrics)
    header = f"| Erweiterung | {header_cells} |"
    lines = [header, "|---|" + "---:|" * len(metrics)]
    for label in EXTENSION_LABELS:
        cells = []
        for metric, _, digits in metrics:
            r = shapley[metric]["per_extension"][label]
            cells.append(
                f"{_signed(r['shapley'], digits)} [{_signed(r['min_marginal'], digits)}; "
                f"{_signed(r['max_marginal'], digits)}]"
            )
        lines.append(f"| {label} | " + " | ".join(cells) + " |")
    return "\n".join(lines)


def _sequence_table(rows: list[dict]) -> str:
    lines = [
        "| Schritt | #Ind | Spearman rho | Delta rho | Kendall tau | Delta tau | Top-5% (C1) | "
        "Delta Top-5% | Top-5% (rank-min) |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for r in rows:
        lines.append(
            f"| {r['step']} | {r['n_indicators']} | {_fmt(r['spearman_rho'])} | "
            f"{_signed(r['delta_spearman_rho'])} | {_fmt(r['kendall_tau'])} | "
            f"{_signed(r['delta_kendall_tau'])} | {_fmt(r['top_5pct_overlap'], 3)} | "
            f"{_signed(r['delta_top_5pct_overlap'], 3)} | "
            f"{_fmt(r['top_5pct_overlap_rankmin'], 3)} |"
        )
    return "\n".join(lines)


def _tie_table(tie: dict) -> str:
    lines = [
        "| Top-k | k | max |Diff| (rank-min - C1) | Teilmenge | #Teilmengen mit Diff != 0 | "
        "max Top-Mengen-Groesse (rank-min) |",
        "|---|---:|---:|---|---:|---:|",
    ]
    for label, entry in tie.items():
        k_str = ", ".join(str(k) for k in entry["k"])
        lines.append(
            f"| {label} | {k_str} | {_fmt(entry['max_abs_tie_diff'], 4)} | "
            f"{entry['max_abs_tie_diff_subset']} | {entry['n_subsets_with_nonzero_diff']} | "
            f"{entry['max_top_set_size_rankmin']:,} |"
        )
    return "\n".join(lines)


def _population_section(title: str, pop: dict) -> str:
    extra = ""
    if "n_placeholder_removed" in pop:
        extra = f" (Platzhalter-Notices entfernt: {pop['n_placeholder_removed']:,})"
    seq = pop["sequences"]
    return "\n".join(
        [
            f"## {title}",
            "",
            f"n = {pop['n_notices']:,} Notices{extra}; {pop['n_subsets']} Teilmengen.",
            "",
            "### (a) Alle 16 Teilmengen (Composite = mean skipna(Kern + Teilmenge) vs. CRI-Proxy)",
            "",
            _subset_table(pop["subsets"]),
            "",
            "### (b) Shapley-Attribution je Erweiterung — Spearman rho und Top-5%-Overlap (C1)",
            "",
            "Shapley = Mittel des marginalen Beitrags ueber alle 24 Reihenfolgen (exakt aus den "
            "16 Teilmengen; Kontrollrechnung ueber Permutationen identisch). min/max = "
            "kleinster/groesster marginaler Beitrag je nach Vorgaenger-Teilmenge; "
            "Spanne = max - min.",
            "",
            _shapley_table(pop["shapley"], "spearman_rho", "top_5pct_overlap", "Top-5%"),
            "",
            "Sekundaer (tau, Top-1%, rank-min-Varianten):",
            "",
            _secondary_shapley_table(pop["shapley"]),
            "",
            "### (c) Sequenzen: C1-Reihenfolge vs. umgekehrte Reihenfolge",
            "",
            f"C1-Reihenfolge: Kern -> {' -> '.join('+' + s for s in seq['c1_order']['order'])}",
            "",
            _sequence_table(seq["c1_order"]["rows"]),
            "",
            f"Umgekehrt: Kern -> {' -> '.join('+' + s for s in seq['reversed_order']['order'])}",
            "",
            _sequence_table(seq["reversed_order"]["rows"]),
            "",
            "### (d) Tie-Sensitivitaet der Top-k-Overlaps (C1: nlargest keep='first' vs. "
            "rank(method='min') <= k)",
            "",
            _tie_table(pop["tie_sensitivity"]),
            "",
        ]
    )


def _interpretation(result: dict) -> str:
    """Drei nuechterne Saetze aus den Zahlen der All-reliable-Population."""
    pop = result["populations"]["all_reliable"]
    rho = pop["shapley"]["spearman_rho"]["per_extension"]
    top = pop["shapley"]["top_5pct_overlap"]["per_extension"]
    fwd = {r["step"]: r for r in pop["sequences"]["c1_order"]["rows"]}
    bwd = {r["step"]: r for r in pop["sequences"]["reversed_order"]["rows"]}
    widest = max(EXTENSION_LABELS, key=lambda lbl: rho[lbl]["range_marginal"])
    tie = pop["tie_sensitivity"]

    parts_rho = ", ".join(
        f"{lbl} {_signed(rho[lbl]['shapley'], 3)} "
        f"[{_signed(rho[lbl]['min_marginal'], 3)}; {_signed(rho[lbl]['max_marginal'], 3)}]"
        for lbl in EXTENSION_LABELS
    )
    sentence_1 = (
        f"Die Shapley-Attribution der rho-Differenz Kern -> Voll "
        f"({_signed(pop['shapley']['spearman_rho']['total_difference'], 3)}) ergibt {parts_rho}; "
        f"die groesste Interaktionsspanne zeigt {widest} "
        f"(Spanne {_fmt(rho[widest]['range_marginal'], 3)}), d. h. der marginale Beitrag dieser "
        f"Erweiterung haengt in dieser Groessenordnung davon ab, welche Erweiterungen bereits "
        f"im Composite sind."
    )
    sentence_2 = (
        f"In umgekehrter Reihenfolge betraegt Delta rho beim ersten Schritt +ind_5 "
        f"{_signed(bwd['+ind_5']['delta_spearman_rho'], 3)} (C1-Reihenfolge, als letzter Schritt: "
        f"{_signed(fwd['+ind_5']['delta_spearman_rho'], 3)}) und bei +ind_4 "
        f"{_signed(bwd['+ind_4']['delta_spearman_rho'], 3)} (C1: "
        f"{_signed(fwd['+ind_4']['delta_spearman_rho'], 3)}); die Einzelschritt-Deltas sind "
        f"damit Pfadgroessen der jeweiligen Reihenfolge und keine additiven Anteile der "
        f"Erweiterungen an der Gesamtdivergenz."
    )
    sentence_3 = (
        f"Fuer den Top-5%-Overlap ist ind_6 nicht neutral (Shapley "
        f"{_signed(top['ind_6']['shapley'], 3)}, min/max "
        f"{_signed(top['ind_6']['min_marginal'], 3)}/{_signed(top['ind_6']['max_marginal'], 3)}), "
        f"waehrend sein rho-Beitrag bei {_signed(rho['ind_6']['shapley'], 3)} liegt; die "
        f"Tie-Sensitivitaet der Top-k-Overlaps betraegt maximal "
        f"{_fmt(tie['5pct']['max_abs_tie_diff'], 4)} (Top-5%) bzw. "
        f"{_fmt(tie['1pct']['max_abs_tie_diff'], 4)} (Top-1%) ueber alle 16 Teilmengen."
    )
    return " ".join([sentence_1, sentence_2, sentence_3])


def build_markdown(result: dict) -> str:
    meta = result["meta"]
    parts = [
        "# C1b — Reihenfolgeabhaengigkeit der C1-Zerlegung: Shapley-Attribution "
        "(DAP-2026-0083, R3.2c)",
        "",
        f"Datum: {meta['date']} · Skript: "
        "`python -m scripts.analysis.run_cri_convergence_shapley`",
        "",
        "**Anlass:** Codex-Review Befund 4 (review-codex-measurements.md): Die C1-Deltas sind "
        "reihenfolgeabhaengig und keine additiven Anteile; ind_6 ist rho-neutral, senkt aber "
        "den Top-5%-Overlap. Befund 1: Top-k-Overlaps in C1 sind eingabereihenfolgeabhaengig "
        "bei Bindungen.",
        "",
        "**Grenze:** Wie C1 keine Validierung (konstruktionsbedingte Konvergenz). Shapley-Werte "
        "sind eine Attributionskonvention (Mittel ueber alle Reihenfolgen), keine kausalen und "
        "keine additiven Prozentanteile; nur ihre Summe ist per Konstruktion gleich der "
        "Gesamtdifferenz Kern -> Voll.",
        "",
        "## Setup",
        "",
        f"- Lots (clean): {meta['n_lots_clean']:,}; Notices nach aggregate_to_notice_level: "
        f"{meta['n_notices_aggregated']:,}",
        f"- Scores v1.2: {meta['n_scores_total']:,} Notices, davon reliable: "
        f"{meta['n_scores_reliable']:,}",
        f"- Inner Join (reliable): {meta['n_joined_reliable']:,} Notices; Platzhalter-Notices im "
        f"Join (B1-Konvention): {meta['n_placeholder_in_join']:,}",
        f"- Kern: ind_1, ind_2, ind_3; Erweiterungen: {', '.join(EXTENSION_LABELS)}; "
        f"C1-Reihenfolge: {' -> '.join(C1_ORDER)}; umgekehrt: {' -> '.join(REVERSED_ORDER)}",
        f"- Rueckpruefung gegen C1 (c1_cri_convergence.json, Sequenz in C1-Reihenfolge): "
        f"max |Diff rho| = {_fmt(meta['c1_match_max_abs_diff_rho'], 12)}, "
        f"max |Diff Top-5%| = {_fmt(meta['c1_match_max_abs_diff_top5'], 12)}",
        "- Top-k-Overlap rank-min: |Top_a ∩ Top_b| / k mit rank(method='min') <= k; Top-Mengen "
        "koennen bei Bindungen an der Grenze groesser als k sein (Groessen in JSON).",
        "",
        _population_section(
            "Population A: alle reliable Notices", result["populations"]["all_reliable"]
        ),
        _population_section(
            "Population B: nur Nicht-Platzhalter-Notices",
            result["populations"]["non_placeholder"],
        ),
        "## Interpretation",
        "",
        result["interpretation"],
        "",
    ]
    return "\n".join(parts)


def _check_against_c1(populations: dict) -> dict[str, float]:
    """Vergleicht die C1-Reihenfolge-Sequenz mit c1_cri_convergence.json (falls vorhanden).

    Raises:
        ValueError: wenn rho oder Top-5%-Overlap ueber die Toleranz hinaus abweichen.
    """
    if not C1_JSON.exists():
        raise FileNotFoundError(f"C1-Referenz fehlt: {C1_JSON}")
    c1 = json.loads(C1_JSON.read_text(encoding="utf-8"))
    max_rho = 0.0
    max_top5 = 0.0
    for pop_name in ("all_reliable", "non_placeholder"):
        ref_rows = c1["populations"][pop_name]["cumulative_sequence"]
        our_rows = populations[pop_name]["sequences"]["c1_order"]["rows"]
        if [r["step"] for r in ref_rows] != [r["step"] for r in our_rows]:
            raise ValueError(f"Schrittfolge weicht von C1 ab ({pop_name})")
        for ref, ours in zip(ref_rows, our_rows):
            max_rho = max(max_rho, abs(ref["spearman_rho"] - ours["spearman_rho"]))
            max_top5 = max(max_top5, abs(ref["top_5pct_overlap"] - ours["top_5pct_overlap"]))
    if max_rho > C1_MATCH_TOLERANCE or max_top5 > C1_MATCH_TOLERANCE:
        raise ValueError(
            f"C1-Sequenz nicht reproduziert: max|Diff rho|={max_rho}, max|Diff top5|={max_top5}"
        )
    return {"c1_match_max_abs_diff_rho": max_rho, "c1_match_max_abs_diff_top5": max_top5}


def main() -> None:
    print("=== C1b: Shapley-Attribution der C1-Zerlegung ===\n")

    df_clean = pd.read_parquet(DATA_DIR / "ted_cpv45_de_2018_2023_clean.parquet")
    scores = pd.read_parquet(DATA_DIR / "integrity_scores.parquet")
    print(f"Clean Lots: {len(df_clean):,}")
    print(f"Scores v1.2: {len(scores):,} Notices, reliable: {int(scores['reliable'].sum()):,}")

    # Notice-Level exakt wie C1 (run_cri_convergence.main)
    df_notices = aggregate_to_notice_level(df_clean)
    df_notices = apply_entity_mapping(
        df_notices,
        buyer_mapping_path=str(DATA_DIR / "entity_mapping_buyers.parquet"),
        supplier_mapping_path=str(DATA_DIR / "entity_mapping_suppliers.parquet"),
    )
    print(f"Notices aggregiert: {len(df_notices):,}")

    cri = compute_cri_on_notices(df_notices)
    merged = join_cri_with_scores(cri, scores, reliable_only=True)
    print(f"Inner Join (reliable): {len(merged):,} Notices")

    # Platzhalter-Maske auf Notice-Ebene (B1-Konvention, wie C1)
    clean_dedup = deduplicate_clean(df_clean)[["ID_NOTICE_CAN", "VALUE_EURO"]]
    value_map = merged[["ID_NOTICE_CAN"]].merge(clean_dedup, on="ID_NOTICE_CAN", how="left")
    if len(value_map) != len(merged):
        raise ValueError("Platzhalter-Join hat Zeilenzahl veraendert")
    ph_mask = is_placeholder(value_map["VALUE_EURO"])
    print(f"Platzhalter-Notices im Join: {int(ph_mask.sum()):,}\n")

    populations = run_both_populations_shapley(merged, ph_mask)
    c1_match = _check_against_c1(populations)
    print(
        f"Rueckpruefung C1-Sequenz: max|Diff rho|={c1_match['c1_match_max_abs_diff_rho']:.2e}, "
        f"max|Diff top5|={c1_match['c1_match_max_abs_diff_top5']:.2e}\n"
    )

    result: dict = {
        "measurement": "C1b_cri_convergence_shapley",
        "meta": {
            "date": "2026-09-09",
            "n_lots_clean": int(len(df_clean)),
            "n_notices_aggregated": int(len(df_notices)),
            "n_scores_total": int(len(scores)),
            "n_scores_reliable": int(scores["reliable"].sum()),
            "n_joined_reliable": int(len(merged)),
            "n_placeholder_in_join": int(ph_mask.sum()),
            "core": [
                "ind_1_single_bidder",
                "ind_2_short_deadline",
                "ind_3_procedure_transparency",
            ],
            "extensions": list(EXTENSION_LABELS),
            "c1_order": list(C1_ORDER),
            "reversed_order": list(REVERSED_ORDER),
            "n_subsets": 16,
            "n_orderings": 24,
            "top_k_methods": {
                "c1": "nlargest(k, keep='first') — eingabereihenfolgeabhaengig bei Bindungen",
                "rankmin": "rank(method='min', ascending=False) <= k — tie-inklusiv, "
                "share = |A∩B|/k",
            },
            **c1_match,
        },
        "populations": populations,
    }
    result["interpretation"] = _interpretation(result)

    for pop_name in ("all_reliable", "non_placeholder"):
        pop = populations[pop_name]
        print(f"--- {pop_name} (n={pop['n_notices']:,}) ---")
        for metric in ("spearman_rho", "top_5pct_overlap"):
            sh = pop["shapley"][metric]
            print(
                f"  Shapley {metric}: total={sh['total_difference']:+.4f} "
                f"sum={sh['sum_shapley']:+.4f}"
            )
            for label in EXTENSION_LABELS:
                r = sh["per_extension"][label]
                print(
                    f"    {label}: {r['shapley']:+.4f}  min={r['min_marginal']:+.4f} "
                    f"({r['min_preceding']})  max={r['max_marginal']:+.4f} ({r['max_preceding']})"
                )
        for name in ("c1_order", "reversed_order"):
            rows = pop["sequences"][name]["rows"]
            path = "  ".join(
                f"{r['step']} rho={r['spearman_rho']:.4f} top5={r['top_5pct_overlap']:.3f}"
                for r in rows
            )
            print(f"  {name}: {path}")
        for label, entry in pop["tie_sensitivity"].items():
            print(
                f"  tie {label}: max|diff|={entry['max_abs_tie_diff']:.4f} "
                f"({entry['max_abs_tie_diff_subset']}), "
                f"nonzero={entry['n_subsets_with_nonzero_diff']}/16"
            )
        print()

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    json_path = OUT_DIR / f"{OUT_STEM}.json"
    md_path = OUT_DIR / f"{OUT_STEM}.md"
    json_path.write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
    md_path.write_text(build_markdown(result), encoding="utf-8")
    print(f"Ergebnis gespeichert: {json_path.relative_to(ROOT)}")
    print(f"Ergebnis gespeichert: {md_path.relative_to(ROOT)}")
    print(f"\n{result['interpretation']}")


if __name__ == "__main__":
    main()
