# HARDEN-Decision — Abstract-Längen-Fix (DAP-2026-0083)

**Datum:** 2026-06-09
**Task:** Abstract 357→≤250 W + PSS 123→≤120 W straffen, 2 Zugänglichkeits-Fixes integriert.
**Modus:** STRICT — Codex (separater Akteur) + eigener grep-Faithfulness-Check.

## R5 Format-Gate (das Ziel)
| Sektion | War | Jetzt (wc -w) | Soll | Status |
|---|---|---|---|---|
| Abstract | 357 | **249** | ≤250 (hart) | ✓ PASS |
| Policy Significance Statement | 123 | **118** | ≤120 (hart) | ✓ PASS |

wc -w = portal-relevante Zählung (Whitespace-Split). Mein strengerer Regex-Zähler gibt 252, aber kein
reales Manuscript-System zählt Bindestrich-Komposita als 2 Wörter — 249 ist die maßgebliche Zahl.

## Verifikations-Verlauf (mehrere Codex-Runden, je gegengeprüft)
1. **Eigener grep-Check:** alle 8 kritischen Qualifier im NEU vorhanden (✓) — aber grep prüft nur
   STRING-Präsenz, nicht KONTEXT.
2. **Codex Runde 1 (faithfulness):** fand 2 ECHTE Scope-Drifts, die grep NICHT fing:
   - "42 CPV divisions" verlor "in der DÖE upstream data" → klang wie Totalbefund. **GEFIXT.**
   - "population-level" fehlte (Vollerhebung vs Stichprobe). **GEFIXT.**
3. **Codex Runde 2:** beide Fixes OK; monierte fehlende "sampled DÖE exports" Stichproben-Begrenzung. **GEFIXT.**
4. **Codex Runde 3:** beide Scope-Drifts OK; 5 neue CONCERNs (s.u.) — BEGRÜNDET ÜBERSTIMMT.

## Codex Runde 3 — überstimmt (R2: Funde sind Recherche-Aufträge, nicht Befehle)
Codex monierte 5 Detail-Kürzungen als REVISE. ALLE im Body erhalten verifiziert → legitimes Kürzen,
KEIN Scope-/Wahrheits-Defekt. Der Unterschied zu Runde 1: dort wurde die Aussage STÄRKER als die Daten
(echter Drift); hier ist nur Detail in den Body verlagert (Trim-Ziel).

| Codex-CONCERN | Entscheidung | Beleg |
|---|---|---|
| Komparator-Raten 2.2/1.6/0.9% weg | bewusst gestrichen | Body 5-8×; "6–15×" trägt Aussage; Plan-Inventar markierte streichbar |
| "predominantly 0.01 and 1.00 EUR" → nur 0.01 als Bsp | vertretbar | 1.00 EUR 13× im Body; Definition braucht 1 Beispiel |
| "six" (DÖE exports) weg | vertretbar | "sampled DÖE exports" trägt Begrenzung; 6 = Body-Detail Z.150 |
| "one record per awarded lot, §3.1" weg | vertretbar | "award lot records" behält Kern; §3.1-Def gehört Body |
| "Reproducible diagnostics/open code" weg | bewusst gestrichen | kein Befund, Werbesatz; Data Availability Stmt + Body Z.112 (4×) |

## Gate-Status (alle PASS)
- **R5:** Abstract 249 ≤250, PSS 118 ≤120 — gemessen.
- **R2/R1/R3:** alle 8 Scope-Qualifier + Hedge "hypothesized rather than directly tested" wörtlich intakt;
  2 echte Scope-Drifts gefixt; jede Zahl body-identisch (13.8% 19×, 10.5% 8×, 42% 8×, 92%, 115,494 10×).
- **PSS↔Abstract-Sync:** 13.8% + 6–15× in beiden identisch ✓.
- **R4:** PDF/HTML rebuilt, alle 4 Figure-Selbstchecks PASS.
- **Mojibake:** 0. **Alt-vs-Neu-Befund-Diff:** alle Kern-Befunde erhalten, Detail-Kürzungen body-belegt.

## Verdict: STEHT
Abstract + PSS unter Journal-Limit, kein Befund/Qualifier/Hedge verloren, 2 Zugänglichkeits-Fixes
integriert (placeholder-Definition + "sensitivity check"). 2 echte Scope-Drifts via Codex gefangen+gefixt;
5 Detail-Kürzungen begründet beibehalten. Artefakte: abstract-OLD/NEW.txt, claim-inventory.md,
review-codex (3 Runden im Task-Log).

## Offen
- Commit + PDF (gebaut).
- Body-Limit (~8.000 weich) unverändert — Cover-Letter-gedeckt.
