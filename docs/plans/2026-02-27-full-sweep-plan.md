# Full Sweep: Neue Hypothesen, Lead-Vertiefung & ML-Anomaly-Detection

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Maximale investigative Tiefe — 9 neue Hypothesen testen, bestehende Leads vertiefen, Cross-Indikator-Interaktionen pruefen, ML-Anomaly-Detection anwenden. Alles statistisch gehaertet.

**Architecture:** Drei Phasen: (1) Domain-Recherche als strategische Grundlage, (2) Confounder-Bereinigung + neue Hypothesen als Analyse-Modul `scripts/analysis/full_sweep.py`, (3) ML-Anomaly-Detection + Interaktionsterme in `scripts/analysis/anomaly_detection.py`. Jede Phase produziert gehaertete Findings mit Null-Hypothese und p-Wert. Notebook `08_full_sweep.ipynb` visualisiert alles.

**Tech Stack:** Python 3.11+, pandas, numpy, scipy, scikit-learn (IsolationForest), rapidfuzz, pytest

**Pre-Registration:** Hypothesen H1–H9 + Interaktionsterme werden VOR Datenkontakt in diesem Plan festgelegt. Jede Analyse hat eine a-priori-Richtung. Explorative Funde werden als solche gekennzeichnet.

---

## Phase 0: Domain-Recherche (Baubranche Vergabebetrug)

### Task 0: Recherche — Bekannte Vergabe-Tricks im Baugewerbe

**Ziel:** Strategische Ableitung konkreter Test-Hypothesen aus realen Faellen.

**Files:**
- Create: `docs/research/2026-02-27-baubranche-vergabetricks.md`

**Step 1: Web-Recherche zu dokumentierten Faellen**

Recherchiere systematisch:
- Deutsche Gerichtsurteile zu Vergabebetrug im Bausektor (GWB §§ 97ff, StGB § 298 Submissionsabsprachen)
- BKartA-Entscheidungen (Bundeskartellamt) zu Baukartellen
- EU-OLAF-Berichte zu Vergabeunregelmaessigkeiten bei Bauprojekten
- OECD/Transparency International Studien zu Vergabe-Red-Flags
- Akademische Literatur: Fazekas/Toth (2016), Decarolis (2014/2022), Charron et al.
- Konkrete Fälle: Berliner Flughafen BER, Stuttgart 21, Autobahnbau-Kartelle

Dokumentiere pro Fall/Studie:
- **Trick/Mechanismus** (z.B. Ringbieten, Preisabsprache, Leistungsaenderung)
- **Datenmaessige Signatur** (Was waere in TED-Daten sichtbar?)
- **Bereits abgedeckt?** (Welcher unserer 7 Indikatoren erfasst das?)
- **Luecke?** (Was fehlt in unserem Modell?)

**Step 2: Strategische Ableitungen formulieren**

Aus den recherchierten Patterns:
- Welche neuen Hypothesen ergeben sich?
- Welche unserer H1–H9 werden bestaetigt/verfeinert?
- Gibt es Mechanismen, die TED-Daten NICHT abbilden koennen?

**Step 3: Dokument schreiben und committen**

Struktur:
```markdown
# Vergabe-Tricks im Baugewerbe — Domain-Recherche

## 1. Dokumentierte Mechanismen
### 1.1 Submissionsabsprachen (Ringbieten)
### 1.2 Low-Balling + Nachtraege
### 1.3 Scheinselbstaendige Bieter
### 1.4 Auftragssplitting unter Schwellenwert
### 1.5 Leistungsbeschreibungs-Manipulation
### 1.6 [weitere aus Recherche]

## 2. Datensignaturen in TED
## 3. Luecken in unserem Modell
## 4. Strategische Ableitungen fuer H1–H9
```

Run: `git add docs/research/2026-02-27-baubranche-vergabetricks.md && git commit -m "docs: add domain research on construction procurement fraud patterns"`

---

## Phase 1: Confounder-Bereinigung (H1, H3, H6)

> Diese drei Hypothesen korrigieren BESTEHENDE Indikatoren. Sie muessen VOR den neuen Hypothesen laufen, weil sie die Baseline veraendern.
> **WICHTIG:** Reihenfolge matters — erst Rahmenvereinbarungen, dann Zentraleinkauf, dann Losvergabe.

### Task 1: Rahmenvereinbarungs-Kontrolle (H6 — hoechste Prioritaet)

**Kontext:** B_FRA_AGREEMENT (100% Coverage) erklaert hohe Repeat-Winner-Raten LEGAL. Solange das nicht kontrolliert wird, sind die 157 gehaerteten Paare (Lead 3) angreifbar.

**Files:**
- Create: `scripts/analysis/full_sweep.py`
- Test: `tests/analysis/test_full_sweep.py`

**Step 1: Failing Test schreiben**

```python
# tests/analysis/test_full_sweep.py
import pandas as pd
import pytest
from scripts.analysis.full_sweep import analyze_framework_impact

class TestAnalyzeFrameworkImpact:
    def test_returns_expected_columns(self):
        scores = pd.DataFrame({
            "ID_NOTICE_CAN": [1, 2, 3, 4],
            "ind_4_repeat_winner": [0.8, 0.6, 0.9, 0.3],
            "integrity_index": [0.5, 0.4, 0.6, 0.2],
        })
        meta = pd.DataFrame({
            "ID_NOTICE_CAN": [1, 2, 3, 4],
            "B_FRA_AGREEMENT": ["Y", "N", "Y", "N"],
        })
        result = analyze_framework_impact(scores, meta)
        assert "is_framework" in result.columns
        assert "group" in result.columns
        assert "mean_ind4" in result.columns
        assert "mean_integrity" in result.columns
        assert "count" in result.columns

    def test_framework_higher_repeat_winner(self):
        """Rahmenvereinbarungen sollten hoehere Repeat-Winner-Scores haben."""
        scores = pd.DataFrame({
            "ID_NOTICE_CAN": range(100),
            "ind_4_repeat_winner": [0.8]*50 + [0.2]*50,
            "integrity_index": [0.5]*100,
        })
        meta = pd.DataFrame({
            "ID_NOTICE_CAN": range(100),
            "B_FRA_AGREEMENT": ["Y"]*50 + ["N"]*50,
        })
        result = analyze_framework_impact(scores, meta)
        fw = result[result["is_framework"]]["mean_ind4"].iloc[0]
        no_fw = result[~result["is_framework"]]["mean_ind4"].iloc[0]
        assert fw > no_fw

    def test_mann_whitney_p_value(self):
        scores = pd.DataFrame({
            "ID_NOTICE_CAN": range(20),
            "ind_4_repeat_winner": [0.9]*10 + [0.1]*10,
            "integrity_index": [0.5]*20,
        })
        meta = pd.DataFrame({
            "ID_NOTICE_CAN": range(20),
            "B_FRA_AGREEMENT": ["Y"]*10 + ["N"]*10,
        })
        result = analyze_framework_impact(scores, meta)
        assert "p_value_ind4" in result.columns
        assert result["p_value_ind4"].iloc[0] < 0.05
```

**Step 2: Run test, verify FAIL**

Run: `python -m pytest tests/analysis/test_full_sweep.py::TestAnalyzeFrameworkImpact -v`
Expected: FAIL (ModuleNotFoundError)

**Step 3: Implementierung**

```python
# scripts/analysis/full_sweep.py
"""Full Sweep: Confounder-Bereinigung, neue Hypothesen, Interaktionsterme.

Phase 1: Confounder (H1, H3, H6)
Phase 2: Neue Hypothesen (H2, H4, H5, H7, H8, H9)
Phase 3: Cross-Indikator-Interaktionen
"""
import numpy as np
import pandas as pd
from scipy import stats

from scripts.analysis.cluster_investigation import IND_COLS


def analyze_framework_impact(
    scores: pd.DataFrame,
    meta: pd.DataFrame,
) -> pd.DataFrame:
    """H6: Vergleicht Scores zwischen Rahmenvereinbarungen und Einzelvergaben.

    Berechnet Mann-Whitney-U-Test fuer ind_4_repeat_winner und integrity_index.
    """
    merged = scores.merge(meta[["ID_NOTICE_CAN", "B_FRA_AGREEMENT"]], on="ID_NOTICE_CAN")
    merged["is_framework"] = merged["B_FRA_AGREEMENT"].str.upper() == "Y"

    groups = []
    for is_fw, grp in merged.groupby("is_framework"):
        row = {
            "is_framework": is_fw,
            "group": "Rahmenvereinbarung" if is_fw else "Einzelvergabe",
            "count": len(grp),
            "mean_ind4": grp["ind_4_repeat_winner"].mean(),
            "mean_integrity": grp["integrity_index"].mean(),
        }
        groups.append(row)

    result = pd.DataFrame(groups)

    # Mann-Whitney U-Test
    fw_scores = merged.loc[merged["is_framework"], "ind_4_repeat_winner"].dropna()
    no_fw_scores = merged.loc[~merged["is_framework"], "ind_4_repeat_winner"].dropna()
    if len(fw_scores) > 0 and len(no_fw_scores) > 0:
        _, p_val = stats.mannwhitneyu(fw_scores, no_fw_scores, alternative="two-sided")
        result["p_value_ind4"] = p_val
    else:
        result["p_value_ind4"] = np.nan

    fw_int = merged.loc[merged["is_framework"], "integrity_index"].dropna()
    no_fw_int = merged.loc[~merged["is_framework"], "integrity_index"].dropna()
    if len(fw_int) > 0 and len(no_fw_int) > 0:
        _, p_val = stats.mannwhitneyu(fw_int, no_fw_int, alternative="two-sided")
        result["p_value_integrity"] = p_val
    else:
        result["p_value_integrity"] = np.nan

    return result
```

**Step 4: Tests gruen**

Run: `python -m pytest tests/analysis/test_full_sweep.py::TestAnalyzeFrameworkImpact -v`
Expected: 3 PASSED

**Step 5: Commit**

Run: `git add scripts/analysis/full_sweep.py tests/analysis/test_full_sweep.py && git commit -m "feat: add framework agreement impact analysis (H6)"`

---

### Task 2: Zentraleinkauf-Kontrolle (H1)

**Kontext:** B_ON_BEHALF (99.9%) + B_AWARDED_BY_CENTRAL_BODY (99.1%). Zentraleinkaeufer bedienen dutzende Auftraggeber — ueberschaetzt Ind 4 (Repeat Winner) und Ind 6 (Splitting) systematisch.

**Files:**
- Modify: `scripts/analysis/full_sweep.py`
- Test: `tests/analysis/test_full_sweep.py`

**Step 1: Failing Tests**

```python
class TestAnalyzeCentralPurchasing:
    def test_returns_comparison(self):
        scores = pd.DataFrame({
            "ID_NOTICE_CAN": [1, 2, 3, 4],
            "ind_4_repeat_winner": [0.8, 0.6, 0.9, 0.3],
            "ind_6_contract_splitting": [0.5, 0.1, 0.4, 0.0],
            "integrity_index": [0.5, 0.4, 0.6, 0.2],
        })
        meta = pd.DataFrame({
            "ID_NOTICE_CAN": [1, 2, 3, 4],
            "B_ON_BEHALF": ["Y", "N", "Y", "N"],
            "B_AWARDED_BY_CENTRAL_BODY": ["Y", "N", "N", "N"],
        })
        result = analyze_central_purchasing(scores, meta)
        assert "is_central" in result.columns
        assert "mean_ind4" in result.columns
        assert "mean_ind6" in result.columns
        assert len(result) == 2  # central vs non-central

    def test_central_flag_combines_both_fields(self):
        """is_central = B_ON_BEHALF=Y ODER B_AWARDED_BY_CENTRAL_BODY=Y"""
        scores = pd.DataFrame({
            "ID_NOTICE_CAN": [1, 2, 3],
            "ind_4_repeat_winner": [0.5, 0.5, 0.5],
            "ind_6_contract_splitting": [0.5, 0.5, 0.5],
            "integrity_index": [0.5, 0.5, 0.5],
        })
        meta = pd.DataFrame({
            "ID_NOTICE_CAN": [1, 2, 3],
            "B_ON_BEHALF": ["Y", "N", "N"],
            "B_AWARDED_BY_CENTRAL_BODY": ["N", "Y", "N"],
        })
        result = analyze_central_purchasing(scores, meta)
        central_count = result.loc[result["is_central"], "count"].iloc[0]
        assert central_count == 2  # beide als zentral
```

**Step 2: Run, verify FAIL**

**Step 3: Implementierung**

```python
def analyze_central_purchasing(
    scores: pd.DataFrame,
    meta: pd.DataFrame,
) -> pd.DataFrame:
    """H1: Vergleicht Scores zwischen Zentraleinkauf und Einzelvergabestellen.

    is_central = B_ON_BEHALF=Y ODER B_AWARDED_BY_CENTRAL_BODY=Y.
    Mann-Whitney-U-Test fuer ind_4 und ind_6.
    """
    cols = ["ID_NOTICE_CAN", "B_ON_BEHALF", "B_AWARDED_BY_CENTRAL_BODY"]
    merged = scores.merge(meta[cols], on="ID_NOTICE_CAN")
    merged["is_central"] = (
        (merged["B_ON_BEHALF"].str.upper() == "Y")
        | (merged["B_AWARDED_BY_CENTRAL_BODY"].str.upper() == "Y")
    )

    groups = []
    for is_c, grp in merged.groupby("is_central"):
        row = {
            "is_central": is_c,
            "group": "Zentraleinkauf" if is_c else "Einzelvergabestelle",
            "count": len(grp),
            "mean_ind4": grp["ind_4_repeat_winner"].mean(),
            "mean_ind6": grp["ind_6_contract_splitting"].mean(),
            "mean_integrity": grp["integrity_index"].mean(),
        }
        groups.append(row)

    result = pd.DataFrame(groups)

    # Mann-Whitney fuer ind_4
    c_ind4 = merged.loc[merged["is_central"], "ind_4_repeat_winner"].dropna()
    nc_ind4 = merged.loc[~merged["is_central"], "ind_4_repeat_winner"].dropna()
    if len(c_ind4) > 0 and len(nc_ind4) > 0:
        _, p = stats.mannwhitneyu(c_ind4, nc_ind4, alternative="two-sided")
        result["p_value_ind4"] = p
    else:
        result["p_value_ind4"] = np.nan

    # Mann-Whitney fuer ind_6
    c_ind6 = merged.loc[merged["is_central"], "ind_6_contract_splitting"].dropna()
    nc_ind6 = merged.loc[~merged["is_central"], "ind_6_contract_splitting"].dropna()
    if len(c_ind6) > 0 and len(nc_ind6) > 0:
        _, p = stats.mannwhitneyu(c_ind6, nc_ind6, alternative="two-sided")
        result["p_value_ind6"] = p
    else:
        result["p_value_ind6"] = np.nan

    return result
```

**Step 4: Tests gruen**

**Step 5: Commit**

Run: `git add -u && git commit -m "feat: add central purchasing impact analysis (H1)"`

---

### Task 3: Losvergabe-Korrektur (H3)

**Kontext:** NUMBER_AWARDS > 1 → Losvergabe. Ind 6 (Splitting) schlaegt bei Losvergaben mechanisch an. Schaerfer: NUMBER_AWARDS vs. LOTS_NUMBER vergleichen.

**Files:**
- Modify: `scripts/analysis/full_sweep.py`
- Test: `tests/analysis/test_full_sweep.py`

**Step 1: Failing Tests**

```python
class TestAnalyzeLotAwardSplitting:
    def test_returns_categories(self):
        scores = pd.DataFrame({
            "ID_NOTICE_CAN": [1, 2, 3],
            "ind_6_contract_splitting": [0.8, 0.3, 0.0],
            "integrity_index": [0.5, 0.3, 0.1],
        })
        meta = pd.DataFrame({
            "ID_NOTICE_CAN": [1, 2, 3],
            "NUMBER_AWARDS": [3, 1, 1],
            "LOTS_NUMBER": [3, 1, 1],
        })
        result = analyze_lot_award_splitting(scores, meta)
        assert "category" in result.columns
        assert set(result["category"]) == {"single_award", "lot_award"}

    def test_multi_award_higher_splitting_score(self):
        scores = pd.DataFrame({
            "ID_NOTICE_CAN": range(20),
            "ind_6_contract_splitting": [0.7]*10 + [0.1]*10,
            "integrity_index": [0.5]*20,
        })
        meta = pd.DataFrame({
            "ID_NOTICE_CAN": range(20),
            "NUMBER_AWARDS": [3]*10 + [1]*10,
            "LOTS_NUMBER": [3]*10 + [1]*10,
        })
        result = analyze_lot_award_splitting(scores, meta)
        lot_mean = result.loc[result["category"] == "lot_award", "mean_ind6"].iloc[0]
        single_mean = result.loc[result["category"] == "single_award", "mean_ind6"].iloc[0]
        assert lot_mean > single_mean

    def test_excess_awards_detected(self):
        """NUMBER_AWARDS > LOTS_NUMBER = echtes Signal (mehr Zuschlaege als Lose)"""
        scores = pd.DataFrame({
            "ID_NOTICE_CAN": [1, 2],
            "ind_6_contract_splitting": [0.5, 0.5],
            "integrity_index": [0.5, 0.5],
        })
        meta = pd.DataFrame({
            "ID_NOTICE_CAN": [1, 2],
            "NUMBER_AWARDS": [5, 2],
            "LOTS_NUMBER": [3, 2],
        })
        result = analyze_lot_award_splitting(scores, meta)
        assert "excess_award" in set(result["category"])
```

**Step 2: Run, verify FAIL**

**Step 3: Implementierung**

```python
def analyze_lot_award_splitting(
    scores: pd.DataFrame,
    meta: pd.DataFrame,
) -> pd.DataFrame:
    """H3: Trennt Losvergaben von echtem Splitting.

    Kategorien:
    - single_award: NUMBER_AWARDS <= 1
    - lot_award: NUMBER_AWARDS == LOTS_NUMBER (regulaere Losvergabe)
    - excess_award: NUMBER_AWARDS > LOTS_NUMBER (mehr Zuschlaege als Lose)
    """
    cols = ["ID_NOTICE_CAN", "NUMBER_AWARDS", "LOTS_NUMBER"]
    merged = scores.merge(meta[cols], on="ID_NOTICE_CAN")

    def _categorize(row):
        na = row.get("NUMBER_AWARDS", 1)
        lots = row.get("LOTS_NUMBER", 1)
        if pd.isna(na) or na <= 1:
            return "single_award"
        if not pd.isna(lots) and na > lots:
            return "excess_award"
        return "lot_award"

    merged["category"] = merged.apply(_categorize, axis=1)

    groups = []
    for cat, grp in merged.groupby("category"):
        groups.append({
            "category": cat,
            "count": len(grp),
            "mean_ind6": grp["ind_6_contract_splitting"].mean(),
            "mean_integrity": grp["integrity_index"].mean(),
        })

    result = pd.DataFrame(groups)

    # Kruskal-Wallis-Test (3 Gruppen)
    group_scores = [
        g["ind_6_contract_splitting"].dropna().values
        for _, g in merged.groupby("category")
    ]
    group_scores = [g for g in group_scores if len(g) > 0]
    if len(group_scores) >= 2:
        _, p = stats.kruskal(*group_scores)
        result["p_value_kruskal"] = p
    else:
        result["p_value_kruskal"] = np.nan

    return result
```

**Step 4: Tests gruen**

**Step 5: Commit**

Run: `git add -u && git commit -m "feat: add lot-award splitting correction (H3)"`

---

## Phase 2: Neue Hypothesen (H2, H4, H5, H7, H8, H9)

### Task 4: Vergabekriterium-Interaktion (H2)

**Kontext:** CRIT_CODE (93.8%): L=nur Preis, M=wirtschaftlichstes Angebot. Hypothese: CRIT_CODE=L + Single Bidder = staerkstes Integritaetsmuster.

**Files:**
- Modify: `scripts/analysis/full_sweep.py`
- Test: `tests/analysis/test_full_sweep.py`

**Step 1: Failing Tests**

```python
class TestAnalyzeAwardCriteria:
    def test_returns_crosstab(self):
        scores = pd.DataFrame({
            "ID_NOTICE_CAN": range(4),
            "ind_1_single_bidder": [1.0, 0.0, 1.0, 0.0],
            "integrity_index": [0.6, 0.3, 0.5, 0.2],
        })
        meta = pd.DataFrame({
            "ID_NOTICE_CAN": range(4),
            "CRIT_CODE": ["L", "L", "M", "M"],
            "NUMBER_OFFERS": [1, 5, 1, 3],
        })
        result = analyze_award_criteria(scores, meta)
        assert "crit_code" in result.columns
        assert "is_single_bidder" in result.columns
        assert "mean_integrity" in result.columns

    def test_lowest_price_single_bidder_highest_score(self):
        n = 100
        scores = pd.DataFrame({
            "ID_NOTICE_CAN": range(n),
            "ind_1_single_bidder": [1.0]*25 + [0.0]*25 + [1.0]*25 + [0.0]*25,
            "integrity_index": [0.8]*25 + [0.3]*25 + [0.5]*25 + [0.2]*25,
        })
        meta = pd.DataFrame({
            "ID_NOTICE_CAN": range(n),
            "CRIT_CODE": ["L"]*50 + ["M"]*50,
            "NUMBER_OFFERS": [1]*25 + [5]*25 + [1]*25 + [5]*25,
        })
        result = analyze_award_criteria(scores, meta)
        l_single = result[(result["crit_code"] == "L") & result["is_single_bidder"]]
        assert l_single["mean_integrity"].iloc[0] > 0.7
```

**Step 2: Run, verify FAIL**

**Step 3: Implementierung**

```python
def analyze_award_criteria(
    scores: pd.DataFrame,
    meta: pd.DataFrame,
) -> pd.DataFrame:
    """H2: Crosstab CRIT_CODE x Single-Bidder.

    Hypothese: L (nur Preis) + Single Bidder = hoechstes Integritaetsrisiko.
    Berechnet Chi-Quadrat-Test fuer Unabhaengigkeit.
    """
    cols = ["ID_NOTICE_CAN", "CRIT_CODE", "NUMBER_OFFERS"]
    merged = scores.merge(meta[cols], on="ID_NOTICE_CAN")
    merged = merged.dropna(subset=["CRIT_CODE", "NUMBER_OFFERS"])
    merged["is_single_bidder"] = merged["NUMBER_OFFERS"] == 1

    # Nur L und M behalten (andere Codes sind selten/unklar)
    merged = merged[merged["CRIT_CODE"].isin(["L", "M"])]

    groups = []
    for (crit, single), grp in merged.groupby(["CRIT_CODE", "is_single_bidder"]):
        groups.append({
            "crit_code": crit,
            "is_single_bidder": single,
            "count": len(grp),
            "mean_integrity": grp["integrity_index"].mean(),
            "mean_ind1": grp["ind_1_single_bidder"].mean() if "ind_1_single_bidder" in grp else np.nan,
        })

    result = pd.DataFrame(groups)

    # Chi-Quadrat: Sind L-Vergaben haeufiger Single-Bidder?
    contingency = pd.crosstab(merged["CRIT_CODE"], merged["is_single_bidder"])
    if contingency.shape == (2, 2):
        chi2, p, _, _ = stats.chi2_contingency(contingency)
        result["chi2"] = chi2
        result["p_value_chi2"] = p
    else:
        result["chi2"] = np.nan
        result["p_value_chi2"] = np.nan

    return result
```

**Step 4: Tests gruen**

**Step 5: Commit**

Run: `git add -u && git commit -m "feat: add award criteria interaction analysis (H2)"`

---

### Task 5: Bietergemeinschaften (H4)

**Kontext:** B_AWARDED_TO_A_GROUP (82.5%). Bietergemeinschaften koennen Wettbewerb simulieren — NUMBER_OFFERS weniger aussagekraeftig.

**Files:**
- Modify: `scripts/analysis/full_sweep.py`
- Test: `tests/analysis/test_full_sweep.py`

**Step 1: Failing Tests**

```python
class TestAnalyzeBidderGroups:
    def test_returns_comparison(self):
        scores = pd.DataFrame({
            "ID_NOTICE_CAN": range(4),
            "ind_1_single_bidder": [0.5, 0.5, 0.5, 0.5],
            "integrity_index": [0.5, 0.5, 0.5, 0.5],
        })
        meta = pd.DataFrame({
            "ID_NOTICE_CAN": range(4),
            "B_AWARDED_TO_A_GROUP": ["Y", "N", "Y", "N"],
            "NUMBER_OFFERS": [3, 3, 1, 1],
        })
        result = analyze_bidder_groups(scores, meta)
        assert "is_group" in result.columns
        assert "mean_offers" in result.columns
        assert len(result) == 2

    def test_groups_have_more_offers(self):
        """Bietergemeinschaften: mehr Angebote (Wettbewerbssimulation-Hypothese)"""
        scores = pd.DataFrame({
            "ID_NOTICE_CAN": range(20),
            "ind_1_single_bidder": [0.3]*10 + [0.7]*10,
            "integrity_index": [0.4]*10 + [0.5]*10,
        })
        meta = pd.DataFrame({
            "ID_NOTICE_CAN": range(20),
            "B_AWARDED_TO_A_GROUP": ["Y"]*10 + ["N"]*10,
            "NUMBER_OFFERS": [5]*10 + [2]*10,
        })
        result = analyze_bidder_groups(scores, meta)
        grp_offers = result.loc[result["is_group"], "mean_offers"].iloc[0]
        no_grp_offers = result.loc[~result["is_group"], "mean_offers"].iloc[0]
        assert grp_offers > no_grp_offers
```

**Step 2: Run, verify FAIL**

**Step 3: Implementierung**

```python
def analyze_bidder_groups(
    scores: pd.DataFrame,
    meta: pd.DataFrame,
) -> pd.DataFrame:
    """H4: Vergleicht Bietergemeinschaften vs. Einzelbieter.

    Prueft ob Bietergemeinschaften hoehere NUMBER_OFFERS haben
    und ob Ind 1 (Single Bidder) bei Gruppen anders verteilt ist.
    """
    cols = ["ID_NOTICE_CAN", "B_AWARDED_TO_A_GROUP", "NUMBER_OFFERS"]
    merged = scores.merge(meta[cols], on="ID_NOTICE_CAN")
    merged = merged.dropna(subset=["B_AWARDED_TO_A_GROUP"])
    merged["is_group"] = merged["B_AWARDED_TO_A_GROUP"].str.upper() == "Y"

    groups = []
    for is_g, grp in merged.groupby("is_group"):
        groups.append({
            "is_group": is_g,
            "group": "Bietergemeinschaft" if is_g else "Einzelbieter",
            "count": len(grp),
            "mean_ind1": grp["ind_1_single_bidder"].mean(),
            "mean_offers": grp["NUMBER_OFFERS"].mean(),
            "single_bidder_rate": (grp["NUMBER_OFFERS"] == 1).mean(),
            "mean_integrity": grp["integrity_index"].mean(),
        })

    result = pd.DataFrame(groups)

    # Mann-Whitney fuer NUMBER_OFFERS
    g_offers = merged.loc[merged["is_group"], "NUMBER_OFFERS"].dropna()
    ng_offers = merged.loc[~merged["is_group"], "NUMBER_OFFERS"].dropna()
    if len(g_offers) > 0 and len(ng_offers) > 0:
        _, p = stats.mannwhitneyu(g_offers, ng_offers, alternative="two-sided")
        result["p_value_offers"] = p
    else:
        result["p_value_offers"] = np.nan

    return result
```

**Step 4: Tests gruen**

**Step 5: Commit**

Run: `git add -u && git commit -m "feat: add bidder group analysis (H4)"`

---

### Task 6: EU-Fonds-Kontrolle (H5)

**Kontext:** B_EU_FUNDS (98.7%). EU-kofinanzierte Auftraege haben strengere Pruefung. Erwartung: niedrigere Scores. Wenn NICHT → starkes Signal.

**Files:**
- Modify: `scripts/analysis/full_sweep.py`
- Test: `tests/analysis/test_full_sweep.py`

**Step 1: Failing Tests**

```python
class TestAnalyzeEuFunds:
    def test_returns_comparison(self):
        scores = pd.DataFrame({
            "ID_NOTICE_CAN": range(4),
            "integrity_index": [0.5, 0.3, 0.6, 0.2],
        })
        meta = pd.DataFrame({
            "ID_NOTICE_CAN": range(4),
            "B_EU_FUNDS": ["Y", "N", "Y", "N"],
        })
        result = analyze_eu_funds(scores, meta)
        assert "is_eu_funded" in result.columns
        assert "mean_integrity" in result.columns

    def test_per_indicator_breakdown(self):
        scores = pd.DataFrame({
            "ID_NOTICE_CAN": range(4),
            "ind_1_single_bidder": [0.5]*4,
            "ind_2_short_deadline": [0.5]*4,
            "ind_3_procedure_transparency": [0.5]*4,
            "ind_4_repeat_winner": [0.5]*4,
            "ind_5_price_anomaly": [0.5]*4,
            "ind_6_contract_splitting": [0.5]*4,
            "ind_8_contract_amendments": [0.5]*4,
            "integrity_index": [0.5]*4,
        })
        meta = pd.DataFrame({
            "ID_NOTICE_CAN": range(4),
            "B_EU_FUNDS": ["Y", "N", "Y", "N"],
        })
        result = analyze_eu_funds(scores, meta)
        # Sollte pro Indikator Mittelwerte haben
        assert "mean_ind_1_single_bidder" in result.columns
```

**Step 2: Run, verify FAIL**

**Step 3: Implementierung**

```python
def analyze_eu_funds(
    scores: pd.DataFrame,
    meta: pd.DataFrame,
) -> pd.DataFrame:
    """H5: Vergleicht EU-kofinanzierte vs. nationale Vergaben.

    Erwartet: EU-gefuerderte haben niedrigere Scores (strengere Pruefung).
    Berechnet Effektgroesse (Cohen's d) und Mann-Whitney pro Indikator.
    """
    merged = scores.merge(meta[["ID_NOTICE_CAN", "B_EU_FUNDS"]], on="ID_NOTICE_CAN")
    merged = merged.dropna(subset=["B_EU_FUNDS"])
    merged["is_eu_funded"] = merged["B_EU_FUNDS"].str.upper() == "Y"

    ind_cols = [c for c in IND_COLS if c in merged.columns]

    groups = []
    for is_eu, grp in merged.groupby("is_eu_funded"):
        row = {
            "is_eu_funded": is_eu,
            "group": "EU-kofinanziert" if is_eu else "National",
            "count": len(grp),
            "mean_integrity": grp["integrity_index"].mean(),
        }
        for col in ind_cols:
            row[f"mean_{col}"] = grp[col].mean()
        groups.append(row)

    result = pd.DataFrame(groups)

    # Mann-Whitney pro Indikator
    for col in ind_cols:
        eu_vals = merged.loc[merged["is_eu_funded"], col].dropna()
        nat_vals = merged.loc[~merged["is_eu_funded"], col].dropna()
        if len(eu_vals) > 0 and len(nat_vals) > 0:
            _, p = stats.mannwhitneyu(eu_vals, nat_vals, alternative="two-sided")
            result[f"p_{col}"] = p
        else:
            result[f"p_{col}"] = np.nan

    return result
```

**Step 4: Tests gruen**

**Step 5: Commit**

Run: `git add -u && git commit -m "feat: add EU funds impact analysis (H5)"`

---

### Task 7: E-Auktion, Subunternehmer, Geographische Distanz (H7, H8, H9)

**Kontext:** Drei kleinere Hypothesen, aehnliche Struktur. Zusammengefasst in einer Funktion.

**Files:**
- Modify: `scripts/analysis/full_sweep.py`
- Test: `tests/analysis/test_full_sweep.py`

**Step 1: Failing Tests**

```python
class TestAnalyzeContextFlags:
    def test_returns_all_flags(self):
        scores = pd.DataFrame({
            "ID_NOTICE_CAN": range(4),
            "ind_1_single_bidder": [0.5]*4,
            "integrity_index": [0.5]*4,
        })
        meta = pd.DataFrame({
            "ID_NOTICE_CAN": range(4),
            "B_ELECTRONIC_AUCTION": ["Y", "N", "Y", "N"],
            "B_SUBCONTRACTED": ["Y", "Y", "N", "N"],
        })
        result = analyze_context_flags(scores, meta,
            flags=["B_ELECTRONIC_AUCTION", "B_SUBCONTRACTED"])
        assert "flag_name" in result.columns
        assert set(result["flag_name"]) == {"B_ELECTRONIC_AUCTION", "B_SUBCONTRACTED"}

    def test_p_values_present(self):
        n = 40
        scores = pd.DataFrame({
            "ID_NOTICE_CAN": range(n),
            "ind_1_single_bidder": np.random.RandomState(42).rand(n),
            "integrity_index": np.random.RandomState(42).rand(n),
        })
        meta = pd.DataFrame({
            "ID_NOTICE_CAN": range(n),
            "B_ELECTRONIC_AUCTION": ["Y"]*(n//2) + ["N"]*(n//2),
        })
        result = analyze_context_flags(scores, meta,
            flags=["B_ELECTRONIC_AUCTION"])
        assert "p_value_integrity" in result.columns


class TestAnalyzeGeographicDistance:
    def test_returns_distance_stats(self):
        meta = pd.DataFrame({
            "ID_NOTICE_CAN": [1, 2, 3],
            "CAE_POSTAL_CODE": ["10115", "80331", "10115"],
            "WIN_POSTAL_CODE": ["10117", "20095", "80331"],
        })
        scores = pd.DataFrame({
            "ID_NOTICE_CAN": [1, 2, 3],
            "integrity_index": [0.3, 0.7, 0.5],
        })
        result = analyze_geographic_proximity(scores, meta)
        assert "same_plz_prefix" in result.columns
        assert "mean_integrity" in result.columns

    def test_same_region_lower_score(self):
        """Lokale Vergabe = Normalfall → niedrigere Scores erwartet"""
        scores = pd.DataFrame({
            "ID_NOTICE_CAN": range(20),
            "integrity_index": [0.2]*10 + [0.6]*10,
        })
        meta = pd.DataFrame({
            "ID_NOTICE_CAN": range(20),
            "CAE_POSTAL_CODE": ["10115"]*10 + ["10115"]*10,
            "WIN_POSTAL_CODE": ["10117"]*10 + ["80331"]*10,
        })
        result = analyze_geographic_proximity(scores, meta)
        local = result.loc[result["same_plz_prefix"], "mean_integrity"].iloc[0]
        remote = result.loc[~result["same_plz_prefix"], "mean_integrity"].iloc[0]
        assert local < remote
```

**Step 2: Run, verify FAIL**

**Step 3: Implementierung**

```python
def analyze_context_flags(
    scores: pd.DataFrame,
    meta: pd.DataFrame,
    flags: list[str] | None = None,
) -> pd.DataFrame:
    """H7/H8: Generische Flag-Analyse (Y/N Spalten vs. Score).

    Berechnet Mann-Whitney pro Flag x integrity_index.
    """
    if flags is None:
        flags = ["B_ELECTRONIC_AUCTION", "B_SUBCONTRACTED"]

    rows = []
    for flag in flags:
        if flag not in meta.columns:
            continue
        merged = scores.merge(meta[["ID_NOTICE_CAN", flag]], on="ID_NOTICE_CAN")
        merged = merged.dropna(subset=[flag])
        merged["_flag"] = merged[flag].str.upper() == "Y"

        for val, grp in merged.groupby("_flag"):
            rows.append({
                "flag_name": flag,
                "flag_value": val,
                "count": len(grp),
                "mean_integrity": grp["integrity_index"].mean(),
                "mean_ind1": grp["ind_1_single_bidder"].mean() if "ind_1_single_bidder" in grp else np.nan,
            })

        # Mann-Whitney
        y_vals = merged.loc[merged["_flag"], "integrity_index"].dropna()
        n_vals = merged.loc[~merged["_flag"], "integrity_index"].dropna()
        if len(y_vals) > 0 and len(n_vals) > 0:
            _, p = stats.mannwhitneyu(y_vals, n_vals, alternative="two-sided")
            for r in rows[-2:]:
                r["p_value_integrity"] = p

    return pd.DataFrame(rows)


def analyze_geographic_proximity(
    scores: pd.DataFrame,
    meta: pd.DataFrame,
    plz_prefix_len: int = 2,
) -> pd.DataFrame:
    """H9: Vergleicht lokale vs. entfernte Vergaben anhand PLZ-Praefix.

    same_plz_prefix = Buyer und Supplier teilen die ersten N Ziffern der PLZ.
    Hypothese: Lokale Vergabe = Normalfall im Bau → niedrigere Scores.
    """
    cols = ["ID_NOTICE_CAN", "CAE_POSTAL_CODE", "WIN_POSTAL_CODE"]
    merged = scores.merge(meta[cols], on="ID_NOTICE_CAN")
    merged = merged.dropna(subset=["CAE_POSTAL_CODE", "WIN_POSTAL_CODE"])

    merged["cae_prefix"] = merged["CAE_POSTAL_CODE"].astype(str).str[:plz_prefix_len]
    merged["win_prefix"] = merged["WIN_POSTAL_CODE"].astype(str).str[:plz_prefix_len]
    merged["same_plz_prefix"] = merged["cae_prefix"] == merged["win_prefix"]

    groups = []
    for same, grp in merged.groupby("same_plz_prefix"):
        groups.append({
            "same_plz_prefix": same,
            "group": "Lokal" if same else "Entfernt",
            "count": len(grp),
            "mean_integrity": grp["integrity_index"].mean(),
        })

    result = pd.DataFrame(groups)

    # Mann-Whitney
    local = merged.loc[merged["same_plz_prefix"], "integrity_index"].dropna()
    remote = merged.loc[~merged["same_plz_prefix"], "integrity_index"].dropna()
    if len(local) > 0 and len(remote) > 0:
        _, p = stats.mannwhitneyu(local, remote, alternative="two-sided")
        result["p_value"] = p
    else:
        result["p_value"] = np.nan

    return result
```

**Step 4: Tests gruen**

**Step 5: Commit**

Run: `git add -u && git commit -m "feat: add context flags and geographic proximity analysis (H7/H8/H9)"`

---

## Phase 3: Cross-Indikator-Interaktionen

### Task 8: Low-Ball + Nachtrag Interaktion (Ind 5 x Ind 8)

**Kontext:** DER klassische Korruptionsmechanismus im Bau — niedriger Erstpreis + hohe Nachtraege. Bisher als Einzelindikatoren, aber nie als Interaktionsterm.

**Files:**
- Modify: `scripts/analysis/full_sweep.py`
- Test: `tests/analysis/test_full_sweep.py`

**Step 1: Failing Tests**

```python
class TestLowBallAmendment:
    def test_returns_interaction_score(self):
        scores = pd.DataFrame({
            "ID_NOTICE_CAN": range(4),
            "ind_5_price_anomaly": [0.9, 0.1, 0.9, 0.1],
            "ind_8_contract_amendments": [0.9, 0.9, 0.1, 0.1],
            "integrity_index": [0.5]*4,
        })
        result = compute_lowball_amendment_interaction(scores)
        assert "interaction_score" in result.columns
        # Hoechster Score bei hohem Ind 5 UND hohem Ind 8
        top = result.sort_values("interaction_score", ascending=False).iloc[0]
        assert top["ind_5_price_anomaly"] > 0.5
        assert top["ind_8_contract_amendments"] > 0.5

    def test_quantifies_top_n(self):
        n = 100
        rng = np.random.RandomState(42)
        scores = pd.DataFrame({
            "ID_NOTICE_CAN": range(n),
            "ind_5_price_anomaly": rng.rand(n),
            "ind_8_contract_amendments": rng.rand(n),
            "integrity_index": rng.rand(n),
        })
        result = compute_lowball_amendment_interaction(scores, top_n=10)
        assert len(result) == 10
```

**Step 2: Run, verify FAIL**

**Step 3: Implementierung**

```python
def compute_lowball_amendment_interaction(
    scores: pd.DataFrame,
    top_n: int | None = None,
) -> pd.DataFrame:
    """Interaktionsterm: Ind 5 (Preis) x Ind 8 (Nachtraege).

    Low-Ball + hohe Nachtraege = klassischer Korruptionsmechanismus.
    interaction_score = ind_5 * ind_8 (geometrisches Mittel wuerde zu viele NaN erzeugen).
    """
    df = scores[["ID_NOTICE_CAN", "ind_5_price_anomaly", "ind_8_contract_amendments", "integrity_index"]].copy()
    df = df.dropna(subset=["ind_5_price_anomaly", "ind_8_contract_amendments"])
    df["interaction_score"] = df["ind_5_price_anomaly"] * df["ind_8_contract_amendments"]
    df = df.sort_values("interaction_score", ascending=False)

    if top_n is not None:
        df = df.head(top_n)

    return df.reset_index(drop=True)
```

**Step 4: Tests gruen**

**Step 5: Commit**

Run: `git add -u && git commit -m "feat: add low-ball amendment interaction term (Ind5 x Ind8)"`

---

### Task 9: Single-Bidder x Verfahrenstyp Interaktion (Ind 1 x Ind 3)

**Kontext:** Single Bidder bei Direktvergabe (AWP/NOC) ist LEGAL — kein Signal. Aber Single Bidder bei offenem Verfahren (OPE) ist ungewoehnlich.

**Files:**
- Modify: `scripts/analysis/full_sweep.py`
- Test: `tests/analysis/test_full_sweep.py`

**Step 1: Failing Tests**

```python
class TestSingleBidderProcedure:
    def test_crosstab_by_procedure(self):
        scores = pd.DataFrame({
            "ID_NOTICE_CAN": range(6),
            "ind_1_single_bidder": [1.0, 0.0, 1.0, 0.0, 1.0, 0.0],
            "integrity_index": [0.5]*6,
        })
        meta = pd.DataFrame({
            "ID_NOTICE_CAN": range(6),
            "TOP_TYPE": ["OPE", "OPE", "NOC", "NOC", "AWP", "AWP"],
            "NUMBER_OFFERS": [1, 5, 1, 3, 1, 1],
        })
        result = analyze_single_bidder_by_procedure(scores, meta)
        assert "procedure" in result.columns
        assert "single_bidder_rate" in result.columns
        # OPE sollte niedrigere Single-Bidder-Rate haben als AWP
        ope_rate = result.loc[result["procedure"] == "OPE", "single_bidder_rate"].iloc[0]
        awp_rate = result.loc[result["procedure"] == "AWP", "single_bidder_rate"].iloc[0]
        assert ope_rate <= awp_rate
```

**Step 2: Run, verify FAIL**

**Step 3: Implementierung**

```python
def analyze_single_bidder_by_procedure(
    scores: pd.DataFrame,
    meta: pd.DataFrame,
) -> pd.DataFrame:
    """Interaktion Ind 1 x Ind 3: Single Bidder nach Verfahrenstyp.

    Single Bidder bei OPE = auffaellig.
    Single Bidder bei AWP/NOC = erwartet (legal).
    """
    merged = scores.merge(
        meta[["ID_NOTICE_CAN", "TOP_TYPE", "NUMBER_OFFERS"]],
        on="ID_NOTICE_CAN",
    )
    merged = merged.dropna(subset=["TOP_TYPE", "NUMBER_OFFERS"])
    merged["is_single"] = merged["NUMBER_OFFERS"] == 1

    groups = []
    for proc, grp in merged.groupby("TOP_TYPE"):
        groups.append({
            "procedure": proc,
            "count": len(grp),
            "single_bidder_rate": grp["is_single"].mean(),
            "mean_ind1": grp["ind_1_single_bidder"].mean(),
            "mean_integrity": grp["integrity_index"].mean(),
        })

    result = pd.DataFrame(groups).sort_values("single_bidder_rate", ascending=False)

    # Chi-Quadrat: Ist Single-Bidder-Rate abhaengig vom Verfahren?
    contingency = pd.crosstab(merged["TOP_TYPE"], merged["is_single"])
    if contingency.shape[0] >= 2 and contingency.shape[1] == 2:
        chi2, p, _, _ = stats.chi2_contingency(contingency)
        result["chi2"] = chi2
        result["p_value_chi2"] = p

    return result.reset_index(drop=True)
```

**Step 4: Tests gruen**

**Step 5: Commit**

Run: `git add -u && git commit -m "feat: add single-bidder by procedure interaction (Ind1 x Ind3)"`

---

## Phase 4: ML-Anomaly-Detection

### Task 10: Isolation Forest auf Indikator-Vektor

**Kontext:** Bisheriger Score = gewichteter Durchschnitt. Isolation Forest erkennt multivariate Ausreisser, die der lineare Score verpasst (z.B. ungewoehnliche Indikator-Kombinationen).

**Files:**
- Create: `scripts/analysis/anomaly_detection.py`
- Test: `tests/analysis/test_anomaly_detection.py`

**Step 1: Failing Tests**

```python
# tests/analysis/test_anomaly_detection.py
import numpy as np
import pandas as pd
import pytest
from scripts.analysis.anomaly_detection import fit_isolation_forest

class TestIsolationForest:
    def test_returns_anomaly_column(self):
        rng = np.random.RandomState(42)
        n = 200
        scores = pd.DataFrame({
            "ID_NOTICE_CAN": range(n),
            "ind_1_single_bidder": rng.rand(n),
            "ind_2_short_deadline": rng.rand(n),
            "ind_3_procedure_transparency": rng.rand(n),
            "ind_4_repeat_winner": rng.rand(n),
            "ind_5_price_anomaly": rng.rand(n),
            "ind_6_contract_splitting": rng.rand(n),
            "ind_8_contract_amendments": rng.rand(n),
            "integrity_index": rng.rand(n),
        })
        result = fit_isolation_forest(scores)
        assert "is_anomaly" in result.columns
        assert "anomaly_score" in result.columns
        assert result["is_anomaly"].dtype == bool

    def test_detects_planted_anomaly(self):
        rng = np.random.RandomState(42)
        n = 500
        # Normale Daten: niedrige Scores
        normal = rng.rand(n - 5, 7) * 0.3
        # Anomalien: alle Indikatoren hoch
        anomalies = np.full((5, 7), 0.95)
        data = np.vstack([normal, anomalies])

        ind_cols = [
            "ind_1_single_bidder", "ind_2_short_deadline",
            "ind_3_procedure_transparency", "ind_4_repeat_winner",
            "ind_5_price_anomaly", "ind_6_contract_splitting",
            "ind_8_contract_amendments",
        ]
        scores = pd.DataFrame(data, columns=ind_cols)
        scores["ID_NOTICE_CAN"] = range(n)
        scores["integrity_index"] = scores[ind_cols].mean(axis=1)

        result = fit_isolation_forest(scores, contamination=0.02)
        # Mindestens 3 der 5 gepflanzten Anomalien sollten erkannt werden
        anomaly_ids = set(result.loc[result["is_anomaly"], "ID_NOTICE_CAN"])
        planted_ids = set(range(n - 5, n))
        overlap = anomaly_ids & planted_ids
        assert len(overlap) >= 3

    def test_nan_handling(self):
        """NaN-Werte sollten mit Median imputiert werden."""
        rng = np.random.RandomState(42)
        n = 100
        scores = pd.DataFrame({
            "ID_NOTICE_CAN": range(n),
            "ind_1_single_bidder": rng.rand(n),
            "ind_2_short_deadline": rng.rand(n),
            "ind_3_procedure_transparency": rng.rand(n),
            "ind_4_repeat_winner": [np.nan]*20 + list(rng.rand(80)),
            "ind_5_price_anomaly": [np.nan]*30 + list(rng.rand(70)),
            "ind_6_contract_splitting": rng.rand(n),
            "ind_8_contract_amendments": rng.rand(n),
            "integrity_index": rng.rand(n),
        })
        result = fit_isolation_forest(scores)
        assert len(result) == n  # Alle Records, keine gedroppt
        assert not result["anomaly_score"].isna().any()
```

**Step 2: Run, verify FAIL**

**Step 3: Implementierung**

```python
# scripts/analysis/anomaly_detection.py
"""ML-basierte Anomaly Detection fuer Integritaets-Indikatoren.

Ergaenzt den linearen Score um multivariate Ausreisser-Erkennung.
Explorativ — Findings muessen gegen Base-Rate gehaertet werden.
"""
import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest

from scripts.analysis.cluster_investigation import IND_COLS


def fit_isolation_forest(
    scores: pd.DataFrame,
    contamination: float = 0.05,
    random_state: int = 42,
) -> pd.DataFrame:
    """Isolation Forest auf 7-Indikator-Vektor.

    NaN-Werte werden mit Spalten-Median imputiert.
    Gibt DataFrame mit is_anomaly (bool) und anomaly_score (float) zurueck.
    """
    ind_cols = [c for c in IND_COLS if c in scores.columns]
    feature_df = scores[ind_cols].copy()

    # Median-Imputation fuer NaN
    for col in ind_cols:
        median_val = feature_df[col].median()
        feature_df[col] = feature_df[col].fillna(median_val if not pd.isna(median_val) else 0.0)

    model = IsolationForest(
        contamination=contamination,
        random_state=random_state,
        n_estimators=200,
    )
    predictions = model.fit_predict(feature_df.values)
    raw_scores = model.decision_function(feature_df.values)

    result = scores[["ID_NOTICE_CAN", "integrity_index"]].copy()
    result["is_anomaly"] = predictions == -1
    result["anomaly_score"] = -raw_scores  # Hoeher = anomaler (sklearn Convention invertiert)

    # Indikator-Werte fuer Interpretation
    for col in ind_cols:
        result[col] = scores[col].values

    return result.sort_values("anomaly_score", ascending=False).reset_index(drop=True)
```

**Step 4: Tests gruen**

Run: `python -m pytest tests/analysis/test_anomaly_detection.py -v`
Expected: 3 PASSED

**Step 5: Commit**

Run: `git add scripts/analysis/anomaly_detection.py tests/analysis/test_anomaly_detection.py && git commit -m "feat: add Isolation Forest anomaly detection on indicator vector"`

---

### Task 11: Isolation Forest vs. linearer Score — Vergleich

**Kontext:** Welche Anomalien findet der IF, die der lineare Score verpasst? Das sind die interessantesten Faelle.

**Files:**
- Modify: `scripts/analysis/anomaly_detection.py`
- Test: `tests/analysis/test_anomaly_detection.py`

**Step 1: Failing Tests**

```python
class TestCompareIfVsLinear:
    def test_returns_discrepancy_column(self):
        rng = np.random.RandomState(42)
        n = 200
        scores = pd.DataFrame({
            "ID_NOTICE_CAN": range(n),
            "ind_1_single_bidder": rng.rand(n),
            "ind_2_short_deadline": rng.rand(n),
            "ind_3_procedure_transparency": rng.rand(n),
            "ind_4_repeat_winner": rng.rand(n),
            "ind_5_price_anomaly": rng.rand(n),
            "ind_6_contract_splitting": rng.rand(n),
            "ind_8_contract_amendments": rng.rand(n),
            "integrity_index": rng.rand(n),
        })
        result = compare_if_vs_linear(scores)
        assert "discrepancy" in result.columns
        assert "if_rank" in result.columns
        assert "linear_rank" in result.columns

    def test_detects_unusual_combinations(self):
        """IF sollte Records finden die linear unauffaellig, aber multivariat auffaellig sind."""
        rng = np.random.RandomState(42)
        n = 500
        ind_cols = [
            "ind_1_single_bidder", "ind_2_short_deadline",
            "ind_3_procedure_transparency", "ind_4_repeat_winner",
            "ind_5_price_anomaly", "ind_6_contract_splitting",
            "ind_8_contract_amendments",
        ]
        data = rng.rand(n, 7) * 0.3
        # Ungewoehnliche Kombination: sehr hohe Ind 1+2, Rest niedrig → integrity_index mittel
        data[-3:, 0] = 0.99  # ind_1
        data[-3:, 1] = 0.99  # ind_2
        data[-3:, 2:] = 0.01  # Rest niedrig

        scores = pd.DataFrame(data, columns=ind_cols)
        scores["ID_NOTICE_CAN"] = range(n)
        scores["integrity_index"] = scores[ind_cols].mean(axis=1)

        result = compare_if_vs_linear(scores, contamination=0.02)
        # Die 3 gepflanzten sollten hohe Discrepancy haben
        planted = result[result["ID_NOTICE_CAN"].isin(range(n-3, n))]
        assert len(planted) > 0
        assert planted["discrepancy"].mean() > 0
```

**Step 2: Run, verify FAIL**

**Step 3: Implementierung**

```python
def compare_if_vs_linear(
    scores: pd.DataFrame,
    contamination: float = 0.05,
    random_state: int = 42,
) -> pd.DataFrame:
    """Vergleicht Isolation-Forest-Ranking mit linearem integrity_index.

    discrepancy = if_rank - linear_rank (positiv = IF findet auffaelliger als linear).
    """
    if_result = fit_isolation_forest(scores, contamination, random_state)
    if_result["if_rank"] = if_result["anomaly_score"].rank(ascending=False, method="min").astype(int)
    if_result["linear_rank"] = if_result["integrity_index"].rank(ascending=False, method="min").astype(int)
    if_result["discrepancy"] = if_result["linear_rank"] - if_result["if_rank"]

    return if_result.sort_values("discrepancy", ascending=False).reset_index(drop=True)
```

**Step 4: Tests gruen**

**Step 5: Commit**

Run: `git add -u && git commit -m "feat: add IF vs linear score comparison for discrepancy analysis"`

---

## Phase 5: Bestehende Leads vertiefen

### Task 12: Lead 3 — Paare nach Confoundern bereinigen

**Kontext:** 157 Paare halten ohne Zirkularitaet. Aber: Wie viele sind Rahmenvereinbarungen (H6)? Wie viele sind Zentraleinkauf (H1)? Wie viele bleiben nach ALLEN Confoundern?

**Files:**
- Modify: `scripts/analysis/full_sweep.py`
- Test: `tests/analysis/test_full_sweep.py`

**Step 1: Failing Tests**

```python
class TestCleanPairsFromConfounders:
    def test_removes_framework_pairs(self):
        pairs = pd.DataFrame({
            "buyer": ["A", "B", "C"],
            "supplier": ["X", "Y", "Z"],
            "pair_count": [10, 8, 5],
            "mean_score": [0.7, 0.6, 0.5],
        })
        meta = pd.DataFrame({
            "ID_NOTICE_CAN": range(6),
            "CAE_NAME": ["A", "A", "B", "B", "C", "C"],
            "WIN_NAME": ["X", "X", "Y", "Y", "Z", "Z"],
            "B_FRA_AGREEMENT": ["Y", "Y", "N", "N", "N", "N"],
            "B_ON_BEHALF": ["N", "N", "N", "N", "N", "N"],
        })
        result = clean_pairs_from_confounders(pairs, meta)
        assert "pct_framework" in result.columns
        # Paar A-X sollte hohen Framework-Anteil haben
        ax = result[(result["buyer"] == "A") & (result["supplier"] == "X")]
        assert ax["pct_framework"].iloc[0] == 1.0

    def test_flags_central_purchasing(self):
        pairs = pd.DataFrame({
            "buyer": ["A", "B"],
            "supplier": ["X", "Y"],
            "pair_count": [10, 8],
            "mean_score": [0.7, 0.6],
        })
        meta = pd.DataFrame({
            "ID_NOTICE_CAN": range(4),
            "CAE_NAME": ["A", "A", "B", "B"],
            "WIN_NAME": ["X", "X", "Y", "Y"],
            "B_FRA_AGREEMENT": ["N", "N", "N", "N"],
            "B_ON_BEHALF": ["Y", "Y", "N", "N"],
        })
        result = clean_pairs_from_confounders(pairs, meta)
        assert "pct_central" in result.columns
        ax = result[(result["buyer"] == "A") & (result["supplier"] == "X")]
        assert ax["pct_central"].iloc[0] == 1.0
```

**Step 2: Run, verify FAIL**

**Step 3: Implementierung**

```python
def clean_pairs_from_confounders(
    pairs: pd.DataFrame,
    meta: pd.DataFrame,
    framework_threshold: float = 0.5,
    central_threshold: float = 0.5,
) -> pd.DataFrame:
    """Lead 3: Annotiert Buyer-Supplier-Paare mit Confounder-Anteilen.

    Fuer jedes Paar: Welcher Anteil der Vergaben ist Rahmenvereinbarung?
    Welcher Anteil ist Zentraleinkauf? Flags fuer Filterung.
    """
    result = pairs.copy()

    # Nutze CAE_NAME_RESOLVED wenn vorhanden
    buyer_col = "CAE_NAME_RESOLVED" if "CAE_NAME_RESOLVED" in meta.columns else "CAE_NAME"
    supplier_col = "WIN_NAME_RESOLVED" if "WIN_NAME_RESOLVED" in meta.columns else "WIN_NAME"

    pct_framework_list = []
    pct_central_list = []

    for _, row in result.iterrows():
        pair_mask = (meta[buyer_col] == row["buyer"]) & (meta[supplier_col] == row["supplier"])
        pair_records = meta.loc[pair_mask]

        if len(pair_records) == 0:
            pct_framework_list.append(np.nan)
            pct_central_list.append(np.nan)
            continue

        # Framework-Anteil
        if "B_FRA_AGREEMENT" in pair_records.columns:
            pct_fw = (pair_records["B_FRA_AGREEMENT"].str.upper() == "Y").mean()
        else:
            pct_fw = 0.0
        pct_framework_list.append(pct_fw)

        # Zentraleinkauf-Anteil
        is_central = pd.Series(False, index=pair_records.index)
        if "B_ON_BEHALF" in pair_records.columns:
            is_central = is_central | (pair_records["B_ON_BEHALF"].str.upper() == "Y")
        if "B_AWARDED_BY_CENTRAL_BODY" in pair_records.columns:
            is_central = is_central | (pair_records["B_AWARDED_BY_CENTRAL_BODY"].str.upper() == "Y")
        pct_central_list.append(is_central.mean())

    result["pct_framework"] = pct_framework_list
    result["pct_central"] = pct_central_list
    result["is_framework_driven"] = result["pct_framework"] >= framework_threshold
    result["is_central_driven"] = result["pct_central"] >= central_threshold
    result["is_clean"] = ~result["is_framework_driven"] & ~result["is_central_driven"]

    return result
```

**Step 4: Tests gruen**

**Step 5: Commit**

Run: `git add -u && git commit -m "feat: add pair confounder cleaning for Lead 3 (H1+H6)"`

---

### Task 13: Lead 6 — OPE-Stichprobe anreichern + klassifizieren

**Kontext:** 20 OPE-Anomalien mit TED-Links bereit. Fuer jede: TED-Volltext holen, auf Rahmenvereinbarung + Leistungsbeschreibung pruefen, manuell klassifizierbar machen.

**Files:**
- Modify: `scripts/analysis/full_sweep.py`
- Test: `tests/analysis/test_full_sweep.py`

**Step 1: Failing Tests**

```python
class TestEnrichOpeSample:
    def test_returns_enriched_columns(self):
        sample = pd.DataFrame({
            "ID_NOTICE_CAN": [1, 2],
            "integrity_index": [0.7, 0.6],
            "ted_url": ["http://ted.europa.eu/1", "http://ted.europa.eu/2"],
        })
        # Ohne Live-API: mock
        result = enrich_ope_sample(sample, fetch_texts=False)
        assert "classification" in result.columns
        assert "notes" in result.columns

    def test_classification_defaults_to_unreviewed(self):
        sample = pd.DataFrame({
            "ID_NOTICE_CAN": [1],
            "integrity_index": [0.7],
            "ted_url": ["http://ted.europa.eu/1"],
        })
        result = enrich_ope_sample(sample, fetch_texts=False)
        assert result["classification"].iloc[0] == "unreviewed"
```

**Step 2: Run, verify FAIL**

**Step 3: Implementierung**

```python
def enrich_ope_sample(
    sample: pd.DataFrame,
    fetch_texts: bool = True,
) -> pd.DataFrame:
    """Lead 6: Bereitet OPE-Stichprobe fuer manuelle Klassifikation vor.

    Fuegt Spalten hinzu: classification (unreviewed/plausible/artifact/unclear),
    notes (Freitext), has_framework, title_text.
    """
    result = sample.copy()
    result["classification"] = "unreviewed"
    result["notes"] = ""
    result["has_framework"] = False
    result["title_text"] = ""

    if fetch_texts:
        from scripts.enrichment.ted_fulltext import (
            check_framework_agreement,
            extract_notice_text,
            fetch_notice_detail,
        )
        for idx, row in result.iterrows():
            notice_id = str(row["ID_NOTICE_CAN"])
            detail = fetch_notice_detail(notice_id)
            if detail is not None:
                result.at[idx, "has_framework"] = check_framework_agreement(detail)
                result.at[idx, "title_text"] = extract_notice_text(detail)[:500]

    return result
```

**Step 4: Tests gruen**

**Step 5: Commit**

Run: `git add -u && git commit -m "feat: add OPE sample enrichment for Lead 6"`

---

## Phase 6: Notebook + Haertung

### Task 14: Notebook 08 — Full Sweep Visualisierung

**Files:**
- Create: `notebooks/08_full_sweep.ipynb`

**Zellen:**

1. **Daten laden** — clean.parquet + integrity_scores, Entity Resolution anwenden
2. **H6: Rahmenvereinbarungen** — Balkendiagramm FRA vs. Nicht-FRA pro Indikator
3. **H1: Zentraleinkauf** — Vergleich mit p-Werten
4. **H3: Losvergabe** — 3-Kategorien-Vergleich (single/lot/excess)
5. **H2: CRIT_CODE x Single Bidder** — Heatmap / Crosstab
6. **H5: EU-Fonds** — Pro-Indikator-Vergleich
7. **H9: Geographische Naehe** — PLZ-Praefix-Vergleich
8. **Interaktion Ind 5 x Ind 8** — Scatter mit Top-20 markiert
9. **Interaktion Ind 1 x Ind 3** — Single-Bidder-Rate nach Verfahrenstyp
10. **Isolation Forest** — IF vs. Linear Discrepancy, Top-20 Anomalien
11. **Lead 3 bereinigt** — Paare nach Confounder-Cleaning
12. **Zusammenfassung** — Tabelle aller Hypothesen mit Ergebnis + p-Wert

**Step 1: Notebook erstellen mit allen Zellen**

**Step 2: Notebook ausfuehren**

Run: `python -c "import nbconvert; ..."`  (programmatisch wie bei Notebook 07)

**Step 3: Commit**

Run: `git add notebooks/08_full_sweep.ipynb notebooks/fig_08_*.png && git commit -m "feat: add full sweep notebook with 12 analysis cells"`

---

### Task 15: Haertung aller neuen Findings

**Kontext:** Jedes Finding aus Task 1-13 muss gehaertet werden: Null-Hypothese, Multiple-Comparisons-Korrektur, Effektgroesse.

**Files:**
- Modify: `scripts/analysis/full_sweep.py` (Funktion `harden_all_findings`)
- Test: `tests/analysis/test_full_sweep.py`

**Step 1: Failing Tests**

```python
class TestHardenAllFindings:
    def test_returns_summary_table(self):
        # Mock-Ergebnisse der einzelnen Analysen
        findings = {
            "H1_central": {"p_value": 0.001, "effect_size": 0.15},
            "H2_crit_code": {"p_value": 0.03, "effect_size": 0.08},
            "H6_framework": {"p_value": 0.0001, "effect_size": 0.25},
        }
        result = harden_all_findings(findings, n_tests=9)
        assert "bonferroni_p" in result.columns
        assert "significant_after_correction" in result.columns

    def test_bonferroni_rejects_weak_findings(self):
        findings = {
            "H_weak": {"p_value": 0.04, "effect_size": 0.02},
        }
        result = harden_all_findings(findings, n_tests=9)
        # p=0.04 * 9 = 0.36 → nicht signifikant nach Bonferroni
        weak = result[result["hypothesis"] == "H_weak"]
        assert not weak["significant_after_correction"].iloc[0]
```

**Step 2: Run, verify FAIL**

**Step 3: Implementierung**

```python
def harden_all_findings(
    findings: dict[str, dict],
    n_tests: int = 9,
    alpha: float = 0.05,
) -> pd.DataFrame:
    """Haertet alle Findings: Bonferroni-Korrektur + Effektgroessen-Bewertung.

    findings: {"H1_name": {"p_value": float, "effect_size": float}, ...}
    """
    rows = []
    for name, vals in findings.items():
        p = vals.get("p_value", np.nan)
        d = vals.get("effect_size", np.nan)
        bonf_p = min(p * n_tests, 1.0) if not pd.isna(p) else np.nan

        rows.append({
            "hypothesis": name,
            "raw_p": p,
            "bonferroni_p": bonf_p,
            "effect_size": d,
            "significant_after_correction": bonf_p < alpha if not pd.isna(bonf_p) else False,
            "effect_magnitude": (
                "large" if d >= 0.2 else
                "medium" if d >= 0.1 else
                "small" if d >= 0.05 else
                "negligible"
            ) if not pd.isna(d) else "unknown",
        })

    return pd.DataFrame(rows).sort_values("bonferroni_p")
```

**Step 4: Tests gruen**

**Step 5: Commit**

Run: `git add -u && git commit -m "feat: add finding hardening with Bonferroni correction"`

---

### Task 16: Abschluss-Report + Gate-Bewertung

**Files:**
- Create: `docs/review/2026-02-27-full-sweep-results.md`

**Inhalt:**
```markdown
# Full Sweep — Ergebnisse

## Zusammenfassung
[Tabelle: Hypothese | Status | p-Wert (roh) | p-Wert (Bonferroni) | Effektgroesse | Bewertung]

## Phase 0: Domain-Recherche
[Zusammenfassung der recherchierten Vergabe-Tricks + strategische Ableitungen]

## Phase 1: Confounder-Bereinigung
### H6: Rahmenvereinbarungen
### H1: Zentraleinkauf
### H3: Losvergabe

## Phase 2: Neue Hypothesen
### H2: Vergabekriterium
### H4: Bietergemeinschaften
### H5: EU-Fonds
### H7–H9: Kontext-Flags + Geographie

## Phase 3: Interaktionsterme
### Ind 5 x Ind 8 (Low-Ball + Nachtrag)
### Ind 1 x Ind 3 (Single Bidder x Verfahren)

## Phase 4: ML-Anomaly-Detection
### Isolation Forest vs. Linearer Score
### Discrepancy-Analyse

## Phase 5: Lead-Vertiefung
### Lead 3 nach Confounder-Bereinigung
### Lead 6 OPE-Stichprobe

## Gate-Bewertung
[Was haelt? Was faellt? Naechste Schritte?]
```

**Step 1: Report schreiben (nach Notebook-Ergebnissen)**

**Step 2: CLAUDE.md + MEMORY.md aktualisieren**

**Step 3: Commit**

Run: `git add docs/review/2026-02-27-full-sweep-results.md CLAUDE.md && git commit -m "docs: add full sweep results report"`

---

## Abhaengigkeiten

```
Task 0 (Recherche) ──→ kann H1–H9 verfeinern, laeuft ZUERST
Task 1 (H6 Framework) ──→ Task 12 (Lead 3 Cleaning) braucht H6
Task 2 (H1 Zentral) ──→ Task 12 (Lead 3 Cleaning) braucht H1
Task 3 (H3 Lose) ──→ unabhaengig
Tasks 4–7 (H2,H4,H5,H7-H9) ──→ parallelisierbar
Tasks 8–9 (Interaktionen) ──→ parallelisierbar
Tasks 10–11 (ML) ──→ parallelisierbar
Task 12 (Lead 3) ──→ braucht Task 1 + Task 2
Task 13 (Lead 6) ──→ unabhaengig (aber TED-API-Calls)
Task 14 (Notebook) ──→ braucht Tasks 1–13
Task 15 (Haertung) ──→ braucht Task 14
Task 16 (Report) ──→ braucht Task 15
```

## Parallelisierungsplan

```
Sequenziell:  Task 0 → [Task 1 → Task 2 → Task 3] → Task 12 → Task 14 → Task 15 → Task 16
Parallel Set A: Tasks 4, 5, 6, 7 (neue Hypothesen)
Parallel Set B: Tasks 8, 9 (Interaktionen)
Parallel Set C: Tasks 10, 11 (ML)
Unabhaengig:  Task 13 (Lead 6 OPE)
```
