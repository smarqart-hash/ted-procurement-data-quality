# Phase 4a Design: Scoring-Iteration

> **Erstellt:** 2026-02-26
> **Status:** Validiert, bereit fuer Implementation
> **Scoring-Config:** v1.0.0 → v1.1.0

---

## Uebersicht

Drei Verbesserungen am Scoring in logischer Reihenfolge:

1. **Korrelationsanalyse Ind 3/7** → Zusammenfuehrung zu "Verfahrenstransparenz"
2. **Entity Resolution in Scoring** → Ind 4, 6, 8 mit bereinigten Namen
3. **Temporal-Baseline** → 12-Monats-Rolling fuer Ind 1, 2, 4, 5

## 1. Korrelationsanalyse Ind 3/7

### Problem

Ind 3 (Verfahrenstyp) und Ind 7 (Keine Bekanntmachung) ueberlappen konzeptionell:
- NOC: Ind 3 = 0.8, Ind 7 = 1.0
- AWP: Ind 3 = 1.0, Ind 7 = 1.0
- OPE: Ind 3 = 0.0, Ind 7 = 0.0

Doppelzaehlung verzerrt den Composite Score.

### Loesung

- Empirische Korrelation berechnen (Pearson + Spearman, alle 8 Indikatoren)
- Falls Korrelation Ind 3/7 > 0.8: Zusammenfuehren
- Neuer Indikator: `procedure_transparency = max(ind_3, ind_7)`
- 8 → 7 Indikatoren, Gewicht je 1/7 ≈ 0.143

### Artefakte

- `notebooks/04_ind_correlation.ipynb` — Analyse + Korrelationsmatrix
- `config/scoring_v1.1.yaml` — Aktualisierte Config
- Tests fuer neuen Indikator

## 2. Entity Resolution in Scoring

### Problem

Ind 4 (Repeat Winner), Ind 6 (Contract Splitting) und Ind 8 (Amendments)
nutzen rohe `CAE_NAME`/`WIN_NAME`. Entity Resolution existiert in
`scripts/utils/entity_resolution.py`, wird aber nicht im Scoring verwendet.

### Loesung

- Neues Modul: `scripts/scoring/resolve_entities.py`
- Clustert CAE_NAME und WIN_NAME separat (`threshold=85`)
- Fuegt Spalten hinzu: `CAE_NAME_RESOLVED`, `WIN_NAME_RESOLVED`
- Ind 4, 6, 8 nutzen resolved-Spalten
- Resolved-Spalten im Output-Parquet fuer Nachvollziehbarkeit

### Auswirkung

- Ind 4: Echte Buyer-Supplier-Paarzaehlungen steigen
- Ind 6: Gleicher Buyer besser erkannt → mehr Splitting-Cluster
- Ind 8: Buyer-Modification-Rate genauer

## 3. Temporal-Baseline (12 Monate rollierend)

### Problem

Indikatoren normalisieren aktuell ueber gesamten Zeitraum 2018-2023.
Ignoriert zeitliche Trends und COVID-Effekt.

### Loesung

- Neue Hilfsfunktion: `assign_temporal_cohort()` in `indicators.py`
- Fuer jeden Record: 12-Monats-Kohorte basierend auf `DT_DISPATCH`
- Normalisierung innerhalb CPV + Zeitfenster statt nur CPV
- COVID-Flag: `is_covid=True` fuer DT_DISPATCH in 2020-03 bis 2021-12
- Fallback: Gruppe < 10 Records → gesamte CPV-Gruppe (wie bisher)

### Betroffene Indikatoren

| Ind | Aktuell | Neu |
|-----|---------|-----|
| 1 (Single Bidder) | CPV-Perzentil | CPV + 12M-Kohorte |
| 2 (Short Deadline) | CPV + Verfahrensart | CPV + Verfahrensart + 12M-Kohorte |
| 4 (Repeat Winner) | CPV-Median | CPV + 12M-Kohorte |
| 5 (Price Anomaly) | CPV + Jahr | CPV + 12M-Kohorte |

### Nicht betroffen

- Ind 3/7 → procedure_transparency (fester Score-Map)
- Ind 6 (Contract Splitting) — hat bereits 60-Tage-Fenster
- Ind 8 (Amendments) — Buyer-Rate, kein Z-Score

## Implementierungsreihenfolge

```
Schritt 1: Korrelationsanalyse (Notebook)
Schritt 2: Ind 3/7 Zusammenfuehrung (Code + Config + Tests)
Schritt 3: Entity Resolution Integration (Modul + Indikator-Anpassung + Tests)
Schritt 4: Temporal-Baseline (Indikator-Refactoring + Tests)
Schritt 5: Scoring-Neuberechnung + Validierung
Schritt 6: Config v1.1.0 finalisieren + Commit
```

## Config-Aenderungen (v1.0.0 → v1.1.0)

- `procedure_switch` + `no_publication` → `procedure_transparency`
- Gewichte: 8x 0.125 → 7x ~0.143
- Neue Felder: `temporal_window_months: 12`, `entity_resolution_threshold: 85`
- `covid_period` bleibt als Kontext-Metadatum

## Risiken

- Entity Resolution auf ~38k WIN_NAME kann langsam sein → Ergebnis cachen
- Temporal-Kohorten koennen bei Nischen-CPV sehr klein werden → Fallback noetig
- Score-Vergleichbarkeit v1.0 vs v1.1: Delta-Analyse im Validierungs-Notebook
