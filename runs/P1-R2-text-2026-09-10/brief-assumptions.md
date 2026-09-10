# BRIEF — P1-R2 Text-Block (Cluster B + C)

## Facetten
F1 §4.6: Zwangslaeufigkeit konzedieren; Reichweite des Wertkanals budgetabhaengig (B1.1); Korrektur Z.184
   (6er traegt ind_6); Konditionierung explizit (B1.1b Permutationsnull).
F2 §4.9 NEU "Composite specification and the value channel": Varianten (B1.2), Complete-Case-Selektion,
   ind_5 orthogonal/nicht dominant/rangwirksam; Position: audited specification, getrennte Wert-Dimension
   fuer operatives Screening empfohlen; Gewichtung offen.
F3 §4.8 Ergaenzung: interne Konvergenz (C1/C1b) + externer Benchmark OpenTender (C1c): komponentenweise
   repliziert (2/4), teils (1/4), nicht (1/4); Index nicht vergleichbar; Platzhalter-Ingestion-Befund.
F4 §5.5: Korrektur "existing systems exposed" → TED-CSV-Direktnutzer; Limitation Composite weighting;
   konvergente Validitaet nur gegen publiziertes System, keine Ground Truth.
F5 §3.3 Satz (Gleichgewichtung Konvention, Sensitivitaet §4.9); §5.3 Bullet (wertabhaengige
   Indikatoren als eigene Messklasse); §6 Conclusion nachziehen; A3 Zaehl-Konsistenz.

## Annahmen (jede mit Verifikationspfad)
A1 Alle Zahlen stammen aus den JSON-Artefakten in runs/P1-R2-measurements-2026-09-09/ — verifiziert durch
   VERIFY-BRIEF (separater Checker liest JSON + Skript).
A2 OpenTender-Skalenrichtung 100 = kein Risiko — im Artefakt c1c empirisch verifiziert (4 Kriterien);
   Checker prueft die Verifikationstabelle, nicht die Annahme.
A3 Fazekas & Kocsis 2020 nutzen Gleichgewichtung — bereits im Paper zitiert; Checker prueft frisch.
A4 Preis-/wertbasierte Red Flags sind in Praktiker-Systemen ueblich (OCP Red Flags Guide 2024) — UNVERIFIZIERT,
   Checker holt Primaerquelle. Ohne Beleg wird der Satz gestrichen.
A5 Csáki & Prier 2018 / Prier et al. 2018 beschreiben TED-Wertfelder als missing/unreliable, nicht als
   Fixed-Nominal-Platzhalter — in R1 verifiziert (Memory + Citation-Audit); Checker prueft erneut.
A6 DIGIWHIST-Code enthaelt einen wertbasierten Plugin (LotCostOverrun), der im DE-Export nicht als CALCULATED
   erscheint — Quelle: Faktencheck-Doc (Sekundaer) + Export-Typenliste (c1c JSON). Aussage im Text nur ueber den
   Export, nicht ueber den Code.

## Claims (Seed fuer claim-ledger; IDs stabil P1-R2-Cnnn)
Siehe claim-ledger.md — 27 Claims, Batches V1 (C001–C013 stat B), V2 (C014–C024 stat C), V3 (C025–C027 literatur).
