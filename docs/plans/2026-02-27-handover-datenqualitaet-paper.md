# Handover: Datenqualitaets-Paper + H4 Kausalanalyse

> **Datum:** 2026-02-27
> **Von:** Full-Sweep-Session
> **Fuer:** Naechste Claude-Instanz
> **Auftrag:** Plan erstellen und ausfuehren fuer (1) Paper-Vorbereitung Datenqualitaet, (2) H4 Kausalanalyse, mit QS-Massnahmen und Adversarial Checks

---

## Projektstatus

### Was ABGESCHLOSSEN ist

| Phase | Status | Tests | Key Commits |
|-------|--------|-------|-------------|
| Phase 1 (Daten & EDA) | DONE | Gate G1b: 8/8 GO | — |
| Phase 2a (Entity Resolution) | DONE | Gate G2a: 7/7 GO | 117 Tests |
| Phase 4a (Scoring v1.0→v1.2) | DONE | 197 Tests | Ind 3+7 Merge, VALUE-Filter |
| Phase 4a (Cluster-Analyse) | DONE | 150 Tests | 4 Analyse-Funktionen |
| Phase 4a (Deepdive) | DONE | 182 Tests | 9 Funktionen, 6 Figuren |
| Phase 4a (Findings Review) | DONE | — | 2/7 FALLEN, 1 HAELT |
| Phase 4a (Stufe 2a Lead-Investigation) | DONE | 264 Tests | 7 Funktionen, TED-Client |
| Phase 4a (Statistische Haertung) | DONE | 264 Tests | Monte-Carlo, Bonferroni |
| Phase 4a (Full Sweep) | DONE | **333 Tests** | 9 Hypothesen, IF, Notebook 08 |
| Lot-vs-Notice Robustheitscheck | DONE | — | Platzhalter-Hypothese gehaertet |
| Adversarial Review Datenqualitaet | DONE | — | 5 Reviewer-Gegenargumente |

### Aktueller Branch: `master` (333 Tests gruen)

---

## Was JETZT zu tun ist: Zwei Arbeitsstroeme

### Strom A: Datenqualitaets-Paper vorbereiten

**Ziel:** Die drei Pflicht-Robustheitschecks durchfuehren, die ein Journal-Reviewer verlangen wuerde, BEVOR ein Paper geschrieben wird.

**Kern-Dokumente die gelesen werden MUESSEN:**
- `docs/review/2026-02-27-datenqualitaet-paper-status.md` — Aktueller Stand, offene Flanken, Reviewer-Gegenargumente
- `docs/review/2026-02-27-datenqualitaet-erklaerung.md` — Ausfuehrliche verstaendliche Erklaerung der 5 Probleme
- `docs/review/2026-02-27-lot-notice-robustness-check.md` — Lot-Check (BESTANDEN)
- `docs/review/2026-02-27-assessment.md` — Gesamtbewertung mit Publizierfaehigkeitseinschaetzung

**Die 3 Pflicht-Checks:**

#### Check 1: Laendervergleich (KRITISCH — Reviewer-Kill-Frage)

Unsere 16,5% Platzhalter-Rate ist ohne Benchmark nicht einordbar. Ist das ein deutsches Problem oder ein TED-Problem?

**Ansatz:**
1. TED CSV Bulk-Download fuer Frankreich, Italien, Spanien (CPV 45, 2018-2023)
   - Download-URL: https://data.europa.eu/data/datasets/ted-csv (gleiche Quelle wie unsere DE-Daten)
   - Filter: CPV LIKE '45%', ISO_COUNTRY_CODE in (FR, IT, ES)
2. Gleiche Platzhalter-Metrik anwenden: VALUE_EURO < 100, Anteil 0.01/1.00
3. Lot-Struktur pruefen (Single-Lot vs Multi-Lot)
4. Ergebnis: Tabelle mit Platzhalter-Rate pro Land

**Erwartung (pre-registriert):**
- Wenn alle Laender ~15-20%: TED-Systemproblem → Paper-Story = "EU-weites Infrastrukturproblem"
- Wenn nur DE hoch: Meldepraxis-Problem → Paper-Story = "Deutsche Vergabestellen melden schlecht"
- Wenn DE niedrig vs andere: Unser Finding relativiert sich

**Output:** `docs/review/2026-02-27-laendervergleich.md` + Notebook-Section oder eigenes Notebook

#### Check 2: TED-API-Stichprobe (KRITISCH — Export-Artefakt vs Eingabe)

Die Frage: Sind die 0,01 EUR ein Eingabefehler der Vergabestelle oder ersetzt TED beim CSV-Export NULL durch 0,01?

**Ansatz:**
1. 20 Records mit VALUE_EURO = 0.01 aus unseren Daten waehlen (verschiedene Buyer, Jahre)
2. TED-API v3 (https://api.ted.europa.eu) oder TED-Website fuer diese Records abfragen
3. Pruefen: Zeigt die API/Website `null` (= Export-Artefakt) oder `0.01` (= Eingabe)?
4. Zusaetzlich: eForms-Notices von 2024 als Vergleich

**Bestehender TED-Client:** `scripts/enrichment/ted_fulltext.py` hat bereits einen TED-API-Client (fetch_notice_text). Kann erweitert werden.

**Output:** `docs/review/2026-02-27-api-stichprobe.md`

#### Check 3: Entity-Resolution-Validierung

39% "Duplikate" bei Threshold 85 — aber wie viele sind False Positives?

**Ansatz:**
1. 100 zufaellige Merge-Paare aus `data/processed/entity_mapping_buyers.parquet` + `entity_mapping_suppliers.parquet` ziehen
2. Manuelle Klassifikation: True Positive (echtes Duplikat) vs False Positive (verschiedene Organisationen)
3. Precision schaetzen: TP / (TP + FP)
4. Sensitivitaetsanalyse: Scoring bei Threshold 80/85/90/95 vergleichen, Top-Listen-Stabilitaet pruefen

**Output:** `docs/review/2026-02-27-entity-resolution-validation.md`

### Strom B: H4 Kausalanalyse (Bietergemeinschaften)

**Ziel:** Klaeren ob der Bietergemeinschafts-Effekt (30% weniger Angebote) kausal ist oder durch Auftragsgroesse/Komplexitaet getrieben.

**Kern-Dokument:** `docs/plans/2026-02-27-h4-causal-analysis.md` — Vollstaendiger 8-Task-Plan mit CEM-Methodik, Code-Templates, Pre-Registration

**Kurz:** Coarsened Exact Matching auf 7 Kontrollvariablen (VALUE, CPV, Verfahrensart, Region, Jahr, Auftraggeber-Typ, Rahmenvertrag). Wenn ATE nach Matching < 0.5 → Confounder. Wenn > 1.0 → kausaler Effekt.

---

## QS-Massnahmen (PFLICHT)

### Fuer jeden Check

1. **Pre-Registration:** Erwartete Ergebnisse VOR Datenkontakt festlegen (steht oben)
2. **TDD:** Tests ZUERST schreiben, dann Implementation
3. **Adversarial Review NACH jedem Check:** Jedes Finding sofort gegen Base-Rate, Confounding, Tautologie pruefen
4. **Dokumentation:** Jeder Check produziert ein Review-Dokument unter `docs/review/`

### Adversarial Checkpoints

| Nach | Adversarial Frage |
|------|-------------------|
| Laendervergleich | "Ist die Varianz zwischen Laendern groesser als innerhalb? Koennte CPV-Mix die Unterschiede treiben?" |
| API-Stichprobe | "20 Records — reicht das? Ist die Stichprobe repraesentativ (verschiedene Jahre, Buyer)?" |
| Entity-Resolution | "Sind 100 Stichproben genug fuer eine Precision-Schaetzung? Konfidenzintervall berechnen!" |
| H4 CEM | "Wie viele Records gehen durch Matching verloren? Sind die gematchten repraesentativ fuer die Gesamtpopulation?" |

### Gate-Kriterien (vor Paper-Entwurf)

- [ ] Laendervergleich: Mindestens 3 Laender, Platzhalter-Rate berichtet, Interpretation klar
- [ ] API-Stichprobe: Export-Artefakt vs Eingabe geklaert (mindestens 20 Records)
- [ ] Entity-Resolution: Precision >= 80% bei Threshold 85, oder Threshold angepasst
- [ ] H4: CEM durchgefuehrt, ATE mit Bootstrap-CI berichtet, Balance-Check bestanden
- [ ] Alle neuen Tests gruen (aktuell 333)
- [ ] Kein Finding ohne Adversarial Check kommuniziert

---

## Kritische Dateien

### Code (lesen vor Aenderungen)

| Datei | Inhalt | Zeilen |
|-------|--------|--------|
| `scripts/analysis/full_sweep.py` | 13 Analyse-Funktionen (H1-H9, Interaktionen, Cleaning) | ~600 |
| `scripts/analysis/anomaly_detection.py` | Isolation Forest, IF vs Linear | ~80 |
| `scripts/analysis/h4_causal.py` | H4-Modul (existiert evtl. schon als Stub) | Neu |
| `scripts/enrichment/ted_fulltext.py` | TED-API-Client (fetch_notice_text) | ~80 |
| `scripts/scoring/indicators.py` | 7 Indikatoren mit VALUE-Filter | ~400 |
| `scripts/scoring/compute_scores.py` | Score-Berechnung | ~150 |
| `scripts/scoring/resolve_entities.py` | Entity Resolution (rapidfuzz) | ~200 |

### Daten

| Datei | Inhalt |
|-------|--------|
| `data/processed/ted_cpv45_de_2018_2023_clean.parquet` | Bereinigte Rohdaten (115.494 Records) |
| `data/processed/integrity_scores.parquet` | Scoring v1.2 (98.563 Records) |
| `data/processed/entity_mapping_buyers.parquet` | Buyer-Mapping (8.046 → 4.902) |
| `data/processed/entity_mapping_suppliers.parquet` | Supplier-Mapping (38.541 → 23.198) |
| `config/scoring_v1.2.yaml` | Scoring-Config (min_value_eur: 100) |

### Reviews & Plaene (Kontext)

| Datei | Lesen fuer |
|-------|-----------|
| `docs/review/2026-02-27-datenqualitaet-paper-status.md` | **ZUERST LESEN** — offene Flanken, Reviewer-Argumente |
| `docs/review/2026-02-27-lot-notice-robustness-check.md` | Lot-Check Methodik (reproduzierbar) |
| `docs/review/2026-02-27-assessment.md` | Gesamtbewertung + Publizierfaehigkeit |
| `docs/review/2026-02-26-adversarial-findings-review.md` | Methodik des Adversarial Reviews |
| `docs/plans/2026-02-27-h4-causal-analysis.md` | H4-Plan (8 Tasks, Code-Templates) |
| `docs/plans/2026-02-27-full-sweep-plan.md` | Full-Sweep-Kontext |

### Notebooks

| Notebook | Inhalt |
|----------|--------|
| `notebooks/08_full_sweep.ipynb` | Alle Analysen, 6 Figuren (fig_08_*.png) |
| `notebooks/06_v12_reanalysis.ipynb` | v1.2 Reanalyse |
| `notebooks/07_lead_investigation.ipynb` | Lead-Investigation Stufe 2a |

---

## OpenRegister API (Optional, 50 Free Credits)

Handelsregister-API fuer Firmen-Validierung. Kosten pro Endpoint: autocomplete=1 Cr., company=10, owners=10, person=10, ubo=25.

**Beste Strategie:** 20x autocomplete (20 Cr.) fuer OPE-Stichproben-Firmen → offizielle Register-IDs. 3x company (30 Cr.) → GF-Overlap pruefen.

**Docs:** https://docs.openregister.de/llms.txt

**Relevant fuer:** Entity-Resolution-Validierung (Check 3) und H4 (Bietergemeinschaften mit gemeinsamem GF).

---

## Empfohlene Ausfuehrungsreihenfolge

```
Parallel Set A (Datenqualitaet):
  Check 1 (Laendervergleich) → Adversarial → Dokumentation
  Check 2 (API-Stichprobe)   → Adversarial → Dokumentation
  Check 3 (Entity-Resolution) → Adversarial → Dokumentation

Parallel Set B:
  H4 Tasks 1-8 (nach Plan docs/plans/2026-02-27-h4-causal-analysis.md)

Sequenziell DANACH:
  Gate-Pruefung → Paper-Outline → Paper-Entwurf
```

Checks 1-3 sind unabhaengig voneinander und koennen parallel laufen. H4 ist unabhaengig von den Checks. Paper-Entwurf kommt NACH allen Gates.

---

## Bekannte Risiken

1. **TED-Bulk-Download fuer andere Laender:** Datei kann gross sein (>1 GB). Ggf. streaming/chunked einlesen.
2. **TED-API-Rate-Limits:** ted_fulltext.py hat Retry-Logik, aber API koennte sich seit letztem Aufruf geaendert haben.
3. **CEM-Datenverlust:** Bei zu vielen exakten Matching-Variablen >60% unmatched. Fallback: Stratified Analysis (im Plan vorgesehen).
4. **Entity-Resolution Precision zu niedrig:** Wenn < 80%, Threshold erhoehen und Scoring neu berechnen (aufwaendig).

---

## Zusammenfassung fuer die neue Instanz

**Lies zuerst:** `docs/review/2026-02-27-datenqualitaet-paper-status.md`

**Dein Auftrag:** Erstelle einen ausfuehrbaren Plan (`superpowers:writing-plans`) der die 3 Pflicht-Checks + H4-Kausalanalyse als Tasks organisiert, mit Adversarial Checkpoints nach jedem Meilenstein und Gate-Kriterien vor dem Paper-Entwurf. Dann fuehre ihn aus.

**Die Paper-These:** "Ein einziges kaputtes Datenfeld kontaminiert ein ganzes Multi-Indikator-Scoring-System — die Kaskadenwirkung mangelnder Datenqualitaet in EU-Vergabedaten."

**333 Tests gruen. Scoring v1.2 stabil. Alles auf `master`.**
