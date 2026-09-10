# C1c — Konvergente Validitaet gegen OpenTender/DIGIWHIST (DAP-2026-0083, R3)

Datum: 2026-09-10 · Skript: `python -m scripts.analysis.run_opentender_benchmark` · Laufzeit Benchmark 7.1 s, Extraktion 103.5 s

**Grenze:** OpenTender/DIGIWHIST berechnet seine Indikatoren auf derselben TED-Quelle wie unser Framework. Uebereinstimmung ist konvergente Validitaet gegen das publizierte System, keine Ground-Truth-Validitaet.

**Lizenz/Attribution:** OpenTender-Daten (opentender.eu, DIGIWHIST / Government Transparency Institute) unter CC BY-NC-SA 4.0; hier ausschliesslich zum nicht-kommerziellen Validierungszweck genutzt. Abgeleitetes Parquet ist gitignored; data_source-Trennung zu TED (CC BY 4.0) bleibt gewahrt.

## Setup

- OT-Extraktion: `data\processed\opentender_de_cpv45_2018_2023.parquet` — 103,602 (notice_id, tender)-Zeilen, 103,602 distinkte Notice-IDs, 91,919 Tender
- 2018: CPV45-Tender 12,945, mit Tender-Indikatoren 8,729, mit CONTRACT_AWARD-OJS-Referenz 10,154, Notice-Zeilen 13,029, Award-Referenzen ohne OJS-Format 14
- 2019: CPV45-Tender 15,766, mit Tender-Indikatoren 11,780, mit CONTRACT_AWARD-OJS-Referenz 13,705, Notice-Zeilen 16,464, Award-Referenzen ohne OJS-Format 40
- 2020: CPV45-Tender 19,388, mit Tender-Indikatoren 15,303, mit CONTRACT_AWARD-OJS-Referenz 17,053, Notice-Zeilen 19,185, Award-Referenzen ohne OJS-Format 76
- 2021: CPV45-Tender 20,342, mit Tender-Indikatoren 15,472, mit CONTRACT_AWARD-OJS-Referenz 17,148, Notice-Zeilen 18,949, Award-Referenzen ohne OJS-Format 55
- 2022: CPV45-Tender 21,161, mit Tender-Indikatoren 14,930, mit CONTRACT_AWARD-OJS-Referenz 17,230, Notice-Zeilen 18,593, Award-Referenzen ohne OJS-Format 76
- 2023: CPV45-Tender 26,266, mit Tender-Indikatoren 16,463, mit CONTRACT_AWARD-OJS-Referenz 16,629, Notice-Zeilen 17,382, Award-Referenzen ohne OJS-Format 2,917
- Award-Referenzen ohne OJS-Format sind eForms-IDs (Muster `00775740-2023`, publications[].source `ted_eforms`, ab Nov 2023) und ausserhalb des TED-CSV-Schluessels
- Tender-Auswahl je Notice: je notice_id Tender mit den meisten CALCULATED-INTEGRITY-Indikatoren, Tiebreak persistent_id aufsteigend; Notices mit >1 Tender: 0 (max 1), verworfene Zeilen: 0
- Framework: Lots (clean) 115,494; Notices aggregiert 98,563; Scores v1.2 98,563 (reliable 97,406)
- Inner Join gesamt: 96,814 Notices; davon reliable: 95,659; Platzhalter im Join: 14,276
- CRI-Proxy: `compute_cri_proxy` (use_temporal=False); Framework v1.2 use_temporal=True

## Match-Statistik je Jahr (Framework-Seite, Jahr = TED YEAR)

| Jahr | Framework-Notices | gematcht | Rate | reliable | gematcht (reliable) | Rate |
|---:|---:|---:|---:|---:|---:|---:|
| 2018 | 11,972 | 10,810 | 90.3% | 11,972 | 10,810 | 90.3% |
| 2019 | 15,614 | 15,270 | 97.8% | 15,614 | 15,270 | 97.8% |
| 2020 | 18,275 | 18,128 | 99.2% | 18,275 | 18,128 | 99.2% |
| 2021 | 18,047 | 17,995 | 99.7% | 18,047 | 17,995 | 99.7% |
| 2022 | 17,661 | 17,639 | 99.9% | 17,661 | 17,639 | 99.9% |
| 2023 | 16,994 | 16,972 | 99.9% | 15,837 | 15,817 | 99.9% |
| gesamt | 98,563 | 96,814 | 98.2% | | 95,659 | |

Alle Jahre mit Match-Rate (reliable) >= 80%.

- OT-Seite: 103,602 CPV45-Award-Notices, davon 89,057 mit Notice-Jahr 2018–2023; davon im Framework: 83,275 (93.5%)

## Skalen-Verifikation (OT-Rohwerte, Tender-Level, alle OT-CPV45-Notices)

| Kriterium | Gruppe A | Mittel A | Gruppe B | Mittel B | 100 = kein Risiko? |
|---|---|---:|---|---:|---|
| INTEGRITY_SINGLE_BID | bidsCount_min = 1 (n=10,522) | 4.5 | bidsCount_min >= 2 (n=74,641) | 100.0 | True |
| INTEGRITY_CALL_FOR_TENDER_PUBLICATION | ohne CONTRACT_NOTICE (n=6,021) | 2.3 | mit CONTRACT_NOTICE (n=81,237) | 100.0 | True |
| TRANSPARENCY_VALUE_MISSING | finalPrice fehlt (n=20,868) | 23.1 | finalPrice vorhanden (n=66,390) | 98.1 | True |
| INTEGRITY_PROCEDURE_TYPE | NEGOTIATED_WITHOUT_PUBLICATION vs OPEN | | | | True |

- Anteil Wert 0 bei bidsCount_min = 1: 92.8%; Anteil Wert 100 bei bidsCount_min >= 2: 100.0%
- PROCEDURE_TYPE Mittel je Verfahrensart: COMPETITIVE_DIALOG: 100.0 (n=20), INOVATION_PARTNERSHIP: 100.0 (n=8), NEGOTIATED: 50.0 (n=24), NEGOTIATED_WITHOUT_PUBLICATION: 0.0 (n=2,181), NEGOTIATED_WITH_PUBLICATION: 50.0 (n=3,455), OPEN: 100.0 (n=96,866), RESTRICTED: 50.0 (n=1,047)
- DECISION_PERIOD Werteverteilung (CALCULATED): 50.0: 62,946, 100.0: 15,743, 0.0: 8,269, 75.0: 75, 25.0: 50, uebrige 26 Werte: 175 — kein Rohwert-Anker im Export; Richtung per Systemkonvention der uebrigen Indikatoren angenommen
- Alle vier pruefbaren Kriterien bestaetigt: **True** (nicht entscheidbar: 0); Transformation: `risk = (100 - value) / 100`

## OT-Composite-Definitionen

- `ot_integrity_all6` = mean skipna der Risiken ['single_bid', 'procedure_type', 'advertisement_period', 'call_for_tender_publication', 'decision_period', 'multiple_valid_bids'] (nur status CALCULATED)
- `ot_integrity_core4` = mean skipna der Risiken ['single_bid', 'procedure_type', 'call_for_tender_publication', 'decision_period'] (nur status CALCULATED)
- Hinweis: INTEGRITY_MULTIPLE_VALID_BIDS ist im DE-Export durchgehend INSUFFICIENT_DATA und faellt damit in `ot_integrity_all6` faktisch heraus (siehe n CALCULATED).
- Unsere Composites: `cri_composite_4` = compute_cri_proxy; `process_composite_5` = mean skipna(ind_1, ind_2, ind_3, ind_4, ind_8); `integrity_index_7` = v1.2-Index

## Population A: reliable == True, alle

n = 95,659 Notices.

### Komponentenpaare (Spearman, OT-Risiko vs. unser Wert)

| Paar | OT-Indikator (Risiko) | unsere Spalte | n | Spearman rho | p |
|---|---|---|---:|---:|---:|
| single_bid_vs_ind_1 | INTEGRITY_SINGLE_BID | ind_1_single_bidder | 82,263 | 0.4971 | 0.000 |
| single_bid_vs_cri_single_bidder | INTEGRITY_SINGLE_BID | cri_single_bidder | 82,263 | 0.5048 | 0.000 |
| procedure_type_vs_cri_procedure_type | INTEGRITY_PROCEDURE_TYPE | cri_procedure_type | 82,579 | 0.9344 | 0.000 |
| call_for_tender_vs_cri_no_call | INTEGRITY_CALL_FOR_TENDER_PUBLICATION | cri_no_call | 82,579 | 0.5021 | 0.000 |
| decision_period_vs_ind_2 | INTEGRITY_DECISION_PERIOD | ind_2_short_deadline | 80,016 | -0.0365 | 0.000 |
| decision_period_vs_cri_decision_period | INTEGRITY_DECISION_PERIOD | cri_decision_period | 81,719 | -0.0341 | 0.000 |

### Binaere Paare (Agreement, Cohen's kappa)

| Paar | Binarisierung | n | Agreement | kappa | beide ja | nur OT | nur wir | beide nein |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| single_bid_binary_vs_number_offers_eq_1 | OT risk >= 0.5 vs. NUMBER_OFFERS(min) == 1 | 82,263 | 98.1% | 0.909 | 8,656 | 830 | 695 | 72,082 |
| procedure_type_binary_vs_cri_procedure_type_gt_0 | OT risk > 0 vs. cri_procedure_type > 0 | 82,579 | 99.5% | 0.933 | 3,210 | 23 | 421 | 78,925 |
| call_for_tender_binary_vs_cri_no_call | OT risk >= 0.5 vs. cri_no_call == 1 | 82,579 | 95.6% | 0.440 | 1,545 | 3,395 | 258 | 77,381 |

### Ohne Gegenstueck

- INTEGRITY_ADVERTISEMENT_PERIOD: n CALCULATED = 82,579, mittleres Risiko = 0.426; Verteilung {'0.0000': 47404, '1.0000': 35175} — kein Gegenstueck im Framework — nur Verteilung berichtet
- INTEGRITY_MULTIPLE_VALID_BIDS: n CALCULATED = 0, mittleres Risiko = n/a; Verteilung {} — kein Gegenstueck im Framework — nur Verteilung berichtet

### Composites (Spearman, Kendall, Top-Overlap)

| OT-Composite | unser Composite | n | Spearman rho | Kendall tau | Top-1% Overlap (k) | Top-5% Overlap (k) |
|---|---|---:|---:|---:|---:|---:|
| ot_integrity_all6 | cri_composite_4 | 82,579 | 0.2790 | 0.2101 | 0.597 (826) | 0.488 (4129) |
| ot_integrity_all6 | process_composite_5 | 82,579 | 0.2155 | 0.1613 | 0.490 (826) | 0.427 (4129) |
| ot_integrity_all6 | integrity_index_7 | 82,579 | 0.1909 | 0.1424 | 0.481 (826) | 0.394 (4129) |
| ot_integrity_core4 | cri_composite_4 | 82,579 | 0.3407 | 0.2659 | 0.597 (826) | 0.517 (4129) |
| ot_integrity_core4 | process_composite_5 | 82,579 | 0.2780 | 0.2157 | 0.490 (826) | 0.452 (4129) |
| ot_integrity_core4 | integrity_index_7 | 82,579 | 0.2544 | 0.1968 | 0.481 (826) | 0.419 (4129) |

## Population B: reliable == True, ohne Platzhalter

n = 81,383 Notices (Platzhalter-Notices entfernt: 14,276).

### Komponentenpaare (Spearman, OT-Risiko vs. unser Wert)

| Paar | OT-Indikator (Risiko) | unsere Spalte | n | Spearman rho | p |
|---|---|---|---:|---:|---:|
| single_bid_vs_ind_1 | INTEGRITY_SINGLE_BID | ind_1_single_bidder | 68,495 | 0.4881 | 0.000 |
| single_bid_vs_cri_single_bidder | INTEGRITY_SINGLE_BID | cri_single_bidder | 68,495 | 0.4954 | 0.000 |
| procedure_type_vs_cri_procedure_type | INTEGRITY_PROCEDURE_TYPE | cri_procedure_type | 68,717 | 0.9231 | 0.000 |
| call_for_tender_vs_cri_no_call | INTEGRITY_CALL_FOR_TENDER_PUBLICATION | cri_no_call | 68,717 | 0.4298 | 0.000 |
| decision_period_vs_ind_2 | INTEGRITY_DECISION_PERIOD | ind_2_short_deadline | 66,608 | -0.0586 | 0.000 |
| decision_period_vs_cri_decision_period | INTEGRITY_DECISION_PERIOD | cri_decision_period | 67,925 | -0.0562 | 0.000 |

### Binaere Paare (Agreement, Cohen's kappa)

| Paar | Binarisierung | n | Agreement | kappa | beide ja | nur OT | nur wir | beide nein |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| single_bid_binary_vs_number_offers_eq_1 | OT risk >= 0.5 vs. NUMBER_OFFERS(min) == 1 | 68,495 | 98.0% | 0.900 | 6,986 | 752 | 613 | 60,144 |
| procedure_type_binary_vs_cri_procedure_type_gt_0 | OT risk > 0 vs. cri_procedure_type > 0 | 68,717 | 99.5% | 0.921 | 2,261 | 20 | 354 | 66,082 |
| call_for_tender_binary_vs_cri_no_call | OT risk >= 0.5 vs. cri_no_call == 1 | 68,717 | 95.3% | 0.358 | 957 | 2,978 | 218 | 64,564 |

### Ohne Gegenstueck

- INTEGRITY_ADVERTISEMENT_PERIOD: n CALCULATED = 68,717, mittleres Risiko = 0.422; Verteilung {'0.0000': 39696, '1.0000': 29021} — kein Gegenstueck im Framework — nur Verteilung berichtet
- INTEGRITY_MULTIPLE_VALID_BIDS: n CALCULATED = 0, mittleres Risiko = n/a; Verteilung {} — kein Gegenstueck im Framework — nur Verteilung berichtet

### Composites (Spearman, Kendall, Top-Overlap)

| OT-Composite | unser Composite | n | Spearman rho | Kendall tau | Top-1% Overlap (k) | Top-5% Overlap (k) |
|---|---|---:|---:|---:|---:|---:|
| ot_integrity_all6 | cri_composite_4 | 68,717 | 0.2595 | 0.1948 | 0.616 (687) | 0.409 (3436) |
| ot_integrity_all6 | process_composite_5 | 68,717 | 0.1948 | 0.1454 | 0.539 (687) | 0.343 (3436) |
| ot_integrity_all6 | integrity_index_7 | 68,717 | 0.1657 | 0.1231 | 0.384 (687) | 0.308 (3436) |
| ot_integrity_core4 | cri_composite_4 | 68,717 | 0.3227 | 0.2508 | 0.616 (687) | 0.457 (3436) |
| ot_integrity_core4 | process_composite_5 | 68,717 | 0.2588 | 0.2001 | 0.539 (687) | 0.371 (3436) |
| ot_integrity_core4 | integrity_index_7 | 68,717 | 0.2303 | 0.1775 | 0.384 (687) | 0.338 (3436) |

## Platzhalter-Ingestion-Check (alle gematchten Notices, inkl. nicht-reliable)

| Gruppe (TED VALUE_EURO) | n | finalPrice leer | finalPrice = TED-Wert | finalPrice < 100 EUR | finalPrice <= 1 EUR | Median finalPrice | VALUE_MISSING = missing | digiwhistPrice < 100 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| placeholder | 14,276 | 97.8% | 0.0% | 0.0% | 0.0% | 225133.00 | 96.5% | 0.0% |
| regular | 72,141 | 5.5% | 89.8% | 0.0% | 0.0% | 299604.59 | 1.4% | 0.0% |
| null | 10,397 | 83.9% | 0.0% | 0.0% | 0.0% | 309568.95 | 40.3% | 0.0% |

- Haeufigste OT-finalPrice-Werte (netAmount) bei TED-Platzhaltern: {'93147.40': 35, '785000.00': 16, '134848.11': 11, '203329.32': 10, '87739.10': 10}
- Gesamt im CPV45-Match (n=96,814): finalPrice vorhanden 70,139; davon < 100 EUR: 0.0% (0); Anteil an allen Matches: 0.0%; TED-Platzhalter im Match: 14,276

## SHA-256 (Quelldateien, read-only; nicht in data/checksums.sha256 eingetragen)

- `3035466d6d01726374701a2d079597a7139a8067fd45db39c15f70c3ef68e585`  data-de-2018.ndjson
- `85bdf6ff5af5e32137b71ba33f048da87c938645163f662d6af55b6c9d4e0b10`  data-de-2019.ndjson
- `b6ac695877636959ad022db016d850abd5731ab0d4f49bb883fb7faf1326b22b`  data-de-2020.ndjson
- `fdd1de6ee0c2df9b41ac0b2f99fff85fcbadaea36143180302732ee37e5cb620`  data-de-2021.ndjson
- `7c15d26bf7b6e7e103b040cc0b233b9971828bc36e7c466ead4060a30145dec7`  data-de-2022.ndjson
- `6137ac31faded54644724f1994d32ac0aab0c4940d26ff4678e11572c9b22d86`  data-de-2023.ndjson
- `568996880583c57215319e3c3a6af28664050c8319f78083dbc3c2a9db7916f2`  data-de-ndjson.zip

## Interpretation

Auf 95,659 gemeinsamen reliable Notices stimmen die publizierten OpenTender-Indikatoren mit unseren Gegenstuecken bei Verfahrenstyp (Spearman rho = 0.934, kappa = 0.933) und auf Rohdatenebene beim Einzelbieter-Status (kappa = 0.909) eng ueberein, waehrend die normalisierten Scores schwaecher korrelieren (Single Bid vs ind_1 rho = 0.497, Bekanntmachung vs cri_no_call rho = 0.502, kappa = 0.440). Die Entscheidungsdauer korreliert praktisch nicht (rho = -0.036 vs ind_2), weil der OT-Wert quasi-konstant ist (72.1% der CALCULATED-Werte liegen bei 50) und andere Zeitanker nutzt; der OT-Kern-Composite (4 Komponenten) erreicht gegen unseren CRI-Proxy rho = 0.341 (Top-5%-Overlap 0.517) und gegen den 7er-integrity_index rho = 0.254 (Top-5%-Overlap 0.419). Fuer unsere 14,276 Platzhalter-Notices ist der OpenTender-finalPrice in 97.8% der Faelle leer, kein einziger nicht-leerer Wert liegt unter 100 EUR oder entspricht dem TED-Scheinwert (Gleichheit mit TED-Wert: 0.0%, bei regulaeren Notices 89.8%) — das etablierte System ingestiert die Scheinwerte nicht als Betraege, sondern verliert sie als fehlende Werte. OpenTender rechnet auf derselben TED-Quelle; die Zahlen belegen konvergente Validitaet gegen das publizierte System, keine Ground-Truth-Validitaet, und die Skalenrichtung (100 = kein Risiko) wurde empirisch bestaetigt: True.
