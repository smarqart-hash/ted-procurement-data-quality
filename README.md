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
- 692 automated tests (pytest)

Scoring configuration: [`config/scoring_v1.2.yaml`](config/scoring_v1.2.yaml)

## Reproduction

### Prerequisites

- Python >= 3.11
- `pip install -r requirements.txt`

### Data

1. Download TED CSV bulk data: <https://data.europa.eu/data/datasets/ted-csv> (API and file downloads: <https://ted.europa.eu/en/simap/developers-corner-for-reusers>)
2. Filter: CPV 45\*, Country DE, Period 2018--2023
3. Place file in `data/raw/`
4. Verify checksums (entries are relative to `data/raw/` for inputs and to `data/` for derived files):

   ```bash
   (cd data/raw && sha256sum -c --ignore-missing ../checksums.sha256)
   (cd data && sha256sum -c --ignore-missing checksums.sha256)
   ```

### Path A — replicate the paper (frozen artifacts)

The score files on which every figure in the paper rests are shipped in `data/processed/`:
`integrity_scores.parquet` (scoring v1.2), `integrity_scores_v1.1.parquet` (unfiltered v1.1) and
`integrity_scores_without_ph.parquet` (recomputed without placeholder records), together with the
entity mappings `entity_mapping_{buyers,suppliers}.parquet`; checksums are in `data/checksums.sha256`.
The mappings are published with contact details redacted (e-mail addresses, phone numbers and named
contact persons that occur inside some TED name strings are replaced by `<email>`, `<phone>`,
`<contact>`; `scripts/etl/publish_entity_mappings.py`). Lookups redact the incoming name the same way,
so cluster membership is preserved except for names whose redacted form is ambiguous: on the full dataset this
affects 36 notices of one contracting authority; the `--exclude-placeholders` recomputation below is bit-identical to the
archived file with the published mapping.

Do **not** run the recomputation commands of Path B into `data/processed/` if you want to keep these
files intact; the revision analyses below read the frozen files as they are.

### Path B — recompute from the raw data

```bash
python -m scripts.etl.prepare_clean_dataset        # data/processed/ted_cpv45_de_2018_2023_clean.parquet
python -m scripts.etl.resolve_entities --out-dir data/processed/recompute   # entity mappings (fresh clustering)
python -m scripts.scoring.compute_scores --output data/processed/recompute/integrity_scores.parquet          # v1.2
python -m scripts.scoring.compute_scores --config config/scoring_v1.1.yaml \\
    --output data/processed/recompute/integrity_scores_v1.1.parquet                                          # unfiltered v1.1
python -m scripts.scoring.compute_scores --exclude-placeholders \\
    --output data/processed/recompute/integrity_scores_without_ph.parquet   # without placeholder records, published mapping held fixed
python -m scripts.analysis.run_hardening           # statistical hardening (Monte Carlo, Bonferroni)
pytest
```

Recomputation reproduces the four entity-independent indicators (single bidder, decision period,
procedure transparency, price anomaly) exactly. The three entity-based indicators (repeat winner,
contract splitting, amendments) depend on the fuzzy-clustering realization: the original runs iterated
over an unordered name set, so their merge order varied with the Python hash seed. Re-runs agree with
the archived scores for 98.0–99.7% of notices per entity-based indicator and for 96–97% on the
composite (composite Spearman ρ ≥ 0.99; 46 of the 50 top-scoring open-procedure records carry
placeholders in the two v1.1 re-runs examined). The clustering is now order-independent (`sorted`
names), so future runs are deterministic. The `--exclude-placeholders` run with the published mapping
reproduces the archived file bit-identically.

### Revision analyses (paper §4.6–§4.9, Tables 11, 14, 15)

```bash
python -m scripts.analysis.run_top50_breakdown             # Table 9: per-indicator decomposition of the v1.1 top 50
python -m scripts.analysis.run_ph_top50_valuefree_rank     # §4.6: value-free ranking of the 46 placeholder records
python -m scripts.analysis.run_ph_top50_permutation_null   # §4.6: stratified permutation null (1,000 draws)
python -m scripts.analysis.run_composite_spec_variants     # §4.9 / Table 15: composite specification variants
python -m scripts.analysis.run_random_removal_recompute --matched-iterations 15   # §4.7 / Table 11 (paper: 15 matched draws)
python -m scripts.analysis.run_core_rank_stability         # Table 11: value-free indicator subsets
python -m scripts.analysis.run_cri_convergence             # §4.8: CRI proxy convergence
python -m scripts.analysis.run_cri_convergence_shapley     # §4.8: Shapley attribution (reads the convergence JSON)
```

OpenTender benchmark (§4.8, Table 14): download the German bulk export from <https://opentender.eu/de/download> (CC BY-NC-SA 4.0; not redistributed), then

```bash
python -m scripts.analysis.extract_opentender_de --src-dir <download-dir>/data-de-ndjson --years 2018-2023 \
    --out data/processed/opentender_de_cpv45_2018_2023.parquet
python -m scripts.analysis.run_opentender_benchmark
```

The cross-country comparison (`country_comparison.py`), the DÖE upstream validation (`doe_crosscheck.py`; exports from <https://oeffentlichevergabe.de/api/notice-exports>), the TED API sample (`api_sample_check.py`) and the CEM confounder analysis (`h4_causal.py`) are library modules; they are exercised by `doe_live_analysis.py`, `h4_live_analysis.py`, `full_sweep.py` and notebook 08, and each documents its inputs in its docstring. Runner outputs are written to `runs/`.

Notebooks in `notebooks/` (01--09) reproduce the exploratory analyses and figures.

## Project Structure

```
scripts/
  etl/          Data preparation and entity resolution
  scoring/      Integrity indicator computation
  analysis/     Statistical analysis, hypothesis testing, validation
  enrichment/   TED API client, text similarity
  utils/        Validation, schemas, helpers
tests/          692 automated tests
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
