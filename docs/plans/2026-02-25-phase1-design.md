# Phase 1: Daten sammeln & verstehen — Design

> **Erstellt:** 25.02.2026
> **Scope:** CPV 45 (Bauarbeiten), Deutschland, 2018–2023
> **Ziel:** OpenTender-DE-Daten herunterladen, explorieren, Datenqualität bewerten

---

## Scope-Entscheidung

| Dimension | Wert | Begründung |
|-----------|------|------------|
| Sektor | CPV 45 (Bauarbeiten) | Höchstes Korruptionsrisiko laut Literatur |
| Zeitraum | 2018–2023 | Pre-COVID Baseline + COVID + Normalisierung |
| Geografie | Deutschland bundesweit | Regionale Vergleichbarkeit |
| Geschätzte Records | ~60.000–80.000 Tenders | Handhabbar für EDA + ML |

## Datenquelle

- **OpenTender.eu** Bulk-Download (CSV)
- Registry: https://data.open-contracting.org/en/publication/53
- Lizenz: CC BY-NC-SA 4.0 (nur nicht-kommerziell!)
- Gesamt: 652.505 Tenders, 676.223 Awards, 662.939 Suppliers
- Download: CSV (~578 MB gz, ~3-4 GB entpackt)

## Aufgaben

### 1. Download + Entpacken
- OpenTender DE Bulk-CSV herunterladen
- In `data/raw/` entpacken
- Dateigröße + Zeilenanzahl dokumentieren

### 2. Explorative Datenanalyse (Jupyter)
- `notebooks/01_exploration.ipynb`
- Feldstruktur aller CSVs dokumentieren
- Nullwert-Analyse pro Feld
- Verteilungen: CPV-Codes, Regionen, Verfahrensarten, Zeitreihen
- Filter auf CPV 45 + 2018–2023 anwenden
- Subset-Statistiken dokumentieren

### 3. Datenqualitäts-Report
- Vollständigkeit: welche Felder sind brauchbar?
- Konsistenz: Formatunterschiede, Encoding-Probleme?
- Kritische Felder für Red Flags: `num_bids`, `award_value`, `estimated_value`, `procedure_type`, `deadline`
- Go/No-Go-Entscheidung für Phase 2

## Erwarteter Output

1. `notebooks/01_exploration.ipynb` — EDA mit Visualisierungen
2. `docs/plans/phase1-data-quality-report.md` — Datenqualitäts-Report
3. Gefilterter Datensatz in `data/processed/` (CPV 45, 2018–2023)

## Nächster Schritt

Nach Phase 1: Supabase-Projekt anlegen, Schema designen, ETL-Pipeline bauen (Phase 2).
