# Memo: Scoring v1.2 Re-Analyse — VALUE_EURO Platzhalter-Filter

**Datum:** 2026-02-26
**Scope:** Alle Analysen mit v1.2 (min_value_eur=100) vs v1.1 (ungefiltert)
**Datenbasis:** 98.563 Notices (115.494 Lot-Records), CPV 45, DE, 2018-2023

---

## 1. Executive Summary

Der VALUE_EURO-Filter (< 100 EUR = Platzhalter) veraendert **91.8% aller Records** im Score, aber der mittlere Impact ist gering (**-0.0045**). Die entscheidende Verbesserung liegt in der **Signalqualitaet**: OPE-Anomalien sind jetzt zu 68% plausibel statt zu 92% Artefakte. Bremen faellt vom 1. auf den 5. Platz im regionalen Ranking — der "Bremen-Effekt" war fast vollstaendig datengetrieben.

**Kern-Erkenntnis:** Der Filter loest kein Score-Problem, sondern ein **Signal-Rausch-Problem**. Die Scores verschieben sich minimal, aber die Interpretierbarkeit steigt drastisch.

---

## 2. Score-Impact

| Metrik | v1.1 | v1.2 | Delta |
|--------|------|------|-------|
| **Mean Integrity Index** | 0.2312 | 0.2267 | **-0.0045** |
| **Coverage** | 93.4% | 91.3% | -2.1% |
| **Reliable (>=50%)** | 98.8% | 98.8% | 0.0% |

### Pro Indikator

| Indikator | v1.1 Mean | v1.2 Mean | v1.1 Cov | v1.2 Cov | Delta |
|-----------|-----------|-----------|----------|----------|-------|
| **Ind 5 (Preisanomalie)** | 0.2436 | 0.2110 | **88.1%** | **73.5%** | **-0.0327** |
| **Ind 6 (Splitting)** | 0.0353 | 0.0314 | 100% | 100% | -0.0040 |
| Ind 1 (Single Bidder) | 0.4940 | 0.4940 | 89.4% | 89.4% | 0.0000 |
| Ind 2 (Fristen) | 0.4586 | 0.4586 | 86.6% | 86.6% | 0.0000 |
| Ind 3 (Verfahren) | 0.0343 | 0.0343 | 100% | 100% | 0.0000 |
| Ind 4 (Repeat Winner) | 0.4736 | 0.4736 | 89.5% | 89.5% | 0.0000 |
| Ind 8 (Nachtraege) | 0.0011 | 0.0011 | 100% | 100% | 0.0000 |

**Ergebnis:** Nur Ind 5 und 6 betroffen (wie erwartet). Coverage-Drop bei Ind 5 von 88% auf 73.5% = 14.500 Records verlieren ihren Ind-5-Score.

---

## 3. OPE-Anomalien — Der Durchbruch

### Top-50 Klassifikation

| Klasse | v1.1 | v1.2 |
|--------|------|------|
| **plausible_anomaly** | 3 (6%) | **34 (68%)** |
| inconclusive | 1 (2%) | 16 (32%) |
| **likely_artifact** | **46 (92%)** | **0 (0%)** |

**Interpretation:** v1.1 war unbrauchbar fuer OPE-Anomalie-Erkennung (92% Artefakte). v1.2 liefert **68% plausible Anomalien** — eine Verbesserung um Faktor 11. Kein einziger der Top-50 ist mehr ein Artefakt.

Gesamt-OPE-Anomalien: 2.760 -> 2.330 (-16%).

> **Figur:** `fig_06_ope_classification.png`

---

## 4. Regionale Analyse — Bremen-Effekt aufgeloest

### Groesste Score-Veraenderungen

| Region | n | v1.1 | v1.2 | Delta | Platzhalter |
|--------|---|------|------|-------|-------------|
| **Bremen** | 478 | **0.2868** | 0.2306 | **-0.0562** | **49.8%** |
| Saarland | 746 | 0.2352 | 0.2105 | -0.0247 | 26.6% |
| Hessen | 6.476 | 0.2424 | 0.2208 | -0.0215 | 23.6% |
| Bad.-Wuerttemberg | 12.293 | 0.2498 | 0.2329 | -0.0169 | 23.9% |
| Hamburg | 2.797 | 0.2248 | 0.2334 | **+0.0086** | 4.7% |
| Meckl.-Vorpommern | 2.556 | 0.2253 | 0.2319 | +0.0066 | 4.8% |

**Kern-Finding:** Bremen hatte in v1.1 den **hoechsten Score** (Rang 1). In v1.2: **Rang 5**. Der "Bremen-Effekt" war fast vollstaendig durch 49.8% Platzhalter-Anteil getrieben — der hoechste aller Bundeslaender.

### Korrelation: Platzhalter-Anteil vs Score-Delta

**r = -0.995** (nahezu perfekt negativ)

Regionen mit hohem Platzhalter-Anteil erleben grosse negative Score-Verschiebungen. Regionen mit niedrigem Platzhalter-Anteil (Hamburg, MV) steigen im Ranking, weil ihre Scores relativ stabiler sind.

### OPE-Only (kontrolliert fuer Verfahrensart)

Nach v1.2-Filter: Bremen faellt auf Rang 12 im OPE-only-Vergleich (Mean 0.2224). Mecklenburg-Vorpommern und Baden-Wuerttemberg fuehren. Der "Bremen-Effekt" war **nicht verhaltensbedingt**, sondern **datenartefaktbedingt**.

> **Figuren:** `fig_06_regional_delta.png`, `fig_06_placeholder_impact.png`

---

## 5. Netzwerk + Suspicious Pairs

| Metrik | v1.1 | v1.2 |
|--------|------|------|
| **Suspicious Pairs** | 196 | **115** (-41%) |
| Netzwerk-Nodes | — | 104 |
| Netzwerk-Kanten | — | 80 |
| Komponenten | — | 31 |
| Modularitaet | — | 0.767 |

**Top-Pairs v1.2:**
1. Deutsches Museum von Meisterwerke <-> Alpha Grundbesitz GmbH (n=45, Score=0.475)
2. Deutsche Bundesbank <-> KAEFER Construction GmbH (n=25, Score=0.481)
3. Deutsche Bundesbank <-> Augustin Bau GmbH (n=21, Score=0.479)

**Interpretation:** Bundesbank dominiert die Top-10 als Hub-Buyer (erwartbar: Sicherheitsanforderungen, beschraenkter Bieterkreis). Die Paar-Reduktion von 41% zeigt, dass viele alte "Suspicious Pairs" durch Platzhalter-verzerrte Volumina aufgeblaeht waren.

> **Figur:** `fig_06_network_v12.png`

---

## 6. HHI-Marktkonzentration

| Metrik | v1.1 | v1.2 |
|--------|------|------|
| Buyer analysiert | 3.052 | **2.611** (-14%) |
| **Median HHI** | 0.1759 | **0.1756** |
| HHI-Score-Korrelation | — | **r = 0.061** |

**Interpretation:** HHI aendert sich kaum (Median fast identisch). Die Korrelation HHI ↔ Integrity Score bleibt schwach (r=0.061) — Marktkonzentration und Integritaets-Indikatoren messen verschiedene Dimensionen. Das bestaetigt die Unabhaengigkeit der Konstrukte.

> **Figur:** `fig_06_hhi_comparison.png`

---

## 7. Temporal Shifts + Splitting

### Score-Shifts
- **2.208 Buyer** mit messbaren Score-Spruengen zwischen Halbjahren
- **47.3% COVID-bezogen** (2020-H1 bis 2021-H2)
- Groesster Sprung: Stadt Muellheim (+0.495 in 2022-H2 -> 2023-H1)

### Splitting-Cluster
- **344 Cluster** mit Splitting-Score >= 0.3
- **Engste Schwellenwert-Naehe:** ABD Suedbayern (0.0%), GSW Gemeinschaftsstadtwerke (0.0%)
- 5 Cluster innerhalb 0.3% des EU-Schwellenwerts

---

## 8. Methodische Erkenntnisse

### Z-Score-Redistribution
Entfernen der Platzhalter aendert Median + Standardabweichung der CPV-Gruppen. Die verbleibenden Records werden relativ zueinander neu bewertet. **Scores sinken nicht einfach — sie redistributieren sich.** Das erklaert, warum manche Regionen (Hamburg, MV) STEIGENDE Scores haben: Ihre echten Werte werden gegen eine engere Verteilung gemessen.

### Filter-Legitimation
Die r=-0.995 Korrelation zwischen Platzhalter-Anteil und Score-Delta validiert den Filter empirisch: Er korrigiert exakt die Verzerrung, die er korrigieren soll, ohne unbeabsichtigte Nebeneffekte.

### Coverage bleibt stabil
Reliable-Flag (>=50% Coverage) bleibt bei 98.8% — der Filter entzieht keinem Record seine Belastbarkeit.

---

## 9. Erzeugte Figuren

| Figur | Beschreibung |
|-------|--------------|
| `fig_06_v12_delta.png` | Score-Delta Verteilung (Histogram + Scatter + Coverage) |
| `fig_06_ope_classification.png` | OPE Top-50 Klassifikation v1.1 vs v1.2 |
| `fig_06_regional_delta.png` | Regionales Ranking Slope-Chart + Delta-Barplot |
| `fig_06_placeholder_impact.png` | Platzhalter-Anteil pro Bundesland + Korrelation mit Score-Delta |
| `fig_06_hhi_comparison.png` | HHI-Verteilung + HHI vs Score Scatter |
| `fig_06_network_v12.png` | Buyer-Supplier-Netzwerk (v1.2 gefiltert) |

---

## 10. Naechste Schritte

1. **OPE Top-50 Case Studies:** Die 34 plausiblen OPE-Anomalien einzeln pruefen
2. **Bremen-Deepdive:** Warum 49.8% Platzhalter? TED-Meldepraxis oder Beschaffungsstruktur?
3. **Splitting-Verification:** Top-5 Schwellenwert-nahe Cluster manuell validieren
4. **Bundesbank-Ausschluss evaluieren:** Soll Bundesbank als Sonderfall behandelt werden?
5. **Dashboard-Integration:** v1.2 Scores als Basis fuer Phase 4b
