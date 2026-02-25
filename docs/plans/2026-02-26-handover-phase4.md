# Handover: OSINT Vergabedaten — Nach Phase 3

> **Stand:** 26.02.2026 — Phase 3 (Integritaets-Indikatoren) abgeschlossen
> **Naechste Phase:** Phase 4 (Validierung & Dashboard)

---

## Prompt (in neue Claude-Code-Instanz einfuegen)

```
Du uebernimmst ein laufendes Forschungsprojekt: OSINT-Plattform zur Analyse historischer EU-Vergabedaten auf statistische Auffaelligkeiten. Fokus: Deutsche Bauauftraege (CPV 45), 2018-2023.

WICHTIG: Lies ZUERST `CLAUDE.md` im Projekt-Root — dort stehen alle Konventionen, Terminologie-Regeln und Referenz-Dokumente.

## Was bereits erledigt ist

### Phase 1: Daten sammeln & verstehen (ABGESCHLOSSEN)

- TED Bulk-Download (CSV): 115.494 Records, CPV 45, Deutschland, 2018-2023
- Clean-Datensatz: `data/processed/ted_cpv45_de_2018_2023_clean.parquet`
- EDA-Notebook: `notebooks/02_eda.ipynb` (9 Figuren, Coverage-Analyse)
- Bunching-Analyse: `notebooks/01_schwellenwert_bunching.ipynb`
- Datenvalidierung: `scripts/utils/validate_tender.py` (Quarantaene-Logik)
- Schemas: `scripts/utils/schemas.py` (Zod-aehnlich fuer Python)
- 54 Tests gruen (Phase 1)

### Phase 2: ETL + Entity Resolution (TEILWEISE)

- Supabase-Schema: `scripts/etl/supabase_schema.sql` (RLS-Policies)
- ETL-Pipeline: `scripts/etl/load_to_db.py` (Transform-Funktionen)
- Entity Resolution: `scripts/utils/entity_resolution.py` (Name-Normalisierung + Fuzzy-Clustering)
- NICHT erledigt: Supabase-Upload, Embeddings (bewusst verschoben — Scoring laeuft auf Parquet)

### Phase 3: Integritaets-Indikatoren (ABGESCHLOSSEN — Gate G3 bestanden)

**Scoring-Pipeline:** `scripts/scoring/` mit 3 Modulen:

| Datei | Zweck |
|-------|-------|
| `config_loader.py` | YAML-Config laden, TED-Feld-Mapping |
| `indicators.py` | 8 Indikator-Funktionen |
| `compute_scores.py` | Notice-Aggregation, Composite Score, Parquet-Export |

**8 Kern-Indikatoren (gleichgewichtet, 0.125 je):**

| # | Indikator | Methode | Coverage | Mean |
|---|-----------|---------|----------|------|
| 1 | Single Bidder | CPV-normalisierter Perzentil-Rang | 89% | 0.499 |
| 2 | Kurze Vergabedauer | Z-Score innerhalb CPV+Verfahrensart | 89% | 0.469 |
| 3 | Verfahrenstyp | Abgestuft (OPE=0, AWP=1.0) | 100% | 0.030 |
| 4 | Repeat Winner | Buyer-Supplier-Paar CPV-normalisiert | 90% | 0.434 |
| 5 | Preisanomalie | Log-Z-Score VALUE_EURO in CPV+Jahr | 89% | 0.244 |
| 6 | Auftragssplitting | 60-Tage-Fenster, Proximity EU-Schwellenwert | 100% | 0.033 |
| 7 | Keine Bekanntmachung | Binaer (NOC/AWP) | 100% | 0.022 |
| 8 | Vertragsnachtraege | Buyer-Modification-Rate | 100% | 0.001 |

**Ergebnisse:**
- 98.563 Notices gescored (nach Lot→Notice Aggregation)
- Integrity Index: Mean=0.200, Median=0.195
- Coverage: 94.6% Mean, 100% reliable (>=50%)
- Sanity Checks: 5/5 bestanden (OPE < NOC, Single > Multi, Range 0-1)
- Output: `data/processed/integrity_scores.parquet`
- Validierung: `notebooks/03_scoring_validation.ipynb` (4 Figuren)
- Config: `config/scoring_v1.yaml`

**117 Tests gruen** (54 Phase 1 + 29 Scoring + 34 Utils)

### Bekannte Limitationen (aus Phase 3)

1. Entity Resolution NICHT im Scoring verwendet — Ind 4+6 unterschaetzen echte Raten
2. Ind 5 redesigned: Intra-CPV statt estimated/award Ratio (EST_VALUE nur 14% Coverage)
3. Ind 2 redesigned: Vergabedauer statt Bewerbungsfrist (DT_APPLICATIONS fehlt komplett)
4. Ind 7 ueberschneidet mit Ind 3 (beide procedure-basiert, aber unterschiedliche Granularitaet)
5. Ind 8 auf Buyer-Ebene: TED-Modifications haben eigene IDs, kein Matching mit Original-CAN
6. Keine Temporal-Baseline (rollierender Median noch nicht implementiert)
7. Experimentelle Indikatoren (Copy-Paste-Specs, Netzwerk-Cluster) NICHT implementiert

## Dein Auftrag: Phase 4 — Validierung & Dashboard

### 4a: Scoring-Iteration (optional, vor Dashboard)

- Temporal-Baseline: Rollierender Median, COVID als Kontextvariable
- Entity Resolution in Scoring integrieren (Ind 4 + 6 verbessern)
- Korrelation Ind 3/7 pruefen — evtl. zusammenfuehren oder Gewichte anpassen

### 4b: Dashboard (Next.js 15)

Lies `CLAUDE.md` Abschnitt "Frontend Design Standards" fuer Stack + Anti-Patterns.

**Minimum-Features:**
1. Integritaets-Explorer: Tabelle mit Filtern (Score, CPV, Jahr, Verfahrensart)
2. Notice-Detail: Alle 8 Indikator-Scores + Coverage + Dekomposition
3. Verteilungs-Dashboards: Histogramme, Zeitreihen (aus Notebook uebernehmen)
4. Disclaimer auf JEDER Seite (Werturteil, keine Tatsachenbehauptung)

**Gestufter Zugang (aus Adversarial Review):**
- Oeffentlich: Aggregierte Statistiken (kein Zugriff auf Einzeldaten)
- Registriert: Einzelne Notices, anonymisierte Buyer/Supplier
- Verifiziert (Journalist/Forscher): Volle Details + Export

**Datenquelle:** `data/processed/integrity_scores.parquet` — kein Supabase noetig fuer MVP.
Spaeter: Supabase fuer Multi-User, Auth, API.

### 4c: Widerspruchsverfahren

- Kontaktmoeglichkeit fuer betroffene Auftraggeber
- Erklaerung warum Score hoch ist (Indikator-Dekomposition)
- Korrektur-Moeglichkeit (z.B. "Dies ist ein Rahmenvertrag")

## Referenz-Dokumente (LESEN)

1. `CLAUDE.md` — Projekt-Konventionen (PFLICHT)
2. `docs/plans/2026-02-25-adversarial-review.md` — Legal, Methodik, Ethik, Technik Review
3. `docs/plans/2026-02-25-phase1-design.md` — Phase 1 Design-Entscheidungen
4. `docs/plans/2026-02-26-phase3-scoring.md` — Phase 3 Implementierungsplan (detailliert)
5. `config/scoring_v1.yaml` — Scoring-Konfiguration

## Projektstruktur

```
config/scoring_v1.yaml          — Scoring-Konfiguration (8 Indikatoren)
data/processed/
  ted_cpv45_de_2018_2023_clean.parquet  — 115.494 Clean Records
  integrity_scores.parquet              — 98.563 Notices gescored
notebooks/
  01_schwellenwert_bunching.ipynb       — Bunching-Analyse
  02_eda.ipynb                          — Explorative Datenanalyse
  03_scoring_validation.ipynb           — Scoring-Validierung
scripts/
  scoring/config_loader.py              — YAML Config + TED-Mapping
  scoring/indicators.py                 — 8 Indikator-Funktionen
  scoring/compute_scores.py             — Pipeline + Composite Score
  etl/load_to_db.py                     — ETL Transform-Funktionen
  utils/entity_resolution.py            — Name-Normalisierung + Clustering
  utils/validate_tender.py              — Eingangsvalidierung
  utils/schemas.py                      — TED-Record-Schema
tests/                                  — 117 Tests (alle gruen)
```

## Erste Aktion

Lies `CLAUDE.md`, dann `docs/plans/2026-02-25-adversarial-review.md`. Entscheide ob zuerst Scoring-Iteration (4a) oder direkt Dashboard (4b). Frage mich bei Unklarheiten.
```
