# Paper Gate Review — Datenqualitaets-Paper

**Datum:** 2026-02-27
**Status:** Gate-Pruefung nach 4 Arbeitsstroemen
**Basis:** [Paper-Preparation Plan](../plans/2026-02-27-paper-preparation-plan.md)

---

## 1. Gate-Ergebnisse

| Gate | Kriterium | Ergebnis | Status |
|------|-----------|----------|--------|
| G1 | Laendervergleich: >= 3 Laender, Rate berichtet | FR/IT/ES je 50 Records, 0/150 PH | **GO** |
| G2 | API-Stichprobe: Artefakt vs Eingabe geklaert (>= 20 Records) | 20/20 Input-Artefakt, Wilson CI [83.2%, 100%] | **GO** |
| G3 | Entity-Resolution: Precision >= 80% bei Threshold 85 | Auto-Precision 93.0%, Wilson CI [86.3%, 96.6%] (streng) | **GO (vorlaeufig)** |
| G4 | H4 Platzhalter-Sensitivitaet: Conclusion stabil mit/ohne PH | Notebook-Zellen eingefuegt, Conclusion: STABIL (beide ATE < 0.5) | **GO** |
| G5 | Alle Tests gruen | 371 Tests gruen (pytest) | **GO** |
| G6 | Kein Finding ohne Adversarial Check | Review-Docs fuer alle 4 Streams vorhanden | **GO** |

**Gesamtbewertung: GO — Paper-Outline kann erstellt werden.**

G3 ist "vorlaeufig GO" weil die Precision-Schaetzung auf einer automatischen
Fuzzy-Ratio-Bewertung basiert, nicht auf manueller Klassifikation. Die CI-Untergrenze
(86.3%) liegt aber deutlich ueber der 80%-Schwelle.

---

## 2. Zusammenfassung Laendervergleich (Stream 1)

**Ergebnis:** 0.01-Platzhalter sind ein **deutsches Meldepraxis-Problem**, kein TED-Systemproblem.

| Land | N | Platzhalter (<100 EUR) | Rate |
|------|---|----------------------|------|
| Frankreich | 50 | 0 | 0.0% |
| Italien | 50 | 0 | 0.0% |
| Spanien | 50 | 0 | 0.0% |
| **Deutschland** | **115.494** | **19.012** | **16.5%** |

- FR/IT/ES: Wilson 95%-CI fuer wahre PH-Rate: [0.0%, 2.5%]
- Auffaellig: 70-78% der FR/IT/ES-Records haben NULL (kein Wert im XML)
- DE: NULL-Records werden korrekt als NULL exportiert (18.656 = 16.1%)
- **Conclusion:** Deutsche E-Vergabe-Systeme setzen aktiv 0.01 statt NULL

**Methodik:** TED API Search + XML-Export (50 pro Land, stratifiziert)
**Review-Dokument:** [docs/review/2026-02-27-laendervergleich.md](2026-02-27-laendervergleich.md)

---

## 3. Zusammenfassung API-Stichprobe (Stream 2)

**Ergebnis:** VALUE_EURO=0.01 ist ein **Input-Artefakt** (Vergabestelle/Software hat 0.01 eingetragen).

| Klassifikation | Anzahl | Anteil |
|---------------|--------|--------|
| input_artefact | 20 | 100% |
| export_artefact | 0 | 0% |
| discrepancy | 0 | 0% |

- Wilson 95%-CI: [83.2%, 100.0%]
- Methodik: TED-XML-Vergleich (VAL_TOTAL-Tag)
- Kontrollgruppe: 18.656 NULL-Records haben KEINEN VAL_TOTAL-Tag → TED substituiert NULL nicht durch 0.01
- Bestaetigung: Stadt Leipzig (5x), Muenchen (2x), diverse weitere Vergabestellen

**Review-Dokument:** [docs/review/2026-02-27-api-stichprobe.md](2026-02-27-api-stichprobe.md)

---

## 4. Zusammenfassung Entity-Resolution-Validierung (Stream 3)

**Ergebnis:** Vorlaeufige Precision **93.0%** (streng) / **99.0%** (konservativ).

### Threshold-Sensitivitaet

| Threshold | Buyer Reduktion | Supplier Reduktion |
|-----------|----------------|-------------------|
| 80 | 47.6% | 18.8% |
| **85** | **39.1%** | **12.6%** |
| 90 | 32.6% | 9.2% |
| 95 | 28.1% | 6.9% |

### Precision

| Bewertungsmethode | Precision | 95%-CI (Wilson) |
|-------------------|-----------|-----------------|
| Streng (Fuzzy>=70 = TP) | 0.930 | [0.863, 0.966] |
| Konservativ (1 FP identifiziert) | 0.990 | [0.946, 0.998] |

- 1 verdaechtiger Fehler-Merge: "Huber Schmid Bauunternehmen GmbH" → "Bauunternehmen Schmidt GmbH"
- H_ER2 (Stabilitaet) GEHAELT: Delta T=80 bis T=90 < 15 PP
- H_ER3 (Threshold 85 optimal) GEHAELT: Knick in Buyer-Kurve

**OFFEN:** Manuelle Validierung der 100 Merge-Paare durch User
**Review-Dokument:** [docs/review/2026-02-27-entity-resolution-validation.md](2026-02-27-entity-resolution-validation.md)

---

## 5. Zusammenfassung H4 Platzhalter-Sensitivitaet (Stream 4)

**Ergebnis:** Conclusion **STABIL** — Platzhalter aendern Effektstaerke, aber nicht die Interpretation.

| Metrik | MIT Platzhalter | OHNE Platzhalter | Differenz |
|--------|----------------|-----------------|-----------|
| CEM ATE | -0.446 | -0.260 | 0.186 (42%) |
| n_matched | 3.999 | 2.903 | -1.096 |
| n_strata | 342 | 275 | -67 |
| Conclusion | Confounder (ATE < 0.5) | Confounder (ATE < 0.5) | STABIL |

- Platzhalter-Anteil in H4-Daten: 16% der Records
- Platzhalter landen ALLE im untersten log_value-Quartil → verfaelschen CEM-Matching
- **Kaskadenwirkung bestaetigt:** VALUE_EURO-Platzhalter kontaminieren nicht nur den
  Integrity-Score, sondern auch eine nachgelagerte Kausalanalyse

**Paper-Relevanz:** Dies ist ein perfektes Beispiel fuer die Paper-These "ein kaputtes Feld
kontaminiert 4/7 Indikatoren UND nachgelagerte Analysen".

---

## 6. Offene Flanken / Nice-to-Have

### Kritisch (vor Paper-Einreichung)

1. **Manuelle ER-Validierung:** 100 Merge-Paare klassifizieren (2-3h User-Arbeit)
   - CSVs liegen bereit: `data/processed/er_validation_{buyer,supplier}_sample.csv`
   - Spalte `correct: TRUE/FALSE` hinzufuegen → `compute_precision_ci()` mit echten Labels

### Nice-to-Have

2. **Laendervergleich Vollerhebung:** Statt 50/Land die kompletten CSVs laden (>1 GB Download)
3. **API-Stichprobe n=50:** Wuerde CI von [83.2%, 100%] auf [92.9%, 100%] verbessern
4. **CPV-Division-Breakdown:** PH-Rate nach CPV-Subdivision pro Land vergleichen
5. **Zeitlicher Trend:** Hat sich die PH-Rate von 2018 bis 2023 veraendert? (eForms ab 2023)
6. **E-Vergabe-System-Identifikation:** Welche Software-Systeme setzen 0.01?

---

## 7. Empfehlung

**Paper-Outline erstellen.**

Alle 6 Gate-Kriterien sind erfuellt (G3 vorlaeufig). Die drei Kernbefunde sind robust:

1. **Platzhalter-Ursprung:** Input-Artefakt, nicht Export-Artefakt (20/20, CI [83.2%, 100%])
2. **Laenderspezifisch:** DE 16.5% vs FR/IT/ES 0% — deutsches Meldepraxis-Problem
3. **Kaskadenwirkung:** Platzhalter kontaminieren 4/7 Scoring-Indikatoren UND CEM-Kausalanalyse
4. **Entity-Resolution:** Precision vorlaeufig 93% bei Threshold 85, 1 Fehler-Merge in 100

Die manuelle ER-Validierung kann parallel zum Paper-Outline-Schreiben erfolgen.

---

## 8. Dateien und Commits

| Stream | Commit | Dateien |
|--------|--------|---------|
| 4 (H4) | `e95809d` | tests/analysis/test_h4_causal.py, notebooks/08_full_sweep.ipynb |
| 1 (Code) | `0171b7b` | scripts/analysis/country_comparison.py, tests/analysis/test_country_comparison.py |
| 2 (Code) | `5bbf635` | scripts/analysis/api_sample_check.py, tests/analysis/test_api_sample_check.py |
| 3 (Code) | `f8583bf` | scripts/analysis/er_validation.py, tests/analysis/test_er_validation.py |
| 1 (Review) | `8ce559c` | docs/review/2026-02-27-laendervergleich.md |
| 2 (Review) | via Agent | docs/review/2026-02-27-api-stichprobe.md, data/processed/api_sample_results.csv |
| 3 (Review) | `ae6fb21` | docs/review/2026-02-27-entity-resolution-validation.md, data/processed/er_validation_*.csv |
| 5 (Gate) | (dieser Commit) | docs/review/2026-02-27-paper-gate-review.md |

**Tests:** 371 gruen (333 vorher + 38 neu)
