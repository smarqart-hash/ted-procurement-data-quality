# Adversarial Review: OSINT Vergabedaten-Analyse — Synthese

> **Datum:** 25.02.2026
> **Status:** DRAFT — kein Ersatz fuer Rechtsberatung
> **Scope:** 4 Review-Dimensionen, 54 Findings total
> **Reviews:** [01-legal](../review/01-legal-compliance.md) | [02-methodik](../review/02-methodik-wissenschaft.md) | [03-ethik](../review/03-ethik-reputation.md) | [04-technik](../review/04-technik-architektur.md)

---

## Severity-Uebersicht (alle Dimensionen)

| Severity | Legal | Methodik | Ethik | Technik | TOTAL |
|----------|-------|----------|-------|---------|-------|
| CRITICAL | 1 | 4 | 2 | 2 | **9** |
| HIGH | 3 | 8 | 4 | 4 | **19** |
| MEDIUM | 3 | 8 | 1 | 3 | **15** |
| LOW | 3 | 5 | 1 | 1 | **10** |

**9 CRITICAL Findings** muessen vor der Implementierung adressiert werden.

---

## Die 9 CRITICAL Findings (konsolidiert)

### 1. UWG Geschaeftsschaedigung (LC-05)
Red-Flag-Score + Firmenname = potenziell geschaeftsschaedigend nach §4 Nr. 1 UWG.
**→ Massnahme:** Score als "Integritaets-Indikator (Werturteil)" bezeichnen, Methodik offenlegen, Disclaimer auf JEDER Ausgabe.

### 2. Willkuerliche Gewichtung (MR-16)
Gewichtung (0.25/0.15/...) hat keine empirische Basis. DIGIWHIST nutzt Gleichgewichtung.
**→ Massnahme:** Gleichgewichtung wie Fazekas/DIGIWHIST verwenden. Wenn manuell: als "nicht empirisch validiert" deklarieren.

### 3. Keine CPV-Normalisierung (MR-10)
Single Bidder in Nischen-CPV ist normal. Ohne CPV-Baseline: massenhaft False Positives.
**→ Massnahme:** CPV-spezifische Baselines (Z-Scores relativ zum CPV-Median) berechnen.

### 4. Willkuerlicher 5%-Schwellenwert (MR-20)
"Top 5% = High Risk" — keine Studie belegt das. CRI ist ein kontinuierlicher Score.
**→ Massnahme:** Keinen festen Perzentil-Schwellenwert. Kontinuierlichen Score anzeigen, relative Kategorien innerhalb vergleichbarer Gruppen.

### 5. Regionaler Datenqualitaets-Bias (MR-13)
Schlechte IT → mehr fehlende Felder → hoeherer Score. Fehlende-Felder-Indikator verstaerkt Bias.
**→ Massnahme:** Fehlende-Felder aus Korruptionsscore entfernen. Separate Transparenz-Dimension.

### 6. Hohe False-Positive-Rate (ETH-01)
70-90% False Positives. 2.800-5.400 Firmen faelschlich als "High Risk".
**→ Massnahme:** Begriffswechsel zu "Integritaets-Indikatoren". Precision-Angabe bei jedem Score.

### 7. Rufschaedigung unschuldiger Unternehmen (ETH-02)
EuGH SCHUFA-Urteil: Scoring = automatisierte Einzelfallentscheidung (Art. 22 DSGVO).
**→ Massnahme:** Keine Namensnennung auf oeffentlicher Startseite. Gestuftes Zugangsmodell. Widerspruchsverfahren.

### 8. Supabase Service Key + fehlende RLS (SEC-03)
Service Key umgeht RLS. Ohne RLS: voller Lesezugriff fuer jeden mit Anon-Key.
**→ Massnahme:** RLS von Anfang an. Service Key nur in Backend-Scripts. Key-Trennung in .env.

### 9. Dependency Supply-Chain-Risiko (SEC-10)
requirements.txt mit `>=` ohne Lock-File. Kompromittiertes Update = Credential-Leak.
**→ Massnahme:** pip-compile mit --generate-hashes. Lock-File in Git.

---

## Konsolidierte Finetuning-Massnahmen

### SOFORT (vor jeder weiteren Entwicklung)

| # | Massnahme | Adressiert | Aufwand |
|---|-----------|------------|---------|
| F-01 | **Begriffswechsel**: "Red Flag Score" → "Integritaets-Indikator" | LC-05, ETH-01, ETH-02 | 1h |
| F-02 | **Dependency Lock**: requirements.txt → requirements.in + pip-compile --generate-hashes | SEC-10 | 1h |
| F-03 | **Pflicht-Disclaimer** Template erstellen | LC-05, LC-06, ETH-03 | 1h |
| F-04 | **CLAUDE.md + Projekt-Docs** mit Terminologie-Aenderung aktualisieren | alle | 1h |

### PHASE 1 (Daten sammeln)

| # | Massnahme | Adressiert | Aufwand |
|---|-----------|------------|---------|
| F-05 | **Rohdaten-Hashing**: SHA-256 nach Download, checksums.sha256 in Git | SEC-01 | 1h |
| F-06 | **Eingangsvalidierung**: validate_tender() vor DB-Import | SEC-07 | 4h |
| F-07 | **Datenherkunft tracken**: `data_source` Feld pro Record | LC-10 | 1h |

### PHASE 2 (Supabase + ETL)

| # | Massnahme | Adressiert | Aufwand |
|---|-----------|------------|---------|
| F-08 | **RLS + Key-Trennung** bei DB-Setup | SEC-03 | 2h |
| F-09 | **Audit-Trail**: pipeline_runs Tabelle + Scoring-Provenance | SEC-02 | 3h |
| F-10 | **OpenAI DPA** abschliessen + Personendaten vor Embedding entfernen | SEC-04 | 2h |
| F-11 | **Quarantaene-Tabelle** fuer invalide Records | SEC-07 | 2h |
| F-12 | **Backup-Strategie**: pg_dump + Offsite-Archivierung | SEC-09 | 2h |
| F-13 | **Pseudonymisierung**: Einzelunternehmer-Namen hashen | LC-03 | 3h |

### PHASE 3 (Scoring)

| # | Massnahme | Adressiert | Aufwand |
|---|-----------|------------|---------|
| F-14 | **Gleichgewichtung** statt willkuerlicher Gewichte | MR-16, MR-17 | 2h |
| F-15 | **CPV-Normalisierung**: Z-Scores relativ zum CPV-Median | MR-10, MR-14 | 4h |
| F-16 | **Indikator-Ueberarbeitung** (siehe Indikator-Matrix unten) | MR-03 bis MR-09 | 8h |
| F-17 | **Scoring-Config externalisieren**: scoring_v1.yaml | SEC-05 | 2h |
| F-18 | **Scoring-Versionierung**: is_current + superseded_by | SEC-06 | 2h |
| F-19 | **Coverage-Metrik**: Wie viele Indikatoren berechenbar? | MR-19 | 2h |
| F-20 | **Temporal-Baseline**: Rollierender Median, COVID-Korrektur | MR-12 | 3h |

### VOR GO-LIVE (Phase 4)

| # | Massnahme | Adressiert | Aufwand |
|---|-----------|------------|---------|
| F-21 | **Rechtsberatung**: Medienrecht + Datenschutz-Anwalt | LC-05, ETH-02 | extern |
| F-22 | **DSFA** (Datenschutz-Folgenabschaetzung) nach Art. 35 DSGVO | ETH-07, LC-04 | extern |
| F-23 | **Gestuftes Zugangsmodell**: Aggregate oeffentlich, Details nach Registrierung | ETH-04 | 8h |
| F-24 | **Widerspruchsverfahren** implementieren | ETH-02, ETH-07 | 4h |
| F-25 | **Score-Dekomposition** oeffentlich machen | ETH-09 | 2h |
| F-26 | **Nutzungsbedingungen** mit Missbrauchsverbot | ETH-05 | 2h |
| F-27 | **Sektor-Bias-Offenlegung** auf Dashboard | ETH-06 | 1h |

---

## Indikator-Matrix (ueberarbeitet)

### Kern-Score (validiert, gleichgewichtet)

| # | Indikator | Evidenz | Aenderung gegenueber Original |
|---|-----------|---------|-------------------------------|
| 1 | Single Bidder | Stark | + CPV-Normalisierung (Z-Score) |
| 2 | Kurze Fristen | Stark | + Gesetzliche Mindestfristen pruefen |
| 3 | Verfahrenswechsel | Stark | Differenziert: Open=0, Restricted=0.3, Negotiated=0.7, Direct=1.0 |
| 4 | Repeat Winner | Maessig | + Marktnormalisierung nach CPV-Segment |
| 5 | Preisanomalien | Stark | Nur wenn estimated_value vorhanden + plausibel |
| 6 | Auftragssplitting | Maessig | + Zeitfenster + Naehe zum Schwellenwert als Faktor |

### NEU aufnehmen

| # | Indikator | Evidenz | Quelle |
|---|-----------|---------|--------|
| 7 | Keine Bekanntmachung | Stark | DIGIWHIST CRI-Kernindikator |
| 8 | Vertragsnachtraege | Stark | Decarolis 2022, OCP 2024 |

### Experimentell (NICHT im Kern-Score)

| # | Indikator | Status | Bedingung fuer Aufnahme |
|---|-----------|--------|------------------------|
| E1 | Copy-Paste-Specs | Nicht validiert | Empirische Kalibrierung + CPV-Baseline |
| E2 | Netzwerk-Cluster | Vereinfacht | Multiple Metriken + bipartite Modellierung |

### Entfernt aus Score

| # | Indikator | Grund | Stattdessen |
|---|-----------|-------|-------------|
| ~~9~~ | ~~Fehlende Felder~~ | Datenqualitaets-Bias | Separate Transparenz-Dimension |

---

## Terminologie-Aenderungen (Pflicht)

| Alt | Neu | Grund |
|-----|-----|-------|
| Red Flag Score | Integritaets-Indikator | UWG + Ethik |
| High Risk | Erhoehte Indikatorendichte | False-Positive-Kommunikation |
| Korruptionsrisiko | Statistische Auffaelligkeit | Keine Tatsachenbehauptung |
| red_flag_scores (DB) | integrity_scores (DB) | Konsistenz |
| Composite Score | Integritaets-Index (II) | DIGIWHIST-Alignment |

---

## Lizenz-Strategie (ueberarbeitet)

| Entscheidung | Empfehlung | Grund |
|-------------|------------|-------|
| Primaere Datenquelle | **TED API** (CC BY 4.0) | Keine NC-Beschraenkung, kein ShareAlike |
| OpenTender-Daten | Nur fuer EDA/Validierung | CC BY-NC-SA "infiziert" Gesamtoutput |
| Projekt-Lizenz | CC BY-NC-SA 4.0 (solange OpenTender genutzt) | ShareAlike-Pflicht |
| Kommerzialisierung | Spaeter: Reiner TED-Datensatz aufbauen | NC-Klausel umgehen |
| data_source Feld | PFLICHT pro Record | Lizenz-Tracking |

---

## Pflicht-Disclaimer (Template)

```
METHODISCHER HINWEIS — Integritaets-Indikatoren

Die angezeigten Werte sind statistische Indikatoren, berechnet
aus oeffentlichen Vergabedaten. Sie messen die Haeufigkeit
bestimmter Auffaelligkeiten relativ zu vergleichbaren Vergaben.

WICHTIG:
- Ein hoher Indikator-Wert ist KEIN Beweis fuer Korruption
- Die Mehrheit der auffaelligen Faelle hat regulaere Ursachen
  (Monopolmaerkte, Spezialauftraege, Datenluecken)
- Dieser Score ist NICHT geeignet als Grundlage fuer rechtliche,
  geschaeftliche oder personelle Entscheidungen

Methodik: [URL]  |  Widerspruch: [URL]  |  Datenstand: [Datum]
Datenquelle: TED/OpenTender.eu (Government Transparency Institute)
```

Muss erscheinen auf: Jeder Dashboard-Seite, in jeder API-Response,
in jedem Export (CSV/PDF), als Wasserzeichen bei Screenshots.

---

## Audit-Trail-Architektur (Nachvollziehbarkeit)

```
Rohdaten-Download
  └─ SHA-256 Hash → data/checksums.sha256 (Git)
  └─ download_manifest.json (URL, Timestamp, Headers)

ETL-Pipeline
  └─ pipeline_runs (DB): Version, Config, Input-Hash, Status
  └─ validate_tender() → quarantine_records (invalide)
  └─ Transformation-Log (JSON Lines)

Scoring
  └─ scoring_v1.yaml (Git): Gewichte, Thresholds, Modell-Versionen
  └─ scoring_baselines (DB): CPV-Mediane pro Run eingefroren
  └─ integrity_scores.pipeline_run_id → pipeline_runs
  └─ integrity_scores.scoring_version → scoring_changelog

Dashboard
  └─ Zugangsprotokollierung (wer, wann, welche Daten)
  └─ Score-Dekomposition (Einzel-Indikatoren sichtbar)
  └─ Widerspruchslog (Anfrage, Bearbeitung, Ergebnis)
```

Jeder Score ist rueckfuehrbar auf:
Rohdaten (Hash) → ETL-Run (ID) → Scoring-Config (Version) → Einzel-Indikatoren

---

## Offene Fragen (vor Implementierung klaeren)

1. **Zugangsmodell**: Komplett oeffentlich oder gestufter Zugang? → Empfehlung: gestuft
2. **Forschungsanbindung**: Kooperation mit Universitaet? → Staerkt Forschungsfreiheit erheblich
3. **TED vs. OpenTender**: Primaerquelle wechseln? → Empfehlung: TED API als Primaerquelle
4. **EU AI Act**: Faellt das Scoring unter Hochrisiko-KI (ab 08/2026)? → Pruefen lassen
5. **Organisationsform**: e.V., Universitaetsprojekt, Privatperson? → Beeinflusst Haftung

---

## Naechste Schritte

1. **F-01 bis F-04 umsetzen** (Terminologie, Dependency Lock, Disclaimer, CLAUDE.md)
2. **Lizenz-Strategie entscheiden** (TED API als Primaerquelle?)
3. **Zugangsmodell entscheiden** (gestuft oder oeffentlich?)
4. **Dann Phase 1 starten** (Download + EDA)
