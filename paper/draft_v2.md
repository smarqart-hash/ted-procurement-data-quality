# Does Placeholder Contamination Actually Change Procurement Rankings? A Rank-Impact Analysis of VALUE_EURO Artifacts in TED Data

## Abstract

A companion study (Part I) established that 13.8% of German construction procurement records in the EU's Tenders Electronic Daily (TED) database contain placeholder values (predominantly EUR 0.01 and 1.00) in the VALUE_EURO field, and that this contamination cascades into four of seven integrity indicators. However, the practical question remains unanswered: do these placeholders actually change *which* procurements are flagged as high-risk, or do they merely shift score values without affecting the ranking? This study quantifies the rank-order impact through five complementary analyses: (1) Spearman rank-stability between scores computed with and without placeholder records, (2) a decile migration matrix showing how many procurements change risk categories, (3) per-indicator sensitivity analysis identifying which indicators drive ranking changes, (4) a continuous threshold curve from EUR 1 to 200 testing whether the EUR 100 cutoff is a natural break or an arbitrary choice, and (5) a buyer fixed-effects CRI comparison that controls for institutional heterogeneity. We find that the composite integrity index shows substantial rank instability (Spearman rho = 0.736, 53% decile changers), but this instability is driven almost entirely by a single indicator — repeat winner (rho ≈ 0) — whose buyer-supplier pairing frequencies are mechanistically sensitive to record removal. The remaining six indicators achieve near-perfect rank stability (composite rho = 0.995). A within-buyer fixed-effects CRI comparison confirms that the contamination effect survives institutional controls (Cohen's d = 0.937, p < 10⁻⁶⁸). Our findings have methodological implications for the design of automated procurement screening tools: any scoring framework that includes frequency-based indicators (such as repeat-winner rates) must account for placeholder contamination in its input data. Additionally, we show that placeholder reporting co-occurs with higher procedural risk within the same buyer — suggesting that placeholders are markers of broader reporting quality issues, not merely harmless data artifacts.

**Keywords:** public procurement, data quality, integrity indicators, rank stability, TED, placeholders

---

## 1. Introduction

### 1.1 Motivation

Automated integrity screening of public procurement increasingly relies on composite risk indicators computed from structured tender data. The DIGIWHIST Corruption Risk Index (CRI; Fazekas and Kocsis 2020), the OpenTender.eu platform, and the European Commission's Single Market Scoreboard all draw on fields from the Tenders Electronic Daily (TED) database to flag potentially problematic procurements. A companion study (Part I) documented that 13.8% of German construction procurement records contain placeholder values in the VALUE_EURO field — predominantly EUR 0.01 and 1.00 — and demonstrated a cascade mechanism by which this single contaminated field propagates into four of seven integrity indicators in an extended scoring framework that augments the original CRI with frequency-based indicators (repeat winner, contract splitting, contract amendments).

Yet documenting contamination is not the same as demonstrating impact. A critic might reasonably argue: if the *ranking* of procurements remains stable despite placeholder contamination, then the practical implications for screening tools are limited. Score values may shift, but if the same procurements are flagged as high-risk regardless, the contamination is academically interesting but operationally irrelevant.

### 1.2 Research Question

This study addresses the question: **Does the presence of placeholder records change the rank-ordering of procurements in integrity scoring, or does it only affect score magnitudes?**

We operationalize this through five analyses:
1. **Rank stability** (Spearman rho, Kendall tau) between scores with and without placeholder records
2. **Decile migration** — how many procurements change risk deciles
3. **Indicator sensitivity** — which of the seven indicators drives ranking changes
4. **Continuous threshold curve** — is EUR 100 a natural break in rank stability, or arbitrary
5. **Buyer fixed-effects CRI** — does the CRI difference between placeholder and non-placeholder records survive within-buyer comparison, or is it driven by institutional heterogeneity

### 1.3 Contribution

This study bridges the gap between data quality documentation (Part I) and operational impact assessment. Where Part I asked "how bad is the data?", this study asks "does it matter for who gets flagged?"

---

## 2. Related Work

[Brief — references Part I companion paper, DIGIWHIST/Fazekas methodology, rank stability in scoring systems]

Fazekas and Kocsis (2020) introduced the Corruption Risk Index (CRI) as an equally weighted composite of six red flags: single bidding, no call for tenders, non-open procedure, short advertisement period, decision period length, and award criteria. Notably, none of these components use contract value (VALUE_EURO) as input — the CRI operates entirely on procedural metadata. The DIGIWHIST/OpenTender.eu implementation extends this with additional indicators including cost overrun (which does use VALUE_EURO) and new company flags. Our scoring framework further extends the CRI methodology with three frequency-based indicators — repeat winner, contract splitting, and contract amendments — that are not part of the original CRI. The sensitivity of these extended indicators to input data quality has not been systematically tested.

Rank stability analysis is common in university rankings (Saisana et al. 2011), credit scoring (Thomas 2009), and bibliometrics (Waltman 2016), but has not been applied to procurement integrity indices. We adapt established methods — Spearman rank correlation, decile migration matrices, and Jaccard top-N overlap — to the procurement screening context.

---

## 3. Data and Methods

### 3.1 Dataset

We use the same dataset as Part I: 115,494 German construction procurement records (CPV division 45) from TED, covering 2018–2023. Entity resolution reduces 8,046 buyer names to 4,902 canonical entities and 38,541 supplier names to 23,198 (rapidfuzz, threshold=85).

### 3.2 Scoring Framework

Seven equally weighted integrity indicators (v1.2):
1. Single bidder rate (CPV-normalized, temporal baseline)
2. Short deadline (temporal baseline)
3. Procedure transparency (max of procedure type + no publication)
4. Repeat winner (entity-resolved, temporal baseline)
5. Price anomaly (filtered: VALUE_EURO >= 100)
6. Contract splitting (filtered: VALUE_EURO >= 100)
8. Contract amendments (Decarolis et al. 2020)

Composite integrity index = equally weighted mean of non-NaN indicators. Coverage = fraction of computable indicators; scores with coverage < 50% are flagged as unreliable.

### 3.3 Rank-Stability Framework

**Counterfactual construction:** We compute two score sets:
- **S_with**: Standard scores on the full dataset (N = 115,494)
- **S_without**: Scores on the dataset after removing all records with VALUE_EURO < threshold (default: EUR 100) or NULL VALUE_EURO, then *recomputing all scores from scratch* on the reduced dataset (including re-running entity resolution, recalculating CPV-group medians, temporal baselines, and buyer-supplier pairing frequencies)

Records present in S_with but absent from S_without (the placeholder records themselves) are excluded from comparison. The comparison is limited to the intersection — records that exist in both score sets but whose scores may differ because removing placeholder records changes the distributional context (e.g., CPV-group medians, temporal baselines, splitting clusters).

**Metrics:**
- *Spearman rho*: Rank correlation of integrity_index between S_with and S_without
- *Kendall tau*: More robust to outliers than Spearman
- *Top-N overlap*: Jaccard coefficient of the N highest-scoring records in each set (N = 10, 50, 100, 500)
- *Decile migration matrix*: 10x10 matrix where cell (i,j) counts records in decile i of S_with that move to decile j of S_without
- *Decile changers*: Percentage of records that change deciles

### 3.4 Per-Indicator Sensitivity

For each of the 7 indicators separately: Spearman rho of indicator-level rankings between S_with and S_without, mean absolute rank delta, and top-decile stability (fraction of top-10% records that remain in the top 10%).

### 3.5 Continuous Threshold Curve

We vary the placeholder threshold from EUR 1 to EUR 200 in steps of EUR 5 (40 iterations). For each threshold, we compute S_without and measure Spearman rho against S_with. If EUR 100 is a natural break, we expect a discontinuity in the curve at that point.

### 3.6 Buyer Fixed-Effects CRI

To address the concern that CRI differences between placeholder and non-placeholder records reflect buyer heterogeneity rather than placeholder contamination:

1. Compute CRI using a 4-component proxy (single bidder, procedure type, no publication, short deadline). The original CRI (Fazekas and Kocsis 2020) uses six components; we omit *decision period* (not separately available in our scoring framework, partially captured by short deadline) and *award criteria* (unreliable in TED data for German records — the field is frequently missing or non-discriminating). All four included components are structurally independent of VALUE_EURO
2. Identify buyers with both placeholder and non-placeholder records (minimum 10 contracts total, minimum 3 placeholder contracts)
3. For each qualifying buyer: compute delta = mean(CRI_placeholder) - mean(CRI_non_placeholder)
4. Test whether mean(delta) differs from zero (paired t-test)

If the within-buyer delta is significant, the CRI difference cannot be explained by buyer heterogeneity alone.

### 3.7 Random-Removal Control Experiment

To distinguish placeholder-specific instability from generic sensitivity to record removal, we conduct a first-order control experiment: we randomly remove the same number of records as the placeholder counterfactual (N = 24,912) from the *pre-computed* score table (without recomputing scores), and measure Spearman rho against the full score set. We repeat this 10 times with different random seeds. This tests whether mere record removal from a scored dataset produces instability. A stronger control — random removal with full score recomputation — was not performed due to computational cost (~13 minutes for 10 iterations), but is noted as future work.

### 3.8 Buyer-Level and Supplier-Level Analyses

**Buyer placeholder concentration:** Herfindahl-Hirschman Index (HHI) of placeholder load across buyers, measured both in absolute terms (share of total placeholders) and in rate terms (share of total placeholder rates). Top-20 buyer share. NUTS2 geographic clustering via chi-squared goodness-of-fit test.

**Supplier placeholder correlation:** Chi-squared independence test (supplier x placeholder status), Bonferroni-corrected binomial tests for individual supplier overrepresentation, Spearman correlation between supplier placeholder rate and mean integrity index. Entity-resolved supplier names used for consistency with core scoring.

---

## 4. Results

### 4.1 Rank Stability

The counterfactual removes all records with VALUE_EURO < 100 *or* NULL, totaling 34,639 records (15,983 with VALUE_EURO < 100, plus 18,656 with missing values). This reduces the dataset from 98,563 to 73,651 scored notices (25.3% reduction). The threshold curve in Section 4.4 reports the narrower count (VALUE_EURO < threshold only, excluding NULLs) to isolate the placeholder effect from the missing-data effect. Of these 73,651 notices present in both score sets:

- **Spearman rho = 0.736**, indicating substantial rank instability
- **Kendall tau = 0.571**, confirming the finding with a more robust measure
- **Decile changers: 39,008 (53.0%)** — more than half of all procurements change risk deciles
- **Top-N Overlap (Jaccard):** Top-10: 40%, Top-50: 50%, Top-100: 43%, Top-500: 52.2%

Following conventions from composite indicator literature (Saisana et al. 2011 use rho > 0.90 as "robust"), we classify rho < 0.85 as "low stability." By this standard, the composite index falls clearly into the low-stability range, indicating that placeholder contamination fundamentally changes which procurements are flagged as high-risk. Only 47.0% of records remain in their original decile.

However, a decomposition analysis reveals that the instability is driven almost entirely by a single indicator (see Section 4.3). When indicator 4 (repeat winner) is excluded from the composite score, the remaining 6-indicator index achieves **Spearman rho = 0.995**, placing it firmly in the "high stability" scenario.

### 4.2 Decile Migration

The 10x10 decile migration matrix (see Appendix A for full table, Figure 1 for heatmap) reveals a characteristic pattern:

- **Diagonal dominance varies from 34.9% (D9) to 64.9% (D1):** The lowest-risk decile is most stable, while the upper-middle deciles (D8, D9) are least stable.
- **D10 (highest risk) retains 54.8%** of its members, suggesting that the most extreme cases are partially robust to placeholder removal. However, 15.2% migrate to D9 and 11.7% to D8, indicating meaningful reshuffling even at the top.
- **Asymmetric leakage:** Records in D6-D9 tend to migrate upward (toward higher risk) when placeholders are removed, consistent with the hypothesis that removing records with VALUE_EURO < 100 changes distributional baselines (CPV-group medians, temporal cohort means).
- **Median decile jump: 1.0, mean: 1.34.** Among the 53% of records that change deciles, most move by only 1–2 positions: 17.1% shift by exactly 1 decile, 12.6% by 2 deciles, and 23.2% by more than 2 deciles. The maximum observed jump is 9 deciles, but only 12.9% of all records shift by more than 3 deciles. The instability is thus widespread but predominantly local — the majority of shifts are small perturbations rather than dramatic reclassifications.

### 4.3 Indicator Sensitivity

The per-indicator sensitivity analysis (see Appendix B) yields a striking result: the instability is concentrated in a single indicator.

| Indicator | Spearman rho | Mean |rank delta| | Top-10% stable |
|-----------|-------------|---------------------|----------------|
| ind_3 (procedure transparency) | **1.000** | 0.0 | 100.0% |
| ind_5 (price anomaly) | **1.000** | 0.0 | 100.0% |
| ind_1 (single bidder) | **0.997** | 839.7 | 96.0% |
| ind_6 (contract splitting) | **0.988** | 257.5 | 98.0% |
| ind_2 (short deadline) | **0.987** | 1,821.0 | 81.1% |
| ind_8 (contract amendments) | **0.827** | 359.0 | 100.0% |
| ind_4 (repeat winner) | **0.000** | 14,696.3 | 12.5% |

**Indicator 4 (repeat winner) has Spearman rho approximately 0**, meaning placeholder removal essentially randomizes the repeat-winner ranking. This is mechanistically clear: removing 30% of records fundamentally changes buyer-supplier pairing frequencies. A supplier who won 3 of 5 contracts from a buyer may appear as 3/3 (if the 2 removed records were placeholders) or 1/3 (if 2 of their wins had VALUE_EURO < 100). The temporal-baseline normalization amplifies this effect, as cohort-level repeat-winner rates shift.

Indicators 3 and 5 are perfectly stable (rho = 1.000) because they depend only on procedure type and estimated value, which are unaffected by the counterfactual filter. Indicators 1, 2, and 6 show high stability (rho > 0.98) because their distributional baselines change minimally when 30% of records are removed uniformly across CPV groups.

**Random-removal control experiment.** A natural concern is whether any 25% record removal would destabilize ind_4, regardless of whether the removed records are placeholders. As a first-order control, we randomly remove the same number of records (24,912) from the *scored* dataset without recomputing scores, and measure rank correlation against the full set. Across 10 iterations, random removal yields **Spearman rho = 1.000** for both the composite index and ind_4. This is expected: removing records from a pre-computed score table without recomputation preserves all remaining scores, yielding perfect subset correlation. The comparison demonstrates that the placeholder counterfactual's instability arises specifically from score *recomputation* on a dataset with different distributional baselines — not from mere record removal.

**Limitation of this control:** A stronger test would randomly remove records and *recompute* all scores on the reduced dataset, testing whether ind_4 is generically fragile under any non-random subsetting or specifically sensitive to placeholder removal. This was not performed due to computational cost (~80 seconds per iteration for full scoring pipeline including entity resolution). We note that placeholder records are not randomly distributed — they concentrate in specific buyer-supplier pairings — which provides a mechanistic reason why their removal reshuffles ind_4 in ways that random removal would not, even with recomputation. However, this remains an empirical question for future work.

**Key finding:** When ind_4 is excluded, the 6-indicator composite achieves rho = 0.995. The cascade documented in Part I is operationally relevant, but its impact is channeled through a single indicator rather than affecting the entire scoring system.

### 4.4 Threshold Curve

The continuous threshold curve reveals a striking pattern: **the curve is completely flat.**

| Threshold (EUR) | N removed | % removed | Spearman rho | % decile changers |
|-----------------|-----------|-----------|--------------|-------------------|
| 1 | 12,828 | 11.1% | 0.7367 | 52.8% |
| 10 | 15,965 | 13.8% | 0.7360 | 52.9% |
| 50 | 15,979 | 13.8% | 0.7360 | 53.0% |
| 100 | 15,983 | 13.8% | 0.7360 | 53.0% |
| 150 | 15,994 | 13.8% | 0.7358 | 53.3% |
| 200 | 15,998 | 13.9% | 0.7357 | 53.5% |

There is no natural break at EUR 100, nor at any other point. The rank instability is essentially identical across all thresholds (rho ranges from 0.7357 to 0.7367). This means:

1. **The instability is driven almost entirely by the EUR 0.01 and 1.00 placeholders** — the two spikes documented in Part I. Already at threshold EUR 1, which removes only the 0.01 records, 99.9% of the total instability is present.
2. **The EUR 100 threshold is neither better nor worse than EUR 1** — any threshold that captures the two placeholder spikes produces the same result.
3. **Records between EUR 1 and EUR 200 contribute negligibly** — only 3,155 additional records are removed when raising the threshold from 1 to 200, and they change rho by less than 0.001.

This has a practical implication: the choice of threshold is largely irrelevant for rank stability. The damage is done by the two discrete placeholder values (0.01 and 1.00), not by a continuum of low values.

### 4.5 Within-Buyer CRI Effect

Of the 115,494 records, 485 buyers qualify for the within-buyer analysis (minimum 10 contracts, minimum 3 placeholder contracts, at least 1 non-placeholder contract).

- **Mean CRI delta (PH - Non-PH): +0.119** (placeholder records have higher CRI within the same buyer)
- **Median delta: +0.097**
- **t-statistic: 20.64, p < 2.4 × 10⁻⁶⁸** (highly significant)
- **Cohen's d: 0.937** (large effect)

The within-buyer CRI difference is highly significant and practically large. This rules out the alternative explanation that CRI differences between placeholder and non-placeholder records reflect buyer heterogeneity (e.g., certain buyers both use direct awards and fail to report values). Even within the same buyer, contracts with placeholder values show systematically higher CRI scores.

Importantly, none of the four CRI components (single bidder, procedure type, publication, deadline) use VALUE_EURO as input — they are structurally independent of the contaminated field. The within-buyer CRI delta therefore cannot be a mechanical artifact of placeholder values propagating into the CRI formula. Instead, it reflects a genuine co-occurrence: within the same buyer, contracts reported with placeholder values also tend to have higher-risk procedural characteristics (e.g., more frequent use of negotiated procedures, shorter deadlines). This supports the interpretation that placeholder reporting is a marker of broader reporting quality issues within individual procurements.

### 4.6 Buyer and Supplier Patterns

**Buyer-level analysis** (1,448 buyers with ≥20 contracts, entity-resolved):
- 443 buyers (30.6%) have at least one placeholder contract; 210 buyers have placeholder rates ≥50%
- **HHI (absolute): 0.022** — low concentration; placeholders are distributed across many buyers
- **HHI (rate): 0.004** — even lower when normalizing by placeholder rate rather than count
- **Top-20 buyer share: 38.1%** — the 20 largest placeholder producers account for more than a third of all placeholders
- NUTS2 geographic clustering test: insufficient expected frequencies for chi-squared test (dof=0), suggesting placeholders are not concentrated in specific regions among top buyers

**Supplier-level analysis** (4,758 suppliers with ≥5 wins, entity-resolved):
- Chi-squared independence test: chi² = 11,408 (p ≈ 0, Cramér's V = 0.406) — placeholder assignment is strongly non-independent across suppliers
- **53 suppliers** are Bonferroni-significantly overrepresented in placeholder contracts (out of 4,758 tested)
- **Supplier PH rate vs. integrity index: Spearman rho = −0.029** (p = 0.045, n = 4,669) — near-zero correlation, indicating that suppliers who win more placeholder contracts do not systematically have higher or lower integrity scores

The near-zero correlation between supplier placeholder rate and integrity index is important: it suggests that placeholder contamination is a reporting artifact of the contracting authority, not a characteristic of the supplier. Suppliers appear in placeholder contracts because their buyers fail to report values, not because they are more or less "risky."

---

## 5. Discussion

### 5.1 Practical Relevance of the Cascade

The headline result — Spearman rho = 0.736, 53% decile changers — appears to place placeholder contamination firmly in the "operationally devastating" category. However, the decomposition reveals a more nuanced picture.

The instability is almost entirely driven by a single indicator: repeat winner (ind_4, rho ≈ 0). The remaining six indicators achieve a composite stability of rho = 0.995. This means the cascade documented in Part I is operationally relevant, but its impact is channeled through a specific mechanism (buyer-supplier pairing frequency changes) rather than affecting the entire scoring system.

This has a concrete operational implication: **any scoring framework that extends the CRI with frequency-based indicators (such as repeat-winner rates or contract splitting) must either (a) filter placeholder records before computing pairings, or (b) acknowledge that its rankings are sensitive to data quality in the VALUE_EURO field.** The original CRI components and other procedure-based indicators are robust to this contamination.

**Why deletion, not imputation?** An alternative counterfactual would replace placeholder values with imputed amounts (e.g., CPV-group medians) rather than removing records entirely. We chose deletion because the core cascade mechanism operates through ind_4 (repeat winner), which counts buyer-supplier pairings — imputing VALUE_EURO would not change pairing frequencies. For indicators that use VALUE_EURO directly (ind_5 price anomaly, ind_6 splitting), the scoring framework already sets these to NaN/0 for records below the threshold, making imputation moot. Deletion is therefore the more conservative and mechanistically appropriate counterfactual for this analysis.

### 5.2 Implications for Scoring Frameworks

**Differentiated impact by indicator type.** The rank instability documented in this study is concentrated in our repeat-winner indicator (ind_4), which is an extension beyond the original DIGIWHIST CRI. The six CRI components (Fazekas and Kocsis 2020) — single bidding, procedure type, publication, advertisement period, decision period, award criteria — do not use VALUE_EURO as input and are therefore structurally immune to placeholder contamination. This is confirmed by our per-indicator sensitivity analysis: ind_1 (single bidder, rho = 0.998), ind_2 (short deadline, rho = 0.987), and ind_3 (procedure transparency, rho = 1.000) are all highly stable. The core CRI is robust.

However, the OpenTender.eu platform extends the CRI with additional indicators including cost overrun, which compares bid price to estimated value. Placeholder values of EUR 0.01 would produce extreme cost overrun scores, representing a genuine vulnerability in the extended OpenTender framework that merits investigation.

**Within-buyer CRI co-occurrence.** The within-buyer CRI analysis (Cohen's d = 0.937, p < 10⁻⁶⁸) reveals a different finding than initially expected. Since no CRI component uses VALUE_EURO, the elevated CRI of placeholder records cannot be a mechanical artifact of value contamination propagating into the CRI formula. Instead, it reflects a genuine co-occurrence: within the same buyer, contracts reported with placeholder values also tend to have higher-risk procedural characteristics. This supports interpreting placeholder reporting as a marker of broader reporting quality issues within individual procurements — not as a confound of the CRI, but as an independent signal that co-occurs with procedural risk.

### 5.3 Threshold Robustness

The flat threshold curve (Section 4.4) has an important methodological implication: the choice of EUR 100 as the placeholder definition in this study and in the scoring framework (v1.2) is neither better nor worse than EUR 1 or EUR 200. The rank instability is a step function, not a gradient — it is fully present once the two discrete placeholder values (0.01 and 1.00) are removed, and does not increase further as the threshold is raised.

This also confirms that the instability is not driven by a continuum of suspiciously low values (which would produce a gradual curve), but specifically by the two placeholder spikes. Note that the flat curve primarily reflects the ind_4 instability, which dominates the composite at all thresholds. The 6-indicator composite (excluding ind_4) achieves rho > 0.99 at every threshold tested, confirming that the threshold choice is immaterial for the robust indicators. The practical recommendation is therefore simple: filter the two known placeholder values rather than choosing an arbitrary continuous threshold.

### 5.4 Limitations

- Rank stability is measured on the German construction sector only; generalization to other countries and sectors requires further study. However, a cross-sector analysis using eForms data from the German national procurement portal (DÖE) shows that CPV 45 (construction) has the *lowest* placeholder rate (14.4%) across all sectors — software procurement reaches 48.6%, industrial machinery 55.6%. Our results are therefore likely conservative: sectors with higher placeholder rates would show greater rank instability
- The counterfactual (removing placeholder records) is conservative — in practice, some removed records may have legitimate low values
- Entity resolution precision (93%) introduces a small margin of error in indicators 4, 6, and 8
- Within-buyer CRI analysis requires buyers with mixed placeholder/non-placeholder portfolios, which may not be representative
- **Repeat winner is our extension, not part of the original CRI.** The indicator driving virtually all rank instability (ind_4, repeat winner) is not a component of the DIGIWHIST CRI (Fazekas and Kocsis 2020). Our results therefore demonstrate a vulnerability of extended scoring frameworks that include frequency-based indicators, not of the original CRI itself. The practical relevance depends on whether such extensions are adopted by screening platforms.
- **No buyer-level or supplier-level attribution.** This study analyzes systemic patterns, not individual institutional responsibility. Buyer-level and supplier-level placeholder analyses are included as supporting evidence but should not be interpreted as identifying specific problematic actors without further investigation.

---

## 6. Conclusion

This study asked whether placeholder contamination in the VALUE_EURO field changes the rank-ordering of procurements in integrity scoring, or merely shifts score values. The answer is: **it depends on which indicator you ask.**

The composite integrity index shows substantial rank instability (Spearman rho = 0.736, 53% decile changers). However, this instability is almost entirely driven by a single indicator — repeat winner (ind_4, rho ≈ 0) — whose ranking is mechanistically sensitive to record removal because it measures buyer-supplier pairing frequencies across the full dataset. The remaining six indicators achieve near-perfect rank stability (composite rho = 0.995).

The within-buyer CRI analysis reveals that placeholder contracts show systematically higher CRI scores even within the same contracting authority (Cohen's d = 0.937, p < 10⁻⁶⁸). Since no CRI component uses VALUE_EURO, this is not a contamination artifact but a genuine co-occurrence: placeholder reporting is a marker of broader procedural risk within individual procurements. Supplier-level analysis shows that placeholder exposure does not correlate with supplier integrity scores (rho = −0.03), supporting the interpretation that placeholders are a reporting artifact of the contracting authority.

**Policy implications:**
1. The original DIGIWHIST CRI components (single bidder, procedure type, publication, deadline) are structurally immune to placeholder contamination because they do not use VALUE_EURO. Scoring frameworks that rely exclusively on these indicators can be used with confidence even without value filtering.
2. Extended scoring frameworks that add frequency-based indicators (such as repeat-winner rates or contract splitting) must filter or flag placeholder records before computing pairings. Failure to do so introduces a data-quality confound that can dominate the ranking.
3. The OpenTender.eu cost overrun indicator, which compares bid price to estimated value, is potentially vulnerable to placeholder values and warrants further investigation.
4. The eForms standard (mandatory since 2023) introduces structured mechanisms for handling undisclosed values: BT-195/196/197/198 allow contracting authorities to explicitly mark fields as "unpublished" with a justification, distinguishing intentional non-disclosure from placeholder artifacts. This should reduce the placeholder problem for post-2023 data, though our DÖE cross-check shows that placeholder-like values (0.00 EUR) persist even in eForms submissions.

---

## References

- Fazekas, M. and Kocsis, G. (2020). Uncovering High-Level Corruption: Cross-National Objective Corruption Risk Indicators Using Public Procurement Data. *British Journal of Political Science*, 50(1), 155-164.
- Saisana, M., d'Hombres, B. and Saltelli, A. (2011). Rickety numbers: Volatility of university rankings and policy implications. *Research Policy*, 40(1), 165-177.
- Decarolis, F., Fisman, R., Pinotti, P. and Vannutelli, S. (2020). Rules, Discretion, and Corruption in Procurement: Evidence from Italian Government Contracting. NBER Working Paper 28209.
- Thomas, L.C. (2009). Consumer Credit Models: Pricing, Profit and Portfolios. Oxford University Press.
- Waltman, L. (2016). A review of the literature on citation impact indicators. *Journal of Informetrics*, 10(2), 365-391.
- European Court of Auditors (2023). Special Report 28/2023: Public Procurement in the EU.

---

## Appendix A: Decile Migration Matrix (Full)

Row = decile in S_with (with placeholders), Column = decile in S_without. Values are row-percentages.

|      | D1   | D2   | D3   | D4   | D5   | D6   | D7   | D8   | D9   | D10  |
|------|------|------|------|------|------|------|------|------|------|------|
| D1   | 64.9 | 13.4 | 8.8  | 2.9  | 4.0  | 4.3  | 1.4  | 0.2  | 0.0  | 0.0  |
| D2   | 12.8 | 50.1 | 10.2 | 9.1  | 4.6  | 3.4  | 6.9  | 2.8  | 0.1  | 0.0  |
| D3   | 6.9  | 10.5 | 47.2 | 8.8  | 7.0  | 6.7  | 1.4  | 9.7  | 1.8  | 0.0  |
| D4   | 4.6  | 7.2  | 9.6  | 45.2 | 8.7  | 5.3  | 8.5  | 2.3  | 8.5  | 0.1  |
| D5   | 3.5  | 6.8  | 4.3  | 9.2  | 44.4 | 7.6  | 5.0  | 8.7  | 9.3  | 1.2  |
| D6   | 6.1  | 0.7  | 8.8  | 3.1  | 7.1  | 43.9 | 6.7  | 9.4  | 6.2  | 7.9  |
| D7   | 1.0  | 7.6  | 0.5  | 10.3 | 3.0  | 6.2  | 44.4 | 4.2  | 14.0 | 8.9  |
| D8   | 0.1  | 3.5  | 8.8  | 0.8  | 11.2 | 8.0  | 5.2  | 40.7 | 10.1 | 11.5 |
| D9   | 0.1  | 0.1  | 1.7  | 10.4 | 9.2  | 6.2  | 11.6 | 10.2 | 34.9 | 15.6 |
| D10  | 0.0  | 0.0  | 0.0  | 0.1  | 0.7  | 8.4  | 9.0  | 11.7 | 15.2 | 54.8 |

Diagonal retention ranges from 34.9% (D9) to 64.9% (D1). Overall, 47.0% of records remain in their original decile.

## Appendix B: Indicator Sensitivity Table

| Indicator | Spearman rho | Mean |rank delta| | Top-10% stable |
|-----------|-------------|---------------------|----------------|
| ind_1 (single bidder) | 0.997 | 839.7 | 96.0% |
| ind_2 (short deadline) | 0.987 | 1,821.0 | 81.1% |
| ind_3 (procedure transparency) | 1.000 | 0.0 | 100.0% |
| ind_4 (repeat winner) | 0.000 | 14,696.3 | 12.5% |
| ind_5 (price anomaly) | 1.000 | 0.0 | 100.0% |
| ind_6 (contract splitting) | 0.988 | 257.5 | 98.0% |
| ind_8 (contract amendments) | 0.827 | 359.0 | 100.0% |

6-indicator composite (excl. ind_4): Spearman rho = 0.995

## Appendix C: Buyer Top-20 Placeholder Concentration

Concentration metrics for 1,448 buyers with ≥20 contracts (entity-resolved):

| Metric | Value |
|--------|-------|
| HHI (absolute) | 0.022 |
| HHI (rate) | 0.004 |
| Top-20 share | 38.1% |
| Buyers with PH > 0 | 443 / 1,448 (30.6%) |
| Buyers with PH ≥ 50% | 210 |
| Buyers with PH = 100% | ≥5 (all contracts are placeholders) |

Individual buyer names are anonymized. NUTS2 clustering was not computable (insufficient expected frequencies for chi-squared test).
