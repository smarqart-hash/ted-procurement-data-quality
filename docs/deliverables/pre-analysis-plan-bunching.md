# Pre-Analysis-Plan: Schwellenwert-Bunching-Analyse

> **PFLICHT:** Dieses Dokument wurde VOR der Datenanalyse verfasst und committet.
> Aenderungen nach Datenkontakt erfordern einen separaten Nachtrag mit Begruendung.

**Datum:** 2026-02-25
**Autor:** Stefan Marquart
**Status:** REGISTRIERT (vor Datenanalyse)
**Scoring-Config:** config/scoring_v1.yaml v1.0.0

---

## 1. Forschungsfrage

**Zeigen deutsche Bauauftraege ueber EU-Schwellenwert ungewoehnliche Verteilungsmuster,
die auf strategisches Verhalten der Vergabestellen hindeuten?**

### Design-Beschraenkung

TED enthaelt NUR Oberschwellenvergaben. Bunching UNTER dem Schwellenwert (Vergaben,
die knapp darunter geschoben werden) ist in TED **nicht messbar**. Diese Analyse
untersucht daher die Verteilung OBERHALB des Schwellenwerts — insbesondere ob eine
ungewoehnliche Haeufung im Bereich knapp oberhalb auftritt, die auf verzoerrte
Meldepraktiken oder strategische Preisgestaltung hindeuten koennte.

**Referenz:** Tas (2022, Empirical Economics) fand fuer tuerkische Daten, dass
10-13% der Vergabestellen systematisches Bunching zeigen. Diese Studie nutzt
jedoch auch Unterschwellendaten — unsere Effekte werden daher vermutlich
schwaercher oder anders gelagert sein.

---

## 2. Hypothesen

### Primaerhypothese

- **H0 (Nullhypothese):** Die Verteilung der Auftragswerte um die
  EU-Schwellenwerte folgt einer glatten (kontrafaktischen) Verteilung.
  Es gibt keine ungewoehnliche Haeufung.

- **H1 (Alternativhypothese):** Es besteht eine signifikante Excess Mass
  (Bunching) in der Naehe der EU-Schwellenwerte, die nicht durch eine
  glatte kontrafaktische Verteilung erklaerbar ist.

### Hilfshypothesen (explorativ, sekundaer)

Diese werden nur untersucht, falls die Primaerhypothese signifikantes
Bunching zeigt. Sie sind explorativ und unterliegen Multiple-Testing-Korrektur.

- **H1a:** Vergabestellen mit Bunching-Mustern haben eine hoehere
  Single-Bidder-Rate als Vergabestellen ohne Bunching.

- **H1b:** Auftraege im Bunching-Bereich haben kuerzere Ausschreibungsfristen
  als Auftraege ausserhalb des Bunching-Bereichs.

- **H1c:** Der Bunching-Effekt aendert sich nach Schwellenwert-Anpassungen
  (z.B. 2020: 5.548.000 → 5.350.000 EUR).

**Multiple-Testing-Korrektur:** Bei gleichzeitigem Test von H1a, H1b, H1c
wird Bonferroni-Korrektur angewandt (adjustiertes alpha = 0.05 / 3 = 0.0167).

---

## 3. Daten

### Quelle

- **Primaer:** TED CSV-Bulk-Download von data.europa.eu (CC BY 4.0)
- **Sekundaer (nur Validierung):** OpenTender.eu (CC BY-NC-SA 4.0)

### Filterkriterien

| Kriterium | Wert |
|-----------|------|
| CPV-Praefix | 45 (Bauarbeiten) |
| Land | DE (Deutschland) |
| Zeitraum | 2018-01-01 bis 2023-12-31 |
| Notice Type | Contract Award Notice (CAN) |

### Primaeres Wertfeld

- **estimated_value** (geschaetzter Auftragswert) — vergaberechtlich relevant,
  da Schwellenwertpruefung VOR Zuschlag erfolgt
- **award_value** (Zuschlagswert) als Robustheitspruefung

### Erwartete Datenmenge

- Geschaetzt: 8.000-15.000 Records (CPV 45 DE, Oberschwelle, 6 Jahre)
- Mindestens 300 Records im Analysefenster (±30% um Schwellenwert) pro Periode
  als Go/No-Go-Kriterium

---

## 4. EU-Schwellenwerte (periodenspezifisch)

Die Schwellenwerte fuer Bauleistungen werden biennal angepasst:

| Periode | Schwellenwert (EUR) | Verordnung |
|---------|---------------------|------------|
| 2018-2019 | 5.548.000 | VO (EU) 2017/2364 |
| 2020-2021 | 5.350.000 | VO (EU) 2019/1828 |
| 2022-2023 | 5.382.000 | VO (EU) 2021/1952 |

**Normalisierung:** Fuer periodenuebergreifende Analyse wird der normalisierte
Wert `ratio = value / threshold_in_period` verwendet, sodass der Schwellenwert
immer bei ratio = 1.0 liegt.

---

## 5. Statistische Methoden

### 5.1 Primaertest: Kleven/Waseem (2013) Bunching-Estimator

**Verfahren:**
1. Definiere ein Analysefenster um den Schwellenwert
2. Schaetze eine kontrafaktische Verteilung (Polynom-Fit, Grad 7)
   unter Ausschluss des Bunching-Bereichs
3. Berechne die Excess Mass als Differenz zwischen beobachteter und
   kontrafaktischer Verteilung im Bunching-Bereich
4. Bootstrapping (N=1000) fuer Standardfehler und Konfidenzintervalle

**Signifikanzniveau:** alpha = 0.05 (zweiseitig)

**Referenz:** Kleven, H. J., & Waseem, M. (2013). "Using notches to uncover
optimization frictions and structural elasticities." *Quarterly Journal of
Economics*, 128(2), 669-723.

### 5.2 Analysefenster und Bandbreiten

| Parameter | Wert | Begruendung |
|-----------|------|-------------|
| Hauptfenster | ±30% um Schwellenwert | Standard in Bunching-Literatur |
| Bunching-Bereich | -10% bis +5% um Schwellenwert | Asymmetrisch, da Oberschwelle |
| Polynom-Grad | 7 | Kleven/Waseem Standard |
| Bin-Breite | 50.000 EUR | ~1% des Schwellenwerts |
| Bootstrap-Iterationen | 1000 | Fuer robuste Standardfehler |

### 5.3 Sensitivitaetsanalysen (vorab festgelegt)

| Analyse | Variation | Konsistenz-Kriterium |
|---------|-----------|---------------------|
| **Bandbreiten** | ±5%, ±10%, ±20% um Schwellenwert | Ergebnis konsistent in ≥2 von 3 |
| **MwSt.-Robustheit** | Analyse mit und ohne ±19% Korrektur | Richtung des Effekts gleichbleibend |
| **Wertfeld** | estimated_value (primaer) vs. award_value (sekundaer) | Richtung konsistent |
| **Perioden** | 3 Perioden separat + gepoolt (normalisiert) | Effekt in ≥2 von 3 Perioden |
| **Polynom-Grad** | Grad 5, 7, 9 | Excess Mass variiert <30% |
| **Bin-Breite** | 25k, 50k, 100k EUR | Visuelles Muster stabil |

### 5.4 Erwartete Effektstaerke

Basierend auf Tas (2022):
- **Excess Mass:** 15-25% (tuerkische Daten, inkl. Unterschwelle)
- **Unsere Erwartung:** Vermutlich schwaercher (0-15%), da nur Oberschwellendaten
- **Kein-Signal ist auch ein Ergebnis:** Falls b < 5% → "Kein Bunching nachweisbar
  bei Oberschwellenvergaben" ist publizierbar

---

## 6. Visualisierungen (vorab festgelegt)

1. **Histogramm** der Auftragswerte pro Periode (Bin-Breite 50k EUR)
2. **Density-Plot** mit kontrafaktischer Verteilung und Excess-Mass-Markierung
3. **Normalisierter Plot** (ratio = value / threshold) alle Perioden ueberlagert
4. **Sensitivitaets-Matrix:** Excess Mass ueber verschiedene Bandbreiten
5. **MwSt.-Vergleich:** Verteilung mit/ohne MwSt.-Korrektur

Alle Plots: Keine Vergabestellen- oder Firmennamen. Nur aggregierte Daten.

---

## 7. Go/No-Go-Kriterien (Gate G1a)

| Kriterium | Schwellenwert | Bei Nicht-Bestehen |
|-----------|--------------|-------------------|
| Records im Analysefenster | ≥300 pro Periode | Perioden zusammenlegen oder Scope erweitern |
| Notebook-Ausfuehrung | Restart & Run All fehlerfrei | Debuggen bis stabil |
| Robustheitspruefungen | ≥2 von 3 Bandbreiten konsistent | Als Limitation dokumentieren |
| Pre-Analysis-Plan | Committet VOR Analyse | PFLICHT |

---

## 8. Limitationen (vorab bekannt)

1. **Selektionsbias:** TED enthaelt nur Oberschwellenvergaben. Bunching
   UNTER dem Schwellenwert (das eigentlich interessantere Phaenomen)
   ist nicht beobachtbar.

2. **MwSt.-Unklarheit:** TED-Werte koennen brutto oder netto sein.
   Inkonsistenzen koennen kuenstliche Haeufungen um ±19% erzeugen.

3. **eForms-Bruch:** Ab November 2022 wurden TED-Notices auf eForms
   umgestellt. Schema-Aenderungen koennten die Datenqualitaet der
   letzten Periode (2022-2023) beeinflussen.

4. **Keine Kausalitaet:** Bunching zeigt Korrelation mit Schwellenwerten,
   aber keine Kausalitaet. Alternative Erklaerungen (Budgetrestriktionen,
   Markpreise) muessen diskutiert werden.

5. **Datenvolumen:** Bei 8-15k Gesamtrecords und Einschraenkung auf das
   ±30%-Fenster koennen Einzelperioden <300 Records haben.

6. **Fehlende Werte:** estimated_value ist in TED oft nicht befuellt.
   Coverage wird dokumentiert; bei <50% non-null wird award_value
   als Fallback verwendet (mit Dokumentation).

---

## 9. Ethische Leitlinien

- **Terminologie:** "Statistische Auffaelligkeit", "Integritaets-Indikator" —
  NIEMALS "Korruption", "Betrug", "Verdacht"
- **Anonymisierung:** Keine Vergabestellen- oder Firmennamen in Outputs
- **Framing:** Systemanalyse (Anreizstruktur), keine Anklage gegen Einzelne
- **Disclaimer:** Jeder Output traegt den Hinweis, dass statistische Muster
  keine Tatsachenbehauptungen ueber individuelles Fehlverhalten darstellen

---

## 10. Reproduzierbarkeit

- **Random Seed:** 42 (fuer alle stochastischen Prozesse inkl. Bootstrap)
- **Scoring-Config:** config/scoring_v1.yaml (Git-versioniert, unveraendert
  waehrend Analyse-Phase)
- **Daten-Checksums:** SHA-256 in data/checksums.sha256 (Git-versioniert)
- **Notebook:** Muss "Restart Kernel & Run All" fehlerfrei durchlaufen
- **Software-Versionen:** requirements.txt (gelockt)

---

## 11. Aenderungsprotokoll

| Datum | Aenderung | Begruendung |
|-------|-----------|-------------|
| 2026-02-25 | Initiale Version | VOR Datenkontakt erstellt |
| 2026-02-25 | Primaerfeld VALUE_EURO statt AWARD_EST_VALUE_EURO | 86% null bei estimated_value, Analyse sonst nicht durchfuehrbar |
| 2026-02-25 | Estimator-Upgrade: Integration Constraint, Residual-Bootstrap, Percentile-p-Wert | Adversarial Review 06 (A-01, A-02, A-04) |
| 2026-02-25 | Bandbreiten-Sensitivitaet: Skalierte Bunching-Parameter | Adversarial Review 06 (A-03) |
| 2026-02-25 | Ergaenzt: Bin-Breiten-Sensitivitaet, Linkszensierung-Check, Power-Analyse | Adversarial Review 06 (A-06, C-01, C-03) |
| 2026-02-25 | Duplikat-Check, Analyse-Ebene-Bestimmung, Record-Count-Erklaerung | Adversarial Review 06 (B-03, B-04, B-05) |

> Alle Aenderungen nach Datenkontakt MUESSEN hier dokumentiert werden.
> Nachtraegliche Anpassungen an Hypothesen oder Tests sind nur mit
> transparenter Begruendung zulassig.
