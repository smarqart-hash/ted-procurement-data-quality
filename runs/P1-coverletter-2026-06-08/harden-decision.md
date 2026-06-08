# HARDEN-Decision — Cover-Letter-Wordcount-Note (DAP-2026-0083)

**Datum:** 2026-06-08
**Block:** Einfügen der Wordcount-Begründungs-Note in `paper/submission/response-to-reviewers.md`
**Modus:** STRICT (Codex als separater Review-Akteur — Claude-Subagent scheiterte am 1M-Context-Credit-Limit)
**Task-Klasse:** Referenz-Integritäts-Verifikation (kein empirischer Befund — die Note macht keine Daten-Claims,
nur Verweise auf Manuskript-Sektionen/Tabellen + interne Reviewer-Tracking-IDs).

## Verifikations-Kette

1. **Eigene Primärquellen-Prüfung** (Claude): §4.6 trägt per-indicator decomposition (draft.md:184) ✓;
   14 Tabellen (1–14) alle im Hauptdok ✓; alle 11 referenzierten IDs existieren im Response-Letter ✓.
2. **Codex-Review** (reviewer-datapolicy-Linse, read-only): 5× OK, 3× CONCERN (C2 Reviewer-Cluster
   unpräzise, C5 R4.4 streut nach §4.2, C8 R2.4 auch §5.4 Rec 1). Artefakt: `review-codex-reviewer-datapolicy.md`.
3. **Selbst-Verifikation der CONCERNs** gegen Summary-of-Changes-Tabelle (SSOT): alle 3 bestätigt,
   keine Codex-Halluzination.
4. **Konventions-Check** (WebSearch, 3 Quellen APA/PMC/MD-Anderson): Reviewer-Punkt-IDs sind im
   Response-Letter konventionskonform; müssen 1:1 zur eigenen Summary-Tabelle konsistent sein.

## Korrekturen eingearbeitet

| # | War | Wurde | Grund |
|---|---|---|---|
| 1 | R3.3/R3.6/R3.9 | R3.3–3.6/3.9 | Konsistenz mit Summary-Tabelle Z.54 |
| 2 | (R4.3/R4.4) bei §4.8 | (R4.3) | R4.4 ist laut SSOT §4.2-lastig, nicht §4.8-Subsection-Erstellung |
| 3 | R1#1/R2.4 | R1#1, R2.4 | Lesbarkeit; beide korrekt für §5.2 |
| 4 | "We recognise" | "The author recognises" | **Cross-Section-Drift gefangen:** AE4 konvertierte Brief zu impersonal register; "We" hätte gegen die gemeldete Änderung verstoßen |

## Gate-Status

- **R1 Primärquelle:** ✓ jede ID gegen Summary-Tabelle (SSOT) geprüft, nicht aus Erinnerung.
- **R2 Inferenz/Konsistenz:** ✓ Register impersonal (0 first-person plural); 13/13 IDs widerspruchsfrei zur Tabelle.
- **R3 Statistik-Beleg:** ⚠️ TEIL — Wordcount-Zahlen (6.982 → 10.528) stammen aus dokumentiertem,
  reproduzierbarem Zählskript der Vor-Session (Handover Z.37–39, gegen `wc -w` gegengeprüft) + Commit-Snapshot
  5dddabf. In DIESER Session NICHT re-gerechnet. Da Stufe 0 (kein Schnitt) → Zahlen unverändert gültig.
  Vor Portal-Upload: Zählskript einmal final laufen lassen (Pflicht laut Handover-Mechanik).
- **R4 Darstellung:** N/A — reiner Text-Block, keine Grafik/Tabelle erzeugt.
- **Mojibake:** 0. **Unicode (→, §, en-dash):** intakt.

## Verdict: STEHT (Stufe 0 umgesetzt)

Note eingefügt in `response-to-reviewers.md` nach dem Citation-Korrektur-Absatz, vor "All line numbers below".
Stufe-0-Entscheidung (kein Schnitt, nur Begründung + Supplement-Angebot) ist umgesetzt.

## Offen bis Portal-Resubmit (nicht Teil dieses Blocks)
- Csáki-Volltext → Lit-Satz §2 wieder einsetzen
- Finaler Wordcount-Skript-Lauf (Bestätigung 10.528 nach allen letzten Edits)
- Portal-Metadaten "IndependAnt" → "Independent"
- PDF-Rebuild (`python paper/build_pdf.py` — baut draft.md; Response-Letter ist separater Upload)
- Portal-Upload mc.manuscriptcentral.com/dataandpolicy
