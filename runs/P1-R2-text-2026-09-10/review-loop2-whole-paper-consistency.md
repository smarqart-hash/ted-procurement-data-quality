# Loop-2 Whole-Paper Consistency Review — Paper 1 (draft.md, R2-Linie a-e)

Rolle: Konsistenz-Reviewer über das gesamte Manuskript (`paper/draft.md`, 677 Zeilen, vollständig
gelesen: Abstract, PSS, §1–§6, Appendices A–D, Tabellen 1–16, Figures-Liste, DAS, Ethics/Author/
Funding/AI/COI/Supplementary). Geprüft gegen die R2-Linie (a)–(e). §4.6, §4.8, §4.9 und die bereits
gehärteten §5.5-Bullets ("No direct test against existing scoring systems") waren vom Scope
ausgenommen; §4.7 war ausdrücklich eingeschlossen.

## Befunde

| # | Zeile/Abschnitt | Zitat (kurz) | Konflikt mit (a)–(e) | Severity | Fix-Vorschlag (Wortlaut) |
|---|---|---|---|---|---|
| 1 | Zeile 19, Abstract | "Before detection, 92% of top anomalies were placeholder artifacts." | (a) — die R2-Linie stellt klar, dass die 46 Records NICHT pauschal "artifacts" sind; ihre Top-50-Position ist platzhaltergetrieben ("a shift within a priority list, not the creation of process anomalies"), nicht die Records selbst sind Artefakte. Der Abstract-Satz widerspricht der bereits in §4.6/§6 gehärteten Lesart wörtlich. | HIGH | "Before detection, placeholder values drove 46 of the 50 top-scoring records (92%) into that list; without the value channel, only 5 of the 46 remain." |
| 2 | Zeile 23, Policy Significance Statement | "These placeholders pass standard quality checks and silently corrupt value-dependent policy analyses, and the problem is also present in the newer eForms standard." | (b) — folgt unmittelbar auf die Nennung von ECA, Anti-Korruptions-Organisationen und Single Market Scoreboard als Nutzer; unterschlägt die getestete Differenzierung aus §4.8/§6: OpenTender übernimmt Platzhalter NICHT als Betrag (97,8 % leer statt Wert), Single Market Scoreboard wurde nicht getestet. Universalformulierung "silently corrupt value-dependent policy analyses" ist die alte, mittlerweile korrigierte Linie. | HIGH | "These placeholders pass standard quality checks and silently corrupt analyses that use the TED contract value field directly, and the problem is also present in the newer eForms standard." |
| 3 | Zeile 35, §1 Introduction | "Where a non-trivial share of contract values consists of artifacts, any value-dependent ranking, indicator, or comparison derived from these data is potentially compromised." | (b) — steht direkt nach der Nennung von OpenTender.eu und Single Market Scoreboard als Downstream-Nutzer im selben Absatz; suggeriert pauschale Exposition dieser konkreten Systeme, obwohl §4.8 zeigt, dass OpenTenders publizierter Export Platzhalter als Missing (nicht als Betrag) übernimmt, und §5.5 explizit sagt, der Single Market Scoreboard sei "not tested". Klassisches "exposed wherever they ingest" / "any ... is compromised"-Muster, das (b) korrigiert. | HIGH | "Where a non-trivial share of contract values consists of placeholders, any ranking, indicator, or comparison that uses those values directly is potentially compromised — though, as Section 4.8 shows, not every downstream system necessarily ingests them as amounts." |
| 4 | Zeile 580, Table 13 Notes (Tabellen-Caption, im Scope unabhängig von §4.8-Ausnahme) | "...the value-independent indicators individually at ρ ≥ 0.987, Table 11." | (d) — numerisch falsch: Table 11 weist für ind_8 (contract amendments, wertunabhängiger Kernindikator laut (d): "three core process indicators plus contract modification") ρ = 0,827 aus, für ind_4 (repeat winner, ebenfalls wertunabhängig) ρ = 0,0003 — beide unter 0,987. Widerspricht zudem §4.7 eigener Aussage: "Contract amendments is substantially but less perfectly stable (ρ = 0.827)." Die Tabellen-Notiz überzeichnet die Stabilitätsaussage, die an anderer Stelle im selben Dokument korrekt differenziert wird. | HIGH | "...the three core process indicators sharing the CRI's normalization basis are individually at ρ ≥ 0.987; contract amendments is less stable (ρ = 0.827) and repeat winner collapses under removal (ρ = 0.0003), Table 11." |
| 5 | Zeile 270, §5.4 Recommendation 5 | "...a single contaminated field can shift effect sizes by 42% and dominate top-anomaly rankings." | (a) — "dominate top-anomaly rankings" ist eine griffige, aber leicht schärfere Formulierung als die R2-Linie ("a shift within a priority list"); nicht falsch, aber grenzwertig unscharf, da sie nahelegt, der Platzhalter erzeuge die Anomalie selbst statt nur deren Rangposition zu verschieben. | MED | "...a single contaminated field can shift effect sizes by 42% and drive a record's rank within a priority list — without necessarily creating a genuine process anomaly." |
| 6 | Zeile 23, Policy Significance Statement | "This study shows that 13.8% of German construction contract values in TED are placeholder artifacts..." | Kosmetisch — "artifacts" hier korrekt im Sinn der Definition (fabrizierte Werte selbst, nicht die Records), konsistent mit §2-Definition; wird aber im selben Absatz direkt von der problematischeren "silently corrupt ... analyses"-Aussage (Befund 2) gefolgt und verstärkt so deren Eindruck. Kein eigenständiger Fix nötig, nur im Kontext von Befund 2 mitzuerledigen. | LOW | — (durch Fix zu Befund 2 miterledigt) |

## Zahlen-Konsistenz-Check (Aufgabe 2)

Geprüft: 92 %, 46/50, 5/46, 13,8 %, 42 %, ρ 0,995/0,736, 98,2 %, n = 98.563/97.406/93.619/63.268.
Alle sind über Abstract, §1, §4.1–4.9, §5, §6, Appendices und Tabellen **konsistent** — keine
abweichenden Werte gefunden. Einzige Ausnahme: die ρ-≥0,987-Verallgemeinerung in Table-13-Notes
(Befund 4 oben), die kein in der Aufgabenliste genannter Wert ist, aber densel­ben Ranking-
Stabilitäts-Themenkomplex betrifft und daher mitaufgenommen wurde.

## Querverweis-Check (Aufgabe 3)

Alle Table-N/Figure-N/Appendix-N/Section-N-Verweise im Fließtext wurden gegen die tatsächlichen
Tabellen (1–16), Figures (F1–F4) und Appendices (A–D) abgeglichen. Keine toten oder falsch
nummerierten Verweise gefunden; Table 14 = OpenTender-Benchmark, Table 15 = Composite-Varianten,
Table 16 = Entity Resolution — wie in der Aufgabenstellung vorgegeben, korrekt.

## Zählung

- HIGH: 4 (Befunde 1, 2, 3, 4)
- MED: 1 (Befund 5)
- LOW: 1 (Befund 6, an Befund 2 gekoppelt)
- Gesamt: 6 Befunde

## Einordnung

Die Kern-Inkonsistenz ist strukturell: §4.6, §4.7 (großteils), §4.8, §4.9 und §6 (Conclusion) sind
bereits sauber auf die R2-Linie (a)/(b) gehärtet — insbesondere Zeile 306 (§6) formuliert (a) und (b)
bereits exakt richtig ("their place in that list was placeholder-driven: without the value channel,
5 of the 46 remain" / "the exposure falls on analyses that use the TED value fields directly").
Abstract (Zeile 19, 23) und §1 (Zeile 35) wurden bei dieser Härtung jedoch nicht mitgezogen und
tragen noch die alte, stärkere Formulierung — ein klassischer Merge-Ledger-Fall: derselbe Claim ist
an der "Eingangstür" des Papers (Abstract/PSS/§1) fakt-schärfer als an der Stelle, wo er tatsächlich
belegt und qualifiziert wird (§4.6–§4.9, §6).
