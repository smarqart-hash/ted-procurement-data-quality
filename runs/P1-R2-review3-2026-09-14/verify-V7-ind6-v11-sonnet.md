# V7 — Blind Claim Verification: ind_6 (Contract Splitting) in v1.1 vs v1.2 for OPE-Top-50 Placeholders

Verifier: separate Sonnet-Akteur (paper-cos STRICT), read code/config/data only, no manuscript context.
Repo: `osint vergabe`, working tree `.claude/worktrees/wizardly-roentgen-95b496`.

## CLAIM V7 (verbatim, as given)

> In scoring v1.1 (no placeholder filter), placeholder records remained in the
> contract-splitting cluster calculations and could receive positive ind_6 scores
> determined by the surrounding cluster: among the 46 placeholder records in the
> open-procedure (TOP_TYPE = OPE) composite top 50 of scoring v1.1, the mean
> contract-splitting score (ind_6) was 0.126 (maximum 0.990). In scoring v1.2 the
> filter (min_value_eur = 100) excludes them from the cluster computation and
> their ind_6 remains 0. In neither version does a placeholder record's own
> contract value carry information into its score.

---

## (a) Set / Population / Field — Attribution Channel (cited BEFORE any numbers)

### Code: `scripts/scoring/indicators.py`, `compute_contract_splitting` (L327-397)

- **Initial value of `scores`** (L340): `scores = pd.Series(0.0, index=df.index, dtype=float)` -- every record defaults to 0.0 unless the loop below overwrites it.
- **`mask` formation** (L342-347):
  ```
  dt_dispatch = pd.to_datetime(df["DT_DISPATCH"], dayfirst=True, errors="coerce")
  mask = dt_dispatch.notna() & df["VALUE_EURO"].notna()
  # Platzhalter-Filter
  if min_value_eur > 0:
      mask = mask & (df["VALUE_EURO"] >= min_value_eur)
  ```
  When `min_value_eur == 0.0` (the function default, and what v1.1's config effectively supplies -- see below), the `if` branch is **not** entered, so `mask` only requires a parseable dispatch date and a non-null `VALUE_EURO`. Placeholder records (VALUE_EURO < 100, not null) satisfy this and stay in `mask`.
- **What `cluster_sum` consists of** (L358-376): grouped by `["CAE_NAME", "cpv_div"]` (in production, `CAE_NAME` is the entity-resolved buyer column -- see `compute_scores.py` L100-110, which overwrites `CAE_NAME` with `CAE_NAME_RESOLVED` before calling `compute_contract_splitting`). Per group, per record `i`, `window_mask` selects all records in the group within +/-60 days of record `i`'s own `dt_i` (L370-375); since the distance of `i` to itself is 0, **`window_mask` always includes record `i` itself**. `cluster_sum = values[window_mask].sum()` (L376) -- i.e., the cluster sum structurally **includes the record's own `VALUE_EURO`**, summed together with same-buyer/same-CPV-division records within the 60-day window.
- **When `min_value_eur > 0`** (i.e. v1.2 behaviour): placeholder rows fail `VALUE_EURO >= min_value_eur` and are dropped from `mask` before the `df_work`/groupby step entirely (L352-356) -- they never enter any group, never contribute to any `cluster_sum`, and their `scores` entry is never touched, so it stays at the L340 default of `0.0`.

### Config: `config/scoring_v1.1.yaml` vs `config/scoring_v1.2.yaml`

- `config/scoring_v1.1.yaml`: **no `min_value_eur` key anywhere in the file** (grep confirms zero matches). The `scoring_rules:` block ends after `covid_period` with no placeholder-filter field.
- `config/scoring_v1.2.yaml`, line 136: `min_value_eur: 100  # VALUE_EURO < 100 = wahrscheinlicher Platzhalter (Datenartefakt-Hypothese)`.
- `scripts/scoring/config_loader.py` L9: `CONFIG_PATH = PROJECT_ROOT / "config" / "scoring_v1.2.yaml"` -- i.e. the *current* default config loaded by `compute_scores.py::load_scoring_config()` is v1.2 (with the filter). `data/processed/integrity_scores.parquet` (compute_scores.py's `SCORES_PATH`, L27) is therefore the **current v1.2-computed** output.
- `data/processed/integrity_scores_v1.1.parquet` is the frozen v1.1-era output (pre-filter, 7-indicator set after the ind_3/ind_7 merge -- confirmed by column list, see below), used as the historical no-filter baseline. Placeholder definition used throughout: `VALUE_EURO < 100 AND notna` (`scripts/analysis/top50_indicator_breakdown.py` L34, `PLACEHOLDER_CUTOFF = 100`).

### Data / population definitions (`scripts/analysis/top50_indicator_breakdown.py`)

- `INDICATOR_COLS` (L23-31): 7 indicators including `ind_6_contract_splitting`.
- `VALUE_DEPENDENT = {"ind_5_price_anomaly", "ind_6_contract_splitting"}` (L34).
- `is_placeholder(value_euro)` (L98-103): `(value_euro < PLACEHOLDER_CUTOFF) & value_euro.notna()`.
- `select_top_n_open_procedure(merged, n=50, score_col="integrity_index")` (L106-117): filters `TOP_TYPE == "OPE"`, sorts by `[score_col, "ID_NOTICE_CAN"]` descending/ascending with `mergesort` (deterministic tiebreak), takes `head(n)`.
- `ID_COL = "ID_NOTICE_CAN"` (`ph_top50_valuefree_rank.py` L45).

---

## (b) Freshly Computed Numbers (this session, independent reproduction)

Reproduced exactly via `join_scores_with_metadata` + `select_top_n_open_procedure` as defined in `top50_indicator_breakdown.py`, applied to `integrity_scores_v1.1.parquet` (98,563 rows) joined with `ted_cpv45_de_2018_2023_clean.parquet`.

| Quantity | Value |
|---|---|
| n rows, `integrity_scores_v1.1.parquet` | 98,563 |
| n merged (join with clean metadata) | 98,563 |
| n Top-50 OPE (v1.1 `integrity_index`) | 50 |
| **n placeholder records in Top-50** | **46** |
| ind_6 mean over the 46 placeholders (v1.1) | **0.12564361...** -> rounds to **0.126** |
| ind_6 max over the 46 placeholders (v1.1) | **0.99010846...** -> rounds to **0.990** |
| ind_6 min over the 46 placeholders (v1.1) | 0.0 |
| n of the 46 with ind_6 > 0 (v1.1) | 32 (i.e. 14 of 46 have ind_6 == 0 even in v1.1 -- no filter does not guarantee a nonzero score) |
| n NaN | 0 |

v1.2 cross-check: looked up the same 46 `ID_NOTICE_CAN` values in `data/processed/integrity_scores.parquet` (the current v1.2 default output, `min_value_eur=100`, confirmed by `config_loader.py` default path):

| Quantity | Value |
|---|---|
| n of the 46 IDs found in v1.2 output | 46 / 46 (not dropped as rows -- they still exist in the notice-level table, just re-scored) |
| ind_6 value distribution for these 46 (v1.2) | **all 46 = 0.0** (100%) |
| ind_6 mean / max (v1.2) | 0.0 / 0.0 |

Cross-read (not used as evidence per task instructions, only for sanity): `runs/P1-R2-measurements-2026-09-09/b11_valuefree_rank.json` -> `value_channel_diagnostics.indicator_means.ind_6_contract_splitting = 0.1256`, `outside_5er_top1pct_ind6_max = 0.9901`. Independently consistent with the freshly computed numbers above.

### Additional check on sentence 4 ("own contract value carries no information")

Attempted a structural reconstruction of `cluster_sum` composition (own value vs. rest of cluster) for the 46 placeholders using raw `CAE_NAME` + lot-deduplicated `VALUE_EURO`. This reconstruction **did not exactly reproduce** the production `cluster_sum`/scores (production groups on entity-resolved `CAE_NAME_RESOLVED`, see `compute_scores.py` L100-111, and uses notice-level VALUE_EURO summed over lots via `aggregate_to_notice_level`, neither of which the quick reconstruction replicated) -- so exact per-record contribution percentages are **not** reported as verified numbers. This limitation is disclosed rather than papered over.

What can be stated reliably from the code alone (L370-376, see above): the 60-day `window_mask` is always centered on the record's own dispatch date, so it structurally always includes the record itself; `cluster_sum` is therefore, as a matter of code mechanics, computed *including* the record's own `VALUE_EURO`. By the placeholder definition (`VALUE_EURO < 100`), that self-contribution is bounded at <100 EUR, which is negligible (<= ~0.002%) relative to the EU thresholds used for proximity scoring (`THRESHOLDS`, ~5.35M-5.55M EUR across 2018-2023, `indicators.py` L384). So a placeholder's own value cannot itself push `cluster_sum` meaningfully toward the threshold -- any positive score must be driven by other (non-placeholder) records in the same buyer+CPV-division+60-day cluster. But "carries no information into its score" is not a literally precise description of the v1.1 code path -- the value IS summed in, just at negligible magnitude.

---

## (c) Per-Sentence Verdicts

**Sentence 1** -- "In scoring v1.1 (no placeholder filter), placeholder records remained in the contract-splitting cluster calculations and could receive positive ind_6 scores determined by the surrounding cluster."
**SUPPORTS_EXACT.** Confirmed: v1.1 config has no `min_value_eur` field (no filter branch triggers), placeholders satisfy `mask`, and 32 of the 46 top-50 placeholders indeed have `ind_6 > 0` (up to 0.990) -- i.e., they demonstrably do receive positive scores in v1.1, driven by the cluster context (see own-value negligibility argument above).

**Sentence 2** -- "among the 46 placeholder records in the open-procedure (TOP_TYPE = OPE) composite top 50 of scoring v1.1, the mean contract-splitting score (ind_6) was 0.126 (maximum 0.990)."
**SUPPORTS_EXACT.** Freshly reproduced: n = 46, mean = 0.12564 -> 0.126, max = 0.99011 -> 0.990. Exact match at the stated precision, independently cross-read against `b11_valuefree_rank.json` (mean 0.1256, max 0.9901).

**Sentence 3** -- "In scoring v1.2 the filter (min_value_eur = 100) excludes them from the cluster computation and their ind_6 remains 0."
**SUPPORTS_EXACT.** Config: `scoring_v1.2.yaml` L136 sets `min_value_eur: 100`. Code: with `min_value_eur > 0`, placeholders fail `VALUE_EURO >= min_value_eur` and are dropped from `mask` before any groupby (L346-347, L352-356), so they never enter a cluster computation. Empirically: all 46 of the same IDs have `ind_6_contract_splitting == 0.0` in the current v1.2 output (`integrity_scores.parquet`), matching "remains 0" precisely (default value never overwritten, L340).

**Sentence 4** -- "In neither version does a placeholder record's own contract value carry information into its score."
**SUPPORTS_WITH_LIMITS.** Fully exact for v1.2 (placeholders are excluded from the mask entirely before any grouping -- literally zero own-value involvement, not even summed). For v1.1 it is a reasonable *substantive* description (own value is capped below 100 EUR, negligible against the ~5.35M+ EUR threshold that drives the proximity score, so any positive score is effectively attributable to the surrounding cluster, not the placeholder's own magnitude) but it overstates the code mechanics slightly: `cluster_sum = values[window_mask].sum()` (L376) structurally *does* include the record's own `VALUE_EURO` in the summation feeding its own score, since the 60-day window is self-centered. So "carries no information" is true in effect/magnitude but not a strictly literal description of the v1.1 formula.

---

## (d) Overall Verdict

**SUPPORTS_WITH_LIMITS.**

Three of the four claim sentences (the core statistical claim: n=46, mean=0.126, max=0.990 in v1.1; and the v1.2 zeroing-out via the filter) are **SUPPORTS_EXACT** -- independently reproduced to the reported precision from the code, config, and data. The closing sentence about "no information from the placeholder's own contract value" is directionally correct and well-supported for v1.2 (exact -- placeholders never enter the computation) and defensible in substance for v1.1 (negligible magnitude, score effectively cluster-driven), but is a mild overstatement of the v1.1 code mechanics, since the record's own value is technically summed into `cluster_sum`. Recommend either softening sentence 4 (e.g., "...does not itself carry the value information that drives a high score" / "...its own near-zero value cannot meaningfully move the cluster sum toward the threshold") or leaving as-is with the understanding that it is a magnitude/substance claim rather than a literal code-mechanics claim.
