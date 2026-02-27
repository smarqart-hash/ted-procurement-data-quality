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
- **Upstream-Validierung:** DÖE OpenData API (oeffentlichevergabe.de) — eForms-DE ab Okt 2023
- **Sekundaer:** OpenTender.eu (CC BY-NC-SA 4.0) — nur fuer EDA/Validierung
- **Unterschwellen-Quellen (recherchiert):** Keine bundesweite historische Quelle fuer 2018–2023 verfuegbar
  - Vergabe.NRW: JSON-API mit Unterschwellen (dl-de/by-2-0), aber nur NRW
  - Destatis Vergabestatistik (GENESIS 79994): Record-Level nur via FDZ-Antrag
  - DÖE: Unterschwellen-Pflicht nur Bund, erst ab Okt 2023, eForms-UNS im Aufbau
  - Siehe `docs/research/2026-02-27-unterschwellen-datenquellen.md`
- **data_source Feld PFLICHT** pro Record (Lizenz-Tracking)

## Projektstruktur

```
notebooks/          — Jupyter Notebooks (Exploration, Analyse)
scripts/etl/        — ETL-Pipeline (CSV → Supabase)
scripts/scoring/    — Integritaets-Indikatoren + Index
scripts/analysis/   — Cluster, Deepdive, Lead-Investigation, Haertung
scripts/enrichment/ — TED-API-Client, Text-Similarity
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

## Qualitaetssicherung (PFLICHT)

- **Maximale Gruendlichkeit** — keine QS-Schritte ueberspringen
- Jedes Deliverable vor Abschluss verifizieren (Tests, Checks, Gates)
- Analysen: Robustheitschecks, Sensitivitaetsanalysen, Power-Analysen
- Pre-Analysis-Plans VOR Datenkontakt committen
- Gate-Kriterien explizit pruefen und dokumentieren
- Code: Linting (Black + Ruff), Tests, Review vor Commit
- Daten: Validierung, Checksums, Coverage-Pruefung

### Statistische Haertung (aus Adversarial Findings Review 2026-02-26)

- **Null-Hypothese PFLICHT:** Kein Finding ohne Gegenhypothese kommunizieren. Vor jeder Aussage "X ist auffaellig": Wie viele Treffer erwarten wir bei Zufall? (Permutationstest, Monte-Carlo, Bootstrap)
- **Multiple-Comparisons-Korrektur:** Bei regionalen/kategorialen Vergleichen (Bundeslaender, Staedte, CPV-Gruppen) immer Bonferroni oder Benjamini-Hochberg anwenden. "Das hoechste von 16" ist kein Befund.
- **Zirkularitaets-Check:** Wenn eine Analyse Merkmale sucht, die der Score bereits misst (z.B. Buyer-Supplier-Paare + ind_4_repeat_winner), Score OHNE den zirkulaeren Indikator neu berechnen.
- **Adversarial Review NACH JEDEM Analyse-Schritt**, nicht erst am Ende. Jedes Finding sofort gegen Base-Rate, Confounding und Ecological Fallacy pruefen.
- **Explorative Analyse ≠ konfirmatorische Aussage:** Cluster, Anomalien und Leads aus explorativer Analyse sind Hypothesen, die statistisch gehaertet werden muessen, bevor sie als Findings kommuniziert werden.

## Code-Konventionen

- Kommentare: Deutsch
- Variablen/Funktionen: Englisch
- Commit Messages: Englisch, Conventional Commits
- Python: Black + Ruff
- Immutable Patterns bevorzugen

## Scoring-Methodik (v1.2.0, aus Adversarial Review + Phase 4a Iteration + Deepdive-Findings)

### Kern-Indikatoren (7 Stueck, gleichgewichtet 1/7, validiert)

1. Single Bidder — CPV-Normalisierung (Z-Score), Temporal-Baseline (Halbjahres-Kohorten)
2. Kurze Fristen — inkl. gesetzliche Mindestfristen, Temporal-Baseline
3. Verfahrenstransparenz — Zusammenfuehrung Ind 3+7 via max() (r=0.840 Redundanz bestaetigt)
   - Verfahrenstyp: Open=0, Restricted=0.3, Negotiated=0.7, Direct=1.0
   - Keine Bekanntmachung: ID_TYPE != 3 (Modifications)
4. Repeat Winner — MIT Marktnormalisierung, Temporal-Baseline, Entity Resolution
5. Preisanomalien — nur wenn estimated_value vorhanden + plausibel, Temporal-Baseline, Platzhalter-Filter (min_value_eur)
6. Auftragssplitting — Zeitfenster + Naehe zum Schwellenwert, Entity Resolution, Platzhalter-Filter (min_value_eur)
   - **ANALYSE-BLOCKER:** TED = nur Oberschwelle. Echtes Splitting drueckt Auftraege UNTER den Schwellenwert → in TED unsichtbar. Splitting-Nachweis mit TED allein nicht moeglich. Recherche (2026-02-27): Keine bundesweite historische Unterschwellen-Quelle verfuegbar — Vergabe.NRW (nur NRW), Destatis FDZ (nur via Antrag), DÖE (erst ab 2023). Bunching-Proxy bleibt bester TED-seitiger Ansatz.
8. Vertragsnachtraege — Decarolis 2022, OCP 2024, Entity Resolution

### Aktive Erweiterungen (v1.2.0)

- **Entity Resolution:** Fuzzy-Matching (rapidfuzz, threshold=85) fuer Ind 4/6/8
- **Temporal-Baseline:** Halbjahres-Kohorten (YYYY-H1/H2) fuer Ind 1/2/4/5
- **COVID-Flag:** 2020-03 bis 2021-12 als Kontextvariable
- **Platzhalter-Filter (v1.2):** VALUE_EURO < 100 EUR → Ind 5 NaN, Ind 6 Score=0 (Datenartefakt-Hypothese)

### Experimentell (NICHT im Kern-Score)

- Copy-Paste-Specs (Embedding-Similarity) — erst nach empirischer Kalibrierung
- Netzwerk-Cluster (Betweenness) — erst nach bipartiter Modellierung

### Entfernt

- ~~Fehlende Felder~~ → separate Transparenz-Dimension (Datenqualitaets-Bias)
- ~~Ind 7 (Keine Bekanntmachung)~~ → zusammengefuehrt mit Ind 3 zu procedure_transparency

### Score-Regeln

- Gleichgewichtung (wie DIGIWHIST/Fazekas)
- KEIN fester Perzentil-Schwellenwert (kein "Top 5% = High Risk")
- Kontinuierlicher Score + relative Kategorien innerhalb CPV-Gruppen
- Coverage-Metrik: Wie viele Indikatoren berechenbar? Score mit Coverage < 50% = "nicht belastbar"
- Temporal-Baseline: Halbjahres-Kohorten, COVID als Kontextvariable
- Scoring-Config: `config/scoring_v1.2.yaml` (Git-versioniert)
- Platzhalter-Filter: min_value_eur=100 (VALUE_EURO < 100 = Datenartefakt-Hypothese)

## Security-Anforderungen (aus Adversarial Review)

- **Rohdaten-Hashing:** SHA-256 nach Download → data/checksums.sha256 (in Git)
- **Eingangsvalidierung:** validate_tender() vor DB-Import, >5% invalide = Abbruch
- **Quarantaene:** Invalide Records → quarantine_records Tabelle
- **Audit-Trail:** pipeline_runs Tabelle, Scoring-Provenance, JSON Lines Logs
- **Supabase RLS:** Von Anfang an. Service Key NUR in Backend-Scripts
- **Scoring-Config:** Externalisiert in config/scoring_v1.2.yaml (Git-versioniert)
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
3. **Integritaets-Indikatoren** — 7 Kern-Indikatoren (v1.2), Gleichgewichtung, CPV-Normalisierung
4. **Validierung & Dashboard** — Gestufter Zugang, Disclaimer, Widerspruchsverfahren, Dekomposition
   - Phase 4a (Scoring-Iteration): ABGESCHLOSSEN — Ind 3/7 Merge, Entity Resolution, Temporal-Baseline
   - Phase 4a (Cluster-Analyse): ABGESCHLOSSEN — OPE-Anomalien, Buyer-Supplier-Netzwerke, Splitting-Vertiefung, Regionale Haefung
   - Phase 4a (Deepdive): ABGESCHLOSSEN — Netzwerk-Graph, Regionale Dekomposition, OPE-Validierung, Temporal-Shifts, HHI
   - Phase 4a (Findings Review): ABGESCHLOSSEN — 2/7 Findings FALLEN (OPE-Paradox, Frankfurt), 3 WACKELN, 1 HAELT (Datenartefakt), 1 WACKELT schwach
   - Phase 4a (Stufe 2a — Lead-Investigation): ABGESCHLOSSEN — 7 Analyse-Funktionen, TED-Client, Text-Similarity, 264 Tests gruen
   - Phase 4a (Statistische Haertung): ABGESCHLOSSEN — Monte-Carlo, Bonferroni, Zirkularitaets-Check
     - Lead 1 (Splitting): **FAELLT** — 30 beobachtet vs 48.1 erwartet (p=1.0, Base-Rate-Artefakt)
     - Lead 2 (Bremen): **FAELLT** — Stadtstaaten-Benchmark zeigt Normalbereich (0.233 vs 0.235)
     - Lead 3 (Buyer-Supplier-Paare): 157/214 Paare halten ohne Zirkularitaet (29% dropped)
     - Lead 4 (Frankfurt): **FAELLT** — Bundesbank-Confounding bestaetigt
     - Lead 5 (Temporal-Shifts): Duenne Datenbasis
     - Lead 6 (OPE-Anomalien): 125/200 plausible, 20 Stichprobe mit TED-Links bereit
     - Regional: 9/19 NUTS2-Regionen signifikant nach Bonferroni (alpha=0.05)
   - Phase 4a (Full Sweep): ABGESCHLOSSEN — 9 Hypothesen, 5/6 Bonferroni-signifikant, aber nur H2+H4 praktisch relevant
     - H1 (Zentraleinkauf): **NICHT SIGNIFIKANT** (p=0.508)
     - H2 (Vergabekriterium): **HAELT** — Medium effect (0.124)
     - H3 (Losvergabe): Signifikant, negligible effect
     - H4 (Bietergemeinschaften): **CONFOUNDER** — Naiv 1.766, CEM-ATE -0.446 (74.8% Reduktion), ohne Platzhalter -0.260 (Kaskadenwirkung)
     - H5 (EU-Fonds): Differenziert — ind_1, 2, 6 signifikant
     - H6 (Rahmenvereinbarung): Signifikant, negligible effect (0.018)
     - H9 (Geographie): Signifikant, negligible effect (0.003)
     - ML: 4.929 IF-Anomalien, Discrepancy-Analyse zeigt komplementaeren Wert
     - Lead 3: 189/214 Paare halten nach Confounder-Bereinigung (88.3%)
   - Phase 4a (Paper-Preparation): ABGESCHLOSSEN — 4 Streams, alle Gates GO
     - Stream 1 (Laendervergleich): FR/IT/ES 0/150 Platzhalter vs DE 16.5% — deutsches Meldepraxis-Problem
     - Stream 2 (API-Stichprobe): 20/20 Input-Artefakt, Wilson CI [83.2%, 100%]
     - Stream 3 (ER-Validierung): Auto-Precision 93%, 1 FP in 100, manuelle Validierung OFFEN
     - Stream 4 (H4 Sensitivitaet): ATE -0.446 (mit PH) vs -0.260 (ohne), Conclusion STABIL
     - Gate-Review: 6/6 GO, 371 Tests gruen

## Referenz-Dokumente

- [Adversarial Review (Synthese)](docs/plans/2026-02-25-adversarial-review.md)
- [Phase 1 Design](docs/plans/2026-02-25-phase1-design.md)
- [Handover](docs/plans/2026-02-25-osint-vergabe-handover.md)
- [OSINT-Strategie](docs/research/20260225-eu-vergabe-apis/osint_vergabedaten_analyse.md)
- [Phase 4a Scoring-Iteration](docs/plans/2026-02-26-phase4a-scoring-iteration.md)
- [Phase 4a Implementation](docs/plans/2026-02-26-phase4a-implementation.md)
- [Phase 4a Cluster-Report](docs/plans/2026-02-26-phase4a-cluster-report.md)
- [Stufe 1 Desk Research](docs/plans/2026-02-26-stufe1-desk-research.md)
- [Phase 4a Deepdive-Report](docs/plans/2026-02-26-phase4a-deepdive-report.md)
- [Scoring v1.2 VALUE-Filter Plan](docs/plans/2026-02-26-scoring-v1.2-value-filter.md)
- [Adversarial Findings Review](docs/review/2026-02-26-adversarial-findings-review.md)
- [Lead-Investigation-Plan Stufe 2](docs/plans/2026-02-26-lead-investigation-plan.md)
- [Stufe 2a Implementation](docs/plans/2026-02-26-lead-investigation-stufe2a.md)
- [Haertungs-Ergebnisse](docs/review/2026-02-26-hardening-results.md)
- [Full Sweep Plan](docs/plans/2026-02-27-full-sweep-plan.md)
- [Full Sweep Ergebnisse](docs/review/2026-02-27-full-sweep-results.md)
- [Domain-Recherche Baubranche](docs/research/2026-02-27-baubranche-vergabetricks.md)
- [Assessment](docs/review/2026-02-27-assessment.md)
- [Datenqualitaet Erklaerung](docs/review/2026-02-27-datenqualitaet-erklaerung.md)
- [Lot-Notice Robustheitscheck](docs/review/2026-02-27-lot-notice-robustness-check.md)
- [Datenqualitaet Paper-Status](docs/review/2026-02-27-datenqualitaet-paper-status.md)
- [H4 Kausalanalyse Plan](docs/plans/2026-02-27-h4-causal-analysis.md)
- [Handover Datenqualitaet-Paper](docs/plans/2026-02-27-handover-datenqualitaet-paper.md)
- [Paper-Preparation Plan (4 Streams)](docs/plans/2026-02-27-paper-preparation-plan.md)
- [Laendervergleich Review](docs/review/2026-02-27-laendervergleich.md)
- [API-Stichprobe Review](docs/review/2026-02-27-api-stichprobe.md)
- [ER-Validierung Review](docs/review/2026-02-27-entity-resolution-validation.md)
- [Paper Gate Review](docs/review/2026-02-27-paper-gate-review.md)
- [DÖE Cross-Check (Upstream-Triangulation + §39 VgV)](docs/review/2026-02-27-doe-crosscheck.md)
- [Adversarial-Flanken Aufloesungen](docs/review/2026-02-27-adversarial-flanken.md)
- [Unterschwellen-Datenquellen Recherche](docs/research/2026-02-27-unterschwellen-datenquellen.md)
- [Wettbewerbsanalyse Machbarkeit](docs/research/2026-02-27-wettbewerbsanalyse-machbarkeit.md)
- [Intelligence-Produkte Plan (Vergabe-Monitor Schnittmenge)](docs/plans/2026-02-27-intelligence-products-plan.md)
