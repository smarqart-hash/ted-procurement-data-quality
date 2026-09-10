"""C1b: Reihenfolgeabhaengigkeit der C1-Zerlegung (Shapley-Attribution, R3.2c-Nachtrag).

Codex-Review (review-codex-measurements.md, Befund 4) zur Messung C1: Die Deltas der
kumulativen Sequenz Kern(3) -> +ind_8 -> +ind_4 -> +ind_6 -> +ind_5 summieren sich nur
entlang der gewaehlten Reihenfolge; wegen Rangbildung, Interaktionen und Umgewichtung
sind sie keine intrinsischen (additiven) Anteile. Ausserdem ist ind_6 zwar rho-neutral,
senkt aber den Top-5%-Overlap.

Dieses Modul quantifiziert die Reihenfolgeabhaengigkeit:
  (a) alle 2^4 = 16 Teilmengen der Erweiterungen {ind_8, ind_4, ind_6, ind_5} zum Kern
      {ind_1, ind_2, ind_3}; je Teilmenge Spearman rho, Kendall tau, Top-1%/Top-5%-Overlap
      gegen den CRI-Proxy-Composite,
  (b) Shapley-Attribution je Erweiterung (Mittel des marginalen Beitrags ueber alle
      4! = 24 Reihenfolgen, exakt aus den 16 Teilmengen) plus min/max des marginalen
      Beitrags ueber die Reihenfolgen (Interaktionsspanne),
  (c) die umgekehrte Sequenz (+ind_5 zuerst) als Kontrast zur C1-Sequenz,
  (d) Tie-Sensitivitaet der Top-k-Overlaps: C1-Methode (nlargest keep='first',
      eingabereihenfolgeabhaengig) vs. rank(method='min') <= k (Codex-Befund 1).

Grenze wie C1: Keine Validierung. Die Konvergenz ist konstruktionsbedingt (geteilte
Kernkomponenten). Shapley-Werte sind eine Attributionskonvention, keine kausalen oder
additiven Prozentanteile; ihre Summe entspricht per Konstruktion der Gesamtdifferenz
Kern -> Voll, die einzelnen Werte bleiben von der Interaktionsstruktur abhaengig.

Datenladen, Join, Composite und Metriken kommen unveraendert aus `cri_convergence.py`.
"""

from __future__ import annotations

import itertools
import math

import pandas as pd

from scripts.analysis.cri_convergence import (
    CORE_COLS,
    CRI_COMPOSITE_COL,
    TOP_FRACTIONS,
    _frac_label,
    mean_composite,
    rank_metrics,
)

# Erweiterungen in C1-Reihenfolge (Label -> Spalte im Framework)
EXTENSIONS: dict[str, str] = {
    "ind_8": "ind_8_contract_amendments",
    "ind_4": "ind_4_repeat_winner",
    "ind_6": "ind_6_contract_splitting",
    "ind_5": "ind_5_price_anomaly",
}
EXTENSION_LABELS: tuple[str, ...] = tuple(EXTENSIONS)
C1_ORDER: tuple[str, ...] = ("ind_8", "ind_4", "ind_6", "ind_5")
REVERSED_ORDER: tuple[str, ...] = tuple(reversed(C1_ORDER))
CORE_KEY = "core_3"

# Metriken, fuer die Shapley-Werte berechnet werden (C1-Methode + rank-min-Variante)
SHAPLEY_METRICS: tuple[str, ...] = (
    "spearman_rho",
    "kendall_tau",
    "top_1pct_overlap",
    "top_5pct_overlap",
    "top_1pct_overlap_rankmin",
    "top_5pct_overlap_rankmin",
)


def subset_key(labels: tuple[str, ...]) -> str:
    """Kanonischer Schluessel: 'core_3' oder 'core_3+ind_8+ind_4' (C1-Reihenfolge)."""
    ordered = [lbl for lbl in EXTENSION_LABELS if lbl in labels]
    if len(ordered) != len(labels):
        raise ValueError(f"Unbekannte Erweiterungslabels in {labels}")
    return "+".join([CORE_KEY, *ordered])


def canonical_subset(labels: tuple[str, ...] | frozenset[str]) -> tuple[str, ...]:
    """Labels in C1-Reihenfolge als Tupel (fuer Dict-Schluessel)."""
    unknown = set(labels) - set(EXTENSION_LABELS)
    if unknown:
        raise ValueError(f"Unbekannte Erweiterungslabels: {sorted(unknown)}")
    return tuple(lbl for lbl in EXTENSION_LABELS if lbl in labels)


def all_subsets() -> list[tuple[str, ...]]:
    """Alle 16 Teilmengen der Erweiterungen, sortiert nach Groesse, dann C1-Reihenfolge."""
    subsets: list[tuple[str, ...]] = []
    for size in range(len(EXTENSION_LABELS) + 1):
        for combo in itertools.combinations(EXTENSION_LABELS, size):
            subsets.append(combo)
    return subsets


def subset_columns(labels: tuple[str, ...]) -> list[str]:
    """Kern-Spalten plus die Framework-Spalten der gewaehlten Erweiterungen."""
    return [*CORE_COLS, *[EXTENSIONS[lbl] for lbl in canonical_subset(labels)]]


def top_overlap_rank_min(a: pd.Series, b: pd.Series, fraction: float) -> dict:
    """Top-k-Overlap mit rank(method='min', ascending=False) <= k (tie-inklusiv).

    Bei Bindungen an der k-Grenze werden ALLE gebundenen Notices aufgenommen, die
    Top-Mengen koennen daher groesser als k sein. `share_k` normiert auf k (vergleichbar
    mit der C1-Methode, kann bei starker Tie-Inflation > 1 werden), `jaccard` normiert
    auf die Vereinigung. n_top_a/n_top_b zeigen die Mengen-Inflation.
    """
    n = len(a)
    k = max(1, int(round(fraction * n)))
    rank_a = a.rank(method="min", ascending=False)
    rank_b = b.rank(method="min", ascending=False)
    top_a = set(a.index[rank_a <= k])
    top_b = set(b.index[rank_b <= k])
    intersection = len(top_a & top_b)
    union = len(top_a | top_b)
    return {
        "k": int(k),
        "share_k": intersection / k,
        "jaccard": intersection / union if union else float("nan"),
        "n_top_a": len(top_a),
        "n_top_b": len(top_b),
    }


def rank_metrics_with_ties(a: pd.Series, b: pd.Series) -> dict:
    """C1-Metriken (rank_metrics) plus rank-min-Variante der Top-k-Overlaps und Differenz.

    Keys je fraction: top_{f}_overlap (C1), top_{f}_overlap_rankmin, top_{f}_rankmin_jaccard,
    top_{f}_rankmin_n_a, top_{f}_rankmin_n_b, top_{f}_tie_diff (= rankmin - C1).
    """
    result = rank_metrics(a, b)
    valid = pd.concat([a.rename("a"), b.rename("b")], axis=1).dropna()
    for frac in TOP_FRACTIONS:
        label = _frac_label(frac)
        if len(valid) < 3:
            result[f"top_{label}_overlap_rankmin"] = float("nan")
            result[f"top_{label}_rankmin_jaccard"] = float("nan")
            result[f"top_{label}_rankmin_n_a"] = 0
            result[f"top_{label}_rankmin_n_b"] = 0
            result[f"top_{label}_tie_diff"] = float("nan")
            continue
        rm = top_overlap_rank_min(valid["a"], valid["b"], frac)
        if rm["k"] != result[f"top_{label}_k"]:
            raise ValueError(
                f"k-Mismatch C1 vs rank-min bei {label}: {result[f'top_{label}_k']} vs {rm['k']}"
            )
        result[f"top_{label}_overlap_rankmin"] = float(rm["share_k"])
        result[f"top_{label}_rankmin_jaccard"] = float(rm["jaccard"])
        result[f"top_{label}_rankmin_n_a"] = int(rm["n_top_a"])
        result[f"top_{label}_rankmin_n_b"] = int(rm["n_top_b"])
        result[f"top_{label}_tie_diff"] = float(rm["share_k"] - result[f"top_{label}_overlap"])
    return result


def subset_metrics(merged: pd.DataFrame) -> dict[tuple[str, ...], dict]:
    """Metriken CRI-Composite vs. mean skipna(Kern + Teilmenge) fuer alle 16 Teilmengen."""
    cri = merged[CRI_COMPOSITE_COL]
    results: dict[tuple[str, ...], dict] = {}
    for labels in all_subsets():
        cols = subset_columns(labels)
        metrics = rank_metrics_with_ties(cri, mean_composite(merged, cols))
        results[labels] = {
            "key": subset_key(labels),
            "labels": list(labels),
            "columns": cols,
            "n_indicators": len(cols),
            **metrics,
        }
    return results


def _require_all_subsets(subset_results: dict[tuple[str, ...], dict]) -> None:
    expected = set(all_subsets())
    if set(subset_results) != expected:
        raise ValueError(
            f"subset_results unvollstaendig: {len(subset_results)} statt {len(expected)} "
            "Teilmengen"
        )


def _value(
    subset_results: dict[tuple[str, ...], dict], labels: tuple[str, ...], metric: str
) -> float:
    return float(subset_results[canonical_subset(labels)][metric])


def marginal_contributions(
    subset_results: dict[tuple[str, ...], dict], metric: str
) -> dict[str, list[dict]]:
    """Marginaler Beitrag je Erweiterung fuer jede Vorgaenger-Teilmenge S (8 pro Erweiterung).

    marginal = v(S ∪ {i}) - v(S). Ueber die Reihenfolgen gesehen ist der marginale Beitrag
    von i in einer Reihenfolge genau der Beitrag bei der Vorgaenger-Menge S dieser
    Reihenfolge; min/max ueber Reihenfolgen = min/max ueber S.
    """
    _require_all_subsets(subset_results)
    n = len(EXTENSION_LABELS)
    out: dict[str, list[dict]] = {}
    for label in EXTENSION_LABELS:
        others = tuple(lbl for lbl in EXTENSION_LABELS if lbl != label)
        rows: list[dict] = []
        for size in range(n):
            for preceding in itertools.combinations(others, size):
                without = _value(subset_results, preceding, metric)
                with_i = _value(subset_results, (*preceding, label), metric)
                # Anzahl Reihenfolgen, in denen genau S vor i steht: |S|! * (n-|S|-1)!
                n_orderings = math.factorial(size) * math.factorial(n - size - 1)
                rows.append(
                    {
                        "preceding": list(preceding),
                        "preceding_key": subset_key(preceding),
                        "value_without": without,
                        "value_with": with_i,
                        "marginal": with_i - without,
                        "n_orderings": n_orderings,
                        "shapley_weight": n_orderings / math.factorial(n),
                    }
                )
        out[label] = rows
    return out


def shapley_values(subset_results: dict[tuple[str, ...], dict], metric: str) -> dict:
    """Exakte Shapley-Werte je Erweiterung aus den 16 Teilmengen plus min/max-Marginal.

    Returns:
        {"metric", "value_core", "value_full", "total_difference", "sum_shapley",
         "sum_check_abs_diff", "per_extension": {label: {shapley, min, max, range,
         argmin_preceding, argmax_preceding, marginals}}}
    """
    marginals = marginal_contributions(subset_results, metric)
    per_extension: dict[str, dict] = {}
    for label, rows in marginals.items():
        shapley = sum(r["shapley_weight"] * r["marginal"] for r in rows)
        weight_sum = sum(r["shapley_weight"] for r in rows)
        if abs(weight_sum - 1.0) > 1e-12:
            raise ValueError(f"Shapley-Gewichte summieren zu {weight_sum}, nicht 1")
        row_min = min(rows, key=lambda r: r["marginal"])
        row_max = max(rows, key=lambda r: r["marginal"])
        per_extension[label] = {
            "shapley": float(shapley),
            "min_marginal": float(row_min["marginal"]),
            "min_preceding": row_min["preceding_key"],
            "max_marginal": float(row_max["marginal"]),
            "max_preceding": row_max["preceding_key"],
            "range_marginal": float(row_max["marginal"] - row_min["marginal"]),
            "marginals": rows,
        }
    value_core = _value(subset_results, (), metric)
    value_full = _value(subset_results, EXTENSION_LABELS, metric)
    sum_shapley = sum(v["shapley"] for v in per_extension.values())
    total = value_full - value_core
    return {
        "metric": metric,
        "value_core": value_core,
        "value_full": value_full,
        "total_difference": float(total),
        "sum_shapley": float(sum_shapley),
        "sum_check_abs_diff": float(abs(sum_shapley - total)),
        "per_extension": per_extension,
    }


def ordering_marginals(subset_results: dict[tuple[str, ...], dict], metric: str) -> list[dict]:
    """Marginale Beitraege entlang jeder der 24 Reihenfolgen (unabhaengiger Rechenpfad).

    Dient als Kontrolle fuer shapley_values: Das Mittel der Marginals je Erweiterung ueber
    alle Reihenfolgen muss dem Shapley-Wert entsprechen.
    """
    _require_all_subsets(subset_results)
    rows: list[dict] = []
    for order in itertools.permutations(EXTENSION_LABELS):
        marginals: dict[str, float] = {}
        previous = _value(subset_results, (), metric)
        for position, label in enumerate(order):
            current = _value(subset_results, order[: position + 1], metric)
            marginals[label] = current - previous
            previous = current
        rows.append({"order": list(order), "marginals": marginals})
    return rows


def shapley_from_orderings(
    subset_results: dict[tuple[str, ...], dict], metric: str
) -> dict[str, float]:
    """Shapley-Wert als Mittel ueber alle 24 Reihenfolgen (Kontrollrechnung)."""
    rows = ordering_marginals(subset_results, metric)
    return {
        label: float(sum(r["marginals"][label] for r in rows) / len(rows))
        for label in EXTENSION_LABELS
    }


def sequence_metrics(
    subset_results: dict[tuple[str, ...], dict], order: tuple[str, ...]
) -> list[dict]:
    """Kumulative Sequenz Kern -> +order[0] -> ... mit Delta rho und Delta Top-5% je Schritt."""
    if canonical_subset(order) != EXTENSION_LABELS or len(order) != len(EXTENSION_LABELS):
        raise ValueError(f"order muss eine Permutation von {EXTENSION_LABELS} sein: {order}")
    rows: list[dict] = []
    previous: dict | None = None
    for position in range(len(order) + 1):
        labels = order[:position]
        entry = subset_results[canonical_subset(labels)]
        step = CORE_KEY if position == 0 else f"+{order[position - 1]}"
        row = {
            "step": step,
            "key": entry["key"],
            "n_indicators": entry["n_indicators"],
            "n_pairs": entry["n_pairs"],
            "spearman_rho": entry["spearman_rho"],
            "kendall_tau": entry["kendall_tau"],
            "top_1pct_overlap": entry["top_1pct_overlap"],
            "top_5pct_overlap": entry["top_5pct_overlap"],
            "top_5pct_overlap_rankmin": entry["top_5pct_overlap_rankmin"],
        }
        for metric in ("spearman_rho", "kendall_tau", "top_1pct_overlap", "top_5pct_overlap"):
            row[f"delta_{metric}"] = (
                float("nan") if previous is None else float(row[metric] - previous[metric])
            )
        rows.append(row)
        previous = row
    return rows


def tie_sensitivity_summary(subset_results: dict[tuple[str, ...], dict]) -> dict:
    """Maximale |Differenz| C1-Methode vs rank-min je Top-k ueber alle 16 Teilmengen."""
    summary: dict = {}
    for frac in TOP_FRACTIONS:
        label = _frac_label(frac)
        diffs = {
            entry["key"]: entry[f"top_{label}_tie_diff"] for entry in subset_results.values()
        }
        worst_key = max(diffs, key=lambda k: abs(diffs[k]))
        max_inflation = max(
            max(e[f"top_{label}_rankmin_n_a"], e[f"top_{label}_rankmin_n_b"])
            for e in subset_results.values()
        )
        k_values = {e[f"top_{label}_k"] for e in subset_results.values()}
        summary[label] = {
            "k": sorted(k_values),
            "max_abs_tie_diff": float(abs(diffs[worst_key])),
            "max_abs_tie_diff_subset": worst_key,
            "n_subsets_with_nonzero_diff": int(sum(1 for d in diffs.values() if abs(d) > 0)),
            "max_top_set_size_rankmin": int(max_inflation),
        }
    return summary


def run_shapley(merged: pd.DataFrame) -> dict:
    """Vollstaendige C1b-Messung fuer eine Population (gejointer df)."""
    subsets = subset_metrics(merged)
    shapley = {metric: shapley_values(subsets, metric) for metric in SHAPLEY_METRICS}
    # Kontrollpfad: Mittel ueber die 24 Reihenfolgen muss der Teilmengen-Formel entsprechen
    for metric, result in shapley.items():
        by_orderings = shapley_from_orderings(subsets, metric)
        for label, value in by_orderings.items():
            if abs(value - result["per_extension"][label]["shapley"]) > 1e-9:
                raise ValueError(f"Shapley-Kontrollrechnung weicht ab ({metric}, {label})")
    return {
        "n_notices": int(len(merged)),
        "n_subsets": len(subsets),
        "subsets": [subsets[labels] for labels in all_subsets()],
        "shapley": shapley,
        "sequences": {
            "c1_order": {"order": list(C1_ORDER), "rows": sequence_metrics(subsets, C1_ORDER)},
            "reversed_order": {
                "order": list(REVERSED_ORDER),
                "rows": sequence_metrics(subsets, REVERSED_ORDER),
            },
        },
        "tie_sensitivity": tie_sensitivity_summary(subsets),
    }


def run_both_populations_shapley(merged: pd.DataFrame, placeholder_mask: pd.Series) -> dict:
    """C1b auf allen reliable Notices und nur auf Nicht-Platzhalter-Notices (wie C1)."""
    if len(placeholder_mask) != len(merged):
        raise ValueError(
            f"placeholder_mask hat {len(placeholder_mask)} Eintraege, merged {len(merged)}"
        )
    mask = placeholder_mask.to_numpy(dtype=bool)
    non_ph = merged.loc[~mask].reset_index(drop=True)
    return {
        "all_reliable": run_shapley(merged),
        "non_placeholder": {"n_placeholder_removed": int(mask.sum()), **run_shapley(non_ph)},
    }
