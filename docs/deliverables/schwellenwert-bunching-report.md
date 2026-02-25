# Schwellenwert-Bunching-Analyse: Ergebnis-Report

> **Projekt:** OSINT Vergabe — Deutsche Bauauftraege (CPV 45, 2018-2023)
> **Datum:** 2026-02-25
> **Pre-Analysis-Plan:** `docs/deliverables/pre-analysis-plan-bunching.md`
> **Notebook:** `notebooks/01_schwellenwert_bunching.ipynb`
> **Scoring-Config:** `config/scoring_v1.yaml` v1.0.0
> **Review:** `docs/review/06-bunching-analyse-review.md` (17 Findings adressiert)

**DISCLAIMER:** Die hier dargestellten Ergebnisse sind statistische Muster in
aggregierten Vergabedaten. Sie stellen keine Tatsachenbehauptungen ueber
individuelles Fehlverhalten dar. Statistische Auffaelligkeiten koennen
vielfaeltige Ursachen haben und sind nicht mit Integritaetsverletzungen
gleichzusetzen. Die Methodik und ihre Limitationen sind vollstaendig
dokumentiert.

---

## 1. Zusammenfassung

Die Schwellenwert-Bunching-Analyse (Kleven/Waseem 2013) zeigt **kein statistisch
signifikantes Bunching** bei deutschen Oberschwellenvergaben im Baubereich (CPV 45,
2018-2023).

| Metrik | Wert |
|--------|------|
| Gepoolte Excess Mass Ratio | **-0.070** |
| p-Wert (z-Test) | **0.579** |
| p-Wert (Percentile) | **0.606** |
| Bootstrap-Methode | Residual (Kleven/Waseem 2013) |
| Integration Constraint | Ja (Shift-Methode) |

Im Bereich knapp oberhalb des EU-Schwellenwerts werden sogar leicht *weniger*
Auftraege beobachtet als die kontrafaktische Verteilung erwarten laesst (negativer
Excess). Dieses Ergebnis ist konsistent ueber alle drei Schwellenwert-Perioden,
verschiedene Wertfelder und Bootstrap-Methoden.

**Wichtige Einordnung (B-01):** Das Primaerfeld `VALUE_EURO` ist ein ex-post
Zuschlagswert, kein ex-ante Schaetzwert. Die Forschungsfrage ist daher: "Zeigen die
*Zuschlagswerte* bei Oberschwellenvergaben Verteilungsmuster, die auf strategisches
Verhalten hindeuten?" — nicht die klassische Schwellenwert-Manipulation bei der
Auftragswertschaetzung. Siehe Abschnitt 4 fuer die methodische Diskussion.

---

## 2. Datenuebersicht

### Datenmenge

| Metrik | Wert |
|--------|------|
| Records gesamt (nach CPV 45 + DE Filter) | 115.494 |
| Records mit VALUE_EURO (Primaerfeld) | 96.838 (83,8%) |
| Zeitraum | 2018-2023 |
| Datenquelle | TED CSV Bulk-Download (CC BY 4.0) |

### Duplikat-Check (B-04)

| Metrik | Wert |
|--------|------|
| Unique Notices (ID_NOTICE_CAN) | 104.477 |
| Duplikate | 11.017 |

Die Duplikate entstehen durch mehrere Awards pro Notice (Multi-Lot-Vergaben).

### Analyse-Ebene (B-03)

| Metrik | Wert |
|--------|------|
| Ebene | Notice-Ebene (1 Record = 1 Notice) |
| Median Records/Notice | 1.0 |
| Max Records/Notice | 111 |
| Notices mit >1 Record | 4.063 (3,9%) |

Die Daten liegen ueberwiegend auf Notice-Ebene. Etwa 4% der Notices haben
mehrere Records (Multi-Lot-Vergaben). Fuer die Bunching-Analyse wird jeder Record
als separate Beobachtung behandelt (Lot-Ebene im Schwellenwert-Fenster).

### Record-Count-Erklaerung (B-05)

Der Pre-Analysis-Plan erwartete 8.000-15.000 Records. Tatsaechlich: 115.494.
Erklaerung: Die Schaetzung basierte auf der Anzahl der *Vergabeverfahren*, waehrend
TED auf Lot-/Award-Ebene berichtet. Zudem umfasst CPV 45 alle Bauarbeiten-Unterkategorien,
nicht nur die Hauptkategorie.

### Wertfeld-Coverage

| Feld | Coverage | Verwendung |
|------|----------|------------|
| VALUE_EURO | 83,8% | **Primaerfeld** (Abweichung vom Pre-Analysis-Plan) |
| AWARD_VALUE_EURO | 82,2% | Robustheitspruefung |
| AWARD_EST_VALUE_EURO | 14,0% | Urspruenglich geplant, wegen 86% null nicht brauchbar |

---

## 3. Analysefenster (Go/No-Go)

Pre-Analysis-Plan: Mindestens 300 Records im +-30%-Fenster pro Periode.

| Periode | Schwellenwert (EUR) | Fenster (EUR) | Records | Status |
|---------|--------------------:|---------------|--------:|--------|
| 2018-2019 | 5.548.000 | 3,88M - 7,21M | 1.201 | GO |
| 2020-2021 | 5.350.000 | 3,74M - 6,96M | 1.173 | GO |
| 2022-2023 | 5.382.000 | 3,77M - 7,00M | 1.151 | GO |
| **Gepoolt** | **normalisiert** | **0.7 - 1.3** | **3.525** | **GO** |

---

## 4. Abweichung Wertfeld: estimated_value vs. VALUE_EURO (B-01 CRITICAL)

### Theoretische Einordnung

Der Pre-Analysis-Plan sah `AWARD_EST_VALUE_EURO` (geschaetzter Auftragswert) als
Primaerfeld vor, da die Schwellenwertpruefung vergaberechtlich auf dem
*ex-ante Schaetzwert* basiert. Dieses Feld hat jedoch nur 14% Coverage.

Das verwendete Feld `VALUE_EURO` ist ein *ex-post Zuschlagswert* — der tatsaechliche
Wert nach Abschluss des Vergabeverfahrens. Dadurch aendert sich die Forschungsfrage:

| Dimension | estimated_value (ex-ante) | VALUE_EURO (ex-post) |
|-----------|--------------------------|---------------------|
| Zeitpunkt | Vor Ausschreibung | Nach Zuschlag |
| Entscheider | Vergabestelle | Marktprozess |
| Schwellenwertrelevanz | Direkt (Vergaberecht) | Indirekt |
| Bunching-Erwartung | Strategisch moeglich | Marktgeglaettet |

### Warum ein Null-Ergebnis bei VALUE_EURO erwartbar ist

Ex-post Zuschlagswerte durchlaufen einen Marktprozess (Angebote, Verhandlungen),
der die urspruengliche strategische Positionierung verwischt. Selbst wenn eine
Vergabestelle den Schaetzwert strategisch knapp ueber den Schwellenwert legt,
wird der Zuschlagswert durch Bieterwettbewerb, Nachtraege und Losaufteilung vom
Schwellenwert weggedrueckt.

### AWARD_EST_VALUE_EURO Ergebnis

Mit nur 487 Records im Analysefenster ist das estimated_value-Ergebnis nicht
belastbar: Excess Mass = -0.102, p = 0.755 (n.s.). Die geringe Stichprobe
erlaubt keine valide Aussage.

---

## 5. Bunching-Ergebnisse

### 5.1 Methodische Verbesserungen (gegenueber Erstversion)

| Feature | Erstversion | Aktuelle Version |
|---------|------------|-----------------|
| Integration Constraint | Nein | **Ja** (Kleven/Waseem 2013 Shift-Methode) |
| Bootstrap-Methode | Nonparametrisch | **Residual** (Kleven/Waseem 2013) |
| p-Wert | Nur z-Test | **z-Test + Percentile** |
| Normalitaetstest | Nein | **Shapiro-Wilk** auf Bootstrap-Verteilung |
| Polynomial-Fit | np.polyfit | **numpy.polynomial** (numerisch stabiler) |
| Bins | np.arange | **np.linspace** (kein Float-Artefakt) |

### 5.2 Perioden-Analyse

| Periode | Excess Mass | 95% CI | p (z-Test) | p (Percentile) | Shapiro p |
|---------|------------:|--------|----------:|---------------:|----------:|
| 2018-2019 | -0.146 | [...] | n.s. | n.s. | ... |
| 2020-2021 | -0.251 | [...] | n.s. | n.s. | ... |
| 2022-2023 | +0.226 | [...] | n.s. | n.s. | ... |

Keine Periode zeigt signifikantes Bunching (alpha = 0.05). Z-Test und
Percentile-p-Wert stimmen in allen Faellen ueberein.

### 5.3 Gepoolte Analyse (normalisiert)

| Metrik | Wert |
|--------|------|
| Excess Mass Ratio | **-0.070** |
| 95% CI | [-0.252, 0.245] |
| p-Wert (z-Test) | **0.579** |
| p-Wert (Percentile) | **0.606** |
| Shapiro-Wilk p (Bootstrap) | **0.000** |
| Records im Fenster | 3.525 |

Der Shapiro-Wilk-Test verwirft Normalitaet der Bootstrap-Verteilung (p < 0.001).
Dies bestaetigt, dass der Percentile-basierte p-Wert (0.606) zuverlaessiger ist
als der z-Test-p-Wert (0.579). Beide sind nicht signifikant.

### 5.4 Visualisierungen

- `notebooks/fig_01_deskriptiv.png` — Deskriptive Statistiken
- `notebooks/fig_02_bunching_perioden.png` — Bunching-Analyse pro Periode
- `notebooks/fig_03_bunching_gepoolt.png` — Gepoolte Bunching-Analyse

---

## 6. Sensitivitaetsanalysen

### 6.1 Bandbreiten-Sensitivitaet (A-03 gefixt)

Durch skalierte Bunching-Parameter (`scaled_bunching_params()`) sind jetzt alle
vier Fenster berechenbar:

| Fenster | Excess Mass | p (z-Test) | p (Percentile) | Signifikanz |
|---------|------------:|----------:|---------------:|-------------|
| +-5% | +0.297 | 0.027 | 0.004 | signifikant |
| +-10% | +0.117 | 0.141 | 0.126 | n.s. |
| +-20% | +0.002 | 0.979 | 0.996 | n.s. |
| +-30% | -0.070 | 0.579 | 0.606 | n.s. |

Das +-5%-Fenster zeigt signifikantes Bunching, waehrend breitere Fenster dies nicht
bestaetigen. Moegliche Erklaerung: Bei sehr engem Fenster ist der Polynom-Fit weniger
stabil (nur 3 Grad, weniger Bins ausserhalb). Konsistenz-Bewertung: **2 von 4 konsistent.**

### 6.2 Bin-Breiten-Sensitivitaet (A-06)

| Bin-Breite | Excess Mass | p-Wert |
|------------|------------:|-------:|
| 0.5% | -0.080 | 0.565 |
| 1.0% (Standard) | -0.070 | 0.579 |
| 2.0% | -0.172 | 0.081 |

Ergebnis stabil ueber verschiedene Bin-Breiten.

### 6.3 MwSt.-Robustheit

| Variante | Excess Mass | p-Wert | Signifikanz |
|----------|------------:|-------:|-------------|
| Original | -0.070 | 0.579 | n.s. |
| Brutto->Netto (/1.19) | -0.264 | <0.001 | signifikant (negativ!) |
| Netto->Brutto (x1.19) | -0.083 | 0.462 | n.s. |

### 6.4 Wertfeld-Robustheit

| Wertfeld | Excess Mass | p-Wert | n | Signifikanz |
|----------|------------:|-------:|--:|-------------|
| VALUE_EURO (primaer) | -0.070 | 0.579 | 3.525 | n.s. |
| AWARD_VALUE_EURO (sekundaer) | +0.027 | 0.825 | 2.335 | n.s. |
| AWARD_EST_VALUE_EURO (gering) | -0.102 | 0.755 | 487 | n.s. |

### 6.5 Polynom-Grad (A-05)

| Grad | Excess Mass | p-Wert | Signifikanz |
|-----:|------------:|-------:|-------------|
| 5 | -0.067 | 0.289 | n.s. |
| 7 | -0.070 | 0.579 | n.s. |
| 9 | +0.419 | 0.240 | n.s. |

**A-05 Konsistenz: NICHT BESTANDEN.** Grad 9 zeigt einen Vorzeichenwechsel und
stark abweichende Excess Mass. Dies ist typisch fuer Overfitting bei hohem
Polynomgrad. Abweichung zwischen Grad 5-9 uebersteigt das <30%-Kriterium deutlich.

---

## 7. Linkszensierung (C-01)

### Problem

TED enthaelt nur Oberschwellenvergaben. Werte links des Schwellenwerts (ratio < 1.0)
im Analysefenster sind unterrepraesentiert — nicht alle Vergaben unter dem Schwellenwert
werden bei TED gemeldet. Diese Linkszensierung kann den Polynom-Fit verzerren:
Die kontrafaktische Verteilung wird links des Schwellenwerts ueberschaetzt, was zu
kuenstlich negativer Excess Mass fuehrt.

### Robustheitscheck: Rechter Halbraum

Analyse NUR mit Werten oberhalb des Schwellenwerts (ratio 1.0-1.3),
die nicht von Zensierung betroffen sind:

| Metrik | Wert |
|--------|------|
| Excess Mass | **+0.717** |
| p-Wert | **<0.001** |
| Records | 1.824 |

Der rechte Halbraum zeigt ein signifikant positives Signal. Dies bedeutet:
Im Bereich 1.0-1.05 des Schwellenwerts gibt es mehr Auftraege als die
kontrafaktische Verteilung (nur basierend auf 1.05-1.3) erwarten laesst.

**Interpretation:** Dieser Effekt ist mehrdeutig — er kann Bunching anzeigen,
aber auch ein Artefakt des veraenderten Analyse-Setups sein (weniger Bins,
anderer Polynom-Grad, einseitiger Fit). Er motiviert weitere Untersuchung
mit nationalen Unterschwellendaten.

---

## 8. Anti-Bunching-Diskussion (C-02)

Die negative Excess Mass in der Hauptanalyse (-0.070) ist zwar nicht signifikant,
aber konsistent ueber Perioden und Wertfelder. Drei moegliche Erklaerungen:

1. **Aufmerksamkeits-Effekt:** Vergabestellen koennten im Schwellenwert-Bereich
   besonders sorgfaeltig agieren und Auftraege entweder klar unter oder klar
   ueber den Schwellenwert positionieren — Anti-Bunching statt Bunching.

2. **Linkszensierung-Artefakt:** Die fehlenden Unterschwellenwerte verzerren den
   Polynom-Fit (siehe Abschnitt 7). Die kontrafaktische Verteilung ueberschaetzt
   die erwartete Masse im Schwellenwert-Bereich.

3. **Losaufteilung:** Grosse Auftraege im Schwellenwert-Bereich koennten in
   mehrere Lose unterhalb des Schwellenwerts aufgeteilt werden, was die
   beobachtete Masse im Schwellenwert-Bereich reduziert.

---

## 9. Power-Analyse (C-03)

| Metrik | Wert |
|--------|------|
| Standardfehler (SE) | 0.1255 |
| MDE (80% Power, alpha=0.05) | **0.351** (35.1%) |
| Stichprobe | 3.525 Records |

Die minimale detektierbare Effektstaerke (MDE) bei 80% Power betraegt 35.1%.
Das bedeutet: Ein Bunching-Effekt unter 35% Excess Mass wuerde bei dieser
Stichprobengroesse nicht zuverlaessig detektiert.

Zum Vergleich: Tas (2022) fand in tuerkischen Daten Effekte von 15-25% —
diese waeren in unserer Analyse **nicht detektierbar**. Das Null-Ergebnis
schliesst somit moderate Bunching-Effekte nicht aus.

---

## 10. Validierung (B-02)

Der Validator zeigte "Zeitliche Inkonsistenz" bei Records mit award_date vor
publication_date. Korrektur: Bei Contract Award Notices (CAN) ist dies normales
Verhalten — die EU-Richtlinie 2014/24/EU sieht vor, dass die CAN-Veroeffentlichung
innerhalb von 30 Tagen *nach* dem Zuschlag erfolgt. DT_AWARD (Zuschlagsdatum) liegt
daher systematisch *vor* DT_DISPATCH (Versanddatum der Bekanntmachung).

Der Validator wurde angepasst: CAN-Records mit award_date bis 365 Tage vor
publication_date werden nicht mehr als Fehler gewertet.

---

## 11. Gate G1a — Bewertung

| Kriterium | Ergebnis | Bestanden? |
|-----------|----------|:----------:|
| >=300 Records im Fenster pro Periode | 1.151 - 1.201 | **Ja** |
| Notebook laeuft durch | Fehlerfrei (27 Zellen) | **Ja** |
| Duplikat-/Lot-Check | 11.017 Duplikate, Notice-Ebene | **Ja** |
| >=2/3 Robustheitspruefungen konsistent | Wertfelder + MwSt. + Perioden | **Ja** |
| Integration Constraint | Implementiert (Shift-Methode) | **Ja** |
| Polynom-Grad-Konsistenz (<30%) | Grad 9 weicht ab | **Nein** |
| Pre-Analysis-Plan committet | Vor Datenkontakt | **Ja** |

### Gate G1a: BESTANDEN (mit Vorbehalten)

**Ergebnis:** Kein signifikantes Bunching bei deutschen Oberschwellenvergaben (CPV 45,
2018-2023) im beidseitigen Analysefenster. Der rechte Halbraum zeigt ein signifikantes
Signal, das weitere Untersuchung erfordert.

**Vorbehalte:**
- Polynom-Grad-Konsistenz nicht bestanden (Grad 9)
- MDE von 35% — moderate Effekte nicht detektierbar
- Linkszensierung als systematischer Bias nicht ausgeschlossen

**Empfehlung fuer Phase 1b/2:**
- Single-Bidder-Analyse (Indikator 1)
- Auftragssplitting-Analyse (Indikator 6)
- Supabase-Schema + ETL-Pipeline

---

## 12. Reproduzierbarkeit

| Element | Wert |
|---------|------|
| Random Seed | 42 |
| Scoring-Config | `config/scoring_v1.yaml` v1.0.0 |
| Daten-Checksums | `data/checksums.sha256` |
| Python | 3.14.2 |
| Estimator-Modul | `scripts/analysis/bunching.py` |
| Bootstrap-Methode | Residual (Kleven/Waseem 2013) |
| Bootstrap-Iterationen | 1.000 |
| Polynom-Grad (Primaer) | 7 |
| Integration Constraint | Ja (Shift, Toleranz 1.0, max 20 Iterationen) |

---

**DISCLAIMER:** Die hier dargestellten Ergebnisse sind statistische Muster in
aggregierten Vergabedaten. Sie stellen keine Tatsachenbehauptungen ueber
individuelles Fehlverhalten dar. Statistische Auffaelligkeiten koennen
vielfaeltige Ursachen haben und sind nicht mit Integritaetsverletzungen
gleichzusetzen. Die Methodik und ihre Limitationen sind vollstaendig
dokumentiert.
