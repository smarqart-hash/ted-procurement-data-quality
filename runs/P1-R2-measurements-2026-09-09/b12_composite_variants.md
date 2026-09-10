# B1.2 -- Composite-Spezifikationsvarianten auf sauberen v1.2-Daten

Stand: 2026-09-09 | Daten: `data/processed/integrity_scores.parquet` (v1.2) + `ted_cpv45_de_2018_2023_clean.parquet` | Skript: `python -m scripts.analysis.run_composite_spec_variants`

## Datenverifikation (v1.2-Stand)

- Notices: 98,563; Platzhalter (VALUE_EURO < 100 & notna): 14,379 (14.6%); VALUE NULL: 10,533
- Platzhalter mit ind_5 = NaN: 14,379/14,379; mit ind_6 = 0: 14,379/14,379
- Kleinster VALUE_EURO mit berechnetem ind_5: 100.00 (= min_value_eur aus `config/scoring_v1.2.yaml`)
- Nicht-Platzhalter mit Wert >= 100, aber ind_5 = NaN: 1,211 (Kohorten-/CPV-Bedingung, nicht Platzhalter)
- Referenz (a) vs. publizierter integrity_index: max. Abweichung 0.00e+00, 0 Records ueber Toleranz 1e-09, NaN-Mismatch 0

## Spezifikationen

Composite = Mittel (skipna) der berechenbaren Indikatoren (publizierte Regel).

- (a) 7 gleichgewichtet (Referenz)
- (b) 6 ohne ind_5
- (c) 5 wertfrei (ohne ind_5, ind_6)
- (d) zweistufig Prozess/Wert 50:50

(d) zweistufig Prozess/Wert 50:50: Prozess = Mittel(ind_1, ind_2, ind_3, ind_4, ind_8), Wert = Mittel(ind_5, ind_6), Composite = 0.5 Prozess + 0.5 Wert; fehlt die Wert-Dimension, zaehlt nur Prozess.

## Selektionsstatistik P1 (Complete-Case) vs. Gesamt

| Kennzahl | Gesamt | P1 Complete-Case |
|---|---:|---:|
| n | 98,563 | 63,268 (64.2%) |
| Platzhalter-Anteil | 14.6% | 0.0% |
| reliable-Anteil | 98.8% | 100.0% |

Platzhalter-Records haben in v1.2 ind_5 = NaN und fallen daher per Konstruktion aus P1 heraus; ebenso Records mit VALUE_EURO NULL. P1 ist somit die platzhalterfreie Teilpopulation mit vollstaendigen Inputs.

## P1 Complete-Case (alle 7 Indikatoren berechenbar) -- n = 63,268

### Metriken gegen (a)

| Variante | n | Spearman rho | Kendall tau | Top-50 Overlap | Top-1% Overlap | Top-5% Overlap | Dezil-Wechsler |
|---|---:|---:|---:|---:|---:|---:|---:|
| (b) 6 ohne ind_5 | 63,268 | 0.9013 | 0.7489 | 0.6600 | 0.6313 | 0.6620 | 0.6240 |
| (c) 5 wertfrei (ohne ind_5, ind_6) | 63,268 | 0.8832 | 0.7199 | 0.6400 | 0.5728 | 0.6067 | 0.6526 |
| (d) zweistufig Prozess/Wert 50:50 | 63,268 | 0.9216 | 0.7619 | 0.3400 | 0.5063 | 0.5985 | 0.6045 |

Top-1 % = 632 Records, Top-5 % = 3,163 Records.

### Effektive Gewichte (Anteil Records je Anzahl berechenbarer Indikatoren)

| Variante | Anzahl berechenbarer Indikatoren k : Anteil |
|---|---|
| (a) 7 gleichgewichtet (Referenz) | k=7: 1.000 |
| (b) 6 ohne ind_5 | k=6: 1.000 |
| (c) 5 wertfrei (ohne ind_5, ind_6) | k=5: 1.000 |
| (d) zweistufig Prozess/Wert 50:50 | process_k=5: 1.000, value_k=2: 1.000 |

### Dominanz-Mass ind_5 in den Top-1 % von (a)

- Top-1 %: n = 632; ind_5 strikt hoechster Einzelindikator bei 41 Records (6.5%); Ties mit dem Maximum der uebrigen: 40 (inkl. Ties 12.8%)
- Gesamtpopulation dieser Population: ind_5 strikt hoechster Einzelindikator bei 5.4% der Records

## P2 Vollpopulation reliable == True (skipna-Mittel) -- n = 97,406

### Metriken gegen (a)

| Variante | n | Spearman rho | Kendall tau | Top-50 Overlap | Top-1% Overlap | Top-5% Overlap | Dezil-Wechsler |
|---|---:|---:|---:|---:|---:|---:|---:|
| (b) 6 ohne ind_5 | 97,406 | 0.9375 | 0.8090 | 0.5800 | 0.6910 | 0.7374 | 0.4861 |
| (c) 5 wertfrei (ohne ind_5, ind_6) | 97,406 | 0.9241 | 0.7861 | 0.5000 | 0.6858 | 0.7294 | 0.4969 |
| (d) zweistufig Prozess/Wert 50:50 | 97,406 | 0.8962 | 0.7295 | 0.5800 | 0.4138 | 0.5643 | 0.5951 |

Top-1 % = 974 Records, Top-5 % = 4,870 Records.

### Effektive Gewichte (Anteil Records je Anzahl berechenbarer Indikatoren)

| Variante | Anzahl berechenbarer Indikatoren k : Anteil |
|---|---|
| (a) 7 gleichgewichtet (Referenz) | k=4: 0.096, k=5: 0.028, k=6: 0.227, k=7: 0.650 |
| (b) 6 ohne ind_5 | k=4: 0.097, k=5: 0.119, k=6: 0.784 |
| (c) 5 wertfrei (ohne ind_5, ind_6) | k=3: 0.097, k=4: 0.119, k=5: 0.784 |
| (d) zweistufig Prozess/Wert 50:50 | process_k=3: 0.097, process_k=4: 0.119, process_k=5: 0.784, value_k=1: 0.256, value_k=2: 0.744 |

### Dominanz-Mass ind_5 in den Top-1 % von (a)

- Top-1 %: n = 974; ind_5 strikt hoechster Einzelindikator bei 28 Records (2.9%); Ties mit dem Maximum der uebrigen: 39 (inkl. Ties 6.9%)
- Gesamtpopulation dieser Population: ind_5 strikt hoechster Einzelindikator bei 4.2% der Records

## ind_5 vs. Prozess-Composite (c) -- P1, Nicht-Platzhalter

Spearman rho = 0.0283 (n = 63,268, p = 1.12e-12)

## Einordnung

Auf der Complete-Case-Population (n = 63,268, 64.2% aller Notices, per Konstruktion 0 % Platzhalter) liegt Spearman rho gegen (a) bei 0.901 ohne ind_5, 0.883 wertfrei und 0.922 zweistufig; die Top-1%-Ueberlappung betraegt 63.1%, 57.3% bzw. 50.6%.
In den Top-1 % von (a) ist ind_5 bei 6.5% der Records der strikt hoechste Einzelindikator (Gesamtpopulation P1: 5.4%); ind_5 korreliert mit dem Prozess-Composite (c) unter Nicht-Platzhalter-Records mit rho = 0.028 (n = 63,268).
Auf der Vollpopulation P2 (n = 97,406, skipna-Mittel) ergeben sich rho = 0.938 (b), 0.924 (c), 0.896 (d); dort variieren die effektiven Gewichte, weil ind_5 bei 24,912 Records (Platzhalter und NULL-Werte) nicht berechenbar ist.
Ob diese Groessenordnungen als Dominanz von ind_5 zu lesen sind, ist eine Interpretationsfrage fuer den Manuskripttext; die Kennzahlen selbst enthalten kein Urteil ueber die Angemessenheit der Gleichgewichtung.
