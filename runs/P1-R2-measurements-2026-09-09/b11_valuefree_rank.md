# B1.1 -- Perzentil-Test der Alternativhypothese R3.1b (DAP-2026-0083.R1)

**Datum:** 2026-09-09
**Frage:** Ranken die 46 Platzhalter-Records der Original-Top-50 (Open Procedure, v1.1)
auch OHNE den Wertkanal hoch? Reviewer 3: "merited attention on process grounds alone".
**Datenquelle:** `integrity_scores_v1.1.parquet` (pre-filter) + `ted_cpv45_de_2018_2023_clean.parquet`
(clean 115,494 Lot-Zeilen -> 104,477 Notices;
scores 98,563; Open-Procedure-Universum n = 93,619).

## Score-Definitionen

- `score_5_valuefree`: mean over ['ind_1_single_bidder', 'ind_2_short_deadline', 'ind_3_procedure_transparency', 'ind_4_repeat_winner', 'ind_8_contract_amendments'] (skipna); excludes ind_5 AND ind_6
- `score_6_wo_ind5`: mean over ['ind_1_single_bidder', 'ind_2_short_deadline', 'ind_3_procedure_transparency', 'ind_4_repeat_winner', 'ind_6_contract_splitting', 'ind_8_contract_amendments'] (skipna); excludes ind_5 only (ind_6 still value-dependent in v1.1)
- Rang-Konvention: rank 1 = highest score; ties: average; percentile = (n + 1 - rank) / n * 100 (100 = top of the open-procedure universe); budgets count rank <= threshold; relative budgets floor(n * pct / 100)

## Sanity-Checks

- Original-Top-50 (integrity_index v1.1, OPE): **46/50** Platzhalter,
  4 Nicht-Platzhalter, 1 NULL (STOPP-Kriterium 46/50 bestanden)
- 6er-Score, Paper-Methode (sort + head(50), ID-Tiebreak): **1** von 46 PH-Records bleiben in den Top-50 -- erwartet 1 (Paper Z.184): REPRODUZIERT
- 6er-Score, Rangmethode (rank <= 50, Average-Ties): 1 von 46

## Budget-Tabelle: die 46 Platzhalter-Records der Original-Top-50

| Budget | Rang <= | 5er wertfrei | 6er ohne ind_5 |
| --- | --- | --- | --- |
| Top-50 | 50 | 5/46 (10.9%) | 1/46 (2.2%) |
| Top-100 | 100 | 14/46 (30.4%) | 1/46 (2.2%) |
| Top-500 | 500 | 38/46 (82.6%) | 22/46 (47.8%) |
| Top-1% | 936 | 38/46 (82.6%) | 46/46 (100.0%) |
| Top-5% | 4680 | 41/46 (89.1%) | 46/46 (100.0%) |
| Top-10% | 9361 | 42/46 (91.3%) | 46/46 (100.0%) |

Tie-Abweichungen (average vs. min/max): 5er wertfrei / Top-100: average=14, min=15

## Perzentil-Verteilung der 46 Platzhalter-Records (100 = Spitze)

| Score | min | p25 | median | p75 | max |
| --- | --- | --- | --- | --- | --- |
| 5er wertfrei | 69.36 | 99.72 | 99.84 | 99.90 | 99.98 |
| 6er ohne ind_5 | 99.24 | 99.35 | 99.46 | 99.58 | 99.96 |

Rang-Verteilung (1 = Spitze, n = 93,619):

| Score | min | p25 | median | p75 | max |
| --- | --- | --- | --- | --- | --- |
| 5er wertfrei | 21.0 | 90.8 | 152.0 | 266.9 | 28686.0 |
| 6er ohne ind_5 | 37.0 | 393.0 | 509.2 | 605.8 | 711.5 |

## Referenz: die 4 Nicht-Platzhalter-Records der Original-Top-50

| Budget | Rang <= | 5er wertfrei | 6er ohne ind_5 |
| --- | --- | --- | --- |
| Top-50 | 50 | 2/4 (50.0%) | 4/4 (100.0%) |
| Top-100 | 100 | 2/4 (50.0%) | 4/4 (100.0%) |
| Top-500 | 500 | 4/4 (100.0%) | 4/4 (100.0%) |
| Top-1% | 936 | 4/4 (100.0%) | 4/4 (100.0%) |
| Top-5% | 4680 | 4/4 (100.0%) | 4/4 (100.0%) |
| Top-10% | 9361 | 4/4 (100.0%) | 4/4 (100.0%) |

Perzentil-Verteilung (100 = Spitze):

| Score | min | p25 | median | p75 | max |
| --- | --- | --- | --- | --- | --- |
| 5er wertfrei | 99.55 | 99.66 | 99.85 | 100.00 | 100.00 |
| 6er ohne ind_5 | 99.98 | 99.98 | 99.99 | 100.00 | 100.00 |

## Wertkanal-Diagnose: Indikator-Profil der 46 Platzhalter-Records

| Indikator | mean (PH-Records) | im Score |
| --- | --- | --- |
| ind_1_single_bidder | 0.918 | 5er + 6er |
| ind_2_short_deadline | 0.519 | 5er + 6er |
| ind_3_procedure_transparency | 0.000 | 5er + 6er |
| ind_4_repeat_winner | 0.924 | 5er + 6er |
| ind_5_price_anomaly | 0.999 | keiner |
| ind_6_contract_splitting | 0.126 | nur 6er |
| ind_8_contract_amendments | 0.018 | 5er + 6er |

- Richtung ind_6 je Record: verduennt (6er < 5er) 41, hebt (6er > 5er) 5, neutral 0, NaN 0
- Ausserhalb 5er-Top-1%: 8 Records, davon im 6er-Top-1%: 8; ind_6 dieser Records 0.1239-0.9901 vs. OPE-Mittel ind_6 = 0.036

## Interpretation

Ohne den Wertkanal (5er-Score) liegen die 46 Platzhalter-Records im Median im 99.84. Perzentil des Open-Procedure-Universums (Rang-Median 152 von 93,619); 5 von 46 bleiben in den Top-50, 14 in den Top-100, 38 in den Top-500, 38 in den Top-1%, und 8 liegen ausserhalb des oberen Prozents (Raenge bis 28686). Der 6er-Score (nur ind_5 entfernt) ist kein wertfreier Vergleich: ind_6 liegt bei 41 von 46 Records unter dem eigenen Prozess-Mittel und drueckt sie aus den Top-50/Top-500 (1 bzw. 22), zugleich liegt es bei den 8 5er-Ausreissern (0.12-0.99) ueber dem OPE-typischen ind_6 (Mittel 0.036) und holt 8 von 8 zurueck ins obere Prozent (6er-Rangspanne 37-712, 46/46 in Top-1%) -- der 1/46-Befund aus Z.184 traegt den Platzhalterwert also ueber ind_6 weiter. Die Lesart 'merited attention on process grounds alone' haelt damit fuer ein Top-500-/Top-1%-Budget (38/46 im wertfreien Score), nicht fuer die im Paper berichteten Top-50 (5/46): Die Prozess-Indikatoren tragen die Records an die Spitze des oberen Prozents, ind_5 von dort in die Top-50.
