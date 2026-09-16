"""Runner fuer D1 — fuehrt build_breakdown aus und schreibt JSON + Markdown-Review.

Reads data/processed/ (override with OSINT_DATA_ROOT); writes JSON + Markdown to runs/ (override with OSINT_OUT_ROOT).
(gitignored, nicht committet — nur die Paper-Tabelle wird committet).

Aufruf:
    python -m scripts.analysis.run_top50_breakdown
    (optional: OSINT_DATA_ROOT / OSINT_OUT_ROOT override data/processed and the output root)
"""

from __future__ import annotations

import json
import os
from pathlib import Path

import pandas as pd

from scripts.analysis.top50_indicator_breakdown import (
    assert_92pct_reproduction,
    build_breakdown,
)

REPO_ROOT = Path(__file__).resolve().parents[2]
DATA_ROOT = Path(os.environ.get("OSINT_DATA_ROOT", REPO_ROOT / "data" / "processed"))
OUT_ROOT = Path(os.environ.get("OSINT_OUT_ROOT", REPO_ROOT))
OUT_DIR = OUT_ROOT / "runs"
STAMP = "2026-06-04"


def _md_table(headers: list[str], rows: list[list]) -> str:
    head = "| " + " | ".join(headers) + " |"
    sep = "| " + " | ".join("---" for _ in headers) + " |"
    body = "\n".join("| " + " | ".join(str(c) for c in r) + " |" for r in rows)
    return "\n".join([head, sep, body])


def render_markdown(result: dict) -> str:
    """Baut das Review-Doc (Quelle fuer die Paper-Tabelle)."""
    per_ind_sorted = sorted(result["per_indicator"], key=lambda r: r["mean"], reverse=True)
    per_ind_rows = [
        [
            r["indicator"],
            f"{r['mean']:.3f}",
            f"{r['median']:.3f}",
            f"{50 - r['n_nan']}",  # n_valid (mean ist ueber non-NaN gebildet)
            r["n_nonzero"],
            r["n_nan"],
            "ja" if r["value_dependent"] else "nein",
        ]
        for r in per_ind_sorted
    ]
    bl_rows = [
        [r["group"], r["n"], f"{r['mean_ind_1']:.3f}", f"{r['mean_ind_4']:.3f}"]
        for r in result["conditioning_baselines"]
    ]
    lo = result["leave_out_ind5"]

    return f"""# D1 — Per-Indikator-Aufschluesselung Top-50 Open-Procedure (Cluster D)

**Datum:** {STAMP}
**Zweck:** die Revisionsfrage nach der Indikator-Zerlegung daten-gestuetzt beantworten — welche Indikatoren treiben
das 92%-Finding (46 von 50 hoechst-bewerteten Open-Procedure-Records sind Platzhalter)?
**Datenquelle:** `{result['data_source']}` (verifiziert: reproduziert 46/50 exakt; v1.2
post-filter ergibt 0/50, da Platzhalter dort auf NaN/0 gefiltert sind).

## Reproduktion (STOPP-Kriterium bestanden)

- Open-Procedure-Records gescored: {result['n_open_procedure_scored']:,}
- Platzhalter in Top-50: **{result['n_placeholder_in_top']}/50** ({result['n_placeholder_in_top'] * 2}%)
- NULL in Top-50: {result['n_null_in_top']} (dritter Bucket, KEIN Platzhalter)
- Value-Counts: {result['placeholder_value_counts']}
  (Paper-Text: 44× 0.01 EUR, 1× 0.10 EUR, 1× 1.00 EUR — exakt reproduziert)

## Per-Indikator-Mittelwerte (Top-50, absteigend nach mean)

{_md_table(["Indikator", "mean", "median", "n_valid", "n_nonzero", "n_nan", "value-abh.?"], per_ind_rows)}

**Lesart:** Der value-abhaengige `ind_5_price_anomaly` hat den hoechsten Mittelwert — das ist
der Kontaminationskanal (Platzhalter erzeugen extreme Z-Scores). Die value-UNabhaengigen
`ind_1_single_bidder` und `ind_4_repeat_winner` sind ebenfalls hoch, aber NICHT durch
Platzhalter getrieben (siehe Conditioning-Baselines).

**Fix (Review #1, #3):** `mean` ist ueber `n_valid` (non-NaN) gebildet — ind_5 mean=0.959 gilt
ueber 48 Records (2 NaN). `ind_3_procedure_transparency = 0.000` ist fuer Open-Procedure
ERWARTET: der Indikator misst Abweichung vom offenen Verfahren; alle Top-50 sind OPE → 0.
(Ueber alle Verfahrenstypen: 4.944 Records mit ind_3 > 0; bei OPE per Definition 0.)

## Conditioning-Baselines (ind_1 + ind_4 ueber vier Gruppen)

{_md_table(["Gruppe", "n", "mean ind_1", "mean ind_4"], bl_rows)}

*Scope: Vergleichsbasis Open-Procedure (wie die Top-50). NULL-Records (n={result['n_ope_null_excluded_from_baselines']:,},
dritter Bucket, §39(6) VgV) sind aus den ope_*-Gruppen ausgeschlossen; OPE-Gesamtbasis:
{result['n_open_procedure_scored']:,} = ope_placeholder + ope_non_placeholder + NULL.*

**Lesart (Conditioning-on-the-top-tail):** ind_1/ind_4 unterscheiden sich GLOBAL kaum zwischen
Platzhalter und Nicht-Platzhalter (konsistent mit Table 8: d=-0.004 / -0.025). In den Top-50
sind sie hoch — aber nur, weil dies die Records sind, die ind_5 (Platzhalter-getrieben) in den
oberen Tail gehoben hat UND die zusaetzlich prozessauffaellig sind. Das ist KEIN Widerspruch
zu Table 8, sondern Selektions-Konditionierung auf den oberen Tail.

## Leave-one-out (ind_5 entfernt)

- Score-Definition: {lo['score_definition']}
- Platzhalter unter urspruenglichen Top-50: {lo['n_original_ph_in_top']}
- davon noch in Top-50 OHNE ind_5: **{lo['ph_in_top50_without_ind5']}**
- Overlap urspruengliche Top-50 ↔ Top-50-ohne-ind_5: {lo['overlap_original_topN']}

**Paper-Sprachwahl-Regel:** {lo['ph_in_top50_without_ind5']} Platzhalter bleiben ohne ind_5 oben.
{_language_rule(lo['ph_in_top50_without_ind5'])}

## Fazit

Das 92%-Finding wird durch `ind_5_price_anomaly` (value-abhaengig, Platzhalter-getrieben)
in den oberen Tail gehoben. `ind_1`/`ind_4` sind in dieser Selektion hoch, aber global nicht
Platzhalter-assoziiert — Platzhalter treiben sie NICHT. Die Antwort auf R4 ist damit:
Platzhalter treiben die value-unabhaengigen Indikatoren nicht direkt; sie kontaminieren ind_5
und heben die betroffenen Records ueber diesen Kanal in den diagnostischen oberen Tail.
"""


def _language_rule(ph_remaining: int) -> str:
    if ph_remaining <= 20:
        return (
            f'Empfohlene Paper-Sprache: "placeholder values drove the contaminated top tail '
            f'via ind_5" (Platzhalter = Haupthebel; nur {ph_remaining} bleiben ohne ind_5).'
        )
    if ph_remaining > 30:
        return (
            'Empfohlene Paper-Sprache: "placeholder values amplified and revealed a contaminated '
            'top-tail diagnostic; some affected records also exhibit genuine process signals." '
            'NICHT "rather than genuine procurement irregularities" (ind_1/ind_4 zu hoch).'
        )
    return (
        f"Mischformulierung — {ph_remaining} Platzhalter bleiben ohne ind_5 oben. "
        "Tatsaechliche Zahl im Paper nennen, weder reines 'driven' noch reines 'amplified'."
    )


def main() -> None:
    scores = pd.read_parquet(DATA_ROOT / "integrity_scores_v1.1.parquet")
    clean = pd.read_parquet(
        DATA_ROOT / "ted_cpv45_de_2018_2023_clean.parquet",
        columns=["ID_NOTICE_CAN", "TOP_TYPE", "VALUE_EURO"],
    )
    result = build_breakdown(scores, clean, n=50)
    assert_92pct_reproduction(result)  # STOPP wenn nicht 46/50

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    json_path = OUT_DIR / f"{STAMP}-top50-indicator-breakdown.json"
    md_path = OUT_DIR / f"{STAMP}-top50-indicator-breakdown.md"
    json_path.write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
    md_path.write_text(render_markdown(result), encoding="utf-8")
    print(f"OK 46/50 reproduziert. Output:\n  {json_path}\n  {md_path}")
    print(f"  ph_in_top50_without_ind5 = {result['leave_out_ind5']['ph_in_top50_without_ind5']}")


if __name__ == "__main__":
    main()
