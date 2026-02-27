# Zwischenreport: Cluster-Analyse Phase 4a

> **Datum:** 2026-02-26
> **Status:** Abgeschlossen
> **Scoring-Version:** v1.1.0 (7 Indikatoren, Gleichgewichtung)
> **Datenbasis:** 98.563 Bauvergaben (CPV 45), Deutschland, 2018-2023

---

## 1. Zusammenfassung

Die Scoring-Pipeline v1.1 identifiziert **drei Haupt-Cluster** statistischer
Auffaelligkeiten in deutschen Bauvergaben oberhalb EU-Schwellenwert. Der
**investigativ wertvollste Cluster** sind offene Verfahren mit abnormalen Preisen
und fehlendem Wettbewerb (2.755 Faelle). Nicht-offene Verfahren (NOC/AWP)
dominieren zwar die hoechsten Scores, sind aber haeufig durch
Sicherheitsanforderungen oder Spezialisierung erklaerbar.

**Wichtig:** Alle Befunde sind statistische Auffaelligkeiten — keine
Tatsachenbehauptungen ueber Fehlverhalten. Hohe Indikatorendichte erfordert
Einzelfallpruefung.

---

## 2. Score-Verteilung (Gesamtbild)

| Metrik | Wert |
|---|---|
| Mean Integrity Index | 0.231 |
| Median | 0.227 |
| Standardabweichung | 0.091 |
| P90 (Oberes Dezil ab) | 0.350 |
| P95 | 0.387 |
| P99 | 0.482 |
| Maximum | 0.802 |
| Coverage (Mean) | 93.4% |
| Reliable (>=50% Coverage) | 98.8% |

Die Verteilung ist **rechtsschief**: Die meisten Vergaben liegen im Bereich
0.10-0.30 (unauffaellig). Nur 1.2% aller Records haben 3 oder mehr Indikatoren
gleichzeitig >= 0.7.

---

## 3. Die drei Haupt-Cluster

### 3.1 Cluster "Preisanomalie + Einzelbieter" (groesster Cluster)

- **2.882 Vergaben** (29% des Top-Dezils)
- Beide Indikatoren gleichzeitig >= 0.7
- Muster: Ausschreibung zieht nur einen Bieter an, Preis weicht stark vom CPV-Median ab
- Literatur-Bezug: "Tailored specifications" (Fazekas 2016)

### 3.2 Cluster "Repeat Winner + Einzelbieter"

- **1.177 Vergaben**
- Gleicher Zuschlagsempfaenger beim gleichen Auftraggeber, ohne Wettbewerb
- Kann harmlos sein (Rahmenvertraege, Spezialisierung)
- Wird investigativ relevant bei gleichzeitig hoher Preisanomalie (424 Faelle)

### 3.3 Cluster "Verfahrenstransparenz + Einzelbieter"

- **834 Vergaben**
- Nicht-offene Verfahren (NOC/AWP) mit nur einem Bieter
- Erwartbar bei restriktiven Verfahrensarten — geringerer investigativer Wert
- Ausnahme: Wenn zusaetzlich Preisanomalie oder Repeat Winner hoch (494 Faelle)

### Multi-Indikator-Faelle (4+ Indikatoren >= 0.7)

- **75 Vergaben** mit Preisanomalie + Verfahrenstransparenz + Repeat Winner + Einzelbieter
- Hoechste Indikatorendichte im Datensatz
- Primaer NOC/AWP-Verfahren

---

## 4. Verfahrensart-Analyse

### Score-Profil nach Verfahrensart

| Verfahrensart | Anteil | Mean Score | Interpretation |
|---|---|---|---|
| OPE (Offen) | 90.6% | 0.224 | Referenzgruppe — niedrigste Auffaelligkeit |
| RES (Nicht-offen) | 1.1% | 0.268 | Leicht erhoehrt |
| NIC (Verhandlung) | 5.8% | 0.335 | +50% gegenueber OPE |
| COD (Wettb. Dialog) | <0.1% | 0.315 | Kleine Stichprobe |
| NOC (Ohne Bekanntm.) | 2.0% | 0.451 | Doppelt so hoch wie OPE |
| AWP (Ausnahme) | 0.5% | 0.430 | Fast identisch mit NOC |

**Sanity Check bestanden:** OPE < RES < NIC < NOC/AWP — entspricht der
theoretischen Erwartung (weniger Wettbewerb = hoehere Indikatorendichte).

### OPE-Anomalien: Der investigativ wertvollste Cluster

**2.755 offene Verfahren** liegen im Top-5%-Score. Das ist bemerkenswert, weil
OPE-Verfahren durch maximale Transparenz gekennzeichnet sind.

Treiber-Analyse:

| Indikator | OPE Top-5% | OPE gesamt | Faktor |
|---|---|---|---|
| **Preisanomalie** | **0.922** | 0.238 | **3.9x** |
| Einzelbieter | 0.746 | 0.481 | 1.6x |
| Repeat Winner | 0.747 | 0.471 | 1.6x |
| Splitting | 0.055 | 0.036 | 1.5x |
| Kurze Fristen | 0.492 | 0.459 | ~1.0x |

**Preisanomalie ist der dominante Treiber** bei OPE-Anomalien (3.9-fach erhoehrt).
In Kombination mit Einzelbieter und Repeat Winner: offenes Verfahren, aber trotzdem
kein echter Wettbewerb und ungewoehnliche Preise.

---

## 5. Fallstudie: Deutsche Bundesbank

Die Deutsche Bundesbank (Beschaffungszentrum) veranschaulicht das Problem der
Interpretation:

| Metrik | Wert |
|---|---|
| Vergaben | 487 |
| Mean Score | 0.495 (2x Durchschnitt) |
| Verfahrensart | 75% NOC |
| Top-Supplier KAEFER Construction | 51 Vergaben (nach Entity Resolution) |

**Erklaerung:** Sicherheitsrelevante Infrastruktur (Tresore, Rechenzentren)
erfordert Sicherheitsueberprüfungen der Auftragnehmer. NOC-Verfahren sind hier
rechtlich zulaessig und sachlich begruendet.

**Lerneffekt fuer die Methodik:**
- Hoher Score allein ist kein Befund — Kontext ist entscheidend
- Sicherheitsbehoerden (BKA, Bundeswehr, Bundesbank) werden systematisch hoeher scoren
- Im Dashboard: Branchenkontext als erklaerende Variable noetig

---

## 6. Buyer-Supplier-Netzwerke

### Top-Paare (Repeat Winner >= 0.8 UND Score >= 0.35, min 3 Vergaben)

| Buyer | Supplier | Vergaben | Mean Score |
|---|---|---|---|
| Deutsches Museum (AdoeR) | Alpha Grundbesitz GmbH & Co. KG | 6 | 0.520 |
| Bundesbank, Beschaffungszentrum | Oertel & Pruemm GmbH & Co. KG | 5 | 0.616 |
| Bundesbank, Beschaffungszentrum | KAEFER Construction GmbH | 4 | 0.619 |
| Bundesbank, Beschaffungszentrum | Caverion Deutschland GmbH | 4 | 0.626 |
| Bundesbank, Beschaffungszentrum | Siemens AG | 3 | 0.637 |
| BLB NRW Zentrale | K&S Gesellschaft f. Geb.technik | 3 | 0.386 |

Entity Resolution hat hier entscheidend geholfen: "KAEFER Construction GmbH" und
"Kaefer Construction GmbH" (35+16 = 51 Records) waeren sonst getrennt geblieben.

---

## 7. Temporal-Analyse

### COVID-Effekt auf Auffaelligkeiten

| Jahr | Anteil Score >= P95 |
|---|---|
| 2018 | 3.8% |
| 2019 | 4.7% |
| **2020** | **5.8%** (Peak, +53% vs. 2018) |
| 2021 | 5.3% |
| 2022 | 5.2% |
| 2023 | 4.7% |

COVID-Kohorte (2020-03 bis 2021-12): **Mean 0.239** vs. Non-COVID **0.227** (+5%).

Der Effekt ist statistisch sichtbar, aber moderat. Die Temporal-Baseline sorgt
dafuer, dass COVID-Vergaben innerhalb ihrer Zeitkohorte bewertet werden — dadurch
werden pandemiebedingte Muster nicht als Anomalien fehlklassifiziert.

**Normalisierung bis 2023 unvollstaendig:** 2022/2023 liegen noch ueber 2018.
Moegliche Erklaerung: veraenderte Vergabepraxis (mehr Verhandlungsverfahren
durch Lieferkettenprobleme).

---

## 8. Auftragsvolumen-Analyse

| Segment | Vergaben | Volumen | Anteil |
|---|---|---|---|
| Top-Dezil (Score >= P90) | 9.857 (10%) | 23.1 Mrd EUR | 11.7% |
| Rest | 88.706 (90%) | 174.0 Mrd EUR | 88.3% |
| **Gesamt** | **98.563** | **197.2 Mrd EUR** | **100%** |

Das Top-Dezil ist volumenmaessig leicht ueberproportional (10% Vergaben = 11.7%
Volumen). Die Konzentration ist geringer als erwartet — auffaellige Vergaben sind
nicht systematisch die groessten.

---

## 9. Bekannte Limitationen

1. **Nur Oberschwelle:** TED erfasst nur Vergaben >= ~5.35 Mio EUR (Bau).
   Unterschwellige Vergaben sind unsichtbar — dort ist das Risiko ggf. hoeher.
2. **Ind 8 (Nachtraege) fast wirkungslos:** Mean 0.001, nur 8% Modifications
   in den Daten. Dieser Indikator traegt kaum zum Score bei.
3. **Ind 5 (Preisanomalie) dominiert:** 3.9-facher Faktor bei OPE-Anomalien.
   Der Indikator hat hohen Einfluss, basiert aber nur auf CPV-interner
   Normalisierung (kein externer Benchmark).
4. **Keine Ausschreibungstexte:** Copy-Paste-Specs koennen ohne Embeddings
   nicht geprueft werden.
5. **Keine Unternehmensvernetzung:** Gesellschafter-Strukturen, wirtschaftliche
   Verflechtungen fehlen als Datenquelle.

---

## 10. Investigative Priorisierung

### Drei Stufen, nach Aufwand/Ertrag sortiert

#### Stufe 1: Desk Research (sofort machbar, keine externen Daten noetig)

1. OPE-Anomalien priorisieren und Top-50 nach Volumen pruefen
2. Buyer-Supplier-Netzwerke visualisieren
3. Splitting-Kandidaten vertiefen (60-Tage-Cluster mit Schwellenwert-Naehe)
4. Regionale Haefung analysieren (Buyer-Lokation aus CAE_NAME extrahieren)

#### Stufe 2: Enrichment (erfordert externe Datenquellen)

5. Handelsregister-Abgleich fuer Repeat-Winner-Paare
6. Ausschreibungstexte via TED API + Embedding-Similarity
7. EU-Laendervergleich (gleicher CPV, andere Laender)

#### Stufe 3: Investigative Vertiefung (Einzelfaelle)

8. IFG-Anfragen fuer Top-Faelle (Vergabeakten)
9. Unterschwellige Vergaben als Kontrollgruppe (Laender-Portale)
10. Zeitreihen-Anomalien pro Buyer (abrupte Verhaltensaenderungen)

---

## 11. Referenzen

- Scoring-Config: `config/scoring_v1.1.yaml`
- Phase 4a Handover: `docs/plans/2026-02-26-phase4a-handover.md`
- Phase 4a Design: `docs/plans/2026-02-26-phase4a-scoring-iteration.md`
- Korrelationsanalyse: `notebooks/04_ind_correlation.ipynb`
- Indikator-Verteilungen: `notebooks/fig_scoring_01_distributions.png`
- Delta v1.0/v1.1: `notebooks/fig_04_delta_v10_v11.png`
- Literatur: Fazekas/Kocsis 2020 (DIGIWHIST CRI), Decarolis 2022 (Amendments)
