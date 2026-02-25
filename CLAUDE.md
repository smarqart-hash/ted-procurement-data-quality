# OSINT Vergabe — Projekt-Konventionen

## Projektzweck

OSINT-Plattform zur Analyse historischer EU-Vergabedaten auf statistische Auffaelligkeiten.
Fokus: Deutsche Bauauftraege (CPV 45), Zeitraum 2018–2023.

**WICHTIG: Terminologie-Regeln (aus Adversarial Review)**
- NIEMALS "Korruption", "Betrug", "Verdacht" in Code, UI oder Docs
- IMMER "Integritaets-Indikator", "statistische Auffaelligkeit", "Indikatorendichte"
- Score = Werturteil, KEINE Tatsachenbehauptung

## Scope-Entscheidung

- **Sektor:** CPV 45 (Bauarbeiten) — hoechstes Forschungsinteresse
- **Zeitraum:** 2018–2023 (Pre-COVID Baseline + COVID + Normalisierung)
- **Geografie:** Deutschland bundesweit
- **Primaere Datenquelle:** TED API (CC BY 4.0) — keine NC-Beschraenkung
- **Sekundaer:** OpenTender.eu (CC BY-NC-SA 4.0) — nur fuer EDA/Validierung
- **data_source Feld PFLICHT** pro Record (Lizenz-Tracking)

## Projektstruktur

```
notebooks/          — Jupyter Notebooks (Exploration, Analyse)
scripts/etl/        — ETL-Pipeline (CSV → Supabase)
scripts/scoring/    — Integritaets-Indikatoren + Index
scripts/utils/      — Integrity-Checks, Audit, Anonymisierung
config/             — Scoring-Config (YAML), Changelog
dashboard/          — Next.js Frontend (Phase 4)
data/raw/           — Rohdaten (NICHT in Git, SHA-256 gehasht)
data/processed/     — Verarbeitete Daten (NICHT in Git)
docs/plans/         — Design-Dokumente, Plaene
docs/research/      — Vorrecherche (APIs, Wettbewerber)
docs/review/        — Adversarial Reviews (Legal, Methodik, Ethik, Technik)
docs/legal/         — DSGVO-Dokumentation, Interessenabwaegung
logs/               — Pipeline-Logs (JSON Lines, NICHT in Git)
```

## Tech Stack

- **Python 3.11+** — ETL, Scoring, ML (pandas, scikit-learn, networkx)
- **pip-tools** — Dependency Management (requirements.in → pip-compile --generate-hashes)
- **Jupyter** — Explorative Analyse
- **Supabase** — PostgreSQL + pgvector (EU Frankfurt, RLS PFLICHT)
- **OpenAI** — text-embedding-3-small (DPA erforderlich, Personendaten vorher entfernen)
- **Next.js 15** — Dashboard (Phase 4)

## Code-Konventionen

- Kommentare: Deutsch
- Variablen/Funktionen: Englisch
- Commit Messages: Englisch, Conventional Commits
- Python: Black + Ruff
- Immutable Patterns bevorzugen

## Scoring-Methodik (aus Adversarial Review)

### Kern-Indikatoren (gleichgewichtet, validiert)

1. Single Bidder — MIT CPV-Normalisierung (Z-Score)
2. Kurze Fristen — inkl. gesetzliche Mindestfristen
3. Verfahrenswechsel — abgestuft (Open=0, Restricted=0.3, Negotiated=0.7, Direct=1.0)
4. Repeat Winner — MIT Marktnormalisierung
5. Preisanomalien — nur wenn estimated_value vorhanden + plausibel
6. Auftragssplitting — Zeitfenster + Naehe zum Schwellenwert
7. Keine Bekanntmachung — NEU (DIGIWHIST CRI-Kernindikator)
8. Vertragsnachtraege — NEU (Decarolis 2022, OCP 2024)

### Experimentell (NICHT im Kern-Score)

- Copy-Paste-Specs (Embedding-Similarity) — erst nach empirischer Kalibrierung
- Netzwerk-Cluster (Betweenness) — erst nach bipartiter Modellierung

### Entfernt

- ~~Fehlende Felder~~ → separate Transparenz-Dimension (Datenqualitaets-Bias)

### Score-Regeln

- Gleichgewichtung (wie DIGIWHIST/Fazekas)
- KEIN fester Perzentil-Schwellenwert (kein "Top 5% = High Risk")
- Kontinuierlicher Score + relative Kategorien innerhalb CPV-Gruppen
- Coverage-Metrik: Wie viele Indikatoren berechenbar? Score mit Coverage < 50% = "nicht belastbar"
- Temporal-Baseline: Rollierender Median, COVID als Kontextvariable

## Security-Anforderungen (aus Adversarial Review)

- **Rohdaten-Hashing:** SHA-256 nach Download → data/checksums.sha256 (in Git)
- **Eingangsvalidierung:** validate_tender() vor DB-Import, >5% invalide = Abbruch
- **Quarantaene:** Invalide Records → quarantine_records Tabelle
- **Audit-Trail:** pipeline_runs Tabelle, Scoring-Provenance, JSON Lines Logs
- **Supabase RLS:** Von Anfang an. Service Key NUR in Backend-Scripts
- **Scoring-Config:** Externalisiert in config/scoring_v1.yaml (Git-versioniert)
- **Scoring-Versionierung:** is_current + superseded_by, alte Scores nie loeschen
- **OpenAI:** DPA abschliessen, Personendaten vor Embedding entfernen
- **Dependencies:** pip-compile --generate-hashes, pip-audit vor Commits

## Rechtliches (KRITISCH)

- **TED-Daten:** CC BY 4.0 — frei, nur Attribution noetig
- **OpenTender-Daten:** CC BY-NC-SA 4.0 → NUR nicht-kommerziell, ShareAlike-Pflicht
- **Lizenz-Infektion:** OpenTender-Daten "infizieren" via ShareAlike → data_source tracken
- **DSGVO:** Art. 6 Abs. 1 lit. f (berechtigtes Interesse) dokumentieren
- **Pseudonymisierung:** Einzelunternehmer-Namen hashen, GF-Namen nicht im Dashboard
- **UWG/BGB:** Score als Werturteil kennzeichnen, Methodik offenlegen
- **Vor Go-Live:** Fachanwalt Medienrecht + DSFA nach Art. 35 DSGVO
- **Disclaimer:** PFLICHT auf jeder Ausgabe (siehe docs/plans/2026-02-25-adversarial-review.md)

## Phasen

1. **Daten sammeln & verstehen** — Download, Hashing, EDA, Validierung, Datenqualitaet
2. **Supabase + Embeddings** — Schema + RLS, ETL + Audit-Trail, Entity Resolution, Embeddings
3. **Integritaets-Indikatoren** — 8 Kern-Indikatoren, Gleichgewichtung, CPV-Normalisierung
4. **Validierung & Dashboard** — Gestufter Zugang, Disclaimer, Widerspruchsverfahren, Dekomposition

## Referenz-Dokumente

- [Adversarial Review (Synthese)](docs/plans/2026-02-25-adversarial-review.md)
- [Phase 1 Design](docs/plans/2026-02-25-phase1-design.md)
- [Handover](docs/plans/2026-02-25-osint-vergabe-handover.md)
- [OSINT-Strategie](docs/research/20260225-eu-vergabe-apis/osint_vergabedaten_analyse.md)
