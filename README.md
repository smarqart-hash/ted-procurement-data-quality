# Placeholder Contamination in EU Public Procurement Data

Statistical analysis of placeholder values in EU Tenders Electronic Daily (TED) data
and their cascading effect on procurement integrity indicators.

## Key Findings

- **115,494** German construction contracts (CPV 45), TED data 2018--2023
- **19.7%** contain placeholder values (VALUE_EURO < 100 EUR for contracts > 5.35M EUR)
- **99.4%** of placeholders are exactly 0.01 or 1.00 EUR -- system artifacts, not data
- **Cross-country:** FR/IT/ES show 0% placeholders in random samples
- **Cascade effect:** 1 broken field contaminates 4/7 integrity indicators
- **92%** of initial statistical anomalies were data artifacts
- **Entity Resolution:** 39% buyer duplicates, 40% supplier duplicates in raw TED data
- **Upstream triangulation** via DÖE (oeffentlichevergabe.de) confirms placeholder problem (10.5%) in newer eForms data

## Methodology

Seven integrity indicators based on the DIGIWHIST Composite Risk Indicator (CRI):

1. **Single Bidder** -- CPV-normalized Z-Score with temporal baseline
2. **Short Deadlines** -- with legal minimum thresholds
3. **Procedure Transparency** -- procedure type + publication status
4. **Repeat Winner** -- market-normalized, entity-resolved
5. **Price Anomalies** -- with placeholder filter (min 100 EUR)
6. **Contract Splitting** -- threshold proximity detection
7. **Contract Amendments** -- based on Decarolis (2022)

Statistical hardening:

- Monte Carlo simulation (10,000 permutations)
- Bonferroni correction for multiple comparisons
- Coarsened Exact Matching (CEM) for causal inference
- 9 hypotheses tested, 5 adversarial flanks resolved
- 440 automated tests

Scoring configuration: [`config/scoring_v1.2.yaml`](config/scoring_v1.2.yaml)

## Reproduction

### Prerequisites

- Python >= 3.11
- `pip install -r requirements.txt`

### Data

1. Download TED CSV bulk data: <https://data.europa.eu/data/datasets/ted-csv>
2. Filter: CPV 45\*, Country DE, Period 2018--2023
3. Place file in `data/raw/`
4. Verify checksums: `sha256sum -c data/checksums.sha256`

### Pipeline

```bash
python scripts/etl/prepare_clean_dataset.py
python scripts/scoring/compute_scores.py
pytest
```

Notebooks in `notebooks/` (01--08) reproduce all analyses and figures.

## Project Structure

```
scripts/
  etl/          Data preparation and entity resolution
  scoring/      Integrity indicator computation
  analysis/     Statistical analysis, hypothesis testing, validation
  enrichment/   TED API client, text similarity
  utils/        Validation, schemas, helpers
tests/          440 automated tests
notebooks/      8 Jupyter notebooks, 35+ figures
config/         Scoring configuration (YAML, versioned)
```

## Data Sources

| Source | License | Usage |
|--------|---------|-------|
| [TED](https://data.europa.eu/data/datasets/ted-csv) (European Commission) | CC BY 4.0 | Primary data source |
| [DÖE](https://oeffentlichevergabe.de) (Datenservice Öffentlicher Einkauf) | dl-de/by-2-0 | Upstream triangulation |

## Disclaimer

All scores are statistical indicators, not factual claims.
"Integrity indicator" does not imply corruption or wrongdoing.

Function names like `find_suspicious_pairs` use "suspicious" as a statistical term
(elevated indicator density), not as a legal judgment.

## Citation

```bibtex
@software{marquart2026ted,
  author  = {Marquart, Stefan},
  title   = {Placeholder Contamination in {EU} Public Procurement Data},
  year    = {2026},
  url     = {https://github.com/smarquart/ted-procurement-data-quality}
}
```

## License

Code: [MIT License](LICENSE)

Data: See source licenses above.
