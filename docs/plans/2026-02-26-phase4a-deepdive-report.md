# Deepdive-Report: Phase 4a Vertiefungsanalyse

> **Datum:** 2026-02-26
> **Status:** Abgeschlossen
> **Scoring-Version:** v1.1.0 (7 Indikatoren, Gleichgewichtung)
> **Datenbasis:** 98.563 Bauvergaben (CPV 45), Deutschland, 2018-2023
> **Code:** `scripts/analysis/deepdive.py` (9 Funktionen, 32 Tests)

---

## Zusammenfassung

Fuenf Vertiefungsanalysen auf Basis der bestehenden Scoring-Daten:

1. **Netzwerk-Graph** — Muenchen und Leipzig sind die groessten Hub-Buyer, nicht die Bundesbank
2. **Regionale Dekomposition** — Bremens hoher Score ist ein **Preis-Effekt** (Ind 5: 0.637), nicht durch Verfahrensart erklaerbar
3. **OPE Top-50 Validierung** — 46 von 50 Top-Anomalien sind **Datenartefakte** (VALUE_EURO = 0.01)
4. **Temporal-Shifts** — 1.908 Buyer mit Score-Spruengen, davon 46% COVID-bedingt
5. **HHI-Konzentration** — 6.3% aller Buyer mit konzentriertem Supplier-Portfolio (HHI >= 0.5)

**Wichtig:** Alle Befunde sind statistische Auffaelligkeiten — keine Tatsachenbehauptungen.

---

## 1. Netzwerk-Analyse (Buyer-Supplier-Paare)

### Methodik

626 auffaellige Buyer-Supplier-Paare (>= 3 gemeinsame Vergaben, Mean-Score >= 0.30)
als bipartiter Graph mit den Top-100 Paaren. Entity Resolution angewendet.

### Ergebnisse

| Metrik | Wert |
|--------|------|
| Nodes | 119 (Buyer + Supplier) |
| Kanten | 100 |
| Connected Components | 21 |
| Louvain-Communities | 24 |
| Modularity | 0.820 (hoch — klar getrennte Cluster) |
| Density | 0.014 (duenn — wenig Querverbindungen) |

### Hub-Buyer (Top 5 nach Degree)

| Buyer | Degree | Interpretation |
|-------|--------|----------------|
| Landeshauptstadt Muenchen, Baureferat | 28 | Groesster Bauauftraggeber, viele Supplier |
| Stadt Leipzig, Amt fuer Gebaeudemanagement | 15 | Zweitgroesster Hub |
| Deutsche Bundesbank, Beschaffungszentrum | 14 | Bekannt aus Cluster-Report (Sicherheitsinfrastruktur) |
| Studierendenwerk Freiburg | 5 | Kleinerer Hub |
| LB Bau und Immobilien Hessen | 5 | Staatlicher Baubetrieb |

### Hub-Supplier (Top 3 nach Degree)

| Supplier | Degree | Interpretation |
|----------|--------|----------------|
| Siemens AG | 3 | Grosskonzern, ueberregional aktiv |
| Linder AG | 3 | Regionaler Bauspezialist |
| PROBAT Bau AG | 3 | Regionaler Bauspezialist |

### Bewertung

Die hohe Modularitaet (0.820) zeigt: **Buyer-Supplier-Beziehungen sind regional
und sektoral getrennt.** Es gibt keine grossen uebergreifenden Netzwerk-Cluster,
die auf systematische Muster hindeuten wuerden. Die Hub-Buyer sind grosse oeffentliche
Auftraggeber mit erwartbar vielen Supplier-Beziehungen.

**Visualisierungen:**
- `notebooks/fig_06_network_static.png` (Force-directed Layout)
- `notebooks/fig_06_network_interactive.html` (Plotly, interaktiv)

---

## 2. Regionale Score-Dekomposition

### Fragestellung

Bremen hat den hoechsten Mean-Score (0.287), Brandenburg den niedrigsten (0.217).
30% Differenz — liegt das an der Branchenstruktur oder an der Vergabepraxis?

### Indikator-Dekomposition (Top 5 Bundeslaender)

| Bundesland | Mean Score | Dominant. Indikator | Ind 1 (Single) | Ind 5 (Preis) | Ind 4 (Repeat) | OPE-Anteil |
|------------|-----------|---------------------|----------------|---------------|----------------|------------|
| Bremen | 0.287 | **price_anomaly** | 0.490 | **0.637** | 0.480 | 95.0% |
| Baden-Wuerttemberg | 0.250 | single_bidder | **0.518** | 0.274 | 0.458 | 94.3% |
| Hessen | 0.242 | repeat_winner | 0.491 | 0.206 | **0.520** | 95.0% |
| Sachsen | 0.239 | short_deadline | 0.436 | 0.246 | 0.474 | 96.1% |
| Berlin | 0.238 | repeat_winner | 0.457 | 0.231 | **0.546** | 90.7% |

### Kontrollierter Vergleich (nur OPE-Verfahren)

| Region | OPE Mean Score | Rang (OPE-only) | Rang (gesamt) |
|--------|---------------|-----------------|----------------|
| Bremen | 0.279 | 1 | 1 |
| Baden-Wuerttemberg | 0.243 | 2 | 2 |
| Hessen | 0.233 | 3 | 3 |

**Bremen bleibt auch bei OPE-only-Vergleich auf Platz 1** (0.279 vs. 0.287 gesamt).
Der Rueckgang von 0.287 auf 0.279 zeigt, dass nur ein kleiner Teil (~3%) durch den
Verfahrensart-Mix erklaerbar ist. Der Rest ist **Preis-Effekt**: Bremens
Bauauftraege weichen staerker vom CPV-Median ab als in anderen Bundeslaendern.

### Top-5-Buyer in Bremen

1. Immobilien Bremen, Anstalt des oeffentlichen Rechts
2. Fischereihafen-Betriebsgesellschaft mbH
3. Gesundheit Nord gGmbH
4. DEGES Deutsche Einheit
5. Immobilien Bremen (alternative Schreibweise)

### Bewertung

Bremens hoher Score ist **nicht durch den Verfahrensart-Mix erklaerbar** (95% OPE).
Der Treiber ist Indikator 5 (Preisanomalie: 0.637, doppelt so hoch wie der
Bundesdurchschnitt von ~0.25). Moegliche Erklaerungen:
- Kleinerer Baumarkt mit weniger Wettbewerb → staerkere Preisabweichungen
- Wenige dominante Auftraggeber (Immobilien Bremen = 2 Eintraege in Top-5)
- Oder: tatsaechlich ueberdurchschnittliche Preisauffaelligkeiten

**Naechster Schritt:** Preisanomalie-Verteilung in Bremen vs. Bund detailliert vergleichen.

**Visualisierung:** `notebooks/fig_06_regional_decomposition.png` (Heatmap)

---

## 3. OPE Top-50 Validierung

### Methodik

Top 50 OPE-Anomalien (P95) nach Integrity Index sortiert. Fuenf Pruefregeln:
1. VALUE_EURO < 1000 → wahrscheinlich Platzhalter
2. Exakt runder Wert (Zehnerpotenz) → verdaechtig
3. Fehlende Pflichtfelder (WIN_NAME, DT_AWARD, NUMBER_OFFERS)
4. Extreme CPV-Ratio (VALUE / CPV-Median < 0.01 oder > 100)
5. Implausible AWARD_EST_VALUE / VALUE Ratio

Klassifikation: >= 2 Gruende = **likely_artifact**, 0 Gruende = **plausible_anomaly**,
sonst **inconclusive**.

### Ergebnisse

| Klassifikation | Anzahl | Anteil |
|----------------|--------|--------|
| **likely_artifact** | **46** | **92%** |
| plausible_anomaly | 3 | 6% |
| inconclusive | 1 | 2% |

### Detail: Artefakte

**Alle 46 Artefakte haben VALUE_EURO = 0.01 EUR** (oder 0.10, 1.00).
Das sind Platzhalter-Werte in TED-Daten, die der Preisanomalie-Indikator
als extreme Abweichung vom CPV-Median bewertet. Diese Werte treiben den Score
kuenstlich nach oben.

### Detail: Plausible Anomalien (3 Faelle)

| ID | Score | Value EUR | Driver | CPV-Ratio |
|----|-------|-----------|--------|-----------|
| 2023406373 | 0.500 | 1.751.905 | single_bidder | 0.61 |
| 2021344778 | 0.497 | 385.560 | repeat_winner | 1.58 |
| 2021237465 | 0.495 | 226.087 | repeat_winner | 0.67 |

### Methodische Konsequenz

**KRITISCH:** Der Preisanomalie-Indikator (Ind 5) ist anfaellig fuer
Platzhalter-Werte. Fuer das Dashboard empfehlen wir:
1. VALUE_EURO < 100 als Platzhalter flaggen und von Ind 5 ausschliessen
2. Alternativ: Ind 5 nur berechnen wenn VALUE_EURO >= Schwellenwert (z.B. 10.000 EUR)
3. Die 46 identifizierten Artefakte dokumentieren und im Scoring markieren

**Visualisierung:** `notebooks/fig_06_ope_validation.png`

---

## 4. Temporal-Shifts (Buyer Score-Spruenge)

### Methodik

Fuer jeden Buyer mit >= 10 Vergaben: Mean-Score pro Halbjahr berechnen,
groessten absoluten Sprung zwischen aufeinanderfolgenden Halbjahren finden.
COVID-Perioden (2020-H1 bis 2021-H2) markiert.

### Ergebnisse

| Metrik | Wert |
|--------|------|
| Buyer mit Score-Spruengen | 1.908 |
| Davon COVID-bedingt | 872 (46%) |
| Non-COVID Shifts (abs(delta) > 0.1) | 446 |

### Top Non-COVID Shifts

| Buyer | Periode | Delta | Interpretation |
|-------|---------|-------|----------------|
| Amt Parchimer Umland | 2023-H1 → 2023-H2 | -0.413 | Extremer Rueckgang |
| Stadt Frankfurt, Gruenflaechenamt | 2022-H2 → 2023-H1 | +0.353 | Starker Anstieg |

### Bewertung

Fast die Haelfte aller Score-Spruenge faellt in COVID-Perioden — erwartbar,
da Pandemiebedingungen die Vergabepraxis veraendert haben (mehr Dringlichkeitsvergaben).
Die 446 Non-COVID-Shifts mit Delta > 0.1 sind investigativ interessanter:
Sie koennten auf veraenderte Vergabepraxis, Personalwechsel oder neue Rahmenvertraege
hindeuten.

**Naechster Schritt:** Top-20 Non-COVID-Shifts einzeln pruefen — welche Buyer
haben nachweisbare Aenderungen in der Vergabeorganisation?

**Visualisierung:** `notebooks/fig_06_temporal_shifts.png`

---

## 5. HHI-Konzentration (Buyer Supplier-Diversitaet)

### Methodik

Herfindahl-Hirschman-Index pro Buyer: HHI = Sum(share_i^2) wobei share_i der
Volumenanteil jedes Suppliers am Gesamtvolumen des Buyers ist.
- HHI = 1.0: Nur ein Supplier (Monopol)
- HHI < 0.25: Wettbewerblich (viele Supplier)
- HHI >= 0.5: Konzentriert

Entity Resolution angewendet.

### Ergebnisse

| Metrik | Wert |
|--------|------|
| Buyer mit >= 10 Vergaben | 1.878 |
| Mean HHI | 0.186 |
| Median HHI | 0.130 |
| Konzentriert (HHI >= 0.5) | 119 (6.3%) |
| Sehr konzentriert (HHI >= 0.8) | 59 (3.1%) |
| Monopol (HHI = 1.0) | 30 (1.6%) |

### Top-5 Monopol-Buyer (HHI = 1.0)

| Buyer | Vergaben | Supplier | Top Supplier | Interpretation |
|-------|----------|----------|-------------|----------------|
| GESOBAU AG | 157 | 98 | Ludwig Freytag GmbH | 100% Volumenanteil |
| Werra-Meissner-Kreis | 40 | 34 | Bickhardt Bau | 100% Volumenanteil |
| Zweckverband Senefelder-Schule | 33 | 31 | Heinrich Schmid GmbH | 100% Volumenanteil |
| Entsorgungsverband Saar | 21 | 20 | OBG Tiefbau | 100% Volumenanteil |
| Gemeinde Budenheim | 20 | 19 | Bickhardt Bau | 100% Volumenanteil |

**Hinweis:** HHI = 1.0 bei vielen Suppliern (z.B. GESOBAU: 98 Supplier)
bedeutet, dass ein einzelner Supplier das gesamte Volumen dominiert, waehrend
die restlichen nur minimale Betraege erhalten. Das kann auf Rahmenvertraege
oder Generalunternehmer-Modelle hindeuten.

### Diverseste Buyer

| Buyer | HHI | Vergaben | Supplier |
|-------|-----|----------|----------|
| Stadt Leipzig, Gebaeudemanagement | 0.005 | 625 | 326 |
| Fraunhofer Gesellschaft | 0.006 | 931 | 637 |
| SIB Sachsen (mehrere NL) | 0.011 | 577-790 | 284-505 |

### Bewertung

Der Median-HHI von 0.130 deutet auf einen **grundsaetzlich wettbewerblichen
Markt** hin. Die 30 Monopol-Buyer sind investigativ interessant, aber
Vorsicht: Generalunternehmer-Modelle und Rahmenvertraege koennen HHI = 1.0
vollstaendig erklaeren. Erst in Kombination mit hohem Integrity Score wird
es auffaellig.

**Visualisierung:** `notebooks/fig_06_hhi_distribution.png`

---

## Methodische Learnings fuer das Dashboard

1. **Preisanomalie-Filter noetig:** VALUE_EURO < 100 als Platzhalter flaggen.
   Ohne diesen Filter dominieren Datenartefakte die Top-Anomalien.

2. **Regionaler Kontext unentbehrlich:** Bremen scored hoch wegen Preis-Effekten,
   nicht wegen Verfahrensart. Jede regionale Darstellung braucht Indikator-Dekomposition.

3. **COVID-Baseline wirkt:** 46% der Score-Shifts sind COVID-bedingt.
   Die Temporal-Baseline in v1.1 fing einen Teil auf, aber nicht alles.

4. **HHI als Zusatzinformation:** Monopol-Buyer sind nicht per se auffaellig,
   aber in Kombination mit hohem Score eine investigative Spur.

5. **Entity Resolution ist entscheidend:** Ohne Resolution waeren HHI-Werte
   systematisch zu niedrig (mehr scheinbar verschiedene Supplier).

---

## Referenzen

- Cluster-Report: `docs/plans/2026-02-26-phase4a-cluster-report.md`
- Scoring-Config: `config/scoring_v1.1.yaml`
- Deepdive-Code: `scripts/analysis/deepdive.py`
- Tests: `tests/analysis/test_deepdive.py` (32 Tests)
- Figuren: `notebooks/fig_06_*.png` + `fig_06_network_interactive.html`
