# Handover-Prompt: Phase 1a fortsetzen (Notebook ausfuehren + Report)

> **Fuer:** Neue Claude-Instanz
> **Datum:** 25.02.2026
> **Letzter Commit:** `4a450e1` (feat: add threshold bunching analysis notebook)

---

## Kontext

Du uebernimmst ein OSINT-Projekt zur Analyse deutscher EU-Vergabedaten (Bauauftraege CPV 45, 2018-2023). Phase 1a ist zu ~80% fertig — Code und Notebook existieren, muessen aber ausgefuehrt und der Report geschrieben werden.

**Lies diese Dateien zuerst:**

1. `CLAUDE.md` — Projekt-Konventionen, Terminologie (NIEMALS "Korruption"/"Betrug")
2. `docs/plans/2026-02-25-phase1a-implementation.md` — Implementierungsplan (Tasks 1-6)
3. `docs/deliverables/pre-analysis-plan-bunching.md` — Pre-Analysis-Plan (committet VOR Daten)
4. `config/scoring_v1.yaml` — Schwellenwert-Historie

---

## Was erledigt ist

### Tasks 1-4: KOMPLETT

- [x] **Task 1:** pytest + pyproject.toml + Package-Struktur (`68ec975`)
- [x] **Task 2:** Pydantic-Schema `scripts/utils/schemas.py` + 11 Tests (`5b03f68`)
- [x] **Task 3:** Validierung `scripts/utils/validate_tender.py` + 6 Tests (`8e9b9da`)
- [x] **Task 4:** TED-CSV Download, Filter, Checksums (`20408e4`, `c28392d`)

**17/17 Tests gruen:** `python -m pytest tests/ -v`

### Daten verfuegbar

| Datei | Pfad | Groesse |
|-------|------|---------|
| TED ZIP (original) | `data/raw/ted-contract-award-notices-2018-2023.zip` | 534 MB |
| Entpackte CSV | `data/raw/export_CAN_2023_2018.csv` | 4.0 GB |
| Gefiltertes Parquet | `data/raw/ted_cpv45_de_2018_2023.parquet` | ~20 MB |
| Checksums | `data/checksums.sha256` | In Git |

**Daten-Statistiken:**
- 6.2 Mio Rohdaten → **115.494 Records** (CPV 45, DE, 2018-2023, Lot-Ebene)
- `AWARD_EST_VALUE_EURO`: **86% null** (fast unbrauchbar!)
- `VALUE_EURO`: **84% Coverage** (Primaerfeld fuer Analyse)
- `AWARD_VALUE_EURO`: **82% Coverage** (Robustheitspruefung)
- `NUMBER_OFFERS`: **83% Coverage**
- `YEAR`, `CPV`, `ISO_COUNTRY_CODE`, `DT_DISPATCH`: 100%

### Task 5: Notebook ERSTELLT aber NICHT AUSGEFUEHRT

- [x] `notebooks/01_schwellenwert_bunching.ipynb` existiert (`4a450e1`)
- [ ] Notebook muss ausgefuehrt werden ("Restart Kernel & Run All")
- [ ] Figuren werden erzeugt in `notebooks/fig_01_*.png` etc.

**Pre-Analysis-Plan Abweichung (im Notebook dokumentiert):**
Primaerfeld geaendert von `estimated_value` (AWARD_EST_VALUE_EURO, 86% null) auf
`VALUE_EURO` (84% Coverage). Begruendung: Analyse sonst mangels Daten nicht durchfuehrbar.

---

## Deine Aufgabe: Task 5 + Task 6 abschliessen

### Schritt 1: Notebook ausfuehren

```bash
cd "c:/Users/stefa/Documents/Claude Code Test/osint vergabe"
python -c "
import nbformat
from nbconvert.preprocessors import ExecutePreprocessor
nb_path = 'notebooks/01_schwellenwert_bunching.ipynb'
with open(nb_path) as f:
    nb = nbformat.read(f, as_version=4)
ep = ExecutePreprocessor(timeout=600, kernel_name='python3')
ep.preprocess(nb, {'metadata': {'path': 'notebooks/'}})
with open(nb_path, 'w') as f:
    nbformat.write(nb, f)
print('OK')
"
```

Falls Fehler auftreten: Notebook-Zellen einzeln debuggen. Haeufige Probleme:
- `sys.path` fuer Import von `scripts.utils` — Notebook laeuft aus `notebooks/` Verzeichnis
- Matplotlib Backend auf Windows — ggf. `plt.switch_backend('Agg')` am Anfang
- Bootstrap kann langsam sein (1000 Iterationen) — Timeout erhoehen

### Schritt 2: Ergebnisse lesen und Gate G1a pruefen

Nach Ausfuehrung: Notebook-Output lesen und pruefen:
1. **≥300 Records im Analysefenster (±30%) pro Periode?** — Falls nicht: gepoolt analysieren
2. **Notebook laeuft komplett durch?**
3. **≥2/3 Robustheitspruefungen konsistent?**

### Schritt 3: Report schreiben (Task 6)

Erstelle `docs/deliverables/schwellenwert-bunching-report.md`:
- Zusammenfassung (1-2 Absaetze)
- Datenuebersicht (Record-Counts, Coverage)
- Bunching-Ergebnisse pro Periode + gepoolt
- Sensitivitaetsanalysen (Tabelle)
- Limitationen
- Gate G1a Bewertung
- **PFLICHT-DISCLAIMER** auf jeder Seite

**ANONYMISIERUNG:** Keine Vergabestellen- oder Firmennamen!

### Schritt 4: Committen

```bash
git add notebooks/01_schwellenwert_bunching.ipynb
git add docs/deliverables/schwellenwert-bunching-report.md
git add notebooks/fig_*.png  # Falls erzeugt
git commit -m "feat: execute bunching analysis and add results report (Phase 1a)

Co-Authored-By: Claude Opus 4.6 <noreply@anthropic.com>"
```

### Schritt 5: Pre-Analysis-Plan Aenderungsprotokoll updaten

In `docs/deliverables/pre-analysis-plan-bunching.md`, Abschnitt 11:
```markdown
| 2026-02-25 | Primaerfeld VALUE_EURO statt AWARD_EST_VALUE_EURO | 86% null bei estimated_value |
```

---

## TED-CSV Spalten-Mapping

| TED-CSV Spalte | Bedeutung | Coverage |
|----------------|-----------|----------|
| `ID_NOTICE_CAN` | Notice-ID | 100% |
| `YEAR` | Jahr | 100% |
| `DT_DISPATCH` | Publikationsdatum (DD/MM/YY) | 100% |
| `CPV` | CPV-Code | 100% |
| `ISO_COUNTRY_CODE` | Kaeufer-Land | 100% |
| `TOP_TYPE` | Verfahrensart (OPE/RES/NEG/...) | 100% |
| `VALUE_EURO` | Berechneter Endwert EUR | 84% |
| `AWARD_VALUE_EURO` | Zuschlagswert EUR | 82% |
| `AWARD_EST_VALUE_EURO` | Geschaetzter Wert EUR | **14%** |
| `NUMBER_OFFERS` | Bieteranzahl | 83% |
| `CAE_NAME` | Auftraggeber-Name | 100% |
| `WIN_NAME` | Auftragnehmer-Name | 86% |
| `TAL_LOCATION_NUTS` | NUTS-Region | 98% |

---

## Technische Details

- **Working Directory:** `c:\Users\stefa\Documents\Claude Code Test\osint vergabe`
- **Python:** 3.14.2 (System), Pakete in User-Site-Packages
- **Git:** Branch `master`, 10 Commits
- **nbconvert:** Installiert, aber CLI nicht im PATH — Python-API nutzen
- **Kein venv** — System-Python direkt
