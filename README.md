# Placeholder Contamination in EU Public Procurement Data

Statistical analysis of placeholder values in EU Tenders Electronic Daily (TED) data
and their cascading effect on procurement integrity indicators.

## Key Findings

- **115,494** German construction contracts (CPV 45), TED data 2018--2023
- **13.8%** of all lot records (16.5% of records with a non-null value) carry a placeholder contract value below 100 EUR; 99.4% of them are exactly 0.01 or 1.00 EUR
- **Cross-country (population level, < 2 EUR):** Germany 13.8% vs France 2.2%, Italy 0.9%, Spain 1.6%
- **Origin:** 20/20 sampled records carry the placeholder in the original TED XML notice (input artifact, not an export artifact)
- **Cascade effect:** two of seven integrity indicators consume the value directly (price anomaly, contract splitting); composite coverage drops; a confounder effect size (CEM-ATE) shifts from -0.446 to -0.260 bids (42%) in a sensitivity check
- **46 of 50** top-ranked open-procedure records carried placeholder values before filtering (scoring v1.1)
- **Entity Resolution:** 39% buyer duplicates, 40% supplier duplicates in raw TED data
- **Upstream triangulation** via DÖE (oeffentlichevergabe.de) confirms placeholder problem (10.5%) in newer eForms data

## Methodology

Seven integrity indicators: three re-implement four red flags of the DIGIWHIST Corruption Risk Index (CRI) (procedure type and no call for tenders are merged into one indicator), one follows the OpenTender contract-modification indicator, and three are extensions of this study (repeat winner, price anomaly, contract splitting):

1. **Single Bidder** -- CPV-normalized Z-Score with temporal baseline
2. **Short Decision Period** -- days between notice dispatch and contract award, Z-scored within CPV group x procedure type
3. **Procedure Transparency** -- procedure type + publication status
4. **Repeat Winner** -- market-normalized, entity-resolved
5. **Price Anomalies** -- with placeholder filter (min 100 EUR)
6. **Contract Splitting** -- threshold proximity detection
7. **Contract Amendments** -- following Decarolis et al. (2020) and Open Contracting Partnership (2024)

Statistical hardening:

- Monte Carlo simulation (10,000 permutations)
- Bonferroni correction for multiple comparisons
- Coarsened Exact Matching (CEM) confounder analysis (sensitivity check; observed covariates only)
- 9 hypotheses tested, 5 adversarial flanks resolved
- 690+ automated tests (pytest)

Scoring configuration: [`config/scoring_v1.2.yaml`](config/scoring_v1.2.yaml)

## Reproduction

### Prerequisites

- Python >= 3.11
- `pip install -r requirements.txt`

### Data

1. Download TED CSV bulk data: <https://data.europa.eu/data/datasets/ted-csv> (API and file downloads: <https://ted.europa.eu/en/simap/developers-corner-for-reusers>)
2. Filter: CPV 45\*, Country DE, Period 2018--2023
3. Place file in `data/raw/`
4. Verify checksums: `sha256sum -c data/checksums.sha256`

### Pipeline

```bash
python scripts/etl/prepare_clean_dataset.py
python scripts/scoring/compute_scores.py
pytest
```

Notebooks in `notebooks/` (01--09) reproduce the exploratory analyses and figures; the revision analyses (§4.6–§4.9 of the paper) run from `scripts/analysis/run_*.py`.

## Project Structure

```
scripts/
  etl/          Data preparation and entity resolution
  scoring/      Integrity indicator computation
  analysis/     Statistical analysis, hypothesis testing, validation
  enrichment/   TED API client, text similarity
  utils/        Validation, schemas, helpers
tests/          690+ automated tests
notebooks/      9 Jupyter notebooks, 35+ figures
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
  url     = {https://github.com/smarqart-hash/ted-procurement-data-quality}
}
```

## License

Code: [MIT License](LICENSE)

Data: See source licenses above.
