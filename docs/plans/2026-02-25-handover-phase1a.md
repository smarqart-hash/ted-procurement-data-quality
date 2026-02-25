# Handover-Prompt: Phase 1a starten

> **Fuer:** Neue Claude-Instanz
> **Datum:** 25.02.2026
> **Letzter Commit:** `e54562f` (docs: add QA strategy)

---

## Kontext

Du uebernimmst ein OSINT-Projekt zur Analyse deutscher EU-Vergabedaten. Ziel: Statistische Auffaelligkeiten in Bauauftraegen (CPV 45, 2018-2023) identifizieren — Systemanalyse, keine Einzelfaelle.

**Lies diese Dateien zuerst (in dieser Reihenfolge):**

1. `CLAUDE.md` — Projekt-Konventionen, Terminologie-Regeln (KRITISCH: niemals "Korruption"/"Betrug"), Tech Stack, Scoring-Methodik, Rechtliches
2. `docs/plans/2026-02-25-vorgehensplan-v2.md` — Gesamtplan v2.2 mit QA-Strategie, Phasen, Gates, Deliverables
3. `config/scoring_v1.yaml` — Scoring-Config mit EU-Schwellenwert-Historie (3 Perioden)
4. `docs/review/05-vorgehensplan-v2-review.md` — Adversarial Review: 41 Findings, 10 CRITICAL (alle in Plan eingearbeitet)

---

## Was erledigt ist (Phase 0 — KOMPLETT)

- [x] Git-Repo mit Initial Commit (`50ae16a`, 34 Dateien, 8023 Zeilen)
- [x] 23 Research/Review-Dokumente (120+ Quellen)
- [x] 2 Adversarial Reviews (54 + 41 Findings, alle adressiert)
- [x] `requirements.in` bereinigt (Phase 1 Deps), `requirements-phase2.in` separiert
- [x] `requirements.txt` Lock-File (manuell, pip-tools inkompatibel mit Python 3.14)
- [x] `config/scoring_v1.yaml` mit threshold_history (3 EU-Perioden)
- [x] Alle Phase-1-Pakete installiert (System-Python 3.14.2, kein venv):
  - pandas 2.3.3, numpy 2.4.1, matplotlib 3.10.8, seaborn 0.13.2
  - scipy 1.17.0, openpyxl 3.1.5, pydantic 2.12.5, rapidfuzz 3.14.3
  - requests 2.32.5, tqdm 4.67.3, python-dotenv 1.2.1
- [x] QA-Strategie + Test-Gates im Vorgehensplan ergaenzt (v2.2)
- [x] TED CSV auf data.europa.eu als Datenquelle bestaetigt (CC BY 4.0)

**Gate G0 bestanden:** `python -c "import pandas; import matplotlib; print('OK')"` laeuft.

---

## Deine Aufgabe: Phase 1a starten

Folge dem Vorgehensplan Abschnitt "3. Quick Win: Schwellenwert-Bunching-Analyse" und "Phase 1a" in Abschnitt 5. Die Reihenfolge ist:

### Schritt 1: Pre-Analysis-Plan (PFLICHT, VOR Datenanalyse)

Schreibe `docs/deliverables/pre-analysis-plan-bunching.md`:
- **H0:** Keine ungewoehnliche Haeufung um EU-Schwellenwerte
- **H1:** Signifikante Excess Mass (Bunching) oberhalb der Schwellenwerte
- **Test:** Kleven/Waseem (2013) Bunching-Estimator
- **Signifikanzniveau:** alpha = 0.05
- **Erwartete Effektstaerke:** ~15-25% Excess Mass (Referenz: Tas 2022, Tuerkei)
- **Bandbreiten:** ±5%, ±10%, ±20% um Schwellenwert
- **Robustheitspruefungen:** MwSt. ±19%, estimated_value vs. award_value, 3 Perioden separat
- **Go/No-Go-Kriterium:** ≥300 Records im Analysefenster (±30%) pro Periode
- Committen BEVOR Daten analysiert werden

### Schritt 2: TED CSV herunterladen

- Quelle: https://data.europa.eu/data/datasets/ted-csv (CC BY 4.0)
- Herunterladen, nach CPV 45 + Land DE + Zeitraum 2018-2023 filtern
- Speichern in `data/raw/`, SHA-256 Hash in `data/checksums.sha256`
- Vorab-Zaehlung: Wie viele Records? Reicht es fuer Go/No-Go (≥300 im ±30%-Fenster)?

### Schritt 3: Daten-Validierung

- `scripts/utils/schemas.py` — Pydantic-Model fuer TED-Records
- `scripts/utils/validate_tender.py` — Plausibilitaets-Checks
- `tests/utils/test_schemas.py` + `tests/utils/test_validate_tender.py` — Unit Tests
- Null-Report: Welche Felder fehlen wie oft?

### Schritt 4: Bunching-Analyse

- `notebooks/01_schwellenwert_bunching.ipynb`
- estimated_value Verteilung (Primaer) + award_value (Robustheit)
- Kleven/Waseem Bunching-Estimator, 3 Perioden separat:
  - 2018-2019: Schwellenwert 5.548.000 EUR
  - 2020-2021: Schwellenwert 5.350.000 EUR
  - 2022-2023: Schwellenwert 5.382.000 EUR
- Bandbreiten-Sensitivitaet: ±5%, ±10%, ±20%
- Normalisiert: ratio = value / threshold_in_period
- MwSt.-Robustheitspruefung (±19%)
- Density Plot + Histogramm pro Periode

### Schritt 5: Report + Gate G1a

- `docs/deliverables/schwellenwert-bunching-report.md` (anonymisiert!)
- Gate G1a pruefen: ≥300 Records, Notebook laeuft durch, 2/3 Robustheitspruefungen konsistent
- Committen

---

## Wichtige Einschraenkungen

- **TED = NUR Oberschwellenvergaben.** Bunching UNTER dem Schwellenwert nicht messbar. Limitation dokumentieren.
- **Realistische Datenmenge:** 8.000-15.000 Records (nicht 60-80k)
- **estimated_value** ist das Primaerfeld (vergaberechtlich relevant), nicht award_value
- **Python 3.14.2** — System-Python, kein venv (venv-Erstellung hing). Pakete in User-Site-Packages.
- **Keine Firmennamen/Vergabestellen-Namen** in Outputs (Anonymisierung!)
- **Terminologie:** "Integritaets-Indikator", "statistische Auffaelligkeit" — NIEMALS "Korruption", "Betrug", "Verdacht"

---

## Technische Details

- **Working Directory:** `c:\Users\stefa\Documents\Claude Code Test\osint vergabe`
- **Python:** 3.14.2 (System), Pakete in `C:\Users\stefa\AppData\Roaming\Python\Python314\`
- **Git:** Branch `master`, 2 Commits
- **Scoring-Config:** `config/scoring_v1.yaml` (threshold_history, 8 Indikatoren, Gleichgewichtung)
- **Kein Code vorhanden** — nur Docs, Config, Requirements. Du startest bei Null mit Code.
