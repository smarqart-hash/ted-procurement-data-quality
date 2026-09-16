"""Runner fuer B1.1 -- Perzentil-Test der Alternativhypothese (revision analysis).

Fuehrt build_valuefree_rank auf den v1.1-Daten aus, prueft die STOPP-Bedingung (46/50),
meldet die 6er-Sanity (1/46, Paper Z.184) und schreibt JSON + Markdown nach
runs/P1-R2-measurements-2026-09-09/.

Datenladen wie run_top50_breakdown.py; OSINT_DATA_ROOT ist optional und defaultet auf
<repo>/data/processed (Daten gitignored, nur im Haupt-Repo vorhanden).

Aufruf:
    python -m scripts.analysis.run_ph_top50_valuefree_rank
"""

from __future__ import annotations

import json
import os
from pathlib import Path

import pandas as pd

from scripts.analysis.ph_top50_valuefree_rank import (
    BUDGET_ABSOLUTE,
    BUDGET_PERCENTS,
    SCORE_5_COL,
    SCORE_6_COL,
    SCORE_COLS,
    SIX_COLS,
    VALUEFREE_COLS,
    assert_46_ph_reproduction,
    build_valuefree_rank,
    check_six_score_sanity,
)

REPO_ROOT = Path(__file__).resolve().parents[2]
DATA_ROOT = Path(os.environ.get("OSINT_DATA_ROOT", REPO_ROOT / "data" / "processed"))
OUT_DIR = REPO_ROOT / "runs" / "P1-R2-measurements-2026-09-09"
STAMP = "2026-09-09"
SCORES_FILE = "integrity_scores_v1.1.parquet"
CLEAN_FILE = "ted_cpv45_de_2018_2023_clean.parquet"

SCORE_LABELS = {SCORE_5_COL: "5er wertfrei", SCORE_6_COL: "6er ohne ind_5"}
BUDGET_LABELS = {
    "top_50": "Top-50",
    "top_100": "Top-100",
    "top_500": "Top-500",
    "top_1pct": "Top-1%",
    "top_5pct": "Top-5%",
    "top_10pct": "Top-10%",
}


def _md_table(headers: list[str], rows: list[list[object]]) -> str:
    head = "| " + " | ".join(headers) + " |"
    sep = "| " + " | ".join("---" for _ in headers) + " |"
    body = "\n".join("| " + " | ".join(str(c) for c in r) + " |" for r in rows)
    return "\n".join([head, sep, body])


def _budget_table(result: dict, group: str, n_group: int) -> str:
    """Tabelle Budgets x {5er, 6er} fuer eine Gruppe (placeholder / non_placeholder)."""
    thresholds = result["budget_thresholds"]
    rows: list[list[object]] = []
    for budget in list(BUDGET_ABSOLUTE) + list(BUDGET_PERCENTS):
        row: list[object] = [BUDGET_LABELS[budget], thresholds[budget]]
        for score_col in SCORE_COLS:
            count = result[score_col][group]["budget_counts"][budget]
            row.append(f"{count}/{n_group} ({count / n_group * 100:.1f}%)")
        rows.append(row)
    headers = ["Budget", "Rang <="] + [SCORE_LABELS[c] for c in SCORE_COLS]
    return _md_table(headers, rows)


def _distribution_table(result: dict, group: str, key: str, fmt: str) -> str:
    """Tabelle {5er, 6er} x {min, p25, median, p75, max} einer Verteilung."""
    stats = ["min", "p25", "median", "p75", "max"]
    rows: list[list[object]] = []
    for score_col in SCORE_COLS:
        dist = result[score_col][group][key]
        rows.append([SCORE_LABELS[score_col]] + [format(dist[s], fmt) for s in stats])
    return _md_table(["Score"] + stats, rows)


def _tie_note(result: dict) -> str:
    """Meldet, ob min/max-Rangmethode von der Average-Zaehlung abweichen."""
    diffs: list[str] = []
    for score_col in SCORE_COLS:
        ph = result[score_col]["placeholder"]
        for method, counts in ph["tie_sensitivity"].items():
            for budget, count in counts.items():
                avg = ph["budget_counts"][budget]
                if count != avg:
                    diffs.append(
                        f"{SCORE_LABELS[score_col]} / {BUDGET_LABELS[budget]}: "
                        f"average={avg}, {method}={count}"
                    )
    if not diffs:
        return "Keine Abweichung zwischen average-, min- und max-Rangmethode (Ties irrelevant)."
    return "Tie-Abweichungen (average vs. min/max): " + "; ".join(diffs)


def _diagnostics_table(result: dict) -> str:
    """Indikator-Mittelwerte der PH-Records (welche Indikatoren tragen den 5er-Score?)."""
    means = result["value_channel_diagnostics"]["indicator_means"]
    rows: list[list[object]] = []
    for col, mean in means.items():
        if col in VALUEFREE_COLS:
            membership = "5er + 6er"
        elif col in SIX_COLS:
            membership = "nur 6er"
        else:
            membership = "keiner"
        rows.append([col, f"{mean:.3f}", membership])
    return _md_table(["Indikator", "mean (PH-Records)", "im Score"], rows)


def _diagnostics_bullets(result: dict) -> str:
    """Richtung des ind_6-Effekts (6er vs. 5er) + Kreuzzaehlung der 5er-Ausreisser."""
    diag = result["value_channel_diagnostics"]
    return (
        f"- Richtung ind_6 je Record: verduennt (6er < 5er) {diag['n_ind6_dilutes']}, "
        f"hebt (6er > 5er) {diag['n_ind6_lifts']}, neutral {diag['n_ind6_neutral']}, "
        f"NaN {diag['n_ind6_nan']}\n"
        f"- Ausserhalb 5er-Top-1%: {diag['n_outside_5er_top1pct']} Records, davon im "
        f"6er-Top-1%: {diag['n_outside_5er_top1pct_inside_6er_top1pct']}; ind_6 dieser Records "
        f"{diag['outside_5er_top1pct_ind6_min']}-{diag['outside_5er_top1pct_ind6_max']} "
        f"vs. OPE-Mittel ind_6 = {diag['ope_ind6_mean']}"
    )


def _interpretation(result: dict) -> str:
    """Drei nuechterne Saetze: haelt 'merited attention on process grounds alone'?"""
    ph5 = result[SCORE_5_COL]["placeholder"]
    ph6 = result[SCORE_6_COL]["placeholder"]
    diag = result["value_channel_diagnostics"]
    n_ph = ph5["n"]
    b5 = ph5["budget_counts"]
    b6 = ph6["budget_counts"]
    med5 = ph5["percentile_distribution"]["median"]
    r5 = ph5["rank_distribution"]
    r6 = ph6["rank_distribution"]
    return (
        f"Ohne den Wertkanal (5er-Score) liegen die {n_ph} Platzhalter-Records im Median im "
        f"{med5:.2f}. Perzentil des Open-Procedure-Universums (Rang-Median {r5['median']:.0f} "
        f"von {result['n_ope']:,}); {b5['top_50']} von {n_ph} bleiben in den Top-50, "
        f"{b5['top_100']} in den Top-100, {b5['top_500']} in den Top-500, {b5['top_1pct']} in "
        f"den Top-1%, und {diag['n_outside_5er_top1pct']} liegen ausserhalb des oberen Prozents "
        f"(Raenge bis {r5['max']:.0f}). "
        f"Der 6er-Score (nur ind_5 entfernt) ist kein wertfreier Vergleich: ind_6 liegt bei "
        f"{diag['n_ind6_dilutes']} von {n_ph} Records unter dem eigenen Prozess-Mittel und "
        f"drueckt sie aus den Top-50/Top-500 ({b6['top_50']} bzw. {b6['top_500']}), zugleich "
        f"liegt es bei den {diag['n_outside_5er_top1pct']} 5er-Ausreissern "
        f"({diag['outside_5er_top1pct_ind6_min']:.2f}-{diag['outside_5er_top1pct_ind6_max']:.2f}) "
        f"ueber dem OPE-typischen ind_6 (Mittel {diag['ope_ind6_mean']:.3f}) und holt "
        f"{diag['n_outside_5er_top1pct_inside_6er_top1pct']} von "
        f"{diag['n_outside_5er_top1pct']} zurueck ins obere Prozent (6er-Rangspanne "
        f"{r6['min']:.0f}-{r6['max']:.0f}, {b6['top_1pct']}/{n_ph} in Top-1%) -- der "
        f"1/{n_ph}-Befund aus Z.184 traegt den Platzhalterwert also ueber ind_6 weiter. "
        f"Die Lesart 'merited attention on process grounds alone' haelt damit fuer ein "
        f"Top-500-/Top-1%-Budget ({b5['top_1pct']}/{n_ph} im wertfreien Score), nicht fuer die "
        f"im Paper berichteten Top-50 ({b5['top_50']}/{n_ph}): Die Prozess-Indikatoren tragen "
        f"die Records an die Spitze des oberen Prozents, ind_5 von dort in die Top-50."
    )


def render_markdown(result: dict, sanity: dict) -> str:
    """Baut den Markdown-Report (Budget-Tabelle, Perzentile, Interpretation)."""
    n_ph = result["n_ph_orig"]
    n_nonph = result["n_nonph_orig"]
    sanity_line = (
        f"- 6er-Score, Paper-Methode (sort + head(50), ID-Tiebreak): **{sanity['found']}** "
        f"von {n_ph} PH-Records bleiben in den Top-50 -- erwartet {sanity['expected']} "
        f"(Paper Z.184): {'REPRODUZIERT' if sanity['ok'] else 'ABWEICHUNG'}\n"
        f"- 6er-Score, Rangmethode (rank <= 50, Average-Ties): "
        f"{result['sanity_six_score_top50_rank_method']} von {n_ph}"
    )
    return f"""# B1.1 -- Perzentil-Test der Alternativhypothese (revision analysis)

**Datum:** {STAMP}
**Frage:** Ranken die 46 Platzhalter-Records der Original-Top-50 (Open Procedure, v1.1)
auch OHNE den Wertkanal hoch? Alternativlesart: das Prozessprofil allein rechtfertigt die Aufmerksamkeit.
**Datenquelle:** `{SCORES_FILE}` (pre-filter) + `{CLEAN_FILE}`
(clean {result['n_clean_rows']:,} Lot-Zeilen -> {result['n_clean_notices']:,} Notices;
scores {result['n_scores']:,}; Open-Procedure-Universum n = {result['n_ope']:,}).

## Score-Definitionen

- `{SCORE_5_COL}`: {result['score_definitions'][SCORE_5_COL]}
- `{SCORE_6_COL}`: {result['score_definitions'][SCORE_6_COL]}
- Rang-Konvention: {result['rank_convention']}

## Sanity-Checks

- Original-Top-50 (integrity_index v1.1, OPE): **{n_ph}/{result['n_orig']}** Platzhalter,
  {n_nonph} Nicht-Platzhalter, {result['n_null_orig']} NULL (STOPP-Kriterium 46/50 bestanden)
{sanity_line}

## Budget-Tabelle: die {n_ph} Platzhalter-Records der Original-Top-50

{_budget_table(result, "placeholder", n_ph)}

{_tie_note(result)}

## Perzentil-Verteilung der {n_ph} Platzhalter-Records (100 = Spitze)

{_distribution_table(result, "placeholder", "percentile_distribution", ".2f")}

Rang-Verteilung (1 = Spitze, n = {result['n_ope']:,}):

{_distribution_table(result, "placeholder", "rank_distribution", ".1f")}

## Referenz: die {n_nonph} Nicht-Platzhalter-Records der Original-Top-50

{_budget_table(result, "non_placeholder", n_nonph)}

Perzentil-Verteilung (100 = Spitze):

{_distribution_table(result, "non_placeholder", "percentile_distribution", ".2f")}

## Wertkanal-Diagnose: Indikator-Profil der {n_ph} Platzhalter-Records

{_diagnostics_table(result)}

{_diagnostics_bullets(result)}

## Interpretation

{_interpretation(result)}
"""


def main() -> None:
    scores = pd.read_parquet(DATA_ROOT / SCORES_FILE)
    clean = pd.read_parquet(
        DATA_ROOT / CLEAN_FILE,
        columns=["ID_NOTICE_CAN", "TOP_TYPE", "VALUE_EURO"],
    )
    result = build_valuefree_rank(scores, clean, n_orig=50)
    assert_46_ph_reproduction(int(result["n_ph_orig"]))  # STOPP wenn nicht 46/50
    sanity = check_six_score_sanity(int(result["sanity_six_score_top50"]))

    result["data_sources"] = {
        "scores": str(DATA_ROOT / SCORES_FILE),
        "clean": str(DATA_ROOT / CLEAN_FILE),
        "placeholder_definition": "VALUE_EURO < 100 AND notna (NULL = separate bucket)",
        "open_procedure_definition": "TOP_TYPE == 'OPE'",
    }
    result["sanity_six_score_check"] = sanity
    result["stamp"] = STAMP

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    json_path = OUT_DIR / "b11_valuefree_rank.json"
    md_path = OUT_DIR / "b11_valuefree_rank.md"
    json_path.write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
    md_path.write_text(render_markdown(result, sanity), encoding="utf-8")

    print(f"OK {result['n_ph_orig']}/{result['n_orig']} reproduziert. {sanity['message']}")
    print(f"Output:\n  {json_path}\n  {md_path}")
    for score_col in SCORE_COLS:
        print(f"  {score_col}: {result[score_col]['placeholder']['budget_counts']}")


if __name__ == "__main__":
    main()
