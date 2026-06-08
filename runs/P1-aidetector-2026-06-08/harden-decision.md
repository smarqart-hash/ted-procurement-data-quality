# HARDEN-Decision — AI-Text-Detektor auf draft.md (DAP-2026-0083)

**Datum:** 2026-06-08
**Task:** Blindes Stilometrie-Review des Manuskripts auf LLM-typische Formulierungen, dann chirurgische Fixes.
**Modus:** STRICT — zwei unabhängige Detektoren:
1. **Codex blind** (`none`-Persona, kein Projekt-Kontext, kein Wissen über Autor/Revision) — `review-codex-ai-detector.md`
2. **Claude mechanischer grep-Pass** (Pattern-Match auf Marker-Vokabular) — tool-andere Perspektive

## Konvergenz beider Pässe

Beide unabhängig: **kein AI-Slop.** Keine schweren Marker (delve/tapestry/intricate/"it is important to note").
Codex-Gesamturteil: **4/10 LLM-Geruch.** Geruch sitzt NICHT in Vokabeln, sondern in Struktur
(Signpost-Inflation, symmetrische First/Second/Third-Schablonen, glatte Intro/Conclusion).

## Codex-Funde gefiltert (R2: jeder Fund = Recherche-Auftrag, nicht fertiger Claim)

Codex lieferte 3 PROBLEM + 14 CONCERN. Selbst geprüft → nur 4 als echte, fachlich verteidigbare Fixes übernommen.
13 CONCERNs verworfen, weil false-positive für ein Methodik-Paper:

| Codex-Fund | Entscheidung | Begründung |
|---|---|---|
| Z.39 "threefold. First/Second/Third" | **FIX** | schematischste Schablone, am Paper-Anfang |
| Z.188 "This experience underscores" | **FIX** | LLM-Vokabel-Tell |
| Z.236 "This underscores the importance" | **FIX** | LLM-Vokabel-Tell |
| Z.286 "When X… When Y…" | **FIX** | zu glatte Anapher (Grenzfall) |
| Z.41 "remainder structured as follows" | verworfen | Standard-Wissenschaftssprache, Reviewer erwarten es |
| Z.47 "this section reviews" | verworfen | Standard-Signpost |
| Z.106 "not a Benford's-Law test" | verworfen | präziser fachlicher Disclaimer = Substanz |
| Z.202/212/254 nummerierte Listen | verworfen | gefüllte Sachargumente; Z.212 reviewer-mandatiert (R4.4-Caveats) |
| Z.288 Conclusion-Summary | verworfen | Genre-Konvention (Rekapitulation), kein LLM-Tell; Schnitt wäre Wordcount-Arbeit, nicht AI-Fix |

## Fixes (git diff verifiziert, 4 insertions / 4 deletions)

Alle 4 als echte Verbesserung gegengelesen (menschlicher, nicht nur anders). Faktencheck: alle Kernzahlen
unverändert (13.8% ×19, 42% ×8, 10.5% ×8, 42 CPV ×4, 6–15× ×9). Mojibake 0. underscore 0.

## Gate-Status
- **R1/R2/R3:** ✓ keine neuen Claims, keine Faktenänderung, kein neuer Glätte-Geruch eingeführt (Diff gegengelesen).
- **R4:** N/A (Text, keine Grafik).
- **Mojibake/Unicode:** 0 / intakt.

## Verdict: STEHT
4 chirurgische Fixes in Intro (§1) + §4.6 + §5.3 + Conclusion (§6). Strukturell ent-schematisiert ohne
Substanzverlust. 13 Codex-CONCERNs bewusst verworfen (Standard-Wissenschaftssprache schützen).

## Offen
- PDF-Rebuild (`python paper/build_pdf.py`) — Edits sind in draft.md, PDF muss neu gebaut werden vor Upload.
- Optional: finaler Wordcount-Lauf (4 Fixes sind ±0 Netto-Wörter, Body bleibt ~10.528).
