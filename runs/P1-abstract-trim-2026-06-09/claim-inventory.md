# Station 0 — Claim-Inventar (Abstract + PSS, DAP-2026-0083)

> Was MUSS im gestrafften Abstract/PSS erhalten bleiben. HARDEN-Gate prüft jede Zeile per grep.

## Abstract — Pflicht-Zahlen (jede muss im NEU-Abstract vorkommen ODER bewusst-gestrichen dokumentiert)
| Zahl | Bedeutung | streichbar? |
|---|---|---|
| 13.8% | DE Placeholder-Rate | NEIN (Kern) |
| 6–15× | DE vs Comparator | NEIN (Kern) |
| 2.2% / 1.6% / 0.9% | FR/ES/IT Raten | JA (→ "6–15× higher" reicht; Zahlen in Tab 4) |
| < 2 EUR | strict threshold | NEIN (1× nötig, 2. Nennung streichbar) |
| 0.01 / 1.00 / 0.00 EUR | Placeholder-Werte | NEIN (0.01+0.00 Kern; 1.00 kann knapp) |
| 10.5% | eForms/DÖE-Rate | NEIN |
| 42 CPV divisions | Sektor-Spannweite | NEIN |
| 42% | Effektgrößen-Shift | NEIN (Kern) |
| 92% | top-anomaly artifacts | NEIN (Kern) |
| 115,494 | N | NEIN |
| n = 20 / 20/20 | XML-Sample | JA-knapp (Methoden-Detail; 1× nötig) |
| 2018–2023 | Zeitraum | NEIN |
| CPV 45 | Sektor | NEIN (→ "construction") |

## Abstract — Pflicht-QUALIFIER (R2/R5, dürfen NICHT verloren gehen)
- **R2.3-Hedge:** "the specific software mechanism is hypothesized rather than directly tested" — WÖRTLICH (Reviewer-Zusage)
- "population-level" cross-country comparison — Präzisierung (kein Sample)
- "For the sampled records" / "input-artifact origin confirmed for 20/20 sampled" — Scope-Begrenzung
- "a different schema and period" (DÖE-eForms) — verhindert Apfel-Birne-Lesart
- "strongly concentrated in German data" — Scope-Ehrlichkeit
- Italien/Frankreich "interfaces were not directly tested" — Mechanismus-Hedge

## Abstract — Pflicht-BEFUNDE (Aussage muss erhalten bleiben, Formulierung frei)
1. 3-stage audit method (spike / cross-country / upstream triangulation)
2. DE 13.8% Placeholder, 6–15× über Comparators
3. Input-Artefakt-Herkunft (20/20, vor TED-Processing)
4. Persistiert in eForms (10.5%, neue 0.00-Variante)
5. Cross-Sektor (42 CPV divisions)
6. Kaskade: 2 Indikatoren direkt, Coverage runter, 42% Effekt-Shift
7. 92% top-anomalies waren Artefakte
8. Methode transferierbar
9. Input-Validation könnte Problem an Quelle reduzieren (gehedged)

## PSS (Z.23) — Pflicht (mitgenommen, Soll ≤120, Ist 129)
- GETEILTE Zahlen mit Abstract: **13.8%** + **6–15×** → MÜSSEN identisch formuliert bleiben (Sync-Gate)
- Kern: TED informiert ECA/Kommission/Scoreboard; Platzhalter passieren Checks; Italien-Rate niedriger
  → Input-Validation; Empfehlung eForms "value withheld" + Monitoring
- 2 neue Zugänglichkeits-Fixes (placeholder-Def + 42%-"sensitivity check") gehören in den ABSTRACT, nicht PSS

## Bewusst-Streichungen erlaubt (im harden-decision zu dokumentieren)
- FR/ES/IT-Einzelraten (2.2/1.6/0.9%) → nur "6–15× higher"
- zweite "< 2 EUR threshold"-Nennung
- "(one record per awarded lot, §3.1)" Parenthese
- "in six sampled DÖE exports" Parenthese
- Section-Marker (**Background.** etc.) — guideline-konform auflösbar
