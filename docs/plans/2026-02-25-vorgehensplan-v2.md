# Vorgehensplan v2: OSINT Vergabedaten-Analyse

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Datum:** 25.02.2026
**Status:** ENTWURF v2.2 — QA-Strategie + Test-Gates ergaenzt
**Grundlage:** Adversarial Review Phase 1 (54 Findings), Forschungsrecherche (120+ Quellen), Adversarial Review Phase 2 (41 Findings)
**Review:** [05-vorgehensplan-v2-review.md](../review/05-vorgehensplan-v2-review.md)

---

## Executive Summary

Das deutsche Vergabesystem kostet geschaetzt 19 Mrd. EUR/Jahr an Buerokratie (Ramboll/BMWi 2008), waehrend es seinen Kernzweck — Wettbewerb — zunehmend verfehlt: Die Single-Bidder-Rate ist EU-weit auf 42% gestiegen, die Bieterzahl von 5,7 auf 3,2 gefallen (EuRH 2023). Gleichzeitig existiert keine systematische datengetriebene Analyse, ob das System in Deutschland funktioniert. Dieses Projekt schliesst diese Luecke: Wir analysieren deutsche Bauauftraege (CPV 45, 2018-2023) auf systemische Muster — nicht um Einzelfaelle anzuklagen, sondern um zu zeigen, wo das System Anreize zur Umgehung erzeugt. Quick Win: Schwellenwert-Bunching-Analyse (2-3 Tage). MVP: Systemische Wettbewerbs- und Integritaetsanalyse mit 8 Kern-Indikatoren.

### Kern-These

**"Der Wettbewerb im deutschen Vergabewesen sinkt seit einem Jahrzehnt. Single-Bidder-Rate und Bieterzahlen zeigen einen klaren Trend — und die Anreizstruktur des Vergaberechts (insbesondere Schwellenwertregeln) koennte diesen Trend verstaerken statt ihn zu bremsen."**

Dies ist eine **Systemanalyse**, keine Anklage an Einzelne. Wir untersuchen, ob die Struktur des Vergaberechts Anreize zur Umgehung erzeugt — unabhaengig von individueller Intention.

**WICHTIG — Adversarial Review L-01/L-02:** Das Systemanalyse-Framing schuetzt NICHT automatisch vor Einzelfall-Klagen. Alle oeffentlichen Outputs muessen anonymisiert/aggregiert sein. Keine Vergabestellen- oder Firmennamen in SSRN, Medien oder Dashboard.

### Kontext-Zahlen (mit Einschraenkungen)

| Kennzahl | Wert | Quelle | Einschraenkung |
|---|---|---|---|
| Single-Bidder-Rate EU | 23% → 42% (2011-2021) | EuRH Sonderbericht 28/2023 | Belastbar, aktuelle EU-Daten |
| Bieterzahl pro Verfahren EU | 5,7 → 3,2 (2011-2021) | EuRH Sonderbericht 28/2023 | Belastbar, aktuelle EU-Daten |
| Kosten pro offenem Verfahren | 28.000 EUR | PwC/EU-Kommission 2011 | Veraltet (2011), EU-Durchschnitt |
| Stunden pro Ausschreibung (Auftraggeber) | 82-139 h | Wegweiser/Thueringen 2022 | Aktuelle DE-Daten, belastbar |
| Vergabebeschleunigungsgesetz 2025 | Direktvergabe auf 50.000 EUR | NKR/BMWK | Gesetzestext, faktisch |
| Entlastung Beschleunigungsgesetz | 380 Mio. EUR/Jahr | NKR 2025 | Schaetzung NKR |
| Buerokratiekosten Vergabe DE | 19 Mrd. EUR/Jahr | Ramboll/BMWi 2008 | **VERALTET (2008!), Methodik nicht aktualisiert** |
| Korruptionskosten EU Vergabe | ~5 Mrd. EUR/Jahr | RAND Europe 2016 | **EU-weit, nicht DE-spezifisch, hohe Unsicherheit** |

**ACHTUNG (Adversarial Review M-05/L-02):** Die Ramboll- und RAND-Zahlen sind **nicht direkt vergleichbar** (unterschiedliche Scopes, Konzepte, Zeitraeume). Sie duerfen NUR als "Kontext-Rahmen mit expliziten Einschraenkungen" verwendet werden — NIEMALS als Tatsachenbehauptung oder Gegenueber-Stellung.

**Forschungsluecke:** Keine belastbare Studie nach 2015 stellt Compliance-Kosten und Integritaetsgewinne direkt gegenueber.

---

## 1. Ist-Zustand und Setup-Luecken

### Was existiert

| Komponente | Status | Anmerkung |
|---|---|---|
| Git-Repo | Initialisiert, KEIN Commit | Alles staged (A), nichts committed |
| Verzeichnisstruktur | Vollstaendig | notebooks/, scripts/, config/, data/, docs/, logs/ |
| CLAUDE.md | Aktualisiert | Terminologie aus Adversarial Review uebernommen |
| .env.local.example | Vorhanden | Supabase + OpenAI + TED API |
| .gitignore | Vorhanden | data/raw/, .env, node_modules etc. |
| requirements.in | Vorhanden | 14 Pakete in 4 Kategorien |
| .venv | Erstellt, LEER | Nur pip installiert |
| Research-Docs | 23 Dateien | 8 Research + 4 Reviews + 3 Plaene + 8 Phase-0-Research |
| Adversarial Review | Abgeschlossen | 54 Findings, 9 CRITICAL, alle adressiert in CLAUDE.md |

### Was fehlt (MUSS vor erstem Code)

| # | Luecke | Prioritaet | Aufwand |
|---|--------|-----------|---------|
| S-01 | **requirements.txt Lock-File** — pip-compile --generate-hashes fehlt | CRITICAL | 15 min |
| S-02 | **Python-Version** — System hat 3.14.2, aber pandas/scikit-learn evtl. inkompatibel | HIGH | 30 min |
| S-03 | **pip-tools installieren** — pip-compile ist nicht verfuegbar | CRITICAL | 5 min |
| S-04 | **Pakete in venv installieren** — venv ist leer | CRITICAL | 10 min |
| S-05 | **Initial Commit** — Git-History beginnt leer | HIGH | 10 min |
| S-06 | **data/checksums.sha256** — Dummy-Datei anlegen (Konvention) | LOW | 2 min |
| S-07 | **config/scoring_v1.yaml** — Scoring-Konfiguration Grundgeruest | MEDIUM | 30 min |
| S-08 | **scripts/__init__.py** — Package-Struktur | LOW | 5 min |

### Python-Kompatibilitaet (RISIKO)

System-Python ist 3.14.2 (sehr neu). Bekannte Probleme:
- `great-expectations>=1.0` hat noch keinen 3.14-Support (Stand Feb 2026)
- `pandas>=2.2` und `scikit-learn>=1.5` funktionieren ab 3.12+
- **Empfehlung:** Python 3.12 als venv-Target verwenden (breite Kompatibilitaet), ODER 3.14 testen und great-expectations erst spaeter installieren

---

## 2. Narrativ und Publikationsstrategie

### Drei Ebenen der Argumentation

| Ebene | Was wir zeigen | Datenquelle |
|---|---|---|
| **1. Eigene Analyse** | Bunching, Single-Bidder-Trends, Verfahrensmuster, regionale Variation | TED API (CPV 45, DE, 2018-2023) |
| **2. Kontext** | Wettbewerbs-Rueckgang, Vergabestatistik, Gesetzesaenderungen | Destatis, EuRH SR 28/2023, NKR |
| **3. Rahmen** | Buerokratiekosten vs. Korruptionsverhuetung (nicht selbst berechnet, zitiert) | Ramboll 2008, RAND 2016, PwC 2011 |

### Vier moegliche Narrative

| Narrativ | Kernaussage | Staerke | Risiko |
|---|---|---|---|
| **A: "Selective Compliance"** | Vergabestellen kennen die Regeln und umgehen sie gezielt | Am staerksten, wenn Bunching + Single Bidder co-occurren | Impliziert Absicht — vorsichtig formulieren |
| **B: "Administrative Burden"** | Bunching = EU-Buerokratie vermeiden, rationale Reaktion | Gegennarrativ das wir testen muessen | Weniger "skandaloes", aber ehrlicher |
| **C: "Regionale Vergabekulturen"** | 16 Landesgesetze = 16 verschiedene Anreizstrukturen | Deutschland-spezifisch, publizierbar | Braucht regionale Daten-Tiefe |
| **D: "COVID-Verstetigung"** | Notmassnahmen 2020 haben dauerhaft Verhalten veraendert | Politisch aktuell, zeitlich messbar | Nur relevant wenn Temporal-Analyse Signal zeigt |

**Empfehlung:** Narrativ B als Ausgangspunkt (sachlich, verteidigbar), mit Elementen von A und C je nach Befundlage. Wir sagen: "Das System setzt falsche Anreize" — nicht "Vergabestellen sind korrupt".

### Publikations-Reihenfolge (korrigiert nach Adversarial Review)

| Zeitpunkt | Kanal | Huerde | Zweck | Voraussetzung |
|---|---|---|---|---|
| **Nach Phase 1b** (Woche 3-4) | SSRN Working Paper | Offen | Sichtbarkeit | Robustheitspruefungen, Anonymisierung |
| **Monat 2-3** | ZEW oder DIW Discussion Paper | Kooperation | Policy-Prestige | Peer-Feedback eingeholt |
| **Monat 3-4** | CORRECTIV oder SZ | Pitch | Oeffentliche Reichweite | **Daten-Nutzungsvertrag (L-03)**, Validierung abgeschlossen |
| **Monat 4-8** | Empirical Economics | Peer Review | Akademische Validierung | Vollstaendiges Paper |
| **Monat 6+** | IPPC 2026 / OECD Forum | Abstract | Internationale Community | — |

**WICHTIG (Adversarial Review L-03, L-04, L-13):**
- SSRN: NUR anonymisiert/aggregiert, KEINE Vergabestellen- oder Firmennamen
- Medien-Pitch: ERST nach Validierung (Top-50-Case-Review). Daten-Nutzungsvertrag PFLICHT
- Vorab: Off-the-record-Gespraech mit Wissenschaftsjournalist (nicht Investigativ-Redakteur)

**Vorbild-Paper:** Tas (2022) in Empirical Economics — unsere Methodik, aber fuer Tuerkei. Differenzierung: (a) erstmals DE-Bausektor, (b) biennal-adjustierte Schwellenwerte, (c) Kombination mit CRI-Indikatoren als Mechanismustest (Adversarial Review M-15).

### Analyse-Kette (aufbauend)

```
Phase 1a: Bunching-Detektion + Benford                   → Quick Win, SSRN-faehig
Phase 1b: Regionale Heatmap + Temporal (COVID-Effekt)     → Kontext + Narrativ C/D
Phase 1c: Single-Bidder-Korrelation + Kaeufer-Segmentierung → Mechanismus-Nachweis
     ↓
  SSRN Working Paper (erste Ergebnisse)
     ↓
Phase 2+: RDD Verfahrensart + Auftragssplitting + Preis   → Vollstaendiges Paper
     ↓
  Journal-Submission (Empirical Economics)
```

---

## 3. Quick Win: Schwellenwert-Bunching-Analyse

### Design-Beschraenkung (CRITICAL — Adversarial Review M-02)

**TED enthaelt NUR Oberschwellenvergaben.** Das bedeutet:
- Bunching UNTER dem Schwellenwert (Vergaben die knapp drunter geschoben werden) ist in TED **nicht messbar**
- Was wir messen koennen: Haeufungsverteilung OBERHALB des Schwellenwerts + Verfahrenswechsel-Muster
- OpenTender-Daten koennten teilweise Unterschwellenvergaben enthalten → als Ergaenzung pruefen

**Korrigierte Forschungsfrage:** "Zeigen deutsche Bauauftraege ueber EU-Schwellenwert ungewoehnliche Verteilungsmuster, die auf strategisches Verhalten der Vergabestellen hindeuten?"

### Methodische Korrekturen (aus Adversarial Review)

| Korrektur | Alt | Neu | Review-Finding |
|---|---|---|---|
| Primaertest | McCrary-Density-Test | **Kleven/Waseem (2013) Bunching-Estimator** | M-01 |
| Schwellenwerte | Ein Wert (5.382.000) | **3 Perioden** (5.548k / 5.350k / 5.382k) | M-03 |
| Primaerfeld | award_value | **estimated_value** (vergaberechtlich korrekt) | M-08 |
| Benford | Ergaenzende Analyse | **Nur explorativ** (Voraussetzungen nicht erfuellt bei Oberschwelle) | M-06 |
| Datenvolumen | 60-80k Records | **8-15k Records** (realistisch fuer CPV 45 DE Oberschwelle) | T-03 |
| Analysefenster | Gesamtzahl | **n≥300 im ±30%-Fenster** um Schwellenwert | M-12 |

### Schwellenwert-Historie (PFLICHT — config/scoring_v1.yaml)

| Periode | Schwellenwert Bauleistungen | Verordnung |
|---|---|---|
| 2018-2019 | 5.548.000 EUR | VO (EU) 2017/2364 |
| 2020-2021 | 5.350.000 EUR | VO (EU) 2019/1828 |
| 2022-2023 | 5.382.000 EUR | VO (EU) 2021/1952 |

→ Analyse MUSS periodenspezifisch erfolgen ODER Werte normalisieren (ratio = value / threshold_in_period).

### Warum trotzdem Quick Win?

| Kriterium | Bewertung |
|---|---|
| **Visueller Wow-Effekt** | Density-Plot zeigt Verteilungsmuster sofort sichtbar |
| **Methodische Fundierung** | Tas (2022), Kleven/Waseem (2013) — etablierte Methodik |
| **Forschungsbeitrag** | Erste Bunching-Analyse fuer deutsche Bauauftraege |
| **Kein-Signal = auch Ergebnis** | Falls KEIN Bunching: "Deutsches System funktioniert" ist publizierbar |
| **Abhaengigkeiten** | Nur pandas + scipy + matplotlib, kein Supabase noetig |

### Konkrete Aufgaben (korrigiert)

```
Tag 0: Pre-Analysis-Plan (VOR jeder Datenanalyse!)
├─ Hypothesen festlegen (H0: keine ungewoehnliche Haeufung, H1: Bunching vorhanden)
├─ Tests + Signifikanzniveau definieren (Kleven/Waseem, alpha = 0.05)
├─ Erwartete Effektstaerke schaetzen (aus Tas 2022: ~15-25% Excess Mass)
├─ Bandbreiten und Sensitivitaets-Parameter vorab fixieren
├─ Ergebnis: docs/deliverables/pre-analysis-plan-bunching.md
└─ In Git committen BEVOR Daten analysiert werden

Tag 1: Daten beschaffen + Vorab-Zaehlung
├─ ZUERST: TED CSV auf data.europa.eu pruefen (10 min, koennte Wochen sparen)
├─ Vorab-Zaehlung via TED Search API: Wie viele CAN fuer CPV 45 DE 2018-2023?
├─ Wenn CSV ausreichend: CSV herunterladen + filtern
├─ Wenn nicht: TED API mit ITERATION-Modus + Checkpoints
├─ Rohdaten in data/raw/, SHA-256 Hashes
└─ Datenueberblick: Zeilenanzahl, Felder, Nullwerte, MwSt.-Konsistenz pruefen

Tag 2-3: Bunching-Analyse
├─ notebooks/01_schwellenwert_bunching.ipynb
├─ estimated_value Verteilung plotten (Primaer) + award_value (Robustheit)
├─ Kleven/Waseem Bunching-Estimator (3 Perioden separat)
├─ Bandbreiten-Sensitivitaet: ±5%, ±10%, ±20% um Schwellenwert
├─ Normalisierte Analyse: ratio = value / threshold_in_period
├─ Visualisierung: Density Plot + Histogramm pro Periode
└─ MwSt.-Robustheitspruefung (±19% Bandbreite)

Tag 4-5: Deskriptive Stats + Report
├─ Begleitende Stats: Bieteranzahl, Verfahrensarten, Zeitreihen
├─ 3 testbare Hilfshypothesen operationalisieren:
│   H1: Vergabestellen mit Bunching haben hoehere Single-Bidder-Rate
│   H2: Bunching-Vergaben haben kuerzere Ausschreibungsfristen
│   H3: Bunching-Effekt aendert sich nach Schwellenwert-Aenderungen
├─ docs/deliverables/schwellenwert-bunching-report.md
└─ Ergebnis-Zusammenfassung mit Visualisierungen + Limitationen
```

### Datenquelle fuer Quick Win

| Option | Vorteil | Nachteil |
|---|---|---|
| **TED CSV (data.europa.eu)** (ZUERST pruefen!) | Pre-aggregiert, schnell, CC BY 4.0 | Evtl. nicht alle Felder |
| **TED API** | Frisch, alle Felder, CC BY 4.0 | Pagination, 2 ETL-Pfade (Legacy/eForms) |
| **OpenTender CSV** | Hat evtl. Unterschwellenvergaben | CC BY-NC-SA, nur zur Validierung |

### Erwartetes Ergebnis

- Density-Plot mit Verteilungsmuster um periodenspezifische Schwellenwerte
- Statistischer Test (Kleven/Waseem) mit Konfidenzintervallen
- Robustheitspruefungen (Bandbreite, MwSt., estimated_value vs. award_value)
- Erste deskriptive Statistiken + Coverage-Analyse
- **ALLE Outputs anonymisiert** — keine Vergabestellen- oder Firmennamen

---

## 4. MVP-Optionen-Matrix

| | Option A: Datenqualitaets-Report | Option B: CRI-Nachbau (empfohlen) | Option C: Schwellenwert-Forensik | Option D: Bieter-Wettbewerbs-Dashboard |
|---|---|---|---|---|
| **Was** | Systematischer TED-Feldabdeckungs-Bericht fuer CPV 45 DE | 8 Kern-Indikatoren (DIGIWHIST-Standard) als Python-Pipeline | Bunching + Benford + Split-Analyse als spezialisiertes Tool | Interaktive Visualisierung von Bieterzahlen, Verfahrensarten, Regionen |
| **Aufwand** | 1-2 Wochen | 4-6 Wochen | 2-3 Wochen | 3-4 Wochen |
| **Impact** | Mittel (nuetzlich fuer Community) | **Hoch** (erste DE-Integritaetsanalyse) | Hoch (spezialisiert, publizierbar) | Mittel (deskriptiv, kein Scoring) |
| **Risiko** | Niedrig | Mittel (Datenabhaengig) | Niedrig | Mittel (Frontend-Aufwand) |
| **Forschungsbeitrag** | Ja (empirische Feldabdeckung) | **Ja** (genuiner Beitrag, keine Vergleichsstudie) | Ja (spezifisch fuer DE Bausektor) | Nein (rein deskriptiv) |
| **Anschlussfaehigkeit** | Grundlage fuer alles Weitere | Kern des Gesamtprojekts | Teilmenge von Option B | Kann auf B aufbauen |
| **Braucht Supabase?** | Nein | Ja (ab Phase 2) | Nein (Notebooks reichen) | Ja |
| **Braucht Dashboard?** | Nein | Optional (CLI/Notebook reicht) | Nein | Ja (Kernprodukt) |

### Empfehlung: Option B (CRI-Nachbau) als strategisches MVP

**Begruendung:**
1. Schliesst die identifizierte Forschungsluecke (erste DE-Integritaetsanalyse)
2. Alle Adversarial-Review-Findings sind darauf zugeschnitten
3. Gleichgewichtung + Z-Scores sind methodisch abgesichert (DIGIWHIST-Standard)
4. Schrittweise aufbaubar: erst 3 einfache Indikatoren, dann erweitern
5. Output: Scoring-Pipeline (Python) + Notebook mit Ergebnissen — Dashboard optional

**Quick Win (Option C teilweise) als Einstieg:** Die Schwellenwert-Bunching-Analyse ist ein Modul von Option B und dient gleichzeitig als Quick Win. So wird Option C in Option B integriert.

---

## 5. Empfohlene Vorgehensweise

### Phase 0: Setup finalisieren (1 Tag)

**Deliverables:**
- [ ] requirements.txt (Lock-File mit Hashes)
- [ ] Pakete in venv installiert und lauffaehig
- [ ] Initial Commit
- [ ] config/scoring_v1.yaml (Grundgeruest)

**Go/No-Go:** `python -c "import pandas; import matplotlib; print('OK')"` laeuft fehlerfrei.

---

### Phase 1a: Quick Win — Schwellenwert-Bunching (5-7 Tage)

**Deliverables:**
- [ ] TED-Daten-Download (CSV oder API-Client) — wiederverwendbar
- [ ] Rohdaten CPV 45 DE 2018-2023 in data/raw/ + checksums
- [ ] config/scoring_v1.yaml mit threshold_history (3 Perioden)
- [ ] notebooks/01_schwellenwert_bunching.ipynb (Kleven/Waseem, 3 Perioden, Bandbreiten-Sensitivitaet)
- [ ] docs/deliverables/schwellenwert-bunching-report.md (anonymisiert)

**QA-Deliverables:**
- [ ] docs/deliverables/pre-analysis-plan-bunching.md — VOR der Analyse schreiben (Hypothesen, Tests, erwartete Effektstaerke)
- [ ] data/checksums.sha256 — SHA-256 Hashes aller Rohdaten, in Git
- [ ] scripts/utils/schemas.py — Pydantic-Model fuer TED-Records + Validierung
- [ ] tests/utils/test_schemas.py — Unit Tests fuer Schema-Validierung
- [ ] tests/utils/test_validate_tender.py — Unit Tests fuer Plausibilitaets-Checks
- [ ] Null-Report im Notebook: Welche Felder fehlen wie oft?
- [ ] Notebook "Restart Kernel & Run All" fehlerfrei

**Go/No-Go (Gate G1a):** Mindestens 300 Records im Analysefenster (±30% um Schwellenwert) pro Periode. Density-Plot zeigt interpretierbare Ergebnisse. Mindestens 2 von 3 Robustheitspruefungen konsistent. Pre-Analysis-Plan geschrieben.

---

### Phase 1b: Vollstaendige EDA + Datenqualitaets-Report (1 Woche)

**Deliverables:**
- [ ] notebooks/02_eda_cpv45_de.ipynb (Feldabdeckung, Verteilungen, Zeitreihen)
- [ ] docs/deliverables/datenqualitaets-report-cpv45-de.md
- [ ] data/processed/cpv45_de_2018_2023.parquet (gefilterter, bereinigter Datensatz)
- [ ] Coverage-Matrix: Welche Indikatoren sind berechenbar?

**QA-Deliverables:**
- [ ] Duplikat-Pruefung: Script + Test (gleiche notice_id/tender_id?)
- [ ] Ausreisser-Report: estimated/award Ratio >10x oder <0.1x dokumentiert
- [ ] Zeitreihen-Konsistenz: Keine Monatsluecken, eForms-Bruch sichtbar?
- [ ] Stichproben-Vergleich TED vs. OpenTender (100 Records, Abweichungen dokumentiert)
- [ ] Notebook "Restart Kernel & Run All" fehlerfrei

**Go/No-Go (Gate G1b):** Mindestens 4 der 8 Kern-Indikatoren haben genuegend Datenabdeckung (>60% nicht-null). Falls weniger: Scope anpassen (Zeitraum erweitern oder CPV-Gruppe aendern).

---

### Phase 2: Supabase + ETL-Pipeline (1-2 Wochen)

**Voraussetzung:** Supabase-Projekt angelegt (Pro-Plan, EU Frankfurt).

**Deliverables:**
- [ ] DB-Schema (tenders, awards, organizations, integrity_scores, pipeline_runs, quarantine_records)
- [ ] RLS-Policies von Anfang an (F-08)
- [ ] scripts/etl/load_tenders.py — CSV/Parquet → Supabase mit Validierung
- [ ] scripts/utils/validate_tender.py — Eingangsvalidierung (F-06)
- [ ] Audit-Trail: pipeline_runs Tabelle befuellt (F-09)
- [ ] Entity Resolution (Organisations-Deduplizierung)
- [ ] data_source Feld pro Record (F-07)

**QA-Deliverables:**
- [ ] tests/etl/test_load_tenders.py — Unit Tests fuer ETL (Randfaelle, Encoding, Duplikate)
- [ ] tests/utils/test_validate_tender.py — erweitert: >5% invalide = Abbruch testen
- [ ] Idempotenz-Test: Pipeline 2x laufen → gleiches Ergebnis, keine Duplikate
- [ ] RLS-Smoke-Test: Script das mit Anon-Key testet (nur Aggregate lesbar)
- [ ] Entity-Resolution-Stichprobe: 50 Matches manuell, Precision/Recall dokumentiert
- [ ] Quarantaene-Analyse: Warum wurden Records abgelehnt? Systematische Muster?

**Go/No-Go (Gate G2):** Alle Records aus Phase 1b in Supabase geladen. validate_tender() laeuft, <5% Quarantaene-Rate. RLS-Test: Anon-Key kann nur Aggregate lesen. Idempotenz-Test bestanden.

---

### Phase 3: Kern-Indikatoren (2-3 Wochen)

**Indikatoren in Reihenfolge der Umsetzbarkeit:**

| Woche | Indikatoren | Abhaengigkeit |
|---|---|---|
| 1 | Single Bidder (+ CPV-Z-Score), Verfahrenswechsel, Keine Bekanntmachung | Nur tenders-Tabelle |
| 2 | Kurze Fristen (+ Mindestfristen), Preisanomalien | estimated_value-Abdeckung pruefen |
| 3 | Repeat Winner (+ Marktnormalisierung), Auftragssplitting, Vertragsnachtraege | Braucht awards + organizations |

**Deliverables:**
- [ ] scripts/scoring/indicators/ — ein Modul pro Indikator
- [ ] scripts/scoring/composite.py — Gleichgewichtung + Coverage-Metrik
- [ ] config/scoring_v1.yaml — externalisierte Konfiguration (F-17)
- [ ] Scoring-Versionierung: is_current + superseded_by (F-18)
- [ ] notebooks/03_scoring_validation.ipynb — Ergebnis-Verteilungen, Sanity Checks
- [ ] Coverage-Metrik pro Score (F-19): Score mit <50% Coverage = "nicht belastbar"

**QA-Deliverables:**
- [ ] tests/scoring/test_indicators.py — Unit Tests pro Indikator (bekannte Inputs/Outputs, Nullen, Extremwerte)
- [ ] tests/scoring/test_composite.py — Bekannte-Ergebnis-Test mit synthetischem Mini-Datensatz (10 Records, handberechnet)
- [ ] Korrelations-Matrix: Indikatoren untereinander (r > 0.8 = Redundanz pruefen)
- [ ] Verteilungs-Sanity: Histogramm nicht bimodal, nicht >80% auf einem Wert
- [ ] Scoring-Config-Freeze: config/scoring_v1.yaml waehrend Analyse-Runde unveraendert (Git-Hash dokumentiert)
- [ ] Multiple-Testing-Korrektur: Bonferroni bei >3 gleichzeitigen Tests

**Go/No-Go (Gate G3):** Mindestens 5 Indikatoren berechnet. Score-Verteilung ist nicht bimodal/degeneriert. Stichprobe von 20 hohen Scores manuell plausibel. Alle Unit Tests gruen.

---

### Phase 4: Validierung + Ergebnis-Report (1-2 Wochen)

**Deliverables:**
- [ ] Temporal-Baseline: COVID als Kontextvariable (F-20)
- [ ] notebooks/04_ergebnis_report.ipynb — Top-50 Cases manuell reviewen
- [ ] docs/deliverables/integritaetsanalyse-cpv45-de.md — Hauptergebnis
- [ ] Pflicht-Disclaimer auf jedem Output (F-03)
- [ ] Pseudonymisierung: Einzelunternehmer-Namen gehasht (F-13)

**QA-Deliverables:**
- [ ] Top-50 Manual Review: Jeder Case mit Begruendung (plausibel / erklaerbar / auffaellig)
- [ ] False-Positive-Rate: Aus Manual Review berechnet und dokumentiert
- [ ] Anonymisierungs-Audit: Automatisiert + manuell pruefen — kein Output enthaelt Namen
- [ ] Limitations-Checklist: Jedes Finding aus Adversarial Review im Report adressiert?
- [ ] Peer-Review-Simulation: Fachfremde Person liest Report → Versteht Methodik? Falsche Schluesse?
- [ ] docs/deliverables/methodik.md — Alle Entscheidungen mit Begruendung (Reproduzierbarkeit)

**Go/No-Go (Gate G4):** False-Positive-Rate geschaetzt und dokumentiert. Anonymisierungs-Audit bestanden. Report ist oeffentlichkeitsfaehig (Disclaimer, keine Tatsachenbehauptungen, Methodik offengelegt). Limitations-Checklist komplett.

---

### Phase 5: Dashboard (OPTIONAL, spaeter)

Nur wenn Phase 4 abgeschlossen und Ergebnisse oeffentlichkeitsfaehig sind.

- Next.js 15 + shadcn/ui + Tailwind v4
- Gestuftes Zugangsmodell (F-23)
- Widerspruchsverfahren (F-24)
- Score-Dekomposition (F-25)

---

## 5a. Qualitaetssicherung & Test-Strategie

### Leitprinzip

**Lieber langsamer, dafuer wasserdicht.** Jede Phase hat ein QA-Gate, das bestanden werden muss, bevor die naechste Phase beginnt. Fehler in fruehen Phasen (Daten, Methodik) propagieren durch das gesamte Projekt und sind spaeter kaum noch korrigierbar.

### Vier QA-Saeulen

| Saeule | Was | Wie | Wann |
|--------|-----|-----|------|
| **1. Daten-Integritaet** | Sind die Daten vollstaendig, korrekt und nachvollziehbar? | SHA-256 Hashes, Pydantic-Schemas, Null-Checks, Plausibilitaetspruefungen | Jeder Daten-Import |
| **2. Reproduzierbarkeit** | Kann jemand anders dasselbe Ergebnis erhalten? | Random Seeds fixiert, Notebooks von oben nach unten ausfuehrbar, alle Parameter in Config | Jede Analyse |
| **3. Statistische Robustheit** | Sind die Ergebnisse stabil, nicht zufaellig? | Sensitivitaetsanalysen, Konfidenzintervalle, Multiple-Testing-Korrektur (Bonferroni), Pre-Analysis-Plan | Jede statistische Aussage |
| **4. Code-Qualitaet** | Ist der Code korrekt, lesbar, wartbar? | Unit Tests (pytest), Type Hints, Black + Ruff, Code Review vor Merge | Jeder Commit |

### Test-Pyramide

```
                    ┌─────────────────┐
                    │  Manuelle Review │  ← Top-50 Cases, Stichproben, Plausibilitaet
                    ├─────────────────┤
                │   Integration Tests   │  ← ETL Pipeline End-to-End, Scoring Pipeline
                ├───────────────────────┤
            │      Unit Tests (pytest)      │  ← Jede Funktion, jeder Indikator
            ├───────────────────────────────┤
        │      Daten-Validierung (Pydantic)     │  ← Schema, Typen, Wertebereiche
        ├───────────────────────────────────────┤
    │         Statische Analyse (Ruff + mypy)       │  ← Linting, Type Checking
    └───────────────────────────────────────────────┘
```

### Konkrete QA-Massnahmen pro Phase

#### Phase 1a: Daten + Bunching

| Massnahme | Beschreibung | Artefakt |
|-----------|-------------|----------|
| **Pre-Analysis-Plan** | VOR der Analyse: Hypothesen, Tests, Schwellenwerte, erwartete Effektstaerke festlegen. Verhindert p-Hacking und nachtraegliches Anpassen. | docs/deliverables/pre-analysis-plan-bunching.md |
| **Daten-Checksums** | SHA-256 nach Download, in Git versioniert | data/checksums.sha256 |
| **Schema-Validierung** | Pydantic-Model fuer TED-Records: Pflichtfelder, Typen, Wertebereiche | scripts/utils/schemas.py + tests/ |
| **Null-Report** | Automatischer Report: Welche Felder fehlen wie oft? Threshold: >30% null = Warning, >70% = Feld nicht nutzbar | Im Notebook dokumentiert |
| **Plausibilitaets-Checks** | estimated_value > 0? award_date nach publication_date? CPV beginnt mit "45"? Land = "DE"? | scripts/utils/validate_tender.py + tests/ |
| **Bandbreiten-Sensitivitaet** | 3 Fenstergroessen (±5%, ±10%, ±20%) — Ergebnis muss in mindestens 2 von 3 konsistent sein | Im Notebook |
| **MwSt.-Robustheit** | Analyse mit und ohne ±19% Korrektur, Differenz dokumentieren | Im Notebook |
| **Reproduzierbarkeits-Test** | Notebook laeuft "Restart Kernel & Run All" fehlerfrei durch | CI-Check oder manuell |

#### Phase 1b: EDA + Datenqualitaet

| Massnahme | Beschreibung | Artefakt |
|-----------|-------------|----------|
| **Coverage-Matrix** | Automatisiert: Pro Feld und Periode: % non-null, Min/Max/Median | notebooks/02_eda + Report |
| **Duplikat-Pruefung** | Gleiche notice_id oder tender_id mehrfach? Deduplizierungs-Logik dokumentieren | Script + Test |
| **Ausreisser-Analyse** | estimated_value / award_value Ratio: Werte >10x oder <0.1x flaggen | Im Notebook |
| **Zeitreihen-Konsistenz** | Keine Luecken in Monats-Aggregaten? eForms-Bruch Nov 2022 sichtbar? | Im Notebook |
| **Vergleich TED vs. OpenTender** | Stichprobe 100 Records: Stimmen Felder ueberein? Systematische Abweichungen? | Dokumentiert im Report |

#### Phase 2: ETL + DB

| Massnahme | Beschreibung | Artefakt |
|-----------|-------------|----------|
| **Eingangsvalidierung** | validate_tender() vor jedem DB-Import. >5% invalide = Pipeline-Abbruch | scripts/utils/validate_tender.py |
| **Quarantaene-Tabelle** | Invalide Records nicht verwerfen, sondern in quarantine_records mit Grund speichern | DB-Schema |
| **Idempotenz-Test** | Pipeline 2x laufen lassen → gleiches Ergebnis, keine Duplikate | Integration Test |
| **Audit-Trail** | pipeline_runs: Zeitstempel, Record-Count, Fehler-Count, Config-Version | DB-Schema |
| **Entity-Resolution-Validierung** | Stichprobe 50 Organisations-Matches manuell pruefen: Precision + Recall schaetzen | Dokumentiert |
| **RLS-Smoke-Test** | Mit Anon-Key: Kann nur Aggregate lesen? Einzeldaten blockiert? | Test-Script |

#### Phase 3: Scoring

| Massnahme | Beschreibung | Artefakt |
|-----------|-------------|----------|
| **Unit Tests pro Indikator** | Jeder Indikator hat eigene Tests mit bekannten Inputs/Outputs (Randfaelle, Nullen, Extremwerte) | tests/scoring/test_indicators.py |
| **Bekannte-Ergebnis-Test** | Synthetischer Mini-Datensatz (10 Records) mit handberechneten erwarteten Scores | tests/scoring/test_composite.py |
| **Verteilungs-Sanity-Check** | Score-Histogramm: Nicht bimodal, nicht >80% auf einem Wert, nicht alle gleich | Im Notebook |
| **Korrelations-Matrix** | Indikatoren untereinander: r > 0.8 = Redundanz pruefen | Im Notebook |
| **Multiple-Testing-Korrektur** | Bonferroni bei >3 gleichzeitigen Hypothesentests. Dokumentiert im Pre-Analysis-Plan | Report |
| **Scoring-Config-Freeze** | config/scoring_v1.yaml darf waehrend einer Analyse-Runde NICHT geaendert werden. Neue Version = neuer Run | Git-versioniert |

#### Phase 4: Validierung

| Massnahme | Beschreibung | Artefakt |
|-----------|-------------|----------|
| **Top-50 Manual Review** | Die 50 hoechsten Scores manuell auf Plausibilitaet pruefen: Kennen wir den Fall? Gibt es eine harmlose Erklaerung? | Dokumentiert im Report |
| **False-Positive-Schaetzung** | Aus Manual Review: Wie viele der Top-50 haben plausible Erklaerung? → FP-Rate | Report |
| **Anonymisierungs-Audit** | Automatisiert pruefen: Kein Output-Dokument enthaelt Organisationsnamen, GF-Namen oder identifizierbare Einzelfaelle | Script + manuell |
| **Peer-Review-Simulation** | Ergebnis-Report einer fachfremden Person geben: Versteht sie die Methodik? Zieht sie falsche Schluesse? | Feedback dokumentiert |
| **Limitations-Vollstaendigkeit** | Jede bekannte Limitation aus Adversarial Review im Report adressiert? Checklist durchgehen | Checklist |

### Dokumentations-Strategie

Ja, Dokumentation ist durchgaengig vorgesehen:

| Typ | Pfad | Zweck |
|-----|------|-------|
| **Pre-Analysis-Plan** | docs/deliverables/pre-analysis-plan-bunching.md | Hypothesen + Tests VOR Analyse festlegen |
| **Bunching-Report** | docs/deliverables/schwellenwert-bunching-report.md | Ergebnis Quick Win (anonymisiert) |
| **Datenqualitaets-Report** | docs/deliverables/datenqualitaets-report-cpv45-de.md | Feldabdeckung, Limitationen |
| **Integritaetsanalyse-Report** | docs/deliverables/integritaetsanalyse-cpv45-de.md | Hauptergebnis (anonymisiert) |
| **Methodik-Dokumentation** | docs/deliverables/methodik.md | Reproduzierbar: Alle Entscheidungen mit Begruendung |
| **Adversarial Reviews** | docs/review/ | Alle Review-Findings + Massnahmen (bereits vorhanden) |
| **Scoring-Config** | config/scoring_v1.yaml | Alle Parameter externalisiert, versioniert |
| **Pipeline-Logs** | logs/ (JSON Lines, nicht in Git) | Jeder ETL/Scoring-Run protokolliert |
| **Checksums** | data/checksums.sha256 | Rohdaten-Integritaet nachweisbar |

### QA-Gates (MUSS bestanden werden)

| Gate | Phase | Kriterium | Bei Nicht-Bestehen |
|------|-------|-----------|-------------------|
| **G0** | 0→1a | Alle Imports laufen, Config valide | Setup fixen |
| **G1a** | 1a→1b | ≥300 Records im Analysefenster, Notebook laeuft durch, Pre-Analysis-Plan geschrieben | Scope anpassen oder Datenquelle wechseln |
| **G1b** | 1b→2 | ≥4 Indikatoren haben >60% Abdeckung, Datenqualitaets-Report fertig | CPV oder Zeitraum erweitern |
| **G2** | 2→3 | validate_tender() <5% Quarantaene, RLS funktioniert, Audit-Trail befuellt | ETL-Pipeline debuggen |
| **G3** | 3→4 | ≥5 Indikatoren berechnet, Scores nicht degeneriert, 20 Stichproben plausibel | Indikatoren anpassen |
| **G4** | 4→Publikation | FP-Rate geschaetzt, Anonymisierungs-Audit bestanden, Limitations komplett | Nachbessern, ggf. Scope reduzieren |

---

## 6. Offene Entscheidungen (VOR Implementierung klaeren)

### Bereits entschieden

| # | Entscheidung | Wahl | Grund |
|---|---|---|---|
| E-01 | Python-Version | **3.12** | Paket-Kompatibilitaet (T-09) |
| E-03 | Supabase wann? | **Lokal bis Phase 4/5** | Kostenersparnis, kein Lock-in |
| E-05 | great-expectations | **Raus** | Overkill, eigene Validierung |
| E-06 | Kalibrierung | **Bundesweit im MVP** | Laenderspezifisch spaeter |

### Noch offen

| # | Entscheidung | Optionen | Empfehlung | Wann |
|---|---|---|---|---|
| E-02 | **Datenquelle Quick Win** | TED CSV (data.europa.eu) vs. TED API vs. OpenTender | **TED CSV zuerst pruefen** (10 min) | Phase 0 |
| E-04 | **OpenTender fuer Validierung?** | Ja (Zwei-Datensatz-Strategie) vs. Nein | Ja, strikt getrennt (data_source Feld) | Phase 1b |
| E-07 | **Organisationsform** | Privatperson vs. e.V. vs. Uni-Anbindung | **Uni-Anbindung pruefen** (staerkste Forschungsfreiheit) | Vor SSRN |
| E-08 | **Pseudonymisierungs-Strategie** | SHA-256 Hash vs. k-Anonymitaet vs. Aggregation-only | **Aggregation fuer oeffentlich, Hash fuer intern** | Phase 1a |
| E-09 | **DSGVO-Interessenabwaegung** | Selbst erstellen vs. Anwalt | **Selbst erstellen, Anwalt vor Go-Live** | Phase 0 |

---

## 7. Parking Lot (kommt spaeter)

| Thema | Fruehester Zeitpunkt | Abhaengigkeit |
|---|---|---|
| **Netzwerkanalyse** (bipartite Graphen, GraphSAGE) | Nach Phase 3 | Entity Resolution muss sauber sein |
| **Kollusionserkennung** (Imhof Bid-Rotation-Screens) | Nach Phase 3 | Braucht Bieter-Daten (nur ~13% in TED) |
| **Copy-Paste-Specs** (Embedding-Similarity) | Nach Phase 2 | OpenAI DPA + Embeddings |
| **Transparenzregister-Verknuepfung** | Phase 5+ | Akkreditierungspflicht, API-Zugang beantragen |
| **Unterschwellenvergaben** | Phase 5+ | 16 Laenderplattformen scrapen |
| **Vergabekammer-Ground-Truth** | Phase 4+ | ibr-online.de scrapen, NLP |
| **Dashboard** (Next.js) | Phase 5 | Ergebnisse muessen oeffentlichkeitsfaehig sein |
| **Rechtsberatung** (Medienrecht + DSFA) | Vor Go-Live | Extern, Budget einplanen |
| **EU AI Act Nicht-Einstufung** | Vor Go-Live | Art. 6(4) Dokumentation |
| **Forschungskooperation** (ZEW, Uni) | Jederzeit | Staerkt Forschungsfreiheit |
| **Kosten-Nutzen-Bilanz Vergaberecht** | Phase 4+ | Braucht Verwaltungsprozessdaten (nicht in TED), eigene Forschungsluecke |
| **Destatis GENESIS-Online Integration** | Phase 2+ | Unterschwellen-Kontext, 195k Auftraege/Jahr |
| **ibr-online.de Vergabekammer-Entscheidungen** | Phase 4+ | Ground Truth fuer Scoring-Validierung, 136k Texte |

---

## 8. Risiko-Register

| Risiko | Wahrscheinlichkeit | Impact | Mitigation | Review |
|---|---|---|---|---|
| **TED Selektions-Bias** (nur Oberschwellenvergaben) | Sicher | Hoch | Als Design-Beschraenkung dokumentieren, Fragestellung anpassen | M-02 |
| **Datenvolumen zu klein** (8-15k statt 60-80k) | Hoch | Mittel | Vorab-Zaehlung, Go/No-Go auf Analysefenster | T-03 |
| **MwSt.-Inkonsistenz** verfaelscht Bunching | Mittel | Hoch | Robustheitspruefung ±19%, als Limitation dokumentieren | M-04 |
| **eForms-Datenbruch** Nov. 2022 | Sicher | Mittel | Schema-Version als Feld, Periode-Dummies | T-06 |
| TED-Feldabdeckung zu lueckenhaft fuer Indikatoren | Mittel | Hoch | Coverage-Check in Phase 1b, Go/No-Go | T-05 |
| Scoring produziert False Positives | Hoch | Hoch | Disclaimer, Coverage-Metrik, kein Schwellenwert | — |
| **Einzelfall-Klagen** trotz Systemanalyse-Framing | Niedrig | Sehr hoch | Anonymisierung, kein Ranking, Rechtsberatung | L-01 |
| **Medien-Kontrollverlust** (Einzelfall-Narrative) | Mittel | Sehr hoch | Daten-Nutzungsvertrag, kein Rohdaten-Zugang | L-03 |
| **Persoenliche Haftung** ohne Organisationsform | Mittel | Sehr hoch | Uni-Anbindung oder e.V. vor SSRN | L-14 |
| OpenTender-Lizenzinfektion (CC BY-NC-SA) | Niedrig | Hoch | Strikte Trennung, data_source Feld | — |
| UWG-Abmahnung bei Veroeffentlichung | Niedrig | Sehr hoch | Terminologie, Disclaimer, Rechtsberatung vor Go-Live | — |

---

## 9. Zeitleiste (Gesamtuebersicht)

```
Woche 1:   [Phase 0 + 1a] Setup + Daten beschaffen + Vorab-Zaehlung
Woche 2:   [Phase 1a]     Bunching-Analyse + Robustheitspruefungen
Woche 3:   [Phase 1b]     Vollstaendige EDA + Datenqualitaets-Report
Woche 4:   [Phase 1b/2]   Coverage-Matrix + lokal DB (SQLite/Parquet)
Woche 5:   [Phase 2]      ETL-Pipeline + Entity Resolution + Validierung
Woche 6:   [Phase 3]      Indikatoren 1-3 (Single Bidder, Verfahren, Bekanntmachung)
Woche 7:   [Phase 3]      Indikatoren 4-5 (Fristen, Preise)
Woche 8:   [Phase 3]      Indikatoren 6-8 (Repeat Winner, Splitting, Nachtraege)
Woche 9:   [Phase 4]      Validierung + Ergebnis-Report (anonymisiert)
Woche 10+: [Phase 5]      Dashboard (optional) / SSRN Working Paper
```

**SSRN-Einreichung:** Fruehestens nach Phase 1b (Woche 3-4), NICHT nach Phase 1a. Robustheitspruefungen und Sensitivitaetsanalysen muessen abgeschlossen sein.

---

## Anhang: Geaenderte Projekt-Annahmen (vs. Handover)

| Thema | Alt (Handover) | Neu (v2) | Grund |
|---|---|---|---|
| Datenquelle | OpenTender primaer | **TED API primaer** | CC BY 4.0 vs. CC BY-NC-SA |
| Gewichtung | Manuelle Gewichte (0.25/0.15/...) | **Gleichgewichtung** | DIGIWHIST-Standard, Adversarial Review |
| Indikatoren | 9 (inkl. Fehlende Felder) | **8** (Fehlende Felder raus) | Datenqualitaets-Bias |
| Schwellenwert | Top 5% = High Risk | **Kein fester Schwellenwert** | Willkuerlich, keine Evidenz |
| Terminologie | Red Flag Score | **Integritaets-Indikator** | UWG/BGB-Risiko |
| DB-Tabelle | red_flag_scores | **integrity_scores** | Konsistenz |
| Scoring-Config | Hardcoded | **config/scoring_v1.yaml** (externalisiert) | Versionierung, Audit-Trail |
| Dashboard | Phase 4 (frueh) | **Phase 5 (optional)** | Erst Ergebnisse validieren |
| Datenqualitaet | Coverage-Metrik | **Eigenes Deliverable** | Forschungsrecherche |
| Quick Win | Nicht vorgesehen | **Schwellenwert-Bunching** | Sofort vorzeigbar |
| Framing | Integritaetsanalyse (technisch) | **Systemanalyse** (Anreizstruktur des Vergaberechts) | Staerker fuer Medien + Policy |
| Zielgruppe | Akademisch | **Akademisch + Journalismus + Policy** | Breitere Wirkung |
| DB Phase 1-3 | Supabase ab Phase 2 | **Lokal (Parquet/SQLite)** | Kostenersparnis, kein Lock-in |
| great-expectations | Eingeplant | **Entfernt** | Overkill, eigene Validierung |
