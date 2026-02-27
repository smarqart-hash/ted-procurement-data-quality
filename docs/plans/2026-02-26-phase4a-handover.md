# Phase 4a Handover — Scoring Iteration v1.1.0

## Zusammenfassung

Phase 4a hat die Scoring-Pipeline von v1.0.0 (8 Indikatoren) auf v1.1.0 (7 Indikatoren) aktualisiert.
Drei Verbesserungen implementiert:

1. **Ind 3+7 Zusammenfuehrung** → `procedure_transparency` (Pearson r=0.840 bestaetigt Redundanz)
2. **Entity Resolution** im Scoring fuer Ind 4/6/8 (rapidfuzz, threshold=85)
3. **Temporal-Baseline** fuer Ind 1/2/4/5 (Halbjahres-Kohorten YYYY-H1/H2)

## Delta-Validierung v1.0 → v1.1

- Pearson-Korrelation: **r=0.936** (Schwelle: >0.9) ✓
- Mean Integrity Index: 0.231
- Coverage: 93.4%
- Reliable (>=50% Coverage): 98.8%
- Sanity Check OPE < NOC: bestanden ✓

## Indikator-Statistiken (v1.1)

| Indikator | Coverage | Mean |
|-----------|----------|------|
| ind_1_single_bidder | 89.4% | 0.494 |
| ind_2_short_deadline | 86.6% | 0.459 |
| ind_3_procedure_transparency | 100.0% | 0.034 |
| ind_4_repeat_winner | 89.5% | 0.471 |
| ind_5_price_anomaly | 88.1% | 0.244 |
| ind_6_contract_splitting | 100.0% | 0.036 |
| ind_8_contract_amendments | 100.0% | 0.001 |

## Geaenderte/Neue Dateien

### Neu
- `scripts/scoring/resolve_entities.py` — Entity Resolution Wrapper fuer Scoring
- `config/scoring_v1.1.yaml` — Scoring-Config v1.1.0
- `tests/scoring/test_resolve_entities.py` — 5 Tests
- `notebooks/04_ind_correlation.ipynb` — Korrelationsanalyse + Delta-Validierung
- `data/processed/integrity_scores_v1.0.parquet` — Backup v1.0

### Geaendert
- `scripts/scoring/indicators.py` — procedure_transparency, temporal cohorts, COVID-Flag
- `scripts/scoring/compute_scores.py` — 7-Indikator-Pipeline, Entity Resolution, Temporal
- `scripts/scoring/config_loader.py` — Pfad auf scoring_v1.1.yaml
- `tests/scoring/test_indicators.py` — +12 Tests (procedure_transparency, temporal)
- `tests/scoring/test_compute_scores.py` — Angepasst auf 7 Indikatoren
- `tests/scoring/test_config_loader.py` — 7 statt 8 Indikatoren
- `CLAUDE.md` — Scoring-Methodik v1.1.0

## Test-Status

- **134/134 Tests GRUEN** (nach Scoring-Neuberechnung)
- TDD-Workflow eingehalten: RED → GREEN fuer alle neuen Features

## Bekannte Limitationen

- Entity Resolution auf ~100k Records dauert mehrere Minuten (O(n*m) Fuzzy-Matching)
- ind_8_contract_amendments hat sehr niedrigen Mean (0.001) — wenige Modifications in Daten
- ind_5_price_anomaly: AWARD_EST_VALUE_EURO weiterhin nur ~14% Coverage

## Naechste Schritte (Phase 4b)

- Dashboard-Grundgeruest (Next.js 15)
- Supabase Cloud-Setup (Phase 2b Voraussetzung)
- Dekomposition: Indikator-Aufschluesselung pro Vergabe im UI
