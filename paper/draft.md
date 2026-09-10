# Silent Placeholder Contamination in EU Procurement Data: A Field-Level Audit of TED Contract Values

**Authors:** Stefan Marquart

**Affiliation:** Independent Researcher, Munich, Germany

**Corresponding Author:** Stefan Marquart (stefan.marquart@gmx.de)

**ORCID:** 0009-0003-7123-9852

**Target Journal:** Data & Policy (Cambridge University Press)

---

## Abstract

The Tenders Electronic Daily (TED) database is the primary source for EU procurement integrity research, yet its field-level quality is rarely audited for fixed nominal placeholders. Unlike nulls, placeholders (e.g., 0.01 EUR instead of a blank) mimic genuine entries and silently contaminate them. This paper develops a three-stage field audit—spike detection, cross-country benchmarking, and upstream triangulation—and applies it to 115,494 German construction (Common Procurement Vocabulary, CPV, division 45) award lot records (2018–2023), benchmarked at population level against France, Italy, and Spain, and triangulated against Germany's eForms platform (Datenservice Öffentlicher Einkauf, DÖE). 13.8% of German records carry placeholder values—6–15× higher than the comparators at the strict < 2 EUR threshold. These originate before TED processing (20/20 sampled German records confirmed via XML; the software mechanism is hypothesized, not directly tested, §5.2), persist in the newer eForms standard (10.5% in DÖE, a different schema and period, with a new 0.00 EUR variant), and span all 42 CPV divisions in sampled DÖE exports. Because placeholders pass non-null checks, they silently enter value-dependent analyses: in the seven-indicator framework, used as the audit instrument, they compromise two indicators directly, cut composite coverage, and change a confounder effect size by 42% in a sensitivity check. Before detection, 92% of top-ranked records owed their rank to placeholder values. Contamination spans all four markets yet concentrates in Germany; the audit transfers to any TED field and member state. Lower rates in Italy and France suggest input validation could reduce it at source, though those interfaces were not tested.

**Keywords:** public procurement; data quality; TED; silent data corruption; placeholder values

**Policy Significance Statement:** The EU's Tenders Electronic Daily (TED) database informs procurement oversight by the European Court of Auditors, anti-corruption organizations, and the European Commission's Single Market Scoreboard. This study shows that 13.8% of German construction contract values in TED are placeholder artifacts — a rate 6–15 times higher than France, Italy, or Spain. These placeholders pass standard quality checks and silently corrupt analyses that use the value field directly, and the problem persists in the newer eForms standard. Italy's much lower rate suggests input validation in e-procurement software could reduce the problem at source (though those platforms' interfaces were not tested). The study recommends mandatory use of the eForms "value withheld" mechanism and automated placeholder monitoring by TED operators.

---

## 1. Introduction

The Tenders Electronic Daily (TED) database is the European Union's central publication platform for public procurement notices above national thresholds. With over 750,000 contract award notices published annually, TED constitutes the primary data source for empirical procurement research across the EU (European Commission, 2023). A growing body of literature leverages TED data to construct integrity indicators—statistical proxies for procurement irregularities such as single-bidder contracts, unusually short deadlines, or concentrated buyer–supplier relationships (Fazekas & Kocsis, 2020; Charron et al., 2015).

These indicator-based approaches have achieved considerable policy influence. The DIGIWHIST project's Corruption Risk Index (CRI) underpins the OpenTender.eu platform, which covers procurement data from 35 European jurisdictions and is cited by anti-corruption organizations, investigative journalists, and the European Court of Auditors (ECA, 2023). The FOPPA database (Potin et al., 2023) provides a comprehensive open procurement dataset, while the European Commission's Single Market Scoreboard offers EU-wide performance assessments based on TED data (European Commission, 2023). The implicit assumption in all these analyses is that the underlying data fields are sufficiently reliable to support the derived indicators.

This paper demonstrates that this assumption fails in a specific and insidious way. When a data field contains no value, standard analytical pipelines handle the resulting null correctly—by excluding, imputing, or flagging the record. But when a field contains a *placeholder* value that mimics a genuine entry, it passes all standard non-null checks—the standard quality gate in large-scale procurement analytics—and silently enters any downstream computation that uses the field directly. The contamination is "silent" not because placeholders are hard to spot manually (a histogram reveals them instantly) but because automated pipelines that check only for non-null status never flag them. This study shows that 13.8% of German construction procurement lot records (Common Procurement Vocabulary [CPV] division 45, N = 115,494; one record per awarded lot, §3.1) in TED contain such placeholder values in the contract value field—predominantly 0.01 EUR or 1.00 EUR. Population-level analysis of the three largest comparator markets reveals that placeholder contamination is not uniquely German but present across all four of the largest EU construction markets, albeit at very different rates: France shows 2.2% (N = 149,228), Spain 1.6% (N = 8,182), and Italy 0.9% (N = 9,096) at the strict < 2 EUR threshold capturing the bimodal 0.01/1.00 spike. At this threshold, Germany's rate is 6–15× higher than any comparator. For the sampled German 0.01 EUR records, XML-level verification confirms that the placeholder value was already present in the national submission, not inserted by TED's processing pipeline.

The practical stakes are high. The European Court of Auditors uses TED data for cross-country procurement assessments (ECA, 2023). Anti-corruption organizations and investigative journalists rely on platforms like OpenTender.eu—built on TED data—to identify procurement irregularities. The European Commission's Single Market Scoreboard draws on TED for performance benchmarking across member states. Where a non-trivial share of contract values consists of artifacts, any ranking, indicator, or comparison that uses those values directly is potentially compromised; as Section 4.8 shows, not every downstream system ingests them as amounts.

The danger of silent contamination is that it is invisible until actively diagnosed. In the study's own integrity scoring framework, the problem emerged only after observing that 46 of the 50 top-scoring records (92%) carried placeholder values, and that their place in that list was driven by the fabricated value rather than by their process indicators alone (Section 4.6). A simple value filter resolves the issue once identified—but the identification itself requires systematic auditing. While prior work has repeatedly flagged TED's data quality as problematic (Prier et al., 2018; Potin et al., 2023), no study has moved from general concern to specific diagnosis: identifying the failure mechanism, quantifying its prevalence, and tracing its downstream effects.

This paper makes three contributions. The first is methodological: a transferable three-stage audit for detecting silent data contamination in administrative databases—(1) distributional spike detection within fields, (2) cross-country benchmarking to establish whether anomalies are system-wide or country-specific, and (3) upstream triangulation against national source systems to determine artifact origin. Applying this audit yields the second contribution, an empirical one: a data quality failure affecting 13.8% of German TED records—6–15× higher than France, Italy, or Spain—also present in the newer eForms standard (10.5% in the Datenservice Öffentlicher Einkauf [DÖE], a different schema and period, with a new 0.00 EUR variant) and, in the DÖE upstream data, spanning all 42 CPV divisions. The third contribution traces the downstream cost: a cascade analysis showing how placeholder values silently compromise two integrity indicators directly, reduce composite score reliability, and shift confounder effect sizes by 42%—consequences that would remain undetected without the audit.

The remainder of this paper is structured as follows. Section 2 reviews related work on procurement integrity indicators, data quality in administrative records, and the distinction between missing and corrupted data. Section 3 describes the dataset, audit methodology, indicator framework, and version-controlled quality gates. Section 4 presents results on placeholder origin, cross-country comparison, upstream validation, sector analysis, and the cascade effect on downstream analyses. Section 5 discusses implications, including a taxonomy of missing versus placeholder values, recommendations, and limitations. Section 6 concludes.

---

## 2. Related Work

In this paper, a *placeholder value* is a fixed, nominal number—most commonly 0.01 EUR or 1.00 EUR—that a data provider enters into a field instead of the true amount or instead of leaving the field empty. Unlike a blank (null) entry, which openly signals that a value is absent, a placeholder looks like a genuine figure and is therefore counted as present by routine completeness checks. *Placeholder contamination* is the resulting situation in which a non-trivial share of a field's apparently valid entries are in fact such stand-in values, silently distorting any analysis that treats the field as real. This section reviews the three literatures this problem touches: procurement integrity indicators, data quality in procurement research, and data quality in information systems.

**Integrity indicators in procurement.** The conceptual foundation for statistical integrity indicators in public procurement was established by Fazekas, Tóth, and King (2016), who developed a set of "red flag" indicators based on process characteristics observable in administrative data. This approach was scaled to 35 European countries through the DIGIWHIST project, which produced the Corruption Risk Index (CRI)—a composite index combining single-bidder rates, procedure types, decision periods, and other process variables (Fazekas & Kocsis, 2020). The CRI methodology relies on equal weighting of binary or normalized indicators, an approach adopted in this study. Subsequent work by Decarolis, Fisman, Pinotti, and Vannutelli (2020) applied similar indicators to Italian procurement, demonstrating associations between indicator scores and subsequent judicial investigations. The OECD's Government at a Glance series (OECD, 2023) and Charron, Dijkstra, and Lapuente's European Quality of Government Index (2015) both incorporate procurement-derived metrics, reinforcing the policy relevance of indicator-based approaches.

**Data quality in procurement research.** Despite the growing influence of these approaches, the data quality of the underlying TED records has received limited systematic attention. Prier, Prysmakova, and McCue (2018) provided the most comprehensive early assessment of TED CSV data, documenting pervasive completeness and consistency issues and concluding that the data "should be approached with an abundance of caution"—but their analysis focused on missing values and structural inconsistencies, not on the presence of systematically entered placeholder amounts. The FOPPA database documentation (Potin et al., 2023) goes furthest in acknowledging the problem's contours: contract prices are "missing in 31% of the lots" and "the prices indicated in the rest of the lots are known to be unreliable, as mentioned in several reports on TED data quality"—but does not investigate *why* they are unreliable or identify fixed nominal amounts as a specific failure mode. The European Court of Auditors' Special Report 28/2023 identified structural deficiencies in e-procurement implementation across member states but focused on process compliance rather than data field reliability. The OECD's Methodology for Assessing Procurement Systems (MAPS, 2018) provides a framework for evaluating procurement system quality, including data integrity, but focuses on institutional assessments rather than field-level statistical auditing.

Outside TED, Soylu et al. (2022) documented the closest analogue to the present finding: they report that in the UK's Contracts Finder database "the number of contract award notices that include a zero value … has exceeded 10% in every year since its launch," and observe more generally that buyers "frequently provide value entries with zero for the sake of compliance." Their work demonstrates that compliance-driven placeholder entry is not unique to German e-procurement software—but occurs in a different system with different field constraints, and the authors did not trace cascade effects through downstream analyses. This three-stage audit method could be applied to verify whether UK zero-value entries exhibit similar cascade effects on procurement integrity indicators.

The gap in the literature is thus not the absence of data quality concerns—these have been raised repeatedly—but the absence of *diagnosis*. While prior work has documented missing contract values as a persistent quality challenge (Potin et al., 2023; Prier et al., 2018; Csáki & Prier, 2018) and compliance-driven placeholder entry in other procurement systems (Soylu et al., 2022), no study has identified the specific mechanism of fixed nominal placeholder amounts in TED, quantified their country-specific prevalence, or traced their cascade effects through multi-indicator scoring systems.

**Data quality in the information systems and database literature.** The concept of "silent data corruption" advanced here connects to the broader data quality literature in information systems (IS). Rahm and Do (2000) established a taxonomy of data quality problems distinguishing single-source issues (including dummy values and missing values disguised as defaults) from multi-source integration problems—a framework that directly describes the TED placeholder mechanism. Abedjan, Chu, Deng, Fernandez, and Ouzzani (2016) surveyed automated data profiling techniques, including distributional anomaly detection, that could be applied to TED quality assurance. The EU Open Data Maturity Report (data.europa.eu, 2024) evaluates open data quality across member states but relies on completeness and accessibility metrics that would classify placeholder-contaminated fields as high-quality. These findings suggest that such frameworks should incorporate field-level integrity checks alongside completeness measures.

**Missing data versus silent corruption.** The statistical literature distinguishes three missing-data mechanisms: missing completely at random (MCAR), missing at random (MAR), and missing not at random (MNAR) (Rubin, 1976; Little & Rubin, 2019). Standard handling assumes that missingness is observable—i.e., that missing values are coded as null. Placeholder values violate this assumption: they are structurally MNAR (the true value is withheld for systematic reasons) but are coded as non-null, making the missingness invisible to standard pipelines. This creates what this paper terms "silent data corruption"—a data quality failure that passes all standard completeness checks. The distinction matters because the growing literature on data quality in government IT systems (Janssen et al., 2020; Wirtz & Müller, 2019) focuses primarily on completeness and timeliness metrics, which would classify a placeholder-contaminated dataset as having *higher* quality than one with honest null values.

**Cascade effects in composite indicators.** The methodological literature on composite indicators warns against ignoring data quality in constituent variables. Nardo, Saisana, Saltelli, and Tarantola (2005) demonstrated that measurement error in individual components can propagate non-linearly through aggregation, particularly when indicators are correlated. Saisana and Tarantola (2002) recommended sensitivity analysis and uncertainty quantification as standard practice for composite indices. This study provides an empirical demonstration of this theoretical concern in the specific context of procurement integrity scoring.


---

## 3. Data and Methods

### 3.1 Dataset Description

This study analyzes all contract award notices (CANs) published in TED for Common Procurement Vocabulary (CPV) division 45 (construction works) from German contracting authorities between January 2018 and December 2023. The dataset was obtained from the TED CSV Bulk Download (CC BY 4.0 license) and comprises 115,494 lot-level records across 75 fields. Each record represents one awarded lot within a contract award notice; a single notice may contain multiple lots, each with its own VALUE_EURO. The lot-vs-notice distinction is immaterial for the present analysis: a robustness check confirms that 99.4% of placeholder values are exactly 0.01 or 1.00 EUR at both the lot and notice level (Appendix C). The study period spans three distinct phases: a pre-COVID baseline (2018–2019), the pandemic period (2020–2021), and a normalization period (2022–2023).

Table 1 summarizes key field coverage rates. The contract value field (VALUE_EURO) has 83.8% coverage (96,838 non-null records), the number of offers received (NUMBER_OFFERS) has 83.2% coverage, and the winner name (WIN_NAME) has 85.7% coverage. By procedure type, 90.6% of records use open procedures (OPE), 5.8% negotiated without publication (NIC), 2.0% negotiated with publication (NOC), and 1.1% restricted (RES). Of all records, 91.8% are original contract award notices (ID_TYPE = 3) and 8.0% are contract modifications (ID_TYPE = 6).

Data integrity was verified through SHA-256 checksums computed at download time and stored in `data/checksums.sha256`. A validation function (`scripts/utils/integrity_checks.py::validate_tender()`) checks each record for type consistency, value ranges, and date plausibility before analysis; batches exceeding 5% invalid records trigger automatic pipeline abort.

### 3.2 Entity Resolution

TED records identify contracting authorities and suppliers through free-text name fields with substantial variation in spelling and formatting. A two-stage entity resolution algorithm is applied: normalization (lowercasing, legal suffix stripping, Unicode standardization) followed by fuzzy string matching (rapidfuzz library, `token_sort_ratio`, threshold = 85). This reduces 8,046 unique buyer names to 4,902 canonical entities (39.1% reduction) and 38,541 supplier names to 23,198 entities (39.8% reduction). Manual validation of 100 randomly sampled merge pairs yields 86% precision (Wilson 95% CI [77.9%, 91.5%]). Full methodological details, error analysis, and threshold sensitivity results are reported in Appendix D.

### 3.3 Integrity Indicator Framework

Seven integrity indicators are constructed following the DIGIWHIST methodology (Fazekas & Kocsis, 2020), with modifications for temporal normalization and entity resolution. Each indicator produces a score between 0 (no anomaly signal) and 1 (maximum anomaly signal). The composite integrity score is the equally weighted arithmetic mean of all computable indicators, following DIGIWHIST's approach of avoiding subjective weighting schemes. Equal weighting is adopted as a convention rather than a validated choice—Fazekas and Kocsis (2020) describe the CRI as "a simple arithmetic average of its components"—and Section 4.9 reports how sensitive the composite ranking is to it, in particular to the inclusion of the value-dependent indicators.

The framework starts from the eight-indicator DIGIWHIST scheme and reduces it to seven by merging two redundant indicators, as summarized below. The original index positions are retained as computational identifiers (e.g., ind_8) to preserve consistency with the released code, configuration files, and replication data; consequently there is no separate indicator labeled ind_7 in this scheme.

| Original DIGIWHIST scheme | This framework (7 indicators) |
|---|---|
| Indicator 1 — single bidder | ind_1 single bidder |
| Indicator 2 — short decision period | ind_2 short deadline |
| Indicator 3 — procedure type + Indicator 7 — no call for tenders | ind_3 procedure transparency (merged via max) |
| Indicator 4 — repeat winner | ind_4 repeat winner |
| Indicator 5 — price anomaly | ind_5 price anomaly |
| Indicator 6 — contract splitting | ind_6 contract splitting |
| Indicator 8 — contract amendments | ind_8 contract amendments (label retained) |

The seven indicators are:

1. **Single bidder** (ind_1): Whether only one bid was received—i.e., whether a contract attracted unusually few bids compared to similar contracts in the same sector and time period. Normalized as a Z-score within CPV group and half-year cohort. Requires NUMBER_OFFERS field.

2. **Short deadline** (ind_2): An unusually short *decision period*—operationalized as the number of days between the dispatch of the notice (DT_DISPATCH) and the contract award (DT_AWARD), Z-scored within CPV group × procedure type (× half-year cohort under temporal normalization), with a shorter-than-typical period yielding a higher score. This corresponds conceptually to the "decision period" process indicator in the DIGIWHIST CRI (Fazekas & Kocsis, 2020) and the duration-based red flags of Decarolis et al. (2020), rather than the submission-window-versus-legal-minimum construct: TED award notices reliably carry dispatch and award dates, whereas tender submission deadlines are inconsistently populated. The absolute difference is used because, for a non-trivial share of award notices, the recorded award date precedes the dispatch date (a known TED date-ordering inconsistency); the indicator therefore measures the magnitude of the dispatch-to-award interval rather than its sign. Requires DT_DISPATCH and DT_AWARD fields.

3. **Procedure transparency** (ind_3): Combined measure of procedure type restrictiveness and publication status, computed as max(procedure_type_score, no_publication_score). Open procedures score 0, restricted 0.3, negotiated 0.7, direct award 1.0. This indicator merges the original DIGIWHIST indicators for procedure type and missing call for tenders, which exhibited Pearson r = 0.84 in the present data—exceeding the conventional threshold of r > 0.80 for redundancy in composite indicators (Nardo et al., 2005). The merger avoids double-counting a single latent construct (procedure restrictiveness) while preserving the information from both original indicators via the max() aggregation.

4. **Repeat winner** (ind_4): Whether the same supplier repeatedly wins contracts from the same buyer—an indicator of potentially entrenched relationships. Normalized by CPV market concentration to account for sectors where few suppliers exist. Uses entity-resolved buyer and supplier names.

5. **Price anomaly** (ind_5): Z-score of log-transformed contract value within CPV group and half-year cohort. This is *not* a Benford's-Law test: Benford's Law examines the frequency distribution of leading digits across many values, whereas this indicator measures whether a *single* contract's value is an outlier relative to the distribution of comparable contracts—specifically, the standardized deviation of log(VALUE_EURO) from the mean of its CPV-group × half-year cohort, so that both unusually high and unusually low values (including near-zero placeholders) produce extreme scores. The contract value thus enters directly as the quantity being assessed, which is precisely why a fabricated placeholder value distorts this indicator (Section 4.5). In the initial specification (v1.0), all non-null VALUE_EURO values entered the computation. The placeholder filter (VALUE_EURO < 100 EUR → NaN) was introduced in scoring v1.2 as a direct consequence of the findings reported in Section 4; see Section 4.5 for the cascade analysis motivating this change.

6. **Contract splitting** (ind_6): Whether the same buyer awards multiple contracts in the same CPV group within a 60-day window, with the sum approaching the EU threshold. Uses entity-resolved buyer names. As with ind_5, the v1.2 filter (VALUE_EURO < 100 EUR → score 0) was introduced after discovering the placeholder problem.

7. **Contract amendments** — the seventh indicator, labeled ind_8 in the replication package (ID_TYPE = 6 modification rate per buyer), following Decarolis et al. (2020) and Open Contracting Partnership (2024). Uses entity-resolved buyer names. As noted in the mapping above, the identifier ind_8 (rather than ind_7) reflects the original DIGIWHIST index position and is retained for traceability to the code and data; the merger of original indicators 3 and 7 into procedure transparency is why the scheme has seven indicators while the highest identifier is ind_8.

Records where fewer than 50% of indicators are computable receive a coverage flag and are excluded from ranking-based analyses. The scoring configuration is externalized in `config/scoring_v1.2.yaml` (Git-versioned) and supports full reproducibility. Of the seven indicators, only two—price anomaly (ind_5) and contract splitting (ind_6)—use the contract value directly and are therefore the channels through which a placeholder value propagates; Figure 1 summarizes this cascade conceptually, and Section 4.5 quantifies it.

### 3.4 Version-Controlled Validation Gates

Before analyzing results, three validation gates with pass/fail criteria were defined and committed to version control (Git) prior to data contact. The term "version-controlled" is used rather than "pre-registered" because the gates were not deposited with an independent registry (e.g., OSF); instead, they are verifiable through the Git commit history of the project repository and the archived Zenodo deposit (DOI: 10.5281/zenodo.19071393).

**Gate G1 (Country comparison):** Compare placeholder prevalence across Germany and at least three comparator EU member states. Original design specified n = 50 per country via XML sampling; subsequently extended to population-level CSV analysis after recognizing that small-sample XML checks lacked statistical power to detect low placeholder rates in comparator countries. The population-level analysis validated this extension by revealing that comparator countries do contain placeholders at 0.9–6.5%—rates invisible at n = 50. Both the original XML results and the population analysis are reported (France N = 149,228; Italy N = 9,096; Spain N = 8,182). Pass criterion: statistically significant difference between Germany and comparator countries. At the original n = 50 per country, the minimal detectable effect (MDE) for a one-sided proportion test (α = 0.05, power = 0.80) is 3.2%—sufficient to detect the German rate of 13.8% but insufficient to detect the lower rates observed in France (2.2%) and Spain (1.6%). The population-level analysis resolves this limitation.

**Gate G2 (API sample):** Draw a stratified random sample of at least 20 German records with VALUE_EURO = 0.01 and verify the value against the original TED XML source. Pass criterion: classification of each record as input artifact (value present in original submission), export artifact (value corrupted during TED processing), or genuine.

**Gate G3 (Entity resolution precision):** Manually classify at least 100 merge pairs as true positive or false positive. Pass criterion: precision ≥ 85%.

All three gates were defined and committed to Git before data contact. Results are reported alongside the main findings in Section 4 and summarized in Appendix B.

---

## 4. Results

### 4.1 Placeholder Origin

Of 115,494 German CPV-45 contract award lot records, 15,983 (13.8% of all records; 16.5% of the 96,838 records with non-null VALUE_EURO) contain a VALUE_EURO below 100 EUR. The distribution of these values is bimodal: 99.4% are exactly 0.01 EUR or 1.00 EUR, with only 30 values between 2 and 100 EUR (0.19% of placeholders). This bimodal spike pattern is inconsistent with genuine contract values for construction works above the EU threshold (approximately 5.4 million EUR) and suggests systematic placeholder entry. The EU threshold varied by regulatory period: 5.548 million EUR in 2018–2019, 5.350 million in 2020–2021, and 5.382 million in 2022–2023.

To determine whether these values originate from national e-procurement systems (input artifact) or from TED's data processing pipeline (export artifact), a stratified random sample of 20 records was drawn with VALUE_EURO = 0.01, stratified by award year. For each record, the original TED XML notice was retrieved via the TED API and its `VAL_TOTAL` field was inspected. In all 20 cases, the XML source already contained the 0.01 value, confirming that for these records the value was present in the submitting national system rather than inserted by TED's export pipeline (Table 2). The exact 95% confidence interval (Clopper-Pearson, chosen for its conservative coverage at small n) for the input-artifact proportion is [83.2%, 100.0%]. A robustness check excluding the five records from a single dominant buyer (Stadt Leipzig) yielded identical results on the remaining 15 (15/15 input artifact, CI [77.3%, 100%]).

**Threshold sensitivity.** The detection procedure was diagnostic, not based on a predefined threshold: the placeholder spike was first identified from the histogram of VALUE_EURO (the bimodal concentration at 0.01 and 1.00 EUR), and the 100 EUR cutoff was then validated post hoc by the threshold-sensitivity analysis below rather than chosen in advance. To assess whether results depend on the 100 EUR cutoff, placeholder prevalence was computed at four thresholds (Table 3). At the strictest cutoff (< 1 EUR, capturing only sub-cent values), 11.1% of German records qualify as placeholders. At < 2 EUR (capturing the bimodal spike of 0.01 and 1.00 EUR), the rate rises to 13.8%. Between 2 EUR and 100 EUR, only 30 additional records are captured (0.03 percentage points), confirming the sharp bimodal distribution. At < 1,000 EUR, the rate increases by a further 0.04 percentage points (52 additional records). The stability across cutoffs confirms that the 100 EUR threshold is not arbitrary: virtually all affected records cluster at exactly 0.01 or 1.00 EUR (99.4% bimodality), and no genuine above-threshold construction contract value falls below 1,000 EUR given the EU threshold of approximately 5.4 million EUR.

### 4.2 Country Comparison

To test whether placeholder contamination is specific to Germany or a broader phenomenon, the complete TED CSV bulk data was analyzed for the three largest EU construction procurement markets after Germany: France (N = 149,228), Italy (N = 9,096), and Spain (N = 8,182)—covering the same CPV division 45, period 2018–2023.

All three comparator countries show placeholder contamination, but at substantially lower rates than Germany (Table 4, Figure 2). At the < 100 EUR threshold: France 2.3% (Wilson 95% CI [2.2%, 2.4%]), Spain 6.5% (CI [6.0%, 7.0%]), and Italy 0.9% (CI [0.8%, 1.2%]), compared to Germany's 13.8% (CI [13.6%, 14.0%]). At the < 100 EUR threshold, the German rate is 2× higher than Spain, 6× higher than France, and 15× higher than Italy. However, Spain's elevated rate at this threshold is driven by values between 2 and 100 EUR (predominantly 5.00, 6.00, and 7.00 EUR), which may reflect unit prices in framework contracts rather than systematic placeholders. At the strictest threshold (< 2 EUR, capturing only the bimodal 0.01/1.00 spike), the ranking shifts: Germany 13.8%, France 2.2%, Spain 1.6%, Italy 0.9%—making Germany's rate 6–15× higher than any comparator at this threshold.

The placeholder value distributions differ characteristically across countries. In Germany, the dominant placeholder is 0.01 EUR (accounting for 80% of German placeholders), whereas in France it is 1.00 EUR (92.7% of French placeholders). In Spain, the distribution is more dispersed, consistent with the framework-contract hypothesis noted above. Italy shows the cleanest data, with only 85 records below 100 EUR in 9,096 total.

These population-level results revise the initial XML-based finding of 0/150 placeholders in comparator countries. At the original sample size of n = 50 per country, the minimal detectable effect was 3.2%—sufficient to detect Germany's 13.8% rate but insufficient to detect France's 2.3% or Italy's 0.9%. The population analysis shows that placeholder contamination is present across all four of the largest EU construction markets, though concentrated in German data by a factor of 6–15× depending on the comparator. A Fisher exact test confirms that the German rate differs significantly from each comparator (all p < 0.001). The XML-level verification (Section 4.1) is retained as evidence of input-artifact origin, while the population-level analysis establishes the cross-country prevalence gradient (Table 4).

A methodological caveat applies to the cross-country comparison: the substantially different sample sizes (Germany N = 115,494; France N = 149,228; Italy N = 9,096; Spain N = 8,182) may partly reflect differences in reporting compliance rates. Countries with lower reporting volumes may disproportionately report high-value contracts where placeholder substitution is less likely—artificially depressing their placeholder rates. This concern applies primarily to Italy and Spain; France's sample is larger than Germany's, yet shows a placeholder rate of only 2.3%, effectively ruling out reporting selectivity as the sole explanation for the cross-country gradient.

### 4.3 Upstream Validation (DÖE)

The German national procurement platform "Datenservice Öffentlicher Einkauf" (DÖE) publishes procurement notices in the newer eForms-DE standard (European Commission, 2019), which was mandated from October 2023. All CPV-45 notices were retrieved from six monthly DÖE data exports sampled across a 14-month window (November 2023, January 2024, March 2024, June 2024, September 2024, December 2024), comprising 65,823 notices of all types, of which 18,624 are award-type records carrying a value or null (4,809 valued + 13,815 null; see Table 5). The six months were spaced at roughly two- to three-month intervals; they cover the full period for which DÖE exports were available and were not drawn at random. Because the platform only began publishing under the eForms-DE mandate in October 2023, this window is constrained by data availability, not chosen for representativeness. This sampling decision is revisited in the limitations (Section 5.5).

Among CAN-Standard notices with non-null contract values (n = 4,274), 447 (10.5%) contained placeholder values below 100 EUR (Wilson 95% CI [9.6%, 11.4%]). Placeholder-like values are thus also observed in the German eForms-era DÖE data, although this is a different schema, period, and population than the historical TED analysis and the two are not directly equivalent. Moreover, a new placeholder type was identified, absent from historical TED data: 0.00 EUR, which accounts for 40.7% of DÖE placeholder values (compared to 40.7% at 0.01 EUR and 16.9% at 1.00 EUR). The 0.00 EUR variant appears to be enabled by the eForms-DE schema, which accepts zero values where legacy TED forms did not.

The DÖE data also reveals a critical structural difference: 71.2% of CAN values are null (compared to 16.1% null in TED). German procurement law (Vergabeverordnung [Public Procurement Ordinance], §39 Abs. 6, hereafter §39(6) VgV) permits contracting authorities to withhold contract values when disclosure could harm legitimate commercial interests—providing a legal basis for null values but not for placeholder substitution. The distinction matters: a null value correctly signals missing data, while a placeholder value of 0.01 EUR mimics a genuine entry and contaminates value-dependent analyses (Table 5).

### 4.4 Sector Comparison

To assess whether placeholder contamination is specific to construction (CPV 45) or a cross-sector phenomenon, DÖE data was analyzed across all 42 CPV divisions. Construction ranks 38th of 42 divisions by placeholder rate (10.7% among records with non-null values; Bonferroni-adjusted 95% CI [9.4%, 12.3%]). The most affected sectors are education services (CPV 80, 87.2%), petroleum products (CPV 09, 51.8%), and transport services (CPV 60, 46.8%). Software packages (CPV 48) show a rate of 39.0%, and medical equipment (CPV 85) reaches 46.6%.

A chi-squared test across all 42 divisions yields χ² = 1,451.2 (df = 41, p < 10⁻²⁷⁷) with Cramér's V = 0.362, indicating a medium-strength association between sector and placeholder prevalence. A sensitivity check excluding the transitional month of November 2023 (when eForms was newly mandated) produces nearly identical results (Cramér's V = 0.357). Placeholder contamination is, on this evidence, a system-wide problem across German procurement sectors, with construction being comparatively less affected than many service sectors (Table 6, Figure 3).

The choice of CPV 45 (construction) as the primary analysis sector reflects both practical and methodological considerations. Construction is the largest EU public procurement market by volume and the sector on which existing integrity indicator frameworks—including the DIGIWHIST CRI—were primarily developed and validated (Fazekas & Kocsis, 2020). The finding that even the least affected major sector shows a 10.7% placeholder rate strengthens rather than weakens the argument: if construction data is contaminated despite being comparatively clean, sectors with 40–87% placeholder rates face substantially greater analytical risk.

### 4.5 Cascade Effect on Indicators

The cascade mechanism of placeholder contamination operates through two direct pathways, one coverage effect, and one indirect analytical pathway (Figure 1).

**Direct pathway 1 (indicator 5, price anomaly):** Records with VALUE_EURO < 100 EUR are excluded from Z-score computation and scored as NaN. This is the correct response—a placeholder value cannot be meaningfully compared to genuine contract values. However, it reduces indicator coverage for affected records, lowering the reliability of their composite scores.

**Direct pathway 2 (indicator 6, contract splitting):** The splitting algorithm searches for clusters of contracts from the same buyer that sum to near the EU threshold. Placeholder values of 0.01 EUR contribute negligibly to cluster sums, causing these records to score 0 regardless of whether genuine splitting occurred. This produces systematic false negatives for the 13.8% of all records affected (16.5% of records with non-null values).

**Coverage effect (composite score):** When indicator 5 returns NaN for placeholder records, the composite score is computed from fewer indicators—six instead of seven. This reduces the reliability of the composite score for 13.8% of all records without producing any visible error. The coverage effect is not a contamination of indicator values but a silent degradation of score quality that affects ranking-based analyses.

**Indirect pathway (confounder analysis):** This study tested whether joint bidding (bidding consortia) is associated with the number of bids received using coarsened exact matching (CEM). The naïve group difference is large (−1.94 bids for joint-bidding contracts). After CEM-matching on project characteristics, the average treatment effect (ATE) is −0.446. Excluding placeholder records (VALUE_EURO < 100 EUR) and re-matching shifts the CEM-ATE to −0.260—a 42% reduction relative to the placeholder-inclusive estimate. Contract value (log-transformed, in quartiles) is itself one of the matching covariates, and every placeholder record falls into the lowest value quartile, so the shift combines a composition effect (the removed records) with a re-stratification of that quartile; the two components are not separated here. Both matched estimates lead to the same qualitative conclusion (joint bidding is confounded by project complexity), but the effect magnitude differs substantially. This demonstrates that silent contamination affects not only indicator scores but also downstream causal analyses (Table 7).

To verify that the numeric placeholder *value* does not carry independent integrity information—which would make filtering informationally destructive—indicator distributions were compared between placeholder and non-placeholder records using Cohen's d (Table 8). Four of six computable indicators show negligible differences (|d| < 0.05): single bidder (d = -0.004), short deadline (d = -0.036), repeat winner (d = -0.025), and amendments (d = +0.044). Procedure transparency shows a small difference (d = +0.190), and contract splitting a medium difference (d = -0.430); the latter reflects the cascade artifact described above rather than a genuine integrity signal. This confirms that the fabricated numeric value is safe to discard for value-based indicators. It does not, however, imply that placeholder *status* is random: as Section 4.7 shows, whether a record carries a placeholder is itself associated with procedural context and is therefore worth retaining as a separate flag.

### 4.6 Impact on Downstream Analysis

The cumulative effect of placeholder contamination on downstream analysis is substantial. In the initial exploratory analysis—before implementing the value filter (scoring v1.1)—the 50 highest-scoring records by composite integrity score among open-procedure contracts were examined. Of these, 46 (92%) contained placeholder values (44 at 0.01 EUR, 1 at 0.10 EUR, 1 at 1.00 EUR). Open-procedure contracts were a natural diagnostic population because they constitute 90.6% of all records, and the top 50 are a tail an analyst would plausibly inspect first; this is therefore the population in which contamination, if present, would most directly mislead an analyst. This 92% figure reflects the specific diagnostic step that revealed the placeholder problem; it is not a general claim about all anomaly detection but demonstrates how silent contamination concentrates in the upper tail of score distributions.

A per-indicator decomposition of these 50 records identifies which indicators produce the inflated scores (Table 9). One reviewer correctly noted that three of the indicators—single bidder, short deadline, and procedure transparency—do not use contract value and therefore cannot be mechanically distorted by a placeholder. A related point is conceded at the outset: that a fabricated nominal value yields an extreme price-anomaly score is not an empirical discovery but an analytic consequence of the indicator's definition, since ind_5 is the standardized log contract value and 0.01 EUR in a cohort of above-threshold contracts in the millions—TED publishes only above the EU threshold, which narrows the cohort further—must lie in the tail (§3.3). What this section documents is the *reach* of that guaranteed effect: how many records it moves, how far, and that no filter caught it. Price anomaly has the highest mean in the top 50 (0.959). Recomputing the open-procedure ranking on a value-free composite—the mean of the five process indicators (single bidder, short deadline, procedure transparency, repeat winner, contract amendments), hereafter the value-free composite—leaves 5 of the 46 placeholder records in the top 50 and 14 in the top 100, while 38 remain within the top 500 and hence within the top 1% (rank ≤ 936 of 93,619); their median rank percentile is 99.84. The previous version of this manuscript reported that only 1 of the 46 remains when ind_5 alone is removed; that six-indicator composite is not value-free, because in scoring v1.1 contract splitting (ind_6) still uses the placeholder value and lies below the record's own process mean for 41 of the 46 records, carrying the placeholder effect forward. The five-indicator figure replaces it. The process indicators carry these records into the upper percentile of the diagnostic population; the placeholder value carries them from there into the top 50—a shift within a priority list, not the creation of process anomalies.

The value-independent indicators are nonetheless also high within this top-50 selection (single bidder mean 0.920, repeat winner 0.929), which might appear to contradict Table 8, where placeholder and non-placeholder records show no global difference on these indicators (Cohen's d = −0.004 and −0.025). The resolution is conditioning on the upper tail, not a contradiction: among all open-procedure records, placeholder and non-placeholder records are nearly indistinguishable on single bidder (0.466 vs. 0.483) and repeat winner (0.466 vs. 0.472); the elevated values appear only in the top-50 subset (Table 9, conditioning panel). A reviewer offered the alternative reading that these records merited attention on process grounds alone and that ind_5 added noise rather than signal. A stratified permutation test asks what process profile the composite would select if the value channel carried no information about it: within strata of CPV group × half-year cohort × missingness pattern, the two value-dependent indicators and the placeholder flag were permuted jointly across records (1,000 draws, seed 20260909, process indicators fixed; 313 single-record strata, holding 9 of the 46 placeholder records, could not be permuted and stay anchored to their observed values, which makes the null resemble the observed configuration slightly more and thus works against rejecting it), the composite top 50 was reselected in each draw, and the value-free retention of the selected placeholder records was recorded (a selection null). Every observed retention statistic lies inside the 2.5–97.5% interval of that null: 5 in the value-free top 50 against a null mean of 5.6 [2, 10], p = 0.97; 38 in the top 1% against 39.9 [35, 44], p = 0.56; median percentile 99.84 against 99.80 [99.73, 99.87], p = 0.37. The process profile of the 46 records is thus consistent with what a composite containing the process indicators selects under the null, whether or not the placeholder value carries information; the reviewer's reading can be neither confirmed nor refuted from the top-50 selection, and whether ind_5 adds valid signal outside the placeholder records is addressed in Section 4.9. What the selection does establish is narrower: without the value channel, 5 rather than 46 of these records are in the top 50, and because the composite weights all available indicators equally (§3.3), one inflated value-dependent indicator suffices for that shift. Whether ind_5 belongs in the composite, and at what weight, is the specification question of Section 4.9.

To further assess the practical consequences, a systematic hypothesis sweep was conducted testing nine structural and contextual factors against integrity scores, and examined six investigative leads generated through exploratory analysis. Three of six leads fell entirely after statistical hardening—each traceable to placeholder contamination or base-rate artifacts rather than genuine procurement irregularities (details in Appendix C). These false leads illustrate a practical consequence of silent contamination: it generates plausible-looking analytical leads that consume research resources and risk misleading policy conclusions. The full hypothesis sweep results (Table 10) and lead investigation details are reported in Appendix C.

### 4.7 Rank Robustness and Indicator Sensitivity

The 92% finding (Section 4.6) shows that placeholder records concentrate in the upper tail of the score distribution, but it does not establish how much the *overall* ranking changes when value-unusable records are removed. To quantify this, the analysis recomputed the full scoring pipeline—aggregation, entity resolution, all indicators, and the composite index—on the dataset with all value-unusable records removed (placeholders *and* genuine nulls: VALUE_EURO < 100 EUR or null; 34,639 of 115,494 lot-level records), then compared the resulting notice-level ranking against the original using Spearman rank correlation. Removal operates at the lot level (34,639 of 115,494 lots), after which the surviving lots are aggregated to notice level; the comparison is run on the 73,651 notices that remain rankable in both the original and the reduced pipeline (notices drop out when all their lots are removed or when coverage falls below the ranking threshold). This removal set is broader than placeholders alone; the random and matched controls below remove the same 34,639 records, so the comparison isolates the effect of deleting this volume of records rather than attributing it to placeholders specifically.

The composite ranking shows moderate instability (ρ = 0.736). Decomposing this by indicator reveals that the instability is driven materially by a single indicator. Five of the seven indicators are near-perfectly stable under placeholder removal (Table 11): procedure transparency (ρ = 1.000), price anomaly (ρ = 1.000), single bidder (ρ = 0.997), contract splitting (ρ = 0.988), and short deadline (ρ = 0.987). Contract amendments is substantially but less perfectly stable (ρ = 0.827). The repeat-winner indicator (ind_4), by contrast, collapses entirely (ρ = 0.0003). When the composite is recomputed excluding ind_4 (six indicators, still including the value-dependent ind_5 and ind_6), the ranking is almost perfectly stable (ρ = 0.995); the four value-free indicators alone give ρ = 0.995 as well (Table 11), establishing that the frequency-based repeat-winner indicator is the dominant source of the composite instability. (Per-indicator ρ here measures rank stability among the records common to both rankings; it does not quantify the value distortion among the removed placeholder records, which is the subject of Sections 4.5–4.6. This is why price anomaly shows ρ = 1.000 despite being directly compromised: its distortion is concentrated in the removed records, not the survivors.)

This raises the question of whether the ind_4 collapse is specific to placeholder removal—which would constitute a placeholder-specific finding—or a generic sensitivity of frequency-based indicators to record deletion of this magnitude. The study tested this with two controls, each removing the same number of records (34,639) and recomputing the full pipeline. Random removal (100 iterations) collapsed ind_4 to the same degree (mean ρ = 0.012, SD 0.006); matched/fallback non-placeholder removal (15 iterations) likewise collapsed it (mean ρ = 0.003, SD 0.005). For the matched control, each removed record was matched to a placeholder record on buyer, year, CPV division, and procedure type, with progressive key relaxation where an exact cell was exhausted; exact matches accounted for 6,167 of 34,639 removed records and relaxed-key fallbacks for the remainder, so the control approximates rather than exactly reproduces the placeholder records' joint structure. The composite ranking under both controls was comparable to placeholder removal (random ρ = 0.773; matched ρ = 0.770; placeholder ρ = 0.736).

The interpretation is therefore deliberately narrow. The repeat-winner indicator—a frequency-based count of buyer–supplier co-occurrences, and an *extension* this framework adds beyond the core DIGIWHIST CRI indicators—is not robust to record deletion of this magnitude. Placeholder removal exposes this fragility but does not by itself prove placeholder-specific causation: equal-size random and (approximately) matched removals collapse the indicator similarly. The core indicator set—three process indicators (single bidder, decision period, and the merged procedure-transparency indicator, which covers the CRI components procedure type and no call for tenders) plus contract modification—remains near-perfectly stable (ρ = 0.995 for these four value-free indicators, and 0.995 for all six indicators excluding ind_4; controls not recomputed for these diagnostic subsets). The small residual difference between placeholder and random removal in the composite (0.037) is confounded by the structural clustering of placeholder records and is reported here only as a non-causal observation. This robustness profile is itself a finding: practitioners building screening tools on frequency-based co-occurrence indicators should expect them to be sensitive to data cleaning and missing-data handling, whereas process-based indicators are comparatively resilient.

A separate specification check addresses whether the framework's own design choice—merging indicator 3 (procedure type) and indicator 7 (no publication) into a single procedure-transparency indicator via the maximum, to avoid double-counting their documented redundancy (r = 0.840)—materially affects the ranking. Reconstructing the alternative eight-indicator specification, in which procedure type and no publication enter as two separate equally weighted indicators, and comparing its composite ranking against the published seven-indicator ranking yields near-identical orderings (Spearman ρ = 0.998, Kendall τ = 0.976, top-50 overlap 88%, n = 98,563). The merge is therefore a redundancy reduction with no material ranking consequence, not a result-determining modeling decision.

Two complementary checks address whether placeholders carry integrity information. First, as reported in Section 4.5, the numeric placeholder value does not shift four of six indicator distributions (|d| < 0.05), confirming that the fabricated value is safe to discard for value-based indicators. Second, and distinctly, an exploratory check beyond the three pre-committed gates indicates that placeholder *status* is not random. This check is reported as a hypothesis for future confirmatory testing, not as a validated risk predictor, and no policy conclusion is drawn from it. With that framing: a within-buyer comparison of a documented CRI proxy (four core process indicators following Fazekas & Kocsis, 2020) shows that, *within the same contracting authority*, placeholder records carry higher procedural-risk scores than non-placeholder records (mean within-buyer difference = 0.119, paired t = 20.6, p < 0.001, Cohen's d = 0.937, n = 485 buyers with sufficient records of both types). Because this CRI proxy does not use contract value at all, the difference cannot be a value-mechanic artifact: placeholder entry co-occurs with procedurally riskier awards. The two results are complementary rather than contradictory: discarding the fabricated *value* is informationally safe for value-based indicators, while the placeholder *flag* itself is, on this exploratory evidence, a within-buyer correlate of procedural-risk context worth retaining as a separate data-quality covariate for future study.

### 4.8 Relation to Established Composite Indicators

A reviewer asked how the seven-indicator framework relates to established composite risk indicators—principally the DIGIWHIST Corruption Risk Index (CRI) and its public deployment in the OpenTender.eu portal (Fazekas & Kocsis, 2020)—and, crucially, whether placeholder records are included in or excluded from such systems and what effect that has. Two questions must be separated: (i) conceptual alignment of the indicators, and (ii) the empirical sensitivity of an established-style index to placeholder contamination.

On alignment (Table 12), three core process indicators of this framework map onto four established CRI components: single bidder and decision period map one-to-one, and the merged procedure-transparency indicator covers the CRI components procedure type and no call for tenders; contract amendments correspond to the contract-modification indicator of the OpenTender deployment. The framework therefore shares three core process indicators plus contract modification with the established system. The framework diverges in two respects: it merges procedure type and no-call into a single procedure-transparency indicator via the maximum (to avoid the documented r = 0.840 redundancy, §4.7), and it adds two extensions beyond the core CRI—a frequency-based repeat-winner indicator and a contract-splitting indicator. The decisive column for the present paper is value dependence: only price anomaly and contract splitting use contract value, and only these are mechanically exposed to placeholder contamination. The CRI-core components are value-independent and therefore structurally insensitive to placeholder values.

This structural prediction is confirmed empirically. Computing a documented CRI proxy—the four core CRI components following Fazekas and Kocsis (2020), kept separate as in the original and corresponding to the framework's three core process indicators, using no contract value—on the German data, and then removing only the placeholder records (retaining null records), shifts the mean CRI proxy negligibly, from 0.2312 to 0.2257 (−0.0055), with coverage essentially unchanged (92.5% to 91.5%). This is consistent with the value-independent rank-stability results of §4.7, where the core process indicators (excluding the frequency-based repeat-winner extension) are near-perfectly stable under placeholder removal (composite of the four value-free indicators, ρ = 0.995, Table 11). The implication for established systems is direct: a value-independent process CRI of the OpenTender type is barely affected by placeholder contamination at the index level, whereas value-dependent indicators (price anomaly, splitting) are the locus of the damage—precisely the cascade this paper documents. The proxy is a methodologically faithful approximation on the present data, not a replication of OpenTender's production index; the published OpenTender indicators themselves are compared with the framework below.

Three caveats bound the cross-country reading of Table 13. First, the cross-country *levels* are exploratory only: the single-bidder component is normalized within each country, so `cri_mean` is a country-internal relative quantity and a cross-country level ranking is not a confirmatory finding; the defensible comparison is Germany versus Germany-without-placeholders, which shares an identical normalization basis. No claim is made that Germany lies in a "normal range," as no statistical test of such bounds was conducted. Second, the proxy keeps procedure type and no-call as two separate components (faithful to Fazekas and Kocsis, 2020), rather than merging them as the framework's own v1.2 model does; this deliberate deviation slightly raises composite scores for the ~2% of negotiated-with-publication awards but is constant across countries and does not affect the Germany-versus-Germany-without-placeholders contrast. Third, the country samples are TED-observed populations, not harmonized national procurement universes: Italy (n = 9,096) and Spain (n = 8,182) are far smaller than France (n = 149,228) because EU/TED inclusion thresholds and national publication practices differ, and national sub-threshold reporting for CPV 45 varies; the EU construction threshold is common, but the below-threshold publication regimes are not. The cross-country counts therefore reflect differing reporting regimes rather than a sampling bias introduced by this study. For small CPV groups the single-bidder component falls back to a binary score (Italy 0.6%, Spain 0.4% of records affected—negligible).

A reviewer further asked what the indicators beyond the shared core add and whether, without convergent or discriminant validity evidence against an external benchmark, the framework improves upon, replicates, or degrades the measurement quality of the CRI. Two analyses address this. The first is internal: a four-component CRI proxy (single bidder, procedure type, no call for tenders, decision period; Fazekas & Kocsis, 2020, without half-year cohorts) correlates with the framework's three-indicator core at Spearman ρ = 0.967 on 97,406 reliable notices, with the five-indicator process composite at 0.789, and with the published seven-indicator composite at 0.748. This convergence is by construction—the core re-implements CRI components—and is not validity evidence; its use is diagnostic. The gap between core and full composite (Δρ = −0.219) arises from the four indicators beyond that three-indicator process core (contract amendments, repeat winner, contract splitting, price anomaly), and a Shapley attribution—the average change in ρ when each indicator is added, taken over all 24 orderings in which the four can enter—identifies repeat winner (ind_4) as the largest driver (−0.167) and price anomaly (ind_5) as the second-largest (−0.059); contract splitting (−0.002) and contract amendments (+0.009) are negligible in rank correlation, though ind_6 does reduce top-5% overlap (−0.070), so its effect shows in the tail rather than in the overall rank order. These values are signed contributions to Δρ under an attribution convention—they sum to the total but are not intrinsic shares. The ordering of ind_4 before ind_5 does not depend on the sequence in which indicators enter, whereas the top-5% overlap contributions do (that of ind_5 ranges from −0.206 to +0.030); the pattern is unchanged on non-placeholder notices.

The second analysis is external. The German bulk export of OpenTender.eu (DIGIWHIST / Government Transparency Institute; CC BY-NC-SA 4.0, used for validation only) publishes tender-level integrity indicators on a 0–100 scale on which 100 denotes no risk (a direction verified empirically on four criteria); of its six indicator types, multiple valid bids is never calculated in the German export (status INSUFFICIENT_DATA or absent). Matching on the Official Journal Supplement (OJS) notice reference links 96,814 of the 98,563 framework notices (98.2%; 90.3% in 2018 to 99.9% in 2022–2023; the unmatched remainder is discussed in §5.5). Table 14 reports the agreement, which is convergent validity against the published system computed on the same TED source, not ground truth. The answer to the reviewer's question is component-wise: the framework closely matches OpenTender's binary single-bidder (Cohen's kappa, κ = 0.909) and procedure-type (κ = 0.933) classifications—strong, not exact, agreement; the graded single-bidder scores correlate less closely (ρ = 0.50, Table 14)—only partly matches its call-for-tender flag (κ = 0.440; OpenTender flags 3,395 notices the framework does not), and does not replicate its decision-period indicator (ρ = −0.036), which takes a single middle value for 72% of calculated records and whose date basis is not exposed in the export. Neither of the two components that disagree consumes the contract value, so neither disagreement bears on the placeholder findings, which enter through ind_5, ind_6, composite coverage, and the value-matched confounder analysis (§4.5). At index level the two composites correlate only weakly (ρ = 0.25–0.34; top-5% overlap 0.42–0.52), as expected when each contains components the other lacks and one shared component does not agree; whether the framework improves or degrades measurement quality cannot be settled by this benchmark and remains open (§5.5).

The benchmark also tests an assumption the previous version of this manuscript stated without evidence: that an established system ingests the placeholder values as amounts. In the published export it does not. For the 14,276 matched placeholder notices, OpenTender's final price is empty in 97.8% of cases, never equals the TED value, and is never below 100 EUR; among notices with a calculated TRANSPARENCY_VALUE_MISSING status (13,862 placeholder / 68,382 regular), the value-missing flag is set for 96.5% of placeholder notices against 1.4% of regular ones, whose final price equals the TED value in 89.8% of cases (Table 14, panel C). Which processing step removes the value is not visible from the export. What the export shows is that the placeholder surfaces there as missingness—consistent with the missing-value characterisation in prior TED data-quality work (§2)—and that its only trace is a transparency flag, which reads as a data-quality signal rather than an integrity signal.

**Where the added value lies.** The framework is not offered as an improvement on the CRI; it is the vehicle for the audit, and the audit—identification, prevalence, origin, and downstream reach of fixed nominal placeholders in a field that every value-dependent indicator consumes—is the contribution. The extensions beyond the CRI core are exactly where the framework diverges from the established measure, and the two drivers of that divergence—repeat winner, which depends on name quality and is fragile to record deletion (§4.7), and price anomaly, which depends on the quality of the value field (§4.6, §4.9)—are data-quality findings, not construct-validity findings; contract splitting adds the cascade artifact of Table 8. A user who extends a process-based CRI with value-dependent flags inherits the exposure this paper documents (§4.9); the audit makes that exposure visible.

### 4.9 Composite Specification and the Value Channel

The reviewer's second question follows: if one indicator is mechanically linked to a raw input field while the others capture procedural signals, does it belong in the composite, and is equal weighting appropriate? Four specifications were compared on scoring v1.2 (Table 15): (a) the published seven-indicator equal-weight mean; (b) six indicators without ind_5; (c) five value-free indicators without ind_5 and ind_6; (d) a two-tier composite averaging the process dimension (five indicators) and the value dimension (two) separately, combined 50:50. Because the composite is the mean of the computable indicators (§3.3) and v1.2 sets ind_5 to NaN and ind_6 to 0 for all 14,379 placeholder notices, effective weights vary by record; the primary comparison therefore uses the complete-case population with all seven indicators computable (63,268 notices, 64.2%), which contains no placeholder notices by construction and also excludes the 10,533 notices with null contract value; the results therefore describe the more completely reported segment of the data. On this population, removing ind_5 changes the ranking appreciably (ρ = 0.901; top-1% overlap 63%), the value-free composite more so (ρ = 0.883; 57%), and the two-tier variant differs most in the extreme tail (top-50 overlap 0.34) despite the highest overall correlation (ρ = 0.922). Within these clean records ind_5 is not redundant with the process indicators—its rank correlation with the value-free process composite is low (ρ = 0.028)—and it is the strictly highest single indicator for 6.5% of top-1% records (5.4% in the population). On the full reliable population under the published rule of averaging only the computable indicators (§3.3), the correlations lie in the same range (ρ = 0.938, 0.924, 0.896, with the two-tier variant lowest rather than highest), but weighting and missingness change together there (Table 15), so that comparison is reported for completeness only.

Two conclusions follow. First, ind_5 is not redundant with the process indicators and materially reshapes the ranking when included; whether that shift carries valid price-anomaly information or uncorrelated noise cannot be established from rank correlation alone, and a genuine value in the field is in any case a necessary (not a sufficient) condition for validity: on genuine values ind_5 is a price-outlier measure, on a placeholder a deterministic artifact. Second, the variants show how much the ranking depends on the specification, not which specification is right; no external criterion validates any weighting here (§5.5). The position taken is accordingly restricted. Retaining ind_5 reproduces the audited specification; it does not endorse its inclusion or equal weighting in operational risk screening. For screening use, value-dependent indicators should be reported as a separate dimension alongside a process composite, so that a field-quality failure cannot silently re-rank a process-based list; the weighting question is left explicitly open. The value channel is nonetheless part of practitioner guidance: among the integrity indicators calculated in the German OpenTender export, none uses the contract value as an input (it enters only the transparency indicator TRANSPARENCY_VALUE_MISSING, a presence check), whereas practitioner guidance lists value-based flags such as tender value above/below category average, unreasonably low or high line items, and award-versus-final-amount differences (Open Contracting Partnership, 2024, R016/R017/R031/R059) alongside process-based flags. The audit shows what that channel costs when the field is contaminated.

---

## 5. Discussion

### 5.1 A Taxonomy of Data Quality Failures

This study reveals a data quality taxonomy that standard completeness metrics miss. German procurement law (Vergabeverordnung, §39 Abs. 6 — hereafter §39(6) VgV) permits withholding contract values when disclosure could harm commercial interests, producing legitimate null entries. The DÖE platform shows 71.2% null values compared to TED's 16.1%, yet the DÖE data is paradoxically *more honest*: a null correctly signals absence, while TED's 0.01 EUR entries mimic presence. Standard data quality metrics—field completeness rates, non-null counts—would rate the placeholder-contaminated TED data as *higher quality* than the honestly sparse DÖE data. This inversion suggests that data quality assessments in government IT systems (Janssen et al., 2020) should distinguish between completeness (non-null rate) and integrity (non-null values that are genuine). Researchers are encouraged to report both metrics.

**Silent contamination extends beyond VALUE_EURO.** The three-stage audit method (spike detection, cross-country benchmarking, upstream triangulation) is not specific to the contract value field. To illustrate transferability, the distributional spike check was applied to a second field: AWARD_EST_VALUE_EURO (estimated contract value, 14% coverage). The result confirms the pattern: 8.0% of non-null records contain values below 100 EUR, with 97.9% of these clustering at exactly 0.01 or 1.00 EUR—the same bimodal spike observed in VALUE_EURO. Given that AWARD_EST_VALUE_EURO already has only 14% coverage, the additional placeholder contamination renders this field practically unusable for analytical purposes. Any TED field where national e-procurement systems substitute placeholder values instead of submitting null could exhibit similar contamination. A cross-country comparison of AWARD_EST_VALUE_EURO placeholders is beyond the present scope but would further validate the method's transferability. Other researchers are encouraged to apply the distributional spike check described in this paper to fields they rely on, and to report the results.

### 5.2 Mechanisms: Software Landscape and Federalism

**The German e-procurement software landscape explains the mechanism.** German public procurement operates through a fragmented ecosystem of regional and commercial e-procurement platforms—including DTVP (Deutsches Vergabeportal), Vergabe24 (Staatsanzeiger network covering 9 federal states), subreport (ELViS platform), and various Cosinex-based state solutions, among others. These platforms submit notices to TED through the DÖE/BKMS (Bekanntmachungsservice) intermediary hub. This paper hypothesizes that mandatory value fields in one or more of these platforms—without a structured "value withheld" option—force procurement officers to enter nominal placeholder values when the true contract value is legally withheld under §39(6) VgV. This hypothesis is consistent with the finding that French, Italian, and Spanish platforms, which show dramatically lower placeholder rates, likely implement explicit "value not disclosed" mechanisms. Identifying which specific German platforms generate the majority of placeholders would require matching notice identifiers to submission platforms—a valuable extension beyond the present scope.

**Germany's federal structure may amplify the problem.** Germany's decentralized procurement governance—with procurement authority distributed across 16 federal states, over 11,000 municipalities, and numerous federal agencies—creates a fragmented software ecosystem where input validation standards vary by platform and jurisdiction. There is no federal mandate for a single central procurement-data platform; notices are submitted through a patchwork of regional and commercial systems before reaching the DÖE/BKMS hub. By contrast, France and Italy operate more centralized e-procurement systems (BOAMP/PLACE in France, ANAC/Simog in Italy). The structural picture is more consolidated still in some non-EU systems: the United Kingdom channels notices through centralized national transparency portals (Contracts Finder and the Find a Tender Service) and the United States routes federal procurement through a single repository (the Federal Procurement Data System), each in principle offering a single point at which input validation could be enforced uniformly. The mechanism this would suggest is that where data entry is consolidated in one mandated system, a single validation rule could in principle prevent placeholder entry system-wide, whereas a landscape fragmented across many platforms offers no equivalent chokepoint. Whether these more centralized systems in fact exhibit lower placeholder rates has not been tested here; this structural account is consistent with the observed cross-country gradient among the four EU markets studied but remains a hypothesis to be tested directly.

**The eForms-DE data still shows placeholder-like values and a new variant.** In the observed DÖE sample, the eForms-DE standard (mandated from October 2023) has not eliminated placeholder-like values and shows a new variant, 0.00 EUR, which accounts for 40.7% of DÖE placeholder values. The eForms schema technically provides a structured mechanism for marking values as withheld (fields BT-195 through BT-198, with structured reasons), but in this sample the mechanism does not appear to be consistently used. The regulatory framework for handling withheld values exists; the gap is in implementation, at least within the months observed. This is consistent with broader critiques of the EU's e-procurement digitalization, which Telles (2025) characterizes as a "lost decade" of electronic public procurement still in need of correction; the uneven uptake of the eForms withheld-value mechanism observed here is one concrete instance.

**The TED time series is consistent with a worsening problem.** The time series analysis (Figure 4) shows an increase in the German placeholder rate from approximately 11% in 2018 to 18.5% in 2021–2023 within the TED CPV-45 data. The rate does not decline during the 2022–2023 normalization period following the COVID-19 pandemic, which is more consistent with a secular trend in e-procurement software practices than with a temporary crisis effect. This trend rests on the six-year TED series; the DÖE upstream data cannot corroborate it, because the apparent rise within the DÖE window (1.7% to 14.4%) is a ramp-up artifact of staggered eForms-DE adoption rather than a genuine increase (Section 4.3), and six exports over 14 months are too few to establish a trend independently. The persistence of placeholder contamination in eForms-era data (10.5% in DÖE) shows the problem has not been resolved by the standard change, but does not by itself establish a direction of change.

### 5.3 Methodological Implications

**Effect sizes matter more than p-values at scale.** With N > 90,000 records, virtually any structural difference becomes statistically significant. In the hypothesis sweep (Appendix C), three of six hypotheses reached Bonferroni-corrected significance but showed negligible practical effect sizes (Cohen's d < 0.02). Effect sizes therefore deserve to be reported alongside significance tests in large-sample procurement research—a practice not yet standard in the field.

**Adversarial review should be methodological standard.** This study employed systematic adversarial self-review after each analytical step, identifying five potential lines of criticism and resolving each before finalizing results. This process prevented three false findings from reaching publication (Appendix A; the three retracted leads are detailed in Appendix C, Leads 1, 2, and 4). Procurement transparency studies should adopt adversarial review protocols, analogous to pre-registration in experimental research.

**Value-dependent indicators are a distinct measurement class.** An indicator that is a transformation of a raw field—price anomaly is the standardized contract value—can be no more valid than that field: on genuine values it measures an outlier, on a placeholder it returns a deterministic extreme. Process indicators derived from coded fields (procedure type, bid counts, dates) are independent of the contract value and therefore untouched by this particular failure, although each has input fields of its own. Reporting the two classes separately rather than averaging them keeps a field-quality failure from silently re-ranking a process-based list (§4.9).

**Standard quality checks operate at the wrong level.** The reason placeholder values survive into downstream analyses is that the validation TED and eForms effectively perform—as evidenced by the survival of placeholders into published notices—is structural, not semantic. The TED publication schema and the eForms standard (Commission Implementing Regulation (EU) 2019/1780) validate that a notice is well-formed—that mandatory elements are present, that data types match (a monetary field contains a number), and that coded fields draw on permitted code lists. A contract value of 0.01 EUR satisfies every one of these constraints: it is present, it is numeric, and it falls within the permitted numeric range. The schema has no plausibility constraint linking the stated value to the contract type or the relevant EU threshold, and the downstream completeness checks used in large-scale procurement analytics test only for non-null status. A placeholder therefore passes both the upstream schema validation and the downstream analytical gate. Closing this gap would require plausibility validation at the point of entry—for above-threshold construction notices, rejecting nominal values orders of magnitude below the applicable threshold—rather than relying on either the publication schema or post-hoc completeness checks alone to catch placeholder values.

### 5.4 Recommendations

Based on these findings, five concrete recommendations are proposed, addressed to different stakeholders:

1. **Structured "value withheld" option and input validation in e-procurement software** (for software vendors and contracting authorities). Germany's placeholder rate of 13.8% is fifteen times higher than Italy's 0.9%, consistent with the feasibility of much lower placeholder rates within the same TED framework. A plausible contributing cause is that German e-procurement platforms—which include DTVP, Vergabe24, subreport, and Cosinex-based solutions among others—require a numeric value entry without offering a structured "value withheld" option; the input interfaces of these platforms were not, however, tested directly. The prerequisite for any input validation is therefore implementing the eForms BT-195 unpublished mechanism, which allows procurement officers to formally mark values as withheld under §39(6) VgV. Only once this option is available should platforms add minimum value validation (e.g., rejecting values below 1,000 EUR for above-threshold construction contracts) as an additional safeguard—otherwise, stricter validation would force non-compliance with reporting obligations when values are legitimately withheld.

2. **Mandatory use of eForms unpublished mechanism** (for EU regulators). The eForms standard provides fields BT-195 through BT-198 for formally marking values as withheld, with structured reasons. This mechanism should be mandated when contract values are not disclosed, replacing the current practice of entering placeholder values. The DÖE analysis shows that this mechanism exists but is not yet consistently used.

3. **Systematic monitoring of placeholder rates** (for TED and DÖE operators). The present data show that the placeholder problem also appears in the newer eForms standard (10.5% in DÖE, a different schema and period) and that eForms has introduced a new variant (0.00 EUR). Regular automated monitoring of value distributions by member state and sector would enable early detection and targeted intervention.

4. **Organization identifiers instead of free-text names** (for EU regulators). The eForms standard's BT-501 field introduces mandatory organization identifiers, which will eventually make fuzzy name matching unnecessary. Until legacy data is retrospectively enriched, entity resolution remains a significant source of measurement error (14% false positive rate in the validation).

5. **Placeholder screening before value-dependent analysis** (for data users—researchers, auditors, and journalists). Until the contamination is addressed at source, anyone deriving value-dependent indicators from TED should treat the contract value field as suspect and screen for placeholders before analysis. Three practical steps follow from this study. First, *tender screening:* inspect the value distribution for fixed nominal spikes (most commonly 0.01, 1.00, and—in eForms data—0.00 EUR) rather than relying on non-null completeness checks, which placeholders pass. Second, *risk-model hygiene:* recompute any composite risk score with placeholder records filtered, and report results both with and without the filter, because, as the cascade analysis shows, a single contaminated field can shift effect sizes by 42% and re-order the top of an anomaly ranking. Third, *cross-country caution:* avoid treating value-based country rankings as comparable across member states, since placeholder rates vary by a factor of 6–15× between otherwise similar markets and can invert a ranking. These steps require no new infrastructure—only the diagnostic awareness that the present audit method provides.

### 5.5 Limitations

Several limitations qualify these findings.

**Sectoral scope.** The primary analysis covers only CPV division 45 (construction). While the sector comparison (Section 4.4) demonstrates that placeholder contamination is a cross-sector phenomenon—and that construction is comparatively less affected—the cascade dynamics may differ in sectors with different indicator distributions.

**Country comparison coverage.** The population-level cross-country analysis covers the four largest EU construction procurement markets (Germany, France, Italy, Spain), representing an estimated 60% of EU construction procurement volume. These four markets were checked comprehensively; a full 27-member-state audit is beyond scope but warranted, particularly for smaller member states with less mature e-procurement infrastructure that may exhibit different placeholder patterns.

**Entity resolution precision.** Manual validation yields 86% precision (CI [77.9%, 91.5%]). While the point estimate exceeds the 85% gate threshold, the lower 95% confidence bound (77.9%) falls 7 percentage points below it. This means true precision may be substantially below the target. False positive merges systematically inflate concentration-based indicators (repeat winner, contract splitting, amendments) by treating distinct organizations as identical—an upward bias in anomaly scores. Applying the 14% false-positive rate to the number of merge operations performed (8,046 → 4,902 buyer names = 3,144 merges; 38,541 → 23,198 supplier names = 15,343 merges) yields an estimated 440 buyer and 2,150 supplier merges that may be erroneous. The bias direction inflates rather than deflates scores, which is problematic because it generates false anomaly signals rather than suppressing real ones.

**Above-threshold data only.** TED captures procurement above EU thresholds (approximately 5.4 million EUR for construction; see Section 4.1 for period-specific values). This structural limitation means that (a) genuine contract splitting that successfully reduces values below threshold is unobservable, and (b) the placeholder problem may differ in characteristics for below-threshold procurement, which cannot be assessed here. This research identified no nationwide historical source for German sub-threshold procurement data covering the 2018–2023 period; systematic sub-threshold data collection would enable both splitting detection and a more complete placeholder prevalence assessment.

**No direct test against existing scoring systems.** The previous version of this manuscript argued that existing systems such as the DIGIWHIST CRI, OpenTender.eu, and the Single Market Scoreboard are exposed to placeholder contamination wherever they ingest the affected TED value fields. For OpenTender.eu this is now tested and does not hold in its published export: placeholder values appear there not as amounts but as missing values (§4.8, Table 14). The exposure documented here applies to analyses that compute value-dependent measures directly from the TED CSV value fields—this study's own framework and any analysis that treats VALUE_EURO as genuine. OpenTender's production index was not recomputed with and without a placeholder filter; the component-level agreement in Table 14 is convergent validity against the published system computed on the same TED source, not ground truth; on the OpenTender side, 2,917 award references in its 2023 export use an identifier format outside the OJS pattern and cannot be keyed to the TED CSV (a count of OpenTender records, separate from the 98.2% match of framework notices reported in §4.8). The documented CRI *proxy* (four core process indicators, no contract value) remains an approximation; its process-based core ranking is highly stable under value-unusable-record removal (ρ = 0.995 for the four value-free indicators, §4.7), and the instability in this study's own composite is confined to the frequency-based repeat-winner extension that the core CRI does not include.

**Composite weighting.** The equal weighting of the seven indicators follows the CRI convention and has no external validation. The specification variants of §4.9 show how far the ranking moves when the value-dependent indicators are removed or separated; they establish rank sensitivity, not which specification is correct, and no criterion independent of the data was available to adjudicate. The same caveat bounds the benchmark: whether the framework improves upon, replicates, or degrades the established measure is answered component-wise in §4.8 and remains open at index level, and no discriminant-validity evidence is offered, because the data contain no criterion that a valid integrity score should be uncorrelated with.

**No external validation of integrity scores.** The integrity scoring framework follows the established DIGIWHIST methodology but has not been externally validated against independent measures of procurement irregularity (e.g., judicial investigations as in Decarolis et al., 2020). The cascade analysis demonstrates contamination of the scoring framework regardless of its external validity—placeholder values corrupt any value-dependent indicator, whether or not that indicator successfully predicts real-world outcomes.

**Causal interpretation.** The H4 confounder analysis (joint bidding) uses coarsened exact matching, which controls for observed covariates but cannot address unobserved confounders. The 42% effect size change between placeholder-inclusive and placeholder-exclusive analyses demonstrates sensitivity but does not establish a causal relationship between joint bidding and procurement outcomes.

**Publication bias.** TED contains only *published* notices. If certain contracting authorities systematically fail to publish notices (a separate compliance issue), the sample is not representative of all German construction procurement. This limitation is unlikely to affect the placeholder analysis (placeholder entry requires a published notice) but may affect the generalizability of integrity score distributions.

**COVID-19 procurement simplifications.** The study period (2018–2023) spans the COVID-19 pandemic, during which German federal and state authorities adopted simplified procurement procedures (raised thresholds, shortened deadlines, increased use of negotiated procedures). These measures may independently affect indicator distributions—particularly short deadlines (ind_2) and procedure transparency (ind_3)—beyond any placeholder effect. The temporal-baseline normalization (half-year cohorts) partially addresses this concern, but pandemic effects cannot be fully disentangled from secular trends.

**Temporal coverage of upstream validation.** The DÖE cross-check covers six monthly exports sampled across a 14-month window (November 2023 to December 2024), a window constrained by data availability rather than chosen for representativeness (Section 4.3). The historical evolution of placeholder practices in German e-procurement systems cannot be traced with this data; moreover, the apparent rise within the window (1.7% to 14.4%) reflects staggered eForms-DE adoption rather than a genuine trend, and should not be read as corroborating the TED time-series finding (§5.2). The persistence or resolution of the problem over time remains to be monitored (Figure 4).

**No buyer-level or supplier-level analysis.** This study focuses on systemic data quality at the field level—documenting the prevalence, origin, and downstream effects of placeholder contamination. It does not analyze whether placeholders are concentrated among specific contracting authorities or disproportionately associated with specific suppliers. Such analyses would address different research questions (institutional practices and market structure, respectively) and carry distinct methodological requirements, including careful control for buyer size, regional software platforms, and the legal basis for value withholding under §39(6) VgV. Buyer-level and supplier-level placeholder analyses are flagged as priority extensions of this work.

---

## 6. Conclusion

Standard analytical pipelines handle a null value correctly. A placeholder that mimics a genuine entry is the harder case: it passes standard completeness checks and silently enters any downstream computation that uses the field directly. This study has documented such a failure in the EU's primary procurement database and provided the tools to detect it.

The scale of the problem is substantial: 13.8% of German construction procurement records in TED contain placeholder contract values, a rate 6–15× higher than France, Italy, or Spain at the strict < 2 EUR threshold. The contamination is strongly concentrated in German data but present in all four markets studied, rising over the TED study period (approximately 11% in 2018 to 18.5% in 2021–2023), also present in the newer eForms standard (10.5% in DÖE, a different schema and period, with a new 0.00 EUR variant), and—in the DÖE upstream data—appearing across all 42 CPV divisions. Because placeholder values pass standard non-null checks, they silently compromise any value-dependent analysis that uses the TED contract value field directly. Whether widely used systems inherit this contamination depends on their pipelines: the OpenTender.eu benchmark (Section 4.8) shows that in the established system's published export German placeholders appear not as amounts but as missing values, so the exposure falls on analyses that use the TED value fields directly and on any value-dependent indicator built on the CSV; the effect on other systems, such as the European Commission's Single Market Scoreboard, was not tested. In the study's own seven-indicator framework, the cascade is substantial: two indicators directly affected, composite score reliability reduced, and confounder effect sizes shifted by 42%. Before the audit method was applied, 46 of the framework's 50 top-scoring open-procedure records (92%) carried placeholder values, and their place in that list was placeholder-driven: without the value channel, 5 of the 46 remain. The framework is the vehicle for that audit, not its contribution: where it departs from the CRI core, it does so through indicators whose validity depends on field quality, and the sensitivity of its ranking to the value channel (Section 4.9) is itself part of the finding.

The three-stage audit method presented here—spike detection, cross-country benchmarking, upstream triangulation—is transferable to any TED field and any member state. Researchers using TED data are encouraged to apply these diagnostics and to report placeholder prevalence alongside their findings.

The technical solutions are straightforward. Input validation in e-procurement software—as suggested by Italy's much lower rate of 0.9% (a cross-country gradient consistent with, but not direct proof of, a software-validation effect; the platform interfaces were not tested here)—could reduce the problem at source. The eForms unpublished mechanism (BT-195 through BT-198) provides the institutional framework for handling legitimately withheld values. What is needed is not new technology but consistent implementation of existing standards. Specifically, this paper calls on the maintainers of OpenTender.eu and the DIGIWHIST CRI to re-evaluate how German placeholder values are represented in their data—in the published export they surface as missing values, which a user may misread as a transparency signal—and on the Publications Office of the EU to implement automated placeholder detection in the TED quality assurance pipeline.

The analysis code, scoring configuration, and audit protocols are publicly available to enable replication and extension.

---

## References

Abedjan, Z., Chu, X., Deng, D., Fernandez, R. C., & Ouzzani, M. (2016). Detecting data errors: Where are we and what needs to be done? *Proceedings of the VLDB Endowment*, *9*(12), 993–1004. https://doi.org/10.14778/2994509.2994518

Charron, N., Dijkstra, L., & Lapuente, V. (2015). Mapping the regional divide in Europe: A measure for assessing quality of government in 206 European regions. *Social Indicators Research*, *122*(2), 315–346. https://doi.org/10.1007/s11205-014-0702-y

Cohen, W. W., Ravikumar, P., & Fienberg, S. E. (2003). A comparison of string distance metrics for name-matching tasks. In *Proceedings of the IJCAI-2003 Workshop on Information Integration on the Web (IIWeb-03)* (pp. 73–78).

Csáki, C., & Prier, E. (2018). Quality issues of public procurement open data. In A. Kő & E. Francesconi (Eds.), *Electronic Government and the Information Systems Perspective* (Lecture Notes in Computer Science, Vol. 11032, pp. 177–191). Springer. https://doi.org/10.1007/978-3-319-98349-3_14

data.europa.eu. (2024). *Open Data Maturity Report 2024*. Publications Office of the European Union. https://data.europa.eu/en/publications/open-data-maturity

Decarolis, F., Fisman, R., Pinotti, P., & Vannutelli, S. (2020). *Rules, discretion, and corruption in procurement: Evidence from Italian government contracting* (NBER Working Paper No. 28209). National Bureau of Economic Research. https://doi.org/10.3386/w28209

European Commission. (2019). Commission Implementing Regulation (EU) 2019/1780 establishing standard forms for the publication of notices in the field of public procurement (eForms). *Official Journal of the European Union*, *L 272*, 1–99.

European Commission. (2023). *Single Market Scoreboard: Public procurement*. Publications Office of the European Union.

European Court of Auditors. (2023). *Public procurement in the EU: Less competition for contracts awarded for works, goods and services in the 10 years up to 2021* (Special Report No. 28/2023, Catalogue No. QJ-AB-23-027-EN-N). https://doi.org/10.2865/04787

Fazekas, M., & Kocsis, G. (2020). Uncovering high-level corruption: Cross-national objective corruption risk indicators using public procurement data. *British Journal of Political Science*, *50*(1), 155–164. https://doi.org/10.1017/S0007123417000461

Fazekas, M., Tóth, I. J., & King, L. P. (2016). An objective corruption risk index using public procurement data. *European Journal on Criminal Policy and Research*, *22*(3), 369–397. https://doi.org/10.1007/s10610-016-9310-6

Janssen, M., Brous, P., Estevez, E., Barbosa, L. S., & Janowski, T. (2020). Data governance: Organizing data for trustworthy artificial intelligence. *Government Information Quarterly*, *37*(3), 101493. https://doi.org/10.1016/j.giq.2020.101493

Little, R. J. A., & Rubin, D. B. (2019). *Statistical analysis with missing data* (3rd ed.). Wiley.

Nardo, M., Saisana, M., Saltelli, A., Tarantola, S., Hoffman, A., & Giovannini, E. (2005). *Handbook on constructing composite indicators: Methodology and user guide* (OECD Statistics Working Papers 2005/03). OECD Publishing. https://doi.org/10.1787/533411815016

OECD. (2018). *Methodology for assessing procurement systems (MAPS)*. OECD Publishing.

OECD. (2023). *Government at a glance 2023*. OECD Publishing. https://doi.org/10.1787/3d5c5d31-en

Open Contracting Partnership. (2024). *Red flags in public procurement: A guide to using data to detect and mitigate risks*. https://www.open-contracting.org/wp-content/uploads/2024/12/OCP2024-RedFlagProcurement-1.pdf

Potin, L., Labatut, V., Morand, P.-H., & Largeron, C. (2023). FOPPA: An open database of French public procurement award notices from 2010–2020. *Scientific Data*, *10*, Article 303. https://doi.org/10.1038/s41597-023-02213-z

Prier, E., Prysmakova, P., & McCue, C. P. (2018). Analysing the European Union's Tenders Electronic Daily: Possibilities and pitfalls. *International Journal of Procurement Management*, *11*(6), 722–747. https://doi.org/10.1504/IJPM.2018.095655

Rahm, E., & Do, H. H. (2000). Data cleaning: Problems and current approaches. *IEEE Data Engineering Bulletin*, *23*(4), 3–13.

Rubin, D. B. (1976). Inference and missing data. *Biometrika*, *63*(3), 581–592. https://doi.org/10.1093/biomet/63.3.581

Saisana, M., & Tarantola, S. (2002). *State-of-the-art report on current methodologies and practices for composite indicator development* (EUR 20408 EN). European Commission, Joint Research Centre.

Soylu, A., Corcho, O., Elvesæter, B., Badenes-Olmedo, C., Yedro-Martínez, F., Kovacic, M., Posinkovic, M., Medešček, M., Makgill, I., Taggart, C., Simperl, E., Lech, T. C., & Roman, D. (2022). Data quality barriers for transparency in public procurement. *Information*, *13*(2), 99. https://doi.org/10.3390/info13020099

Telles, P. (2025). Correcting the lost decade of electronic public procurement in the EU. *ERA Forum*, *26*, 509–525. https://doi.org/10.1007/s12027-025-00851-x

Wirtz, B. W., & Müller, W. M. (2019). An integrated artificial intelligence framework for public management. *Public Management Review*, *21*(7), 1076–1100. https://doi.org/10.1080/14719037.2018.1549268

---

## Appendix A: Adversarial Review Summary

Systematic adversarial review was conducted after each analytical step, identifying five potential lines of criticism ("flanks") and resolving each:

**Flank 1: Placeholders ≠ integrity signal.** Counterargument: placeholder records might have genuinely different integrity characteristics, making the VALUE filter informationally destructive. Resolution: Four of six computable indicators show negligible differences between placeholder and non-placeholder records (|Cohen's d| < 0.05); the procedure-transparency difference is small (d = +0.190) and the contract-splitting difference (ind_6, d = -0.430) is a methodological cascade artifact. The fabricated numeric *value* therefore carries no independent integrity information and is safe to discard for value-based indicators. This is distinct from placeholder *status*: §4.7 shows that whether a record carries a placeholder is itself non-random and correlates, within buyer, with procedural-risk context—so the status flag is worth retaining as a separate covariate even though the value is discardable.

**Flank 2: Country comparison is superficial.** Counterargument: small-sample XML checks cannot establish reporting mechanisms. Resolution: initial XML sampling (n = 50 per country) was extended to population-level CSV analysis, revealing that comparator countries do contain placeholders—France at 2.2%, Spain at 1.6%, Italy at 0.9%—but at 6–15× lower rates than Germany (at the < 2 EUR threshold). The comparison establishes a cross-country prevalence gradient, not why Germany differs—the latter is a software engineering question beyond the present scope.

**Flank 3: Cascade is by design, not a finding.** Counterargument: any value filter will change downstream indicators mechanically. Resolution: reframed as a property of the data source, not the scoring system. The finding is that 13.8% of records carry a data artifact that propagates—this applies to any methodology using TED contract values, not only the present framework.

**Flank 4: eForms will solve the problem.** Counterargument: in the observed DÖE sample, placeholder-like values are still present (10.7% pooled across all notice types; 10.5% in the CAN-standard subset), with a new variant (0.00 EUR). The rate *appears* to rise within the 14-month window (1.7% to 14.4%), but this reflects a ramp-up artifact of staggered eForms-DE adoption (Section 4.3) rather than a genuine increase; the persistence at 10.7% shows the problem is not resolved by the standard change. The BT-195 unpublished mechanism exists but does not appear to be consistently used in this sample.

**Flank 5: Placeholders are randomly distributed.** Counterargument: if placeholders were random, they would not bias analyses. Resolution: placeholder records are 2× overrepresented in investigative lead pairs (33.8% vs. 16.5% baseline among non-null-value records, Fisher's exact p < 0.0001), demonstrating systematic non-random distribution that can bias downstream anomaly detection.

## Appendix B: Gate Review Protocol

Three validation gates were defined and committed to version control before data analysis. The protocol table below documents the pre-registered pass/fail criteria and is intentionally not part of the numbered results tables (Tables 1–14); the underlying results appear in Tables 2, 4, and 14.

| Gate | Criterion | Result | Decision |
|------|-----------|--------|----------|
| G1: Country comparison | ≥ 3 countries, significant difference | Population-level (< 2 EUR): DE 13.8% vs FR 2.2%, IT 0.9%, ES 1.6%; all Fisher p < 0.001 | **GO** |
| G2: API sample | ≥ 20 records classified | 20/20 input artifact, CI [83.2%, 100%] | **GO** |
| G3: ER precision | ≥ 85% manual precision | 86% (CI [77.9%, 91.5%]) | **GO** (marginal) |

Gate G3 passed at the point estimate (86%) but the lower 95% CI bound (77.9%) falls below the threshold—a marginal result flagged as a substantive limitation (Section 5.5). A stricter protocol requiring the lower CI bound to exceed the threshold would have required either a larger sample or a lower threshold. The result is reported transparently and the downstream impact of potential false positive merges is quantified in the limitations discussion.

## Appendix C: Hypothesis Sweep and Investigative Leads

A systematic hypothesis sweep tested nine structural and contextual factors against integrity scores (Table 10). Of six testable hypotheses, five reached Bonferroni-corrected statistical significance (p < 0.05/6). However, only two showed practically relevant effect sizes: procurement award criteria (H2, Cohen's d = 0.124, medium) and joint bidding (H4, naïve Cohen's d = 1.766, large—but confounded). For H4, the effect is reported in two scales that should not be conflated: the standardized naïve effect is Cohen's d = 1.766, while the matching analysis reports the effect in raw units (number of bids received)—naïve ATE = −1.94 bids, CEM-adjusted ATE = −0.446 bids, and CEM-adjusted ATE excluding placeholder records = −0.260 bids (Table 7, §4.5). The remaining significant hypotheses (lot division H3, framework agreements H6, geography H9) showed negligible effect sizes despite statistical significance, a consequence of the large sample size (N > 90,000) that renders even trivial differences significant.

Of six investigative leads generated through exploratory analysis, three fell entirely after statistical hardening: Lead 1 (contract splitting) was consistent with base-rate expectations (Monte Carlo simulation: 30 observed vs. 48.1 expected, p = 1.0); Lead 2 (Bremen's elevated scores) normalized within a city-state comparison corridor (0.233 vs. 0.235 benchmark); Lead 4 (Frankfurt's anomaly) was explained by Bundesbank headquarters confounding. Of the remaining three leads, Lead 3 (buyer–supplier pair concentration) retained 189 of 214 pairs (88.3%) after removing circular and confounder-driven associations; Lead 5 (temporal shifts) showed insufficient sample size; and Lead 6 (OPE anomalies) yielded 125 of 200 plausible cases warranting further investigation. These results illustrate how silent contamination generates false leads: each initially plausible anomaly dissolved under statistical hardening, consuming analytical resources that could have been directed at genuine irregularities.

Additional quality checks performed but not pre-registered:
- Lot-vs-notice robustness check: 99.4% of placeholder values are exactly 0.01 or 1.00 at both lot and notice level, confirming consistency
- DÖE upstream triangulation: independent confirmation of placeholder persistence in eForms era
- Threshold sensitivity analysis: entity resolution precision at thresholds 80/85/90/95 confirms 85 as balanced choice
- H4 placeholder sensitivity: CEM-ATE with and without placeholders leads to same qualitative conclusion

## Appendix D: Entity Resolution Methodology

**Algorithm.** Following the general framework for record linkage under uncertainty (Cohen, Ravikumar, & Fienberg, 2003), entity resolution operates in two stages. Stage 1 normalizes names by lowercasing, stripping legal form suffixes (GmbH, AG, e.V., mbH), replacing Unicode variants (em-dashes, ligatures), and collapsing whitespace. Stage 2 clusters normalized names using fuzzy string matching via the rapidfuzz library (`token_sort_ratio` metric), with a similarity threshold of 85.

**Validation.** 100 randomly sampled merge pairs (50 buyers, 50 suppliers) were classified; each pair was labeled as a true positive (TP, same organization) or false positive (FP, different organizations). Results: overall precision 86% (86/100 TP; Wilson 95% CI [77.9%, 91.5%]), buyer precision 84% (42/50), supplier precision 88% (44/50).

**Error patterns.** Buyer false positives were predominantly geographic confusions (e.g., "Gemeindeverwaltung Murg" merged with "Gemeindeverwaltung Salem"). Supplier false positives involved short similar names (e.g., "MDL Metallbau" merged with "Dodel Metallbau").

**Threshold sensitivity (Table 16).** At threshold 80: buyer reduction 47.6%, supplier reduction 18.8% (aggressive, high false positive risk). At threshold 85 (chosen): buyer reduction 39.1%, supplier reduction 12.6%. At threshold 90: buyer reduction 32.6%, supplier reduction 9.2%. At threshold 95: buyer reduction 28.1%, supplier reduction 6.9%. The threshold of 85 balances reduction rate against precision; higher thresholds miss legitimate merges, while lower thresholds produce unacceptable false positive rates.

---

## Tables

**Table 1. Dataset overview — field coverage and procedure distribution (German CPV 45, 2018–2023, N = 115,494).** Coverage is the share of non-null records; procedure and notice types are shares of all records.

| Field / category | Value |
|---|---|
| Total records | 115,494 |
| VALUE_EURO coverage | 83.8% (96,838 non-null) |
| NUMBER_OFFERS coverage | 83.2% (96,058 non-null) |
| WIN_NAME coverage | 85.7% (99,021 non-null) |
| Procedure: open (OPE) | 90.6% |
| Procedure: negotiated w/o publication (NIC) | 5.8% |
| Procedure: negotiated w/ publication (NOC) | 2.0% |
| Procedure: restricted (RES) | 1.1% |
| Notice: contract award (ID_TYPE = 3) | 91.8% |
| Notice: modification (ID_TYPE = 6) | 8.0% |
| Placeholder rate (VALUE_EURO < 100 EUR) | 13.8% (16.5% of non-null) |

**Table 2. API/XML verification sample — origin of the 0.01 EUR placeholder (n = 20, stratified by award year).** Each sampled record's TED XML source was inspected for the `VAL_TOTAL` field. All 20 records already carried 0.01 in the XML, confirming input-artifact origin (Clopper-Pearson 95% CI for the input-artifact proportion: [83.2%, 100.0%]).

| Classification | XML finding | n | Share |
|---|---|---|---|
| Input artifact | VAL_TOTAL = 0.01 present in source XML | 20 | 100.0% |
| Export artifact | VAL_TOTAL absent (TED-inserted) | 0 | 0.0% |
| Discrepancy | VAL_TOTAL = other value | 0 | 0.0% |
| XML error | retrieval failure | 0 | 0.0% |
| **Robustness (5 Stadt Leipzig records excluded)** | input artifact | **15/15** | **100% (CI [77.3%, 100%])** |

**Table 3. Threshold sensitivity of the placeholder definition (German CPV 45).** Prevalence is stable across cutoffs: virtually all affected records cluster at exactly 0.01 or 1.00 EUR (99.4% bimodality), so the 100 EUR cutoff is not arbitrary.

| Cutoff | Records below cutoff | Share of all | Share of non-null |
|---|---|---|---|
| < 1 EUR | 12,828 | 11.1% | 13.3% |
| < 2 EUR (bimodal spike) | 15,953 | 13.8% | 16.5% |
| < 100 EUR (baseline) | 15,983 | 13.8% | 16.5% |
| < 1,000 EUR | 16,035 | 13.9% | 16.6% |
| Records 2 ≤ value < 100 | 30 | +0.03 pp | — |

**Table 4. Cross-country comparison of placeholder prevalence (CPV 45, 2018–2023, population-level).** Rates at two thresholds with Wilson 95% confidence intervals, computed directly from the TED CSV bulk data for each country. The strict < 2 EUR threshold captures only the bimodal 0.01/1.00 spike; the < 100 EUR threshold additionally captures low non-spike values (relevant for Spain). At the strict threshold, Germany's rate is 6–15× higher than any comparator.

| Country | N | < 2 EUR rate | Wilson 95% CI | < 100 EUR rate | Wilson 95% CI | Dominant placeholder |
|---|---|---|---|---|---|---|
| **Germany** | 115,494 | **13.8%** | [13.6%, 14.0%] | **13.8%** | [13.6%, 14.0%] | 0.01 EUR (80%) |
| France | 149,228 | 2.2% | [2.2%, 2.3%] | 2.3% | [2.2%, 2.4%] | 1.00 EUR (92.7%) |
| Spain | 8,182 | 1.6% | [1.4%, 1.9%] | 6.5% | [6.0%, 7.0%] | dispersed (2–100 EUR) |
| Italy | 9,096 | 0.9% | [0.8%, 1.1%] | 0.9% | [0.8%, 1.2%] | 1.00 EUR (84 of 85) |

**Table 5. Upstream validation — placeholder rates in the German eForms platform (DÖE), CPV 45, six monthly exports.** Placeholder-like values are still observed in the eForms-era DÖE sample; the rate rises over the ramp-up period (a ramp-up artifact of staggered eForms-DE adoption, not indicative of a genuine trend; see §5.2). The "CPV-45 notices" column counts all notice types (calls, prior information, and awards); only award-type notices carry a contract value, so the placeholder and null rates use the valued + null award records as denominator (4,809 + 13,815 = 18,624), not the full notice count. The totals below pool all award notice types (516 placeholders among 4,809 valued records, 10.7%; 74.2% null among the 18,624 award records). Restricting to the CAN-standard subset comparable to the TED contract award notices analyzed in this paper yields 447 placeholders among 4,274 valued records (10.5%; 71.2% null) — the figure cited in the main text. Of all DÖE placeholders, 40.7% are 0.01 EUR, 40.7% the new 0.00 EUR variant, and 16.9% are 1.00 EUR.

| Month | CPV-45 notices | with value | NULL | placeholder | PH rate (of valued) | NULL rate |
|---|---|---|---|---|---|---|
| 2023-11 | 8,943 | 419 | 1,759 | 7 | 1.7% | 80.8% |
| 2024-01 | 10,018 | 659 | 2,116 | 53 | 8.0% | 76.3% |
| 2024-03 | 13,308 | 700 | 2,561 | 49 | 7.0% | 78.5% |
| 2024-06 | 12,688 | 816 | 3,052 | 97 | 11.9% | 78.9% |
| 2024-09 | 10,879 | 1,004 | 2,423 | 136 | 13.5% | 70.7% |
| 2024-12 | 9,987 | 1,211 | 1,904 | 174 | 14.4% | 61.1% |
| **Total** | **65,823** | **4,809** | **13,815** | **516** | **10.7%** | **74.2%** |

**Table 6. Sector comparison — placeholder prevalence across CPV divisions (DÖE, six months, divisions with N ≥ 50, Bonferroni-adjusted Wilson CIs).** Rates pool all notice types (consistent with the Table 5 totals), as the cross-sector χ² test requires sufficient per-sector counts that the narrower CAN-standard subset cannot provide. The CPV-45 valued count here (4,807) differs by two records from the Table 5 total (4,809) because the sector breakdown excludes two award records lacking a parseable CPV-division code; the difference is immaterial to the rate (10.7% in both). Construction (CPV 45) ranks 38th of 42 divisions; the problem is cross-sector. χ²(41) = 1,451.2, p < 10⁻²⁷⁷, Cramér's V = 0.362 (medium).

| CPV | Sector | N (valued) | placeholder | PH rate (of valued) | Bonferroni 95% CI |
|---|---|---|---|---|---|
| 80 | Education | 274 | 239 | 87.2% | [79.3%, 92.4%] |
| 09 | Petroleum / gas | 166 | 86 | 51.8% | [39.5%, 63.9%] |
| 60 | Transport services | 109 | 51 | 46.8% | [32.3%, 61.9%] |
| 85 | Health | 103 | 48 | 46.6% | [31.7%, 62.1%] |
| 48 | Software | 269 | 105 | 39.0% | [30.0%, 48.9%] |
| 72 | IT services | 323 | 119 | 36.8% | [28.7%, 45.8%] |
| 79 | Business services | 343 | 124 | 36.2% | [28.3%, 44.9%] |
| 71 | Architecture / engineering | 1,875 | 415 | 22.1% | [19.2%, 25.4%] |
| **45** | **Construction (rank 38/42)** | **4,807** | **516** | **10.7%** | **[9.4%, 12.3%]** |

**Table 7. Confounder sensitivity — joint bidding (H4) effect on number of bids, with and without placeholder records (coarsened exact matching).** Controlling for project characteristics via CEM and additionally excluding placeholder records shifts the effect estimate by 42%, while the qualitative conclusion (joint bidding confounded by project complexity) is unchanged. ATE in number of bids received. Log contract value (quartiles) is one of the CEM matching covariates; all placeholder records fall into the lowest quartile, so the shift combines composition and re-stratification effects (§4.5).

| Specification | Naïve ATE | CEM ATE | n matched (CEM) | match rate |
|---|---|---|---|---|
| With placeholders (N = 88,462) | −1.94 | **−0.446** | 3,999 | 4.5% |
| Without placeholders (N = 74,347) | −0.92 | **−0.260** | 2,903 | 3.9% |
| Effect-size shift (CEM) | — | **42% reduction** | — | — |

**Table 8. Placeholder vs. non-placeholder indicator distributions (Cohen's d, Bonferroni-corrected over 6 tests).** Four of six computable indicators show negligible differences (|d| < 0.05); the procedure-transparency difference is small, and the contract-splitting difference is a methodological cascade artifact (placeholders force ind_6 to 0), not a genuine integrity signal. Price anomaly (ind_5) is not computable for placeholder records (value → NaN). The Diff and Cohen's d columns are computed from unrounded means, so they may differ in the last displayed digit from the difference of the rounded means shown (e.g. ind_1).

| Indicator | Mean (PH) | Mean (non-PH) | Diff | p (Bonf.) | Cohen's d | Interpretation |
|---|---|---|---|---|---|---|
| ind_1 single bidder | 0.500 | 0.502 | −0.001 | 1.000 | −0.004 | no difference |
| ind_2 short deadline | 0.454 | 0.458 | −0.004 | 0.0001 | −0.036 | negligible |
| ind_3 procedure transparency | 0.062 | 0.031 | +0.031 | <0.0001 | +0.190 | small effect |
| ind_4 repeat winner | 0.468 | 0.474 | −0.006 | 0.043 | −0.025 | negligible |
| ind_5 price anomaly | — | 0.232 | — | — | — | not computable (PH → NaN) |
| ind_6 contract splitting | 0.000 | 0.041 | −0.041 | <0.0001 | −0.430 | medium (cascade artifact) |
| ind_8 contract amendments | 0.002 | 0.001 | +0.001 | 1.000 | +0.044 | no difference |

**Table 9. Per-indicator decomposition of the 50 highest-scoring open-procedure records (pre-filter diagnostic, scoring v1.1).** This is the exploratory pre-filter state that revealed the placeholder problem; in the post-filter model (v1.2) placeholder records receive NaN for price anomaly and 0 of these 50 records remain placeholders (46 → 0). Means are computed over non-NaN records (n_valid). Indicators are sorted by mean. The leave-one-out rows show how many of the 46 placeholder records remain in the top 50 when the open-procedure ranking is recomputed without price anomaly (ind_5) and on the value-free five-indicator composite (without ind_5 and ind_6); the value-free figure is the one reported in §4.6, because ind_6 still uses the placeholder value in scoring v1.1.

| Indicator | Mean | Median | n_valid | n_nonzero | Value-dependent? |
|---|---:|---:|---:|---:|---|
| Price anomaly (ind_5) | 0.959 | 1.000 | 48 | 48 | **yes** |
| Repeat winner (ind_4) | 0.929 | 1.000 | 49 | 49 | no |
| Single bidder (ind_1) | 0.920 | 0.945 | 49 | 49 | no |
| Short deadline (ind_2) | 0.519 | 0.517 | 48 | 48 | no |
| Contract splitting (ind_6) | 0.155 | 0.000 | 50 | 34 | yes |
| Contract amendments (ind_8) | 0.057 | 0.000 | 50 | 4 | no |
| Procedure transparency (ind_3) | 0.000 | 0.000 | 50 | 0 | no |

*Before/after filter:* placeholders in the top 50 are **46/50** under v1.1 (pre-filter) and **0/50** under v1.2 (post-filter). *Leave-one-out:* without price anomaly (ind\_5) only, **1 of the 46** placeholder records remains in the top 50 (ind\_6 retained, still value-dependent in v1.1); on the value-free five-indicator composite (without ind\_5 and ind\_6), **5 of the 46** remain in the top 50, 14 in the top 100, 38 in the top 500 and in the top 1% (rank ≤ 936), with a median rank percentile of 99.84 (§4.6).

*Notes:* Procedure transparency is 0.000 for all 50 records by construction—every top-50 record is an open procedure (TOP_TYPE = OPE), and the indicator measures deviation from open procedure (across all procedure types, 4,944 records score > 0). Conditioning panel (single bidder / repeat winner means): open-procedure placeholder records 0.466 / 0.466, open-procedure non-placeholder records 0.483 / 0.472, top-50 placeholder records 0.918 / 0.924, top-50 non-placeholder records 0.957 / 1.000. Open-procedure base n = 93,619 (13,241 placeholder + 70,496 non-placeholder + 9,882 null, the null bucket excluded from the conditioning panel). The global near-equality versus the top-50 elevation is conditioning on the upper tail, not a placeholder effect on the value-independent indicators (§4.6).

**Table 10. Hypothesis sweep — nine structural and contextual factors against integrity scores (Bonferroni-corrected, α = 0.05/6 for the six testable hypotheses).** Five of six reach significance, but only H2 and H4 show practically relevant effect sizes; the others are significant only because of the large sample (N > 90,000).

| Hypothesis | Result | p (raw) | p (Bonferroni) | Effect size |
|---|---|---|---|---|
| H1 central purchasing | not significant | 0.508 | 1.000 | 0.002 (negligible) |
| H2 award criterion | significant | 8.0e-17 | 4.8e-16 | 0.124 (medium) |
| H3 lot division | significant | 2.5e-209 | 1.5e-208 | 0.008 (negligible) |
| H4 joint bidding | significant | 4.8e-14 | 2.9e-13 | 1.766 (large; confounded) |
| H5 EU funds | differentiated | — | — | ind_1/2/6 significant |
| H6 framework agreement | significant | 5.2e-3 | 3.1e-2 | 0.018 (negligible) |
| H7–H8 context flags | not testable | — | — | data unavailable |
| H9 geography | significant | 4.2e-11 | 2.5e-10 | 0.003 (negligible) |

**Table 11. Rank robustness under record removal.** Spearman rank correlation between the original notice-level ranking and a ranking recomputed after removing records, on records common to both. "Placeholder removal" is shorthand for the value-unusable set defined in §4.7 (placeholders *and* genuine nulls: VALUE_EURO < 100 EUR or null, 34,639 records); the composite row additionally reports random and matched controls removing the same 34,639 records.

| Indicator / composite | Placeholder removal ρ | Random removal ρ (mean, n=100) | Matched removal ρ (mean, n=15) |
|---|---|---|---|
| ind_3 procedure transparency | 1.000 | — | — |
| ind_5 price anomaly | 1.000 | — | — |
| ind_1 single bidder | 0.997 | — | — |
| ind_6 contract splitting | 0.988 | — | — |
| ind_2 short deadline | 0.987 | — | — |
| ind_8 contract amendments | 0.827 | — | — |
| ind_4 repeat winner | 0.0003 | 0.012 (SD 0.006) | 0.003 (SD 0.005) |
| **Composite (all 7)** | **0.736** | 0.773 (SD 0.002) | 0.770 (SD 0.002) |
| **Composite excluding ind_4** (six indicators, incl. ind_5 and ind_6) | **0.995** | — | — |
| Composite, four value-free indicators (ind_1, ind_2, ind_3, ind_8) | 0.995 | — | — |
| Composite, three process indicators (ind_1, ind_2, ind_3) | 0.996 | — | — |

*Notes:* Per-indicator and composite ρ measure rank stability among the records common to both rankings; they do not quantify value distortion among the removed placeholder records (Sections 4.5–4.6). The composite instability is driven materially by ind_4 (repeat winner), a frequency-based extension beyond the core DIGIWHIST CRI indicators. ind_4 collapses under placeholder, random, and matched/fallback removal alike, indicating generic sensitivity to record deletion of this magnitude rather than placeholder-specific causation. The matched control matched on buyer, year, CPV division, and procedure type with progressive key relaxation; 6,167 of 34,639 removed records were exact matches and the remainder relaxed-key fallbacks. "Composite excluding ind_4" retains the value-dependent ind_5 and ind_6; the value-free subsets are reported separately (same method: equal-weight mean, 73,651 common notices). These diagnostic subsets were recomputed only under placeholder removal, not under the controls. The within-buyer CRI-proxy comparison (Section 4.7) is computed separately (Cohen's d = 0.937, n = 485 buyers).

**Table 12. Mapping of the seven-indicator framework to established composite risk indicators (DIGIWHIST CRI / OpenTender.eu).** Value-dependent indicators are the only ones mechanically exposed to placeholder contamination.

| This framework | DIGIWHIST CRI / OpenTender analogue | Value-dependent? | Expected placeholder sensitivity |
|---|---|---|---|
| Single bidder (ind_1) | Single bidder | no | none |
| Short deadline (ind_2) | Decision period (dispatch-to-award) | no | none |
| Procedure transparency (ind_3, merged) | Procedure type + no call for tenders (kept separate in CRI) | no | none |
| Repeat winner (ind_4) | — (extension beyond core CRI) | no | none (but fragile to record deletion, §4.7) |
| Price anomaly (ind_5) | — (value-based; not a core CRI process indicator) | **yes** | **high** (NaN under filter) |
| Contract splitting (ind_6) | — (extension; value-based) | **yes** | **high** (forced to 0) |
| Contract amendments (ind_8) | Contract modification | no | none |

**Table 13. CRI proxy by country and the isolated placeholder effect (four core process indicators, Fazekas & Kocsis, 2020, with procedure type and no call for tenders kept separate—corresponding to the framework's three core process indicators; no contract value used).** Cross-country *levels* are exploratory (single-bidder Z-score normalized within country); the defensible contrast is Germany versus Germany-without-placeholders (identical normalization basis, null records retained). Country counts are TED-observed populations, not harmonized national universes.

| Variant | CRI mean | CRI median | CRI std | n | Coverage |
|---|---:|---:|---:|---:|---:|
| Germany (all) | 0.231 | 0.231 | 0.140 | 115,493 | 92.5% |
| **Germany (placeholders removed, nulls retained)** | **0.226** | 0.228 | 0.139 | 99,510 | 91.5% |
| France | 0.274 | 0.248 | 0.210 | 149,228 | 91.1% |
| Italy | 0.239 | 0.238 | 0.138 | 9,096 | 91.2% |
| Spain | 0.203 | 0.213 | 0.156 | 8,182 | 84.3% |

*Notes:* The German row reports n = 115,493 (one record of the 115,494 total carries no computable CRI proxy and is dropped from this analysis). The isolated placeholder effect (Germany all vs. Germany placeholders-removed) is −0.0055 at the mean (0.2312 → 0.2257), with coverage essentially unchanged—consistent with the value-independent rank stability of §4.7, where the core process indicators excluding the frequency-based extension are near-perfectly stable (composite of the four value-free indicators ρ = 0.995; the three core process indicators individually at ρ ≥ 0.987, while contract amendments is less stable at ρ = 0.827 and repeat winner collapses at ρ = 0.0003, Table 11). Removing null records instead of placeholders has a larger effect on this proxy (0.231 → 0.250 in an exploratory check), indicating that legitimately withheld values (§39(6) VgV) correlate more strongly with the process-risk profile than placeholders do—a side observation that supports the paper's thesis that nulls are honest but not risk-neutral, while placeholders are the silent problem.

**Table 14. Agreement between the framework and the published OpenTender.eu integrity indicators (Germany, CPV 45, 2018–2023).** Convergent validity against the published system computed on the same TED source, not ground truth. Reading: agreement is close for two components (single bid, procedure type), partial for one (call-for-tender publication), not comparable for one (decision period, whose OpenTender value is a single constant for 72% of calculated records); index-level correlation is low. Population: 95,659 jointly covered reliable notices; component pairs use the notices on which both values are calculated. OpenTender indicators are published on a 0–100 scale (100 = no risk) and transformed to risk = (100 − value)/100. Binary agreement and Cohen's κ compare OpenTender risk ≥ 0.5 (procedure type: > 0) with the framework's raw single-bidder status (NUMBER_OFFERS = 1) and CRI-proxy components; Spearman ρ compares the graded values. Panel C covers all matched notices with a non-null TED value; the VALUE_MISSING column counts notices with a calculated TRANSPARENCY_VALUE_MISSING status (13,862 placeholder / 68,382 regular). Data: OpenTender.eu bulk export (DIGIWHIST / Government Transparency Institute, CC BY-NC-SA 4.0), used for validation only.

| Panel A: Component pairs | Framework counterpart | n | Agreement | Cohen's κ | Spearman ρ |
|---|---|---:|---:|---:|---:|
| Single bid | Single bidder (NUMBER_OFFERS = 1; graded: ind_1) | 82,263 | 98.1% | 0.909 | 0.497 |
| Procedure type | Procedure type (CRI-proxy component) | 82,579 | 99.5% | 0.933 | 0.934 |
| Call-for-tender publication | No call for tenders (CRI-proxy component) | 82,579 | 95.6% | 0.440 | 0.502 |
| Decision period | Short deadline (ind_2) | 80,016 | — | — | −0.036 |
| Advertisement period | — (no counterpart) | 82,579 | — | — | — |
| Multiple valid bids | — (never calculated in the German export) | 0 | — | — | — |

| Panel B: Composites (n = 82,579) — OpenTender four-component mean vs. | Spearman ρ | Kendall τ | Top-1% overlap | Top-5% overlap |
|---|---:|---:|---:|---:|
| CRI proxy (four core components) | 0.341 | 0.266 | 0.597 | 0.517 |
| Process composite (five value-free indicators) | 0.278 | 0.216 | 0.490 | 0.452 |
| Published composite (seven indicators) | 0.254 | 0.197 | 0.481 | 0.419 |

| Panel C: Placeholder ingestion (TED value group) | n | Final price empty | Final price = TED value | Final price < 100 EUR | VALUE_MISSING flag set |
|---|---:|---:|---:|---:|---:|
| Placeholder (VALUE_EURO < 100) | 14,276 | 97.8% | 0.0% | 0.0% | 96.5% |
| Regular | 72,141 | 5.5% | 89.8% | 0.0% | 1.4% |

*Notes:* Call-for-tender disagreement: OpenTender flags 3,395 notices the framework does not, the framework 258 that OpenTender does not. OpenTender's decision-period indicator equals 50 for 72% of calculated records. Across all 96,814 matched notices, none of the 70,139 final prices present is below 100 EUR.

**Table 15. Composite specification variants against the published seven-indicator composite (scoring v1.2).** Primary population: complete case (all seven indicators computable; n = 63,268, 64.2% of notices; no placeholder notices by construction; excludes the 10,533 null-value notices). Secondary population: all reliable notices under the published rule of averaging only computable indicators (n = 97,406), where the effective number of averaged indicators is 7 for 65.0% of notices, 6 for 22.7%, 5 for 2.8% and 4 for 9.6%, so that weighting and missingness change together. The table reports sensitivity of the ranking to the specification, not evidence for any weighting.

| Variant | Population | Spearman ρ | Kendall τ | Top-50 overlap | Top-1% overlap | Top-5% overlap |
|---|---|---:|---:|---:|---:|---:|
| (b) Six indicators, without ind\_5 | complete case | 0.901 | 0.749 | 0.66 | 0.631 | 0.662 |
| (c) Five value-free indicators, without ind\_5 and ind\_6 | complete case | 0.883 | 0.720 | 0.64 | 0.573 | 0.607 |
| (d) Two-tier process/value, 50:50 | complete case | 0.922 | 0.762 | 0.34 | 0.506 | 0.598 |
| (b) Six indicators, without ind\_5 | all reliable | 0.938 | 0.809 | 0.58 | 0.691 | 0.737 |
| (c) Five value-free indicators, without ind\_5 and ind\_6 | all reliable | 0.924 | 0.786 | 0.50 | 0.686 | 0.729 |
| (d) Two-tier process/value, 50:50 | all reliable | 0.896 | 0.730 | 0.58 | 0.414 | 0.564 |

*Notes:* Variant (a) is the published composite (reference; identical to the released integrity_index with zero deviation across 98,563 notices). Top-1% = 632 notices (complete case) / 974 (all reliable). Within the complete-case population, the Spearman correlation between ind_5 and the value-free process composite is 0.028, and ind_5 is the strictly highest single indicator for 41 of the 632 top-1% notices (6.5%; 12.8% including ties) against 5.4% in the population.

**Table 16. Entity resolution validation — manual precision and threshold sensitivity.** Manual classification of 100 merge pairs (50 buyers, 50 suppliers) yields 86% precision (Gate G3 threshold 85%; lower CI bound 77.9% — flagged as a limitation, Section 5.5). The reduction rate is most informative at threshold 85, which sits at the knee of the buyer-reduction curve.

| Panel A: Precision (threshold 85) | n | TP | FP | Precision | Wilson 95% CI |
|---|---|---|---|---|---|
| Buyers | 50 | 42 | 8 | 84.0% | [71.5%, 91.7%] |
| Suppliers | 50 | 44 | 6 | 88.0% | [76.2%, 94.4%] |
| **Combined** | **100** | **86** | **14** | **86.0%** | **[77.9%, 91.5%]** |
| Automated estimate (strict, fuzzy ≥ 70 = TP) | 100 | 93 | 7 | 93.0% | [86.3%, 96.6%] |

| Panel B: Threshold sensitivity | Buyer reduction | Supplier reduction |
|---|---|---|
| Threshold 80 | 47.6% | 18.8% |
| **Threshold 85 (chosen)** | **39.1%** | **12.6%** |
| Threshold 90 | 32.6% | 9.2% |
| Threshold 95 | 28.1% | 6.9% |

## Figures

| # | Title | File | Status |
|---|-------|------|--------|
| F1 | Cascade Flowchart | paper/figures/fig1_cascade_flowchart.png | DONE |
| F2 | Country Comparison Bar Plot | paper/figures/fig2_country_comparison.png | DONE |
| F3 | Sector Comparison Bar Plot | paper/figures/fig3_sector_comparison.png | DONE |
| F4 | Placeholder Rate Time Series | paper/figures/fig4_ph_timeseries.png | DONE |

---

## Data Availability Statement

The TED CSV Bulk Download data is publicly available under CC BY 4.0 license from the EU Publications Office (https://data.europa.eu/data/datasets/ted-csv). DÖE data is available under dl-de/by-2-0 license from https://oeffentlichevergabe.de/api/notice-exports. The OpenTender.eu bulk export for Germany used in the benchmark of §4.8 (DIGIWHIST / Government Transparency Institute) is available under CC BY-NC-SA 4.0 from https://opentender.eu/de/download; it was used for validation only, is not redistributed, and its SHA-256 checksums are recorded in `data/checksums.sha256`. All analysis code, scoring configuration, entity resolution algorithms, validation scripts, and Jupyter notebooks are available at https://github.com/smarqart-hash/ted-procurement-data-quality (MIT License), archived on Zenodo (DOI: 10.5281/zenodo.19071393; https://zenodo.org/records/19071393). The repository is already public and will remain publicly available after publication. It includes SHA-256 checksums for raw data verification, a complete test suite (573 tests), and step-by-step reproduction instructions. Raw TED XML files can be retrieved via the TED API (https://docs.ted.europa.eu/api/latest/index.html; developer resources at https://ted.europa.eu/en/simap/developers-corner-for-reusers) using the notice IDs provided in the repository.

## Ethics Statement

This study analyzes publicly available administrative data on institutional procurement processes. No personal data of natural persons is included in the analysis. Entity resolution operates on organizational names (contracting authorities and companies), not individuals. The study was conducted in compliance with GDPR Article 6(1)(f) (legitimate interest). Names of individual public officials mentioned in procurement notices were excluded from all analyses and outputs.

## Author Contributions

Conceptualization: S.M.; Data curation: S.M.; Formal analysis: S.M.; Investigation: S.M.; Methodology: S.M.; Project administration: S.M.; Resources: S.M.; Software: S.M.; Validation: S.M.; Visualization: S.M.; Writing – original draft: S.M.; Writing – review & editing: S.M. (S.M. = Stefan Marquart, sole author; all roles Lead.)

## Funding

This research received no external funding.

## Use of AI-Assisted Tools

The author used Claude Code (Anthropic, Claude Opus) as an AI-assisted programming tool during data processing pipeline development, statistical analysis implementation, and test suite construction. All research design decisions, analytical interpretations, methodological choices, and conclusions are solely the author's responsibility. The AI tool was not used to generate text for the manuscript.

## Conflicts of Interest

The author declares no conflicts of interest.

## Supplementary Materials

- Analysis code: https://github.com/smarqart-hash/ted-procurement-data-quality (MIT License, archived on Zenodo: DOI 10.5281/zenodo.19071393, https://zenodo.org/records/19071393)
- Scoring configuration: `config/scoring_v1.2.yaml`
- Entity resolution validation data: `data/processed/er_validation_*_classified.csv`
- Figure generation scripts: `paper/figures/fig*.py`
- All review documents: `docs/review/`
