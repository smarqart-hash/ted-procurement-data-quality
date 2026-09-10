# VERIFY V3 — Top-50 / XML-Sample / DÖE-Crosscheck (H4, H5, H6)

Rolle: unabhängiger Claim-Checker (paper-cos VERIFY, STRICT). Repo: `C:/Users/stefa/Documents/Claude Code Test/osint vergabe`
(NICHT der Worktree). Keine Manuskript-/Letter-/Review-Dateien gelesen — nur Evidenzquellen (JSON/CSV/Scripts/Rohdaten).

---

## Claim H4 — Top-50 Open-Procedure Platzhalter-Anteil (92%)

**Claim:** 50 höchst-bewertete Open-Procedure-Records (vor v1.1-Value-Filter); davon 46 (92%)
Platzhalter (44× 0,01 EUR, 1× 0,10 EUR, 1× 1,00 EUR).

**Status: SUPPORTS_EXACT**

### Zahlen

| Größe | Wert (JSON) | Wert (live reproduziert) |
|---|---|---|
| n Top | 50 | 50 |
| Platzhalter in Top-50 | 46 | 46 |
| NULL in Top-50 | 1 | 1 |
| Value-Counts | {0.01: 44, 0.1: 1, 1.0: 1} | {0.01: 44, 0.1: 1, 1.0: 1} |
| n Open-Procedure gescored | 93.619 | 93.619 |

### Ausgeführter Code (live reproduziert, nichts überschrieben — nur Funktionen importiert,
`run_top50_breakdown.py` selbst NICHT ausgeführt da es ins Repo schreibt)

```python
import pandas as pd
from scripts.analysis.top50_indicator_breakdown import build_breakdown, assert_92pct_reproduction

scores = pd.read_parquet("data/processed/integrity_scores_v1.1.parquet")
clean = pd.read_parquet("data/processed/ted_cpv45_de_2018_2023_clean.parquet",
                         columns=["ID_NOTICE_CAN", "TOP_TYPE", "VALUE_EURO"])
result = build_breakdown(scores, clean, n=50)
assert_92pct_reproduction(result)  # -> PASS, keine AssertionError
```

Ergebnis: `n_placeholder_in_top=46`, `n_null_in_top=1`,
`placeholder_value_counts={0.01: 44, 0.1: 1, 1.0: 1}` — exakt identisch zu
`docs/review/2026-06-04-top50-indicator-breakdown.json`.

### Kanal

- **Score-Version:** `integrity_scores_v1.1.parquet` (VOR dem v1.2-Platzhalter-Filter, ausdrücklich
  als "pre-filter diagnostic" im JSON und Skript-Docstring markiert). v1.2 (post-filter) ergibt
  laut Skript-Kommentar 0/50, weil Platzhalter dort auf NaN/0 gefiltert sind — konsistent mit dem
  Claim-Text "before implementing the value filter (scoring v1.1)".
- **Filter:** `TOP_TYPE == "OPE"` (Open Procedure), angewandt nach Join von Scores mit
  `clean`-Metadaten (`TOP_TYPE`, `VALUE_EURO`).
- **Dedup-Regel:** `clean` wird deterministisch auf `ID_NOTICE_CAN` dedupliziert
  (`sort_values(kind="mergesort") + drop_duplicates(keep="first")`); `scores` ist bereits
  Notice-Level und enthält KEINE Duplikate auf `ID_NOTICE_CAN` (live geprüft:
  `scores["ID_NOTICE_CAN"].duplicated().any() == False`). **Die "Top 50" sind also auf
  Notice-Ebene gezählt, nicht auf Lot-Ebene.**
  Tie-Break bei Score-Gleichständen: `ID_NOTICE_CAN` aufsteigend, `kind="mergesort"` (stabil,
  reproduzierbar über Environments).
  **Achtung, nur zur Kenntnis:** `scores.shape = (98.563, 12)` vs. `n_open_procedure_scored =
  93.619` (OPE-Teilmenge nach Join) — konsistent, kein Diskrepanzbefund.
- **Platzhalter-Test:** `VALUE_EURO < 100 AND VALUE_EURO.notna()` (`PLACEHOLDER_CUTOFF = 100`).
  NULL ist explizit ein dritter Bucket (kein Platzhalter) — im Code (`is_placeholder`) und im
  Docstring so dokumentiert.
- **Abhängigkeit von ind_5/ind_6 (wertabhängig):** JA per Konstruktion, das ist der eigentliche
  Befund. Leave-one-out-Check (ohne `ind_5_price_anomaly`) im JSON: von den 46 ursprünglichen
  Top-50-Platzhaltern bleibt nur **1** in einer neuen Top-50 ohne `ind_5` — bestätigt, dass
  `ind_5` (value-abhängig) der Haupt-Kontaminationskanal ist, nicht `ind_1`/`ind_4` (die laut
  Conditioning-Baselines global NICHT Platzhalter-assoziiert sind: `ope_placeholder` mean_ind_1
  0,4663 vs. `ope_non_placeholder` mean_ind_1 0,4832 — kaum Unterschied).

---

## Claim H5 — 20/20 XML-Stichprobe (Input-Artefakt) + CI [83,2%, 100%]

**Claim:** 20/20 gesampelte deutsche Records via XML bestätigt (Platzhalter bereits im
Bekanntmachungs-XML, nicht erst durch TED-Verarbeitung); CI [83,2%, 100%].

**Status: SUPPORTS_WITH_LIMITS** (scope_limit: CI-Methode ist Clopper-Pearson-exact, nicht Wilson;
Provenienz der CSV nicht end-to-end nachvollziehbar — s. Kanal-Abschnitt)

### Zahlen

| Größe | Wert |
|---|---|
| n Stichprobe | 20 |
| Klassifikation `input_artefact` | 20/20 (100%) |
| Klassifikation `export_artefact` / `discrepancy` / `xml_error` | 0 / 0 / 0 |
| Wilson 95%-CI (20/20) | [83,9%, 100%] |
| **Clopper-Pearson (exact) 95%-CI (20/20)** | **[83,2%, 100%]** ← matcht den Claim |

### Ausgeführter Code

```python
import math
from scipy.stats import beta

def wilson_ci(k, n, z=1.959963984540054):
    phat = k/n
    denom = 1 + z**2/n
    center = (phat + z**2/(2*n)) / denom
    half = (z/denom) * math.sqrt(phat*(1-phat)/n + z**2/(4*n**2))
    return center-half, center+half

n=20; k=20
print("Wilson 95% CI:", wilson_ci(k,n))                       # (0.8389, 1.0)
print("Clopper-Pearson 95% CI:", (beta.ppf(0.025, k, n-k+1), 1.0))  # (0.8316, 1.0)
```

`data/processed/api_sample_results.csv` (20 Zeilen) zeigt für alle 20 Records
`csv_value == xml_value == 0.01` und `classification == input_artefact` — d.h. der
Platzhalter-Wert 0,01 EUR steht bereits im öffentlichen TED-XML-Export der Bekanntmachung
(`<VAL_TOTAL>`-Tag), nicht erst im TED-CSV. Das stützt exakt die Formulierung "confirmed via
XML" / "bereits im XML, nicht erst nach TED-Verarbeitung".

### Kanal

- **XML-Feld/XPath:** Regex `<VAL_TOTAL[^>]*>([\d.,]+)</VAL_TOTAL>` auf den Rohtext des
  öffentlichen TED-XML-Exports (`https://ted.europa.eu/en/notice/{notice_id}/xml`), kein API-Key
  nötig (`fetch_xml_value()`). Kein strukturiertes XML-Parsing (kein XPath im eigentlichen Sinn),
  sondern String-Regex auf dem ersten `VAL_TOTAL`-Tag.
- **Vergleich mit CSV:** Ja — `classify_artefact(csv_value, xml_value)` vergleicht `VALUE_EURO`
  aus dem TED-CSV-Export mit dem XML-Wert; bei Abweichung >0,001 EUR von 0,01 würde
  "discrepancy" zurückgegeben (kein solcher Fall in den 20 Stichproben).
- **Auswahl der 20:** `select_sample_records()` implementiert eine nach `YEAR` stratifizierte
  Zufallsstichprobe (`seed=42`, `groupby("YEAR").sample(random_state=seed)`). Die tatsächliche
  CSV (Jahre 2018–2023) ist **konsistent** mit dieser Stratifizierung.
  **Einschränkung:** Ich habe **kein Runner-Skript gefunden**, das `select_sample_records` +
  `fetch_xml_value` + CSV-Schreiben end-to-end verkettet (anders als bei H4/H6, wo
  `run_top50_breakdown.py` bzw. `doe_live_analysis.py` den vollen Pfad zeigen). Die
  Provenienz von `api_sample_results.csv` ist daher NICHT vollständig aus dem Code
  nachvollziehbar — nur die Bausteine (Funktionen) sind belegt, nicht ihre tatsächliche
  Verkettung zur Erzeugung dieser konkreten Datei. Die CSV selbst ist aber intern konsistent.
  **Nebenbefund:** Alle 20 Stichproben haben `csv_value = 0,01` — es wurde offenbar NICHT aus
  der vollen Platzhalter-Population (< 100 EUR, inkl. 0,10/1,00-Varianten) gezogen, sondern
  (mutmaßlich) aus der 0,01-EUR-Teilmenge. Das ist enger als "sampled placeholder records"
  im Claim-Text nahelegen könnte — sollte im Manuskript-Kontext geprüft werden, ob "20/20"
  explizit auf 0,01-EUR-Records beschränkt formuliert ist.
- **CI-Methode:** Der Claim-Wert [83,2%, 100%] matcht **Clopper-Pearson (exact)**, NICHT Wilson
  (Wilson ergibt [83,9%, 100%]). Falls das Manuskript an dieser Stelle "Wilson" schreibt (wie bei
  H6 explizit der Fall), wäre das ein Methoden-Fehlzitat — das kann ich ohne Manuskriptzugriff
  nicht prüfen, daher als Kanal-Hinweis, nicht als eigenständiger REFUTES-Punkt gewertet.

---

## Claim H6 — DÖE-Crosscheck: CAN-Standard 10,5% / 10,7% pooled / 0,00-EUR-Variante / 42 CPV-Divisionen

**Status:**
- "10,7% pooled across all notice types": **SUPPORTS_EXACT**
- "a new 0.00 EUR variant": **SUPPORTS_EXACT**
- "CAN-Standard n=4.274, 447 (10,5%), CI [9,7%, 11,4%]": **NOT_ENOUGH_INFO** (eigene Reproduktion
  ergibt andere Fallzahl bei plausibler, aber nicht identischer Rate — siehe unten)
- "span all 42 CPV divisions in sampled DÖE exports": **NOT_ENOUGH_INFO** (nicht in der
  bereitgestellten Evidenzdatei enthalten; eigene Ad-hoc-Berechnung liefert 45 Divisionen bei
  `min_notices=50`, nicht 42)

### Zahlen

| Größe | JSON/Claim | Live reproduziert |
|---|---|---|
| Pooled CPV45, alle Notice-Typen, 14 Monate: n mit Wert | — (Summe aus `monthly_stats`) | 11.854 |
| Pooled: Platzhalter | — | 1.272 |
| **Pooled Rate** | **"10,7% pooled across all notice types"** | **1.272/11.854 = 10,73%** OK |
| CAN-Standard ∩ CPV45, 14 Monate: n mit Wert | Claim: **4.274** | **10.331** (Notice-Level, `noticeResult.csv`) |
| CAN-Standard ∩ CPV45: Platzhalter | Claim: **447** | **1.072** |
| CAN-Standard Rate | Claim: **10,5%** | **10,38%** (nahe, aber nicht exakt) |
| Wilson-CI auf Claim-Zahlen (447/4.274) | Claim: [9,7%, 11,4%] | Berechnet: **[9,58%, 11,41%]** (≈ [9,6%, 11,4%]) |
| Wilson-CI auf eigener Reproduktion (1.072/10.331) | — | [9,80%, 10,98%] |
| 0,00-EUR-Wert vorhanden (CAN-Standard ∩ CPV45)? | "a new 0.00 EUR variant" | JA — 381 Records mit exakt 0,00 EUR |

### Ausgeführter Code

```python
# 1) Pooled-Rate direkt aus dem JSON nachgerechnet
import json
d = json.load(open("data/processed/doe_live_results.json", encoding="utf-8"))
wv = sum(m["results_with_value"] for m in d["monthly_stats"])   # 11854
ph = sum(m["placeholders"] for m in d["monthly_stats"])          # 1272
print(ph, wv, ph/wv)   # 1272 11854 0.10730555086890502  -> 10.7% pooled OK

# 2) CAN-Standard-Filter live aus den DÖE-Rohdaten (14 Monatsarchive), da compute_doe_placeholder_stats()
#    in doe_crosscheck.py KEINEN noticeType-Filter kennt (nur CPV-Filter) -> selbst nachgebaut:
import zipfile, io, csv
from pathlib import Path
doe_dir = Path("data/raw/doe")
zip_files = sorted(f for f in doe_dir.glob("doe_*.csv.zip") if not f.name.startswith("test_"))
total_with_value = total_placeholders = 0
for zf_path in zip_files:
    with zipfile.ZipFile(zf_path) as zf:
        with zf.open("notice.csv") as f:
            can_std_ids = {r["noticeIdentifier"] for r in csv.DictReader(io.TextIOWrapper(f, "utf-8"))
                           if r["noticeType"] == "can-standard"}
        with zf.open("classification.csv") as f:
            cpv45_ids = {r["noticeIdentifier"] for r in csv.DictReader(io.TextIOWrapper(f, "utf-8"))
                         if r.get("mainClassificationCode", "").startswith("45")}
        target_ids = can_std_ids & cpv45_ids
        with zf.open("noticeResult.csv") as f:
            for r in csv.DictReader(io.TextIOWrapper(f, "utf-8")):
                if r["noticeIdentifier"] not in target_ids:
                    continue
                v = r.get("noticeValue", "").strip()
                if not v:
                    continue
                val = float(v)
                total_with_value += 1
                if val < 100.0:
                    total_placeholders += 1
print(total_with_value, total_placeholders, total_placeholders/total_with_value)
# -> 10331 1072 0.10376536637305198
```

Zusätzlich per-CPV-Division mit `compute_cpv_sector_comparison(datasets, min_notices=50)`
(vorhandene Funktion in `doe_crosscheck.py`, nicht Teil von `doe_live_analysis.py`s Output):
**45 Divisionen** oberhalb `min_notices=50` über die 14 Monate — CPV 45 (Bauarbeiten) selbst
zeigt `with_value=11.850`, `placeholders=1.272`, `ph_rate=0,1073` (konsistent mit der
Pooled-Rate oben).

### Kanal

- **Wertfeld:** `noticeValue` in `noticeResult.csv` (eine Zeile pro `noticeIdentifier`, keine
  Lot-Duplikate — live geprüft: `n rows == n unique noticeIdentifier` in einem Beispielmonat).
  Entspricht `VALUE_EURO` im TED-CSV.
- **CAN-Standard-Definition:** `noticeType == "can-standard"` in `notice.csv` (eForms-Notice-Typ
  für Contract Award Notice, Standard-Formular; abgegrenzt von `can-modif`, `can-desg`,
  `can-social`). Diese Definition wird von `compute_doe_placeholder_stats()` in
  `doe_crosscheck.py` **NICHT verwendet** — die Funktion filtert nur nach CPV-Präfix, nicht nach
  Notice-Typ. Die Notice-Typ-Filterung für den "CAN-Standard"-Teilclaim musste ich selbst
  nachbauen (Code oben), weil im bereitgestellten Evidenz-Set (`doe_live_results.json` +
  `doe_live_analysis.py` + `doe_crosscheck.py`) keine noticeType-spezifische Aggregation
  vorhanden ist.
- **Monatsexporte:** 14 (`2023-11` bis `2024-12`), plus eine `test_2024-01-15.csv.zip` die
  explizit von der Analyse ausgeschlossen wird (`doe_*.csv.zip`-Glob greift nicht auf
  `test_*`-Dateien zu, da das Präfix nicht passt — konsistent mit dem Docstring-Kommentar
  "test-Datei ausschliessen").
- **Diskrepanz n=4.274 vs. n=10.331:** Meine vollständige Reproduktion über alle 14
  Monatsexporte (CAN-Standard ∩ CPV45, Notice-Level) liefert eine **2,4x größere** Fallzahl als
  im Claim genannt (10.331 vs. 4.274), bei einer **ähnlichen Rate** (10,38% vs. 10,5%) und einer
  **ähnlichen, aber nicht identischen** Wilson-CI ([9,80%, 10,98%] eigene Reproduktion vs.
  [9,7%, 11,4%] Claim — CI-Breite meiner größeren Stichprobe ist enger, wie bei mehr N erwartet).
  Mögliche Erklärungen (nicht abschließend prüfbar ohne Manuskriptzugriff): (a) der Claim bezieht
  sich auf eine frühere/kleinere DÖE-Ziehung mit weniger Monaten als die hier vorliegenden 14
  "live"-Monate, (b) eine engere Wertfeld-Definition (z. B. `contract.csv`/
  `procedureLotResult.csv` statt `noticeResult.csv`), oder (c) zusätzliche Filter (z. B.
  `procedureLegalBasis`), die im bereitgestellten Code nicht sichtbar sind. Die **Rate** ist
  plausibel reproduzierbar (~10,4-10,5%), die **exakte Fallzahl n=4.274 und Zähler=447 sind aus
  der bereitgestellten Evidenz NICHT reproduzierbar** — das ist der zentrale Befund dieses
  Kanal-Checks.
- **0,00-EUR im <100-Zähler enthalten?** JA, bestätigt: `val < 100.0` in
  `compute_doe_placeholder_stats()` (und in meiner Nachbildung) schließt `0.0` explizit mit ein
  (`val < PLACEHOLDER_THRESHOLD`, kein `val > 0`-Ausschluss). Live gefunden: 381 Records mit
  exakt 0,00 EUR im CAN-Standard∩CPV45-Sample — die "new 0.00 EUR variant" ist damit bestätigt
  vorhanden und im 10,x%-Zähler mitgezählt.
- **"span all 42 CPV divisions":** Nicht in `doe_live_results.json` enthalten (dort nur
  `monthly_stats`, `temporal_trend`, `h4_replication`, `meta` — keine CPV-Sektor-Aufschlüsselung).
  Die zugehörige Funktion `compute_cpv_sector_comparison()` existiert in `doe_crosscheck.py`, wird
  aber von `doe_live_analysis.py` (dem einzigen bereitgestellten Runner) nicht aufgerufen. Meine
  Ad-hoc-Ausführung dieser Funktion (min_notices=50, 14 Monate) liefert **45** Divisionen, nicht
  42 — bei einem anderen `min_notices`-Schwellenwert oder anderer Monatsauswahl könnte sich das
  ändern, aber aus der bereitgestellten Evidenz ist die "42"-Zahl nicht verifizierbar.

---

## Zusammenfassung

| Claim | Status |
|---|---|
| H4: 46/50 (92%), Value-Counts 44/1/1, v1.1 pre-filter, OPE, Notice-Level | **SUPPORTS_EXACT** |
| H5: 20/20 XML-bestätigt (Input-Artefakt, bereits im XML) | **SUPPORTS_EXACT** |
| H5: CI [83,2%, 100%] | **SUPPORTS_WITH_LIMITS** (= Clopper-Pearson exact, nicht Wilson; Sample-Provenienz nicht end-to-end im Code belegt) |
| H6: "10,7% pooled across all notice types" | **SUPPORTS_EXACT** |
| H6: "a new 0.00 EUR variant" | **SUPPORTS_EXACT** |
| H6: CAN-Standard n=4.274, 447 (10,5%), CI [9,7%,11,4%] | **NOT_ENOUGH_INFO** (Rate plausibel ~10,4%, aber n/Zähler aus Evidenz nicht reproduzierbar — eigene Reproduktion: n=10.331, ph=1.072) |
| H6: "span all 42 CPV divisions" | **NOT_ENOUGH_INFO** (nicht in JSON; eigene Ad-hoc-Rechnung: 45 Divisionen bei min_notices=50) |

**Wichtigster offener Punkt für den Autor:** Die CAN-Standard-Fallzahl n=4.274 (447 Platzhalter,
10,5%) lässt sich aus den bereitgestellten 14 DÖE-Monatsexporten NICHT reproduzieren — die volle
Reproduktion ergibt n=10.331 (1.072 Platzhalter, 10,38%). Falls das Manuskript n=4.274 nennt,
sollte geprüft werden, ob diese Zahl aus einer älteren/kleineren DÖE-Ziehung stammt oder ob die
"CAN-Standard"-Filterlogik im tatsächlich verwendeten Analyse-Code enger gefasst war als die hier
nachgebaute Definition (`noticeType == "can-standard"` ∩ CPV-Präfix `45` ∩ `noticeResult.noticeValue`
notna).
