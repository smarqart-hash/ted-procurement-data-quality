"""Runner fuer B1.1b -- selektionskorrigierter Permutationstest (revision analysis).

Fuehrt build_permutation_null auf den v1.1-Daten aus, prueft die STOPP-Bedingung
(Identitaets-Permutation reproduziert 46/50 Platzhalter UND die Paper-Top-50), misst die
Laufzeit und schreibt JSON + Markdown nach runs/P1-R2-measurements-2026-09-09/.

Aufruf:
    python -m scripts.analysis.run_ph_top50_permutation_null [--n-perm 1000] [--seed S]
        [--out-dir DIR]
"""

from __future__ import annotations

import argparse
import json
import os
import time
from pathlib import Path

import pandas as pd

from scripts.analysis.ph_top50_permutation_null import (
    DEFAULT_N_PERM,
    DEFAULT_SEED,
    METRIC_KEYS,
    RETENTION_KEYS,
    build_permutation_null,
)
from scripts.analysis.ph_top50_valuefree_rank import EXPECTED_PH_IN_TOP50

REPO_ROOT = Path(__file__).resolve().parents[2]
DATA_ROOT = Path(os.environ.get("OSINT_DATA_ROOT", REPO_ROOT / "data" / "processed"))
OUT_DIR = REPO_ROOT / "runs" / "P1-R2-measurements-2026-09-09"
STAMP = "2026-09-09"
SCORES_FILE = "integrity_scores_v1.1.parquet"
CLEAN_FILE = "ted_cpv45_de_2018_2023_clean.parquet"
BASENAME = "b11b_permutation_null"

METRIC_LABELS = {
    "n_ph_in_top50": "Platzhalter in Top-50 (Composite)",
    "n_in_5er_top50": "davon im 5er-Top-50",
    "n_in_5er_top500": "davon im 5er-Top-500",
    "n_in_5er_top1pct": "davon im 5er-Top-1%",
    "share_in_5er_top50": "Anteil im 5er-Top-50",
    "share_in_5er_top500": "Anteil im 5er-Top-500",
    "share_in_5er_top1pct": "Anteil im 5er-Top-1%",
    "median_pct_5er": "Median-Perzentil im 5er",
}
POSITION_LABELS = {
    "within": "INNERHALB",
    "below": "UNTER",
    "above": "UEBER",
    "undefined": "n/a",
}


def _md_table(headers: list[str], rows: list[list[object]]) -> str:
    head = "| " + " | ".join(headers) + " |"
    sep = "| " + " | ".join("---" for _ in headers) + " |"
    body = "\n".join("| " + " | ".join(str(c) for c in r) + " |" for r in rows)
    return "\n".join([head, sep, body])


def _fmt(value: object, fmt: str) -> str:
    return "n/a" if value is None else format(value, fmt)


def _comparison_table(result: dict, null_key: str) -> str:
    """Tabelle beobachtet vs. Null je Kenngroesse fuer eine der beiden Nullen."""
    rows: list[list[object]] = []
    for key in METRIC_KEYS:
        entry = result[null_key][key]
        null = entry["null"]
        p = entry["p_values"]
        fmt = ".4f" if key.startswith("share") else ".2f"
        rows.append(
            [
                METRIC_LABELS[key],
                _fmt(entry["observed"], fmt),
                _fmt(null["mean"], fmt),
                _fmt(null["sd"], fmt),
                f"[{_fmt(null['q025'], fmt)}, {_fmt(null['q975'], fmt)}]",
                f"{_fmt(p['p_ge'], '.4f')} / {_fmt(p['p_le'], '.4f')}",
                _fmt(p["p_two_sided"], ".4f"),
                POSITION_LABELS[entry["position"]],
            ]
        )
    return _md_table(
        [
            "Kenngroesse",
            "beobachtet",
            "Null-Mittel",
            "Null-SD",
            "Null 2,5-97,5%",
            "p(>=) / p(<=)",
            "p zweiseitig",
            "Lage",
        ],
        rows,
    )


def _ph_count_note(result: dict) -> str:
    """Verteilung der Platzhalter-Anzahl in den Null-Top-50 (Erwartung: nahe 46)."""
    lines: list[str] = []
    for null_key, label in (("stratified", "stratifiziert"), ("global", "global")):
        entry = result[null_key]["n_ph_in_top50"]
        null = entry["null"]
        deviates = abs(float(null["mean"]) - EXPECTED_PH_IN_TOP50) > 2 * float(null["sd"])
        flag = " -- ABWEICHUNG von der Erwartung ~46" if deviates else ""
        lines.append(
            f"- {label}: Mittel {null['mean']:.2f}, SD {null['sd']:.2f}, "
            f"Spanne [{null['min']:.0f}, {null['max']:.0f}], 2,5-97,5% "
            f"[{null['q025']:.0f}, {null['q975']:.0f}] (beobachtet {entry['observed']:.0f}){flag}"
        )
    return "\n".join(lines)


def _interpretation(result: dict) -> str:
    """Nuechterne Einordnung nach der Interpretationslogik (stratifizierte Null)."""
    strat = result["stratified"]
    glob = result["global"]
    positions = {k: strat[k]["position"] for k in RETENTION_KEYS}
    n_below = sum(p == "below" for p in positions.values())
    n_above = sum(p == "above" for p in positions.values())
    n_within = sum(p == "within" for p in positions.values())

    def _cell(entry: dict, fmt: str) -> str:
        n = entry["null"]
        return (
            f"beobachtet {_fmt(entry['observed'], fmt)} vs. Null "
            f"{_fmt(n['mean'], fmt)} [{_fmt(n['q025'], fmt)}, {_fmt(n['q975'], fmt)}], "
            f"p = {_fmt(entry['p_values']['p_two_sided'], '.3f')}"
        )

    detail = "; ".join(
        f"{METRIC_LABELS[k]}: {_cell(strat[k], '.2f')} ({POSITION_LABELS[positions[k]]})"
        for k in RETENTION_KEYS
    )
    # Richtung der Abweichung vom Null-Mittel (informativ, kein Signifikanzurteil).
    below_mean = [
        METRIC_LABELS[k]
        for k in RETENTION_KEYS
        if strat[k]["observed"] is not None and strat[k]["observed"] < strat[k]["null"]["mean"]
    ]
    above_mean = [
        METRIC_LABELS[k]
        for k in RETENTION_KEYS
        if strat[k]["observed"] is not None and strat[k]["observed"] > strat[k]["null"]["mean"]
    ]
    direction = (
        f"Unter dem Null-Mittel liegen: {', '.join(below_mean) or 'keine'}; darueber: "
        f"{', '.join(above_mean) or 'keine'}."
    )
    if n_within == len(RETENTION_KEYS):
        verdict = (
            "Alle vier Retentions-Kenngroessen liegen innerhalb des 2,5-97,5%-Intervalls der "
            "stratifizierten Null. Die hohe Prozess-Auffaelligkeit der 46 Platzhalter-Records "
            "ist damit durch die Konditionierung auf den 7er-Composite erklaert; sie ist kein "
            "Merkmal der Platzhalter-Records selbst, sondern das, was der Composite unter H0 "
            "ohnehin selektiert."
        )
    elif n_below > 0 and n_above == 0:
        verdict = (
            f"{n_below} von {len(RETENTION_KEYS)} Retentions-Kenngroessen liegen UNTER dem "
            "2,5-97,5%-Intervall der stratifizierten Null, keine darueber. Die Platzhalter-"
            "Records sind prozessual schwaecher als das, was der Composite unter H0 sonst in "
            "die Top-50 hebt: ind_5 hat prozessual unauffaelligere Records hochgezogen "
            "(Verzerrung durch den Wertkanal)."
        )
    elif n_above > 0 and n_below == 0:
        verdict = (
            f"{n_above} von {len(RETENTION_KEYS)} Retentions-Kenngroessen liegen UEBER dem "
            "2,5-97,5%-Intervall der stratifizierten Null, keine darunter. Die Platzhalter-"
            "Records sind prozessual auffaelliger als unter H0 erwartet -- konsistent mit dem "
            "within-buyer-Befund (Section 4.7, d = 0,937)."
        )
    else:
        verdict = (
            f"Gemischtes Bild: {n_below} Kenngroessen unter, {n_above} ueber, {n_within} "
            "innerhalb des 2,5-97,5%-Intervalls der stratifizierten Null. Die Richtung haengt "
            "vom Inspektionsbudget ab; keine einheitliche Lesart."
        )

    # Stratum-Effekt: Differenz der Null-Mittel (stratifiziert minus global) je Kenngroesse.
    def _shift(key: str) -> str:
        s_mean, g_mean = strat[key]["null"]["mean"], glob[key]["null"]["mean"]
        if s_mean is None or g_mean is None:
            return f"{METRIC_LABELS[key]} n/a"
        return f"{METRIC_LABELS[key]} {float(s_mean) - float(g_mean):+.2f}"

    mean_shift = "; ".join(_shift(k) for k in RETENTION_KEYS)
    global_note = (
        "Die globale (unstratifizierte) Null ist als schwaechere Referenz mitgefuehrt: "
        + "; ".join(f"{METRIC_LABELS[k]} {_cell(glob[k], '.2f')}" for k in RETENTION_KEYS)
        + ". Verschiebung der Null-Mittel durch die Stratifizierung (stratifiziert minus "
        f"global): {mean_shift}. "
        + (
            "Die Lage-Einordnung ist unter beiden Nullen dieselbe."
            if all(strat[k]["position"] == glob[k]["position"] for k in RETENTION_KEYS)
            else "Die Lage-Einordnung unterscheidet sich zwischen den Nullen: "
            + ", ".join(
                f"{METRIC_LABELS[k]} {POSITION_LABELS[glob[k]['position']]} (global)"
                for k in RETENTION_KEYS
            )
            + "."
        )
    )
    return f"{detail}.\n\n{direction}\n\n{verdict}\n\n{global_note}"


def render_markdown(result: dict, runtime_s: float) -> str:
    """Baut den Markdown-Report (Design, Strata, Tabellen, PH-Anzahl, Interpretation)."""
    strata = result["strata"]
    sizes = strata["stratum_size_quantiles"]
    thr = result["budget_thresholds"]
    patterns = ", ".join(f"`{k}`: {v:,}" for k, v in strata["missing_patterns"].items())
    match = "JA" if result["observed_top_matches_paper_selection"] else "NEIN"
    return f"""# B1.1b -- Selektionskorrigierter Permutationstest zu B1.1 (revision analysis)

**Datum:** {STAMP}
**Anlass:** interne Messungs-Review, Befunde 2 + 6: Die 46 Platzhalter-Records aus B1.1 wurden ueber den
7er-Composite selektiert, der die Prozessindikatoren enthaelt. Ihre Prozess-Retention im
wertfreien 5er-Score braucht eine auf dieselbe Selektion konditionierte Nullverteilung, keine
unkonditionierte Basisrate.
**Datenquelle:** `{SCORES_FILE}` (pre-filter) + `{CLEAN_FILE}`;
Open-Procedure-Universum n = {result['n_ope']:,}; Top-N = {result['n_top']}.
**Laufzeit:** {runtime_s:.1f} s fuer 2 x {result['n_perm']:,} Permutationen
(Seed {result['seed']}).

## Design

- **H0:** Der Wertkanal traegt keine Information ueber das Prozessprofil eines Records.
- **Permutierte Einheit:** Tripel `{'`, `'.join(result['permuted_unit'])}` wird als Ganzes
  zwischen Records vertauscht, innerhalb von Strata.
- **Fix (nicht permutiert):** Prozessindikatoren `{'`, `'.join(result['fixed_process_cols'])}`
  und der daraus gebildete 5er-Score samt Raengen (average-Ties, wie B1.1).
- **Strata:** {strata['definition']}.
  {strata['n_cpv_divisions']} CPV-Divisionen x {strata['n_cohorts']} Kohorten
  ({', '.join(strata['cohorts'])}) x {strata['n_missing_patterns']} Missingness-Muster
  (Reihenfolge ind_1, ind_2, ind_3, ind_4, ind_8; '1' = NaN): {patterns}.
  **Besetzte Strata: {strata['n_strata']:,}**; Groesse min {sizes['min']},
  Median {sizes['median']:.0f}, max {sizes['max']}.
  Strata mit < {strata['min_stratum_size']} Records bleiben unpermutiert:
  {strata['n_strata_below_min']} Strata = {strata['n_records_unpermuted']} Records
  (davon {strata['n_placeholder_unpermuted']} Platzhalter).
- **Je Permutation:** 7er-Composite = Mittel skipna neu; Top-{result['n_top']} OPE per
  Paper-Methode (sort + head, ID-Tiebreak); darin Records mit permutiertem Platzhalter-Flag;
  fuer diese Anzahl im 5er-Top-50 / Top-500 / Top-1% (Rang <= {thr['top_1pct']}) und
  Median-Perzentil im 5er.
- **p-Werte:** Permutations-p mit +1-Korrektur; zweiseitig = min(1, 2 * min(p(>=), p(<=))).
  Lage = Position des beobachteten Werts relativ zum 2,5-97,5%-Intervall der Null.
- **Zweite Null:** globale Permutation ohne Strata (schwaechere Referenz).
- **Beobachtung:** Identitaets-Permutation durch dieselbe Pipeline. Reproduziert die
  Paper-Top-50 (integrity_index-Selektion) exakt: **{match}**
  (Overlap {result['observed_top_overlap_with_paper']}/{result['n_top']};
  Platzhalter {result['observed']['n_ph_in_top50']:.0f}/{result['n_top']}).

## Stratifizierte Null (CPV x Halbjahr x Missingness)

{_comparison_table(result, "stratified")}

## Globale Null (ohne Strata, Referenz)

{_comparison_table(result, "global")}

## Platzhalter-Anzahl in den Null-Top-50

{_ph_count_note(result)}

## Interpretation

{_interpretation(result)}
"""


def assert_observed_reproduction(result: dict) -> None:
    """STOPP: Identitaets-Permutation muss 46/50 UND die Paper-Top-50 reproduzieren."""
    n_ph = result["observed"]["n_ph_in_top50"]
    if n_ph != EXPECTED_PH_IN_TOP50:
        raise AssertionError(
            f"Erwartet {EXPECTED_PH_IN_TOP50} Platzhalter in beobachteter Top-50, gefunden "
            f"{n_ph} -- Pipeline pruefen, nicht anpassen."
        )
    if not result["observed_top_matches_paper_selection"]:
        raise AssertionError(
            "Beobachtete Top-50 (Composite-Rekonstruktion) != Paper-Top-50 (integrity_index); "
            f"Overlap {result['observed_top_overlap_with_paper']}/{result['n_top']}."
        )


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--n-perm", type=int, default=DEFAULT_N_PERM)
    parser.add_argument("--seed", type=int, default=DEFAULT_SEED)
    parser.add_argument("--out-dir", type=Path, default=OUT_DIR)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    scores = pd.read_parquet(DATA_ROOT / SCORES_FILE)
    clean = pd.read_parquet(
        DATA_ROOT / CLEAN_FILE,
        columns=["ID_NOTICE_CAN", "TOP_TYPE", "VALUE_EURO", "CPV", "DT_DISPATCH"],
    )
    started = time.perf_counter()
    result = build_permutation_null(scores, clean, n_perm=args.n_perm, seed=args.seed)
    runtime_s = time.perf_counter() - started
    assert_observed_reproduction(result)

    result["runtime_seconds"] = round(runtime_s, 2)
    result["stamp"] = STAMP
    result["data_sources"] = {
        "scores": str(DATA_ROOT / SCORES_FILE),
        "clean": str(DATA_ROOT / CLEAN_FILE),
        "placeholder_definition": "VALUE_EURO < 100 AND notna (NULL = separate bucket)",
        "open_procedure_definition": "TOP_TYPE == 'OPE'",
    }

    out_dir: Path = args.out_dir
    out_dir.mkdir(parents=True, exist_ok=True)
    json_path = out_dir / f"{BASENAME}.json"
    md_path = out_dir / f"{BASENAME}.md"
    json_path.write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
    md_path.write_text(render_markdown(result, runtime_s), encoding="utf-8")

    print(
        f"OK {result['observed']['n_ph_in_top50']:.0f}/{result['n_top']} reproduziert, "
        f"{result['n_perm']} Permutationen x 2 Nullen in {runtime_s:.1f} s"
    )
    print(
        f"Strata: {result['strata']['n_strata']} (unpermutiert: "
        f"{result['strata']['n_records_unpermuted']} Records)"
    )
    for key in RETENTION_KEYS:
        s = result["stratified"][key]
        print(
            f"  {key}: obs {s['observed']} | null {s['null']['mean']} "
            f"[{s['null']['q025']}, {s['null']['q975']}] p2={s['p_values']['p_two_sided']} "
            f"({s['position']})"
        )
    print(f"Output:\n  {json_path}\n  {md_path}")


if __name__ == "__main__":
    main()
