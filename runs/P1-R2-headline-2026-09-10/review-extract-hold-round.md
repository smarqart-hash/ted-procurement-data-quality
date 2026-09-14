# Reviewer-Extract — HOLD-Runde 2026-09-14, geaenderte Zeilen paper/draft.md

Hinweis: Back-Matter-Sektionen wurden verschoben (erscheinen als geloescht + eingefuegt, Text unveraendert); die interne Figures-Tabelle wurde entfernt.


## ALT 1

The Tenders Electronic Daily (TED) database is the primary source for EU procurement integrity research, yet its field-level quality is rarely audited for fixed nominal placeholders. Unlike nulls, placeholders (e.g., 0.01 EUR instead of a blank) mimic genuine entries and silently contaminate them. This paper develops a three-stage field audit—spike detection, cross-country benchmarking, and upstream triangulation—and applies it to 115,494 German construction (Common Procurement Vocabulary, CPV, division 45) award lot records (2018–2023), benchmarked at population level against France, Italy, and Spain, and triangulated against Germany's eForms platform (Datenservice Öffentlicher Einkauf, DÖE). 13.8% of German records carry placeholder values—6–15× higher than the comparators at the strict < 2 EUR threshold. These originate before TED processing (20/20 sampled German records confirmed via XML; the software mechanism is hypothesized, not directly tested, §5.2), persist in the newer eForms standard (10.5% in DÖE, a different schema and period, with a new 0.00 EUR variant), and span all 42 CPV divisions in sampled DÖE exports. Because placeholders pass non-null checks, they silently enter value-dependent analyses: in the seven-indicator framework, used as the audit instrument, they compromise two indicators directly, cut composite coverage, and change a confounder effect size by 42% in a sensitivity check. Before detection, 92% of top-ranked records owed their rank to placeholder values. Contamination spans all four markets yet concentrates in Germany; the audit transfers to any TED field and member state. Lower rates in Italy and France suggest input validation could reduce it at source, though those interfaces were not tested.


## ALT 2

These indicator-based approaches have achieved considerable policy influence. The DIGIWHIST project's Corruption Risk Index (CRI) underpins the OpenTender.eu platform, which covers procurement data from 35 European jurisdictions and is cited by anti-corruption organizations, investigative journalists, and the European Court of Auditors (ECA, 2023). The FOPPA database (Potin et al., 2023) provides a comprehensive open procurement dataset, while the European Commission's Single Market Scoreboard offers EU-wide performance assessments based on TED data (European Commission, 2023). The implicit assumption in all these analyses is that the underlying data fields are sufficiently reliable to support the derived indicators.


## ALT 3

This paper demonstrates that this assumption fails in a specific and insidious way. When a data field contains no value, standard analytical pipelines handle the resulting null correctly—by excluding, imputing, or flagging the record. But when a field contains a *placeholder* value that mimics a genuine entry, it passes all standard non-null checks—the standard quality gate in large-scale procurement analytics—and silently enters any downstream computation that uses the field directly. The contamination is "silent" not because placeholders are hard to spot manually (a histogram reveals them instantly) but because automated pipelines that check only for non-null status never flag them. This study shows that 13.8% of German construction procurement lot records (Common Procurement Vocabulary [CPV] division 45, N = 115,494; one record per awarded lot, §3.1) in TED contain such placeholder values in the contract value field—predominantly 0.01 EUR or 1.00 EUR. Population-level analysis of the three largest comparator markets reveals that placeholder contamination is not uniquely German but present across all four of the largest EU construction markets, albeit at very different rates: France shows 2.2% (N = 149,228), Spain 1.6% (N = 8,182), and Italy 0.9% (N = 9,096) at the strict < 2 EUR threshold capturing the bimodal 0.01/1.00 spike. At this threshold, Germany's rate is 6–15× higher than any comparator. For the sampled German 0.01 EUR records, XML-level verification confirms that the placeholder value was already present in the national submission, not inserted by TED's processing pipeline.


## ALT 4

The danger of silent contamination is that it is invisible until actively diagnosed. In the study's own integrity scoring framework, the problem emerged only after observing that 46 of the 50 top-scoring records (92%) carried placeholder values, and that their place in that list was driven by the fabricated value rather than by their process indicators alone (Section 4.6). A simple value filter resolves the issue once identified—but the identification itself requires systematic auditing. While prior work has repeatedly flagged TED's data quality as problematic (Prier et al., 2018; Potin et al., 2023), no study has moved from general concern to specific diagnosis: identifying the failure mechanism, quantifying its prevalence, and tracing its downstream effects.


## ALT 5

This paper makes three contributions. The first is methodological: a transferable three-stage audit for detecting silent data contamination in administrative databases—(1) distributional spike detection within fields, (2) cross-country benchmarking to establish whether anomalies are system-wide or country-specific, and (3) upstream triangulation against national source systems to determine artifact origin. Applying this audit yields the second contribution, an empirical one: a data quality failure affecting 13.8% of German TED records—6–15× higher than France, Italy, or Spain—also present in the newer eForms standard (10.5% in the Datenservice Öffentlicher Einkauf [DÖE], a different schema and period, with a new 0.00 EUR variant) and, in the DÖE upstream data, spanning all 42 CPV divisions. The third contribution traces the downstream cost: a cascade analysis showing how placeholder values silently compromise two integrity indicators directly, reduce composite score reliability, and shift confounder effect sizes by 42%—consequences that would remain undetected without the audit.


## ALT 6

**Integrity indicators in procurement.** The conceptual foundation for statistical integrity indicators in public procurement was established by Fazekas, Tóth, and King (2016), who developed a set of "red flag" indicators based on process characteristics observable in administrative data. This approach was scaled to 35 European countries through the DIGIWHIST project, which produced the Corruption Risk Index (CRI)—a composite index combining single-bidder rates, procedure types, decision periods, and other process variables (Fazekas & Kocsis, 2020). The CRI methodology relies on equal weighting of binary or normalized indicators, an approach adopted in this study. Subsequent work by Decarolis, Fisman, Pinotti, and Vannutelli (2020) applied similar indicators to Italian procurement, demonstrating associations between indicator scores and subsequent judicial investigations. The OECD's Government at a Glance series (OECD, 2023) and Charron, Dijkstra, and Lapuente's European Quality of Government Index (2015) both incorporate procurement-derived metrics, reinforcing the policy relevance of indicator-based approaches.


## ALT 7

**Data quality in procurement research.** Despite the growing influence of these approaches, the data quality of the underlying TED records has received limited systematic attention. Prier, Prysmakova, and McCue (2018) provided the most comprehensive early assessment of TED CSV data, documenting pervasive completeness and consistency issues and concluding that the data "should be approached with an abundance of caution"—but their analysis focused on missing values and structural inconsistencies, not on the presence of systematically entered placeholder amounts. The FOPPA database documentation (Potin et al., 2023) goes furthest in acknowledging the problem's contours: contract prices are "missing in 31% of the lots" and "the prices indicated in the rest of the lots are known to be unreliable, as mentioned in several reports on TED data quality"—but does not investigate *why* they are unreliable or identify fixed nominal amounts as a specific failure mode. The European Court of Auditors' Special Report 28/2023 identified structural deficiencies in e-procurement implementation across member states but focused on process compliance rather than data field reliability. The OECD's Methodology for Assessing Procurement Systems (MAPS, 2018) provides a framework for evaluating procurement system quality, including data integrity, but focuses on institutional assessments rather than field-level statistical auditing.


## ALT 8

TED records identify contracting authorities and suppliers through free-text name fields with substantial variation in spelling and formatting. A two-stage entity resolution algorithm is applied: normalization (lowercasing, legal suffix stripping, Unicode standardization) followed by fuzzy string matching (rapidfuzz library, `token_sort_ratio`, threshold = 85). This reduces 8,046 unique buyer names to 4,902 canonical entities (39.1% reduction) and 38,541 supplier names to 23,198 entities (39.8% reduction). Manual validation of 100 randomly sampled merge pairs yields 86% precision (Wilson 95% CI [77.9%, 91.5%]). Full methodological details, error analysis, and threshold sensitivity results are reported in Appendix D.


## ALT 9

Seven integrity indicators are constructed following the DIGIWHIST methodology (Fazekas & Kocsis, 2020), with modifications for temporal normalization and entity resolution. Each indicator produces a score between 0 (no anomaly signal) and 1 (maximum anomaly signal). The composite integrity score is the equally weighted arithmetic mean of all computable indicators, following DIGIWHIST's approach of avoiding subjective weighting schemes. Equal weighting is adopted as a convention rather than a validated choice—Fazekas and Kocsis (2020) describe the CRI as "a simple arithmetic average of its components"—and Section 4.9 reports how sensitive the composite ranking is to it, in particular to the inclusion of the value-dependent indicators.


## ALT 10

The framework starts from the eight-indicator DIGIWHIST scheme and reduces it to seven by merging two redundant indicators, as summarized below. The original index positions are retained as computational identifiers (e.g., ind_8) to preserve consistency with the released code, configuration files, and replication data; consequently there is no separate indicator labeled ind_7 in this scheme.


## ALT 11

| Original DIGIWHIST scheme | This framework (7 indicators) |


## ALT 12

| Indicator 1 — single bidder | ind_1 single bidder |


## ALT 13

| Indicator 2 — short decision period | ind_2 short deadline |


## ALT 14

| Indicator 3 — procedure type + Indicator 7 — no call for tenders | ind_3 procedure transparency (merged via max) |


## ALT 15

| Indicator 4 — repeat winner | ind_4 repeat winner |


## ALT 16

| Indicator 5 — price anomaly | ind_5 price anomaly |


## ALT 17

| Indicator 6 — contract splitting | ind_6 contract splitting |


## ALT 18

| Indicator 8 — contract amendments | ind_8 contract amendments (label retained) |


## ALT 19

5. **Price anomaly** (ind_5): Z-score of log-transformed contract value within CPV group and half-year cohort. This is *not* a Benford's-Law test: Benford's Law examines the frequency distribution of leading digits across many values, whereas this indicator measures whether a *single* contract's value is an outlier relative to the distribution of comparable contracts—specifically, the standardized deviation of log(VALUE_EURO) from the mean of its CPV-group × half-year cohort, so that both unusually high and unusually low values (including near-zero placeholders) produce extreme scores. The contract value thus enters directly as the quantity being assessed, which is precisely why a fabricated placeholder value distorts this indicator (Section 4.5). In the initial specification (v1.0), all non-null VALUE_EURO values entered the computation. The placeholder filter (VALUE_EURO < 100 EUR → NaN) was introduced in scoring v1.2 as a direct consequence of the findings reported in Section 4; see Section 4.5 for the cascade analysis motivating this change.


## ALT 20

To determine whether these values originate from national e-procurement systems (input artifact) or from TED's data processing pipeline (export artifact), a stratified random sample of 20 records was drawn with VALUE_EURO = 0.01, stratified by award year. For each record, the original TED XML notice was retrieved via the TED API and its `VAL_TOTAL` field was inspected. In all 20 cases, the XML source already contained the 0.01 value, confirming that for these records the value was present in the submitting national system rather than inserted by TED's export pipeline (Table 2). The exact 95% confidence interval (Clopper-Pearson, chosen for its conservative coverage at small n) for the input-artifact proportion is [83.2%, 100.0%]. A robustness check excluding the five records from a single dominant buyer (Stadt Leipzig) yielded identical results on the remaining 15 (15/15 input artifact, CI [77.3%, 100%]).


## ALT 21

**Direct pathway 1 (indicator 5, price anomaly):** Records with VALUE_EURO < 100 EUR are excluded from Z-score computation and scored as NaN. This is the correct response—a placeholder value cannot be meaningfully compared to genuine contract values. However, it reduces indicator coverage for affected records, lowering the reliability of their composite scores.


## ALT 22

**Direct pathway 2 (indicator 6, contract splitting):** The splitting algorithm searches for clusters of contracts from the same buyer that sum to near the EU threshold. Placeholder values of 0.01 EUR contribute negligibly to cluster sums, causing these records to score 0 regardless of whether genuine splitting occurred. This produces systematic false negatives for the 13.8% of all records affected (16.5% of records with non-null values).


## ALT 23

**Coverage effect (composite score):** When indicator 5 returns NaN for placeholder records, the composite score is computed from fewer indicators—six instead of seven. This reduces the reliability of the composite score for 13.8% of all records without producing any visible error. The coverage effect is not a contamination of indicator values but a silent degradation of score quality that affects ranking-based analyses.


## ALT 24

The value-independent indicators are nonetheless also high within this top-50 selection (single bidder mean 0.920, repeat winner 0.929), which might appear to contradict Table 8, where placeholder and non-placeholder records show no global difference on these indicators (Cohen's d = −0.004 and −0.025). The resolution is conditioning on the upper tail, not a contradiction: among all open-procedure records, placeholder and non-placeholder records are nearly indistinguishable on single bidder (0.466 vs. 0.483) and repeat winner (0.466 vs. 0.472); the elevated values appear only in the top-50 subset (Table 9, conditioning panel). A reviewer offered the alternative reading that these records merited attention on process grounds alone and that ind_5 added noise rather than signal. A stratified permutation test asks what process profile the composite would select if the value channel carried no information about it: within strata of CPV group × half-year cohort × missingness pattern, the two value-dependent indicators and the placeholder flag were permuted jointly across records (1,000 draws, seed 20260909, process indicators fixed; 313 single-record strata, holding 9 of the 46 placeholder records, could not be permuted and stay anchored to their observed values, which makes the null resemble the observed configuration slightly more and thus works against rejecting it), the composite top 50 was reselected in each draw, and the value-free retention of the selected placeholder records was recorded (a selection null). Every observed retention statistic lies inside the 2.5–97.5% interval of that null: 5 in the value-free top 50 against a null mean of 5.6 [2, 10], p = 0.97; 38 in the top 1% against 39.9 [35, 44], p = 0.56; median percentile 99.84 against 99.80 [99.73, 99.87], p = 0.37. The process profile of the 46 records is thus consistent with what a composite containing the process indicators selects under the null, whether or not the placeholder value carries information; the reviewer's reading can be neither confirmed nor refuted from the top-50 selection, and whether ind_5 adds valid signal outside the placeholder records is addressed in Section 4.9. What the selection does establish is narrower: without the value channel, 5 rather than 46 of these records are in the top 50, and because the composite weights all available indicators equally (§3.3), one inflated value-dependent indicator suffices for that shift. Whether ind_5 belongs in the composite, and at what weight, is the specification question of Section 4.9.


## ALT 25

This raises the question of whether the ind_4 collapse is specific to placeholder removal—which would constitute a placeholder-specific finding—or a generic sensitivity of frequency-based indicators to record deletion of this magnitude. The study tested this with two controls, each removing the same number of records (34,639) and recomputing the full pipeline. Random removal (100 iterations) collapsed ind_4 to the same degree (mean ρ = 0.012, SD 0.006); matched/fallback non-placeholder removal (15 iterations) likewise collapsed it (mean ρ = 0.003, SD 0.005). For the matched control, each removed record was matched to a placeholder record on buyer, year, CPV division, and procedure type, with progressive key relaxation where an exact cell was exhausted; exact matches accounted for 6,167 of 34,639 removed records and relaxed-key fallbacks for the remainder, so the control approximates rather than exactly reproduces the placeholder records' joint structure. The composite ranking under both controls was comparable to placeholder removal (random ρ = 0.773; matched ρ = 0.770; placeholder ρ = 0.736).


## ALT 26

The second analysis is external. The German bulk export of OpenTender.eu (DIGIWHIST / Government Transparency Institute; CC BY-NC-SA 4.0, used for validation only) publishes tender-level integrity indicators on a 0–100 scale on which 100 denotes no risk (a direction verified empirically on four criteria); of its six indicator types, multiple valid bids is never calculated in the German export (status INSUFFICIENT_DATA or absent). Matching on the Official Journal Supplement (OJS) notice reference links 96,814 of the 98,563 framework notices (98.2%; 90.3% in 2018 to 99.9% in 2022–2023; the unmatched remainder is discussed in §5.5). Table 14 reports the agreement, which is convergent validity against the published system computed on the same TED source, not ground truth. The answer to the reviewer's question is component-wise: the framework closely matches OpenTender's binary single-bidder (Cohen's kappa, κ = 0.909) and procedure-type (κ = 0.933) classifications—strong, not exact, agreement; the graded single-bidder scores correlate less closely (ρ = 0.50, Table 14)—only partly matches its call-for-tender flag (κ = 0.440; OpenTender flags 3,395 notices the framework does not), and does not replicate its decision-period indicator (ρ = −0.036), which takes a single middle value for 72% of calculated records and whose date basis is not exposed in the export. Neither of the two components that disagree consumes the contract value, so neither disagreement bears on the placeholder findings, which enter through ind_5, ind_6, composite coverage, and the value-matched confounder analysis (§4.5). At index level the two composites correlate only weakly (ρ = 0.25–0.34; top-5% overlap 0.42–0.52), as expected when each contains components the other lacks and one shared component does not agree; whether the framework improves or degrades measurement quality cannot be settled by this benchmark and remains open (§5.5).


## ALT 27

The scale of the problem is substantial: 13.8% of German construction procurement records in TED contain placeholder contract values, a rate 6–15× higher than France, Italy, or Spain at the strict < 2 EUR threshold. The contamination is strongly concentrated in German data but present in all four markets studied, rising over the TED study period (approximately 11% in 2018 to 18.5% in 2021–2023), also present in the newer eForms standard (10.5% in DÖE, a different schema and period, with a new 0.00 EUR variant), and—in the DÖE upstream data—appearing across all 42 CPV divisions. Because placeholder values pass standard non-null checks, they silently compromise any value-dependent analysis that uses the TED contract value field directly. Whether widely used systems inherit this contamination depends on their pipelines: the OpenTender.eu benchmark (Section 4.8) shows that in the established system's published export German placeholders appear not as amounts but as missing values, so the exposure falls on analyses that use the TED value fields directly and on any value-dependent indicator built on the CSV; the effect on other systems, such as the European Commission's Single Market Scoreboard, was not tested. In the study's own seven-indicator framework, the cascade is substantial: two indicators directly affected, composite score reliability reduced, and confounder effect sizes shifted by 42%. Before the audit method was applied, 46 of the framework's 50 top-scoring open-procedure records (92%) carried placeholder values, and their place in that list was placeholder-driven: without the value channel, 5 of the 46 remain. The framework is the vehicle for that audit, not its contribution: where it departs from the CRI core, it does so through indicators whose validity depends on field quality, and the sensitivity of its ranking to the value channel (Section 4.9) is itself part of the finding.


## ALT 28

Three validation gates were defined and committed to version control before data analysis. The protocol table below documents the pre-registered pass/fail criteria and is intentionally not part of the numbered results tables (Tables 1–14); the underlying results appear in Tables 2, 4, and 14.


## ALT 29




## ALT 30

## Figures


## ALT 31




## ALT 32

| # | Title | File | Status |


## ALT 33

|---|-------|------|--------|


## ALT 34

| F1 | Cascade Flowchart | paper/figures/fig1_cascade_flowchart.png | DONE |


## ALT 35

| F2 | Country Comparison Bar Plot | paper/figures/fig2_country_comparison.png | DONE |


## ALT 36

| F3 | Sector Comparison Bar Plot | paper/figures/fig3_sector_comparison.png | DONE |


## ALT 37

| F4 | Placeholder Rate Time Series | paper/figures/fig4_ph_timeseries.png | DONE |


## ALT 38




## ALT 39




## ALT 40

## Data Availability Statement


## ALT 41




## ALT 42

The TED CSV Bulk Download data is publicly available under CC BY 4.0 license from the EU Publications Office (https://data.europa.eu/data/datasets/ted-csv). DÖE data is available under dl-de/by-2-0 license from https://oeffentlichevergabe.de/api/notice-exports. The OpenTender.eu bulk export for Germany used in the benchmark of §4.8 (DIGIWHIST / Government Transparency Institute) is available under CC BY-NC-SA 4.0 from https://opentender.eu/de/download; it was used for validation only, is not redistributed, and its SHA-256 checksums are recorded in `data/checksums.sha256`. All analysis code, scoring configuration, entity resolution algorithms, validation scripts, and Jupyter notebooks are available at https://github.com/smarqart-hash/ted-procurement-data-quality (MIT License), archived on Zenodo (DOI: 10.5281/zenodo.19071393; https://zenodo.org/records/19071393). The repository is already public and will remain publicly available after publication. It includes SHA-256 checksums for raw data verification, a complete test suite (573 tests), and step-by-step reproduction instructions. Raw TED XML files can be retrieved via the TED API (https://docs.ted.europa.eu/api/latest/index.html; developer resources at https://ted.europa.eu/en/simap/developers-corner-for-reusers) using the notice IDs provided in the repository.


## ALT 43




## ALT 44

## Ethics Statement


## ALT 45




## ALT 46

This study analyzes publicly available administrative data on institutional procurement processes. No personal data of natural persons is included in the analysis. Entity resolution operates on organizational names (contracting authorities and companies), not individuals. The study was conducted in compliance with GDPR Article 6(1)(f) (legitimate interest). Names of individual public officials mentioned in procurement notices were excluded from all analyses and outputs.


## ALT 47




## ALT 48

## Author Contributions


## ALT 49




## ALT 50

Conceptualization: S.M.; Data curation: S.M.; Formal analysis: S.M.; Investigation: S.M.; Methodology: S.M.; Project administration: S.M.; Resources: S.M.; Software: S.M.; Validation: S.M.; Visualization: S.M.; Writing – original draft: S.M.; Writing – review & editing: S.M. (S.M. = Stefan Marquart, sole author; all roles Lead.)


## ALT 51




## ALT 52

## Funding


## ALT 53




## ALT 54

This research received no external funding.


## ALT 55




## ALT 56

## Use of AI-Assisted Tools


## ALT 57




## ALT 58

The author used Claude Code (Anthropic, Claude Opus) as an AI-assisted programming tool during data processing pipeline development, statistical analysis implementation, and test suite construction. All research design decisions, analytical interpretations, methodological choices, and conclusions are solely the author's responsibility. The AI tool was not used to generate text for the manuscript.


## ALT 59




## ALT 60

## Conflicts of Interest


## ALT 61




## ALT 62

The author declares no conflicts of interest.


## ALT 63




## ALT 64

## Supplementary Materials


## ALT 65




## ALT 66

- Analysis code: https://github.com/smarqart-hash/ted-procurement-data-quality (MIT License, archived on Zenodo: DOI 10.5281/zenodo.19071393, https://zenodo.org/records/19071393)


## ALT 67

- Scoring configuration: `config/scoring_v1.2.yaml`


## ALT 68

- Entity resolution validation data: `data/processed/er_validation_*_classified.csv`


## ALT 69

- Figure generation scripts: `paper/figures/fig*.py`


## ALT 70

- All review documents: `docs/review/`


## NEU 1

The Tenders Electronic Daily (TED) database is the primary source for EU procurement integrity research, yet its field-level quality is rarely audited for fixed nominal placeholders. Unlike nulls, placeholders (0.01 EUR instead of a blank) mimic genuine entries and silently contaminate them. This paper develops a three-stage field audit—spike detection, cross-country benchmarking, and upstream triangulation—and applies it to 115,494 German construction (Common Procurement Vocabulary, CPV, division 45) award lot records (2018–2023), benchmarked at population level against France, Italy, and Spain, and triangulated against Germany's eForms platform (Datenservice Öffentlicher Einkauf, DÖE). 13.8% of German records carry placeholder values—6–15× higher than the comparators at the strict < 2 EUR threshold. These originate before TED processing (20/20 sampled German records confirmed in the source notices; the software mechanism is hypothesized, not directly tested, §5.2), persist in the newer eForms standard (10.5% in DÖE, a different schema and period, with a new 0.00 EUR variant), and span all 42 CPV divisions in sampled DÖE exports. Because placeholders pass non-null checks, they silently enter value-dependent analyses: in the seven-indicator framework, used as the audit instrument, they compromise two indicators directly, cut composite coverage, and change a confounder effect size by 42% in a sensitivity check. Before detection, 46 of the 50 top-ranked records carried placeholder values. Contamination spans all four markets yet concentrates in Germany; the audit transfers to any TED field and member state. Lower rates in Italy and France suggest input validation could reduce it at source, though those interfaces were not tested.


## NEU 2

These indicator-based approaches have achieved considerable policy influence. The DIGIWHIST project's Corruption Risk Index (CRI) underpins the OpenTender.eu platform, which covers procurement data from 35 European jurisdictions and is cited by anti-corruption organizations, investigative journalists, and the European Court of Auditors (ECA, 2023). The FOPPA database (French Open Public Procurement Award notices; Potin et al., 2023) provides a comprehensive open procurement dataset, while the European Commission's Single Market Scoreboard offers EU-wide performance assessments based on TED data (European Commission, 2023). The implicit assumption in all these analyses is that the underlying data fields are sufficiently reliable to support the derived indicators.


## NEU 3

This paper demonstrates that this assumption fails in a specific and insidious way. When a data field contains no value, standard analytical pipelines handle the resulting null correctly—by excluding, imputing, or flagging the record. But when a field contains a *placeholder* value that mimics a genuine entry, it passes all standard non-null checks—the standard quality gate in large-scale procurement analytics—and silently enters any downstream computation that uses the field directly. The contamination is "silent" not because placeholders are hard to spot manually (a histogram reveals them instantly) but because automated pipelines that check only for non-null status never flag them. This study shows that 13.8% of German construction procurement lot records (Common Procurement Vocabulary [CPV] division 45, N = 115,494; one record per awarded lot, §3.1) in TED contain such placeholder values in the contract value field—predominantly 0.01 EUR or 1.00 EUR. Population-level analysis of the three largest comparator markets reveals that placeholder contamination is not uniquely German but present across all four of the largest EU construction markets, albeit at very different rates: France shows 2.2% (N = 149,228), Spain 1.6% (N = 8,182), and Italy 0.9% (N = 9,096) at the strict < 2 EUR threshold capturing the bimodal 0.01/1.00 spike. At this threshold, Germany's rate is 6–15× higher than any comparator. For the sampled German 0.01 EUR records, verification of the original notice in Extensible Markup Language (XML) confirms that the placeholder value was already present in the national submission, not inserted by TED's processing pipeline.


## NEU 4

The danger of silent contamination is that it is invisible until actively diagnosed. In the study's own integrity scoring framework, the problem emerged only after observing that 46 of the 50 top-scoring records (92%) carried placeholder values, and that for 41 of the 46 their place in that list depended on the fabricated value rather than on their process indicators alone (Section 4.6). A simple value filter resolves the issue once identified—but the identification itself requires systematic auditing. While prior work has repeatedly flagged TED's data quality as problematic (Prier et al., 2018; Potin et al., 2023), no study has moved from general concern to specific diagnosis: identifying the failure mechanism, quantifying its prevalence, and tracing its downstream effects.


## NEU 5

This paper makes three contributions. The first is methodological: a transferable three-stage audit for detecting silent data contamination in administrative databases—(1) distributional spike detection within fields, (2) cross-country benchmarking to establish whether anomalies are system-wide or country-specific, and (3) upstream triangulation against national source systems to determine artifact origin. Applying this audit yields the second contribution, an empirical one: a data quality failure affecting 13.8% of German TED records—6–15× higher than France, Italy, or Spain—also present in the newer eForms standard (10.5% in the Datenservice Öffentlicher Einkauf [DÖE], a different schema and period, with a new 0.00 EUR variant) and, in the DÖE upstream data, spanning all 42 CPV divisions. The third contribution traces the downstream cost: a cascade analysis showing how placeholder values silently compromise two integrity indicators directly, change composite coverage and weighting, and shift confounder effect sizes by 42%—consequences that would remain undetected without the audit.


## NEU 6

**Integrity indicators in procurement.** The conceptual foundation for statistical integrity indicators in public procurement was established by Fazekas, Tóth, and King (2016), who developed a set of "red flag" indicators based on process characteristics observable in administrative data. This approach was scaled to 35 European countries through the DIGIWHIST project, which produced the Corruption Risk Index (CRI)—a composite index combining single-bidder rates, procedure types, decision periods, and other process variables (Fazekas & Kocsis, 2020). The CRI methodology relies on equal weighting of binary or normalized indicators, an approach adopted in this study. Subsequent work by Decarolis, Fisman, Pinotti, and Vannutelli (2020) applied similar indicators to Italian procurement, demonstrating associations between indicator scores and subsequent judicial investigations. The Organisation for Economic Co-operation and Development's (OECD) Government at a Glance series (OECD, 2023) and Charron, Dijkstra, and Lapuente's European Quality of Government Index (2015) both incorporate procurement-derived metrics, reinforcing the policy relevance of indicator-based approaches.


## NEU 7

**Data quality in procurement research.** Despite the growing influence of these approaches, the data quality of the underlying TED records has received limited systematic attention. Prier, Prysmakova, and McCue (2018) provided the most comprehensive early assessment of TED comma-separated values (CSV) data, documenting pervasive completeness and consistency issues and concluding that the data "should be approached with an abundance of caution"—but their analysis focused on missing values and structural inconsistencies, not on the presence of systematically entered placeholder amounts. The FOPPA database documentation (Potin et al., 2023) goes furthest in acknowledging the problem's contours: contract prices are "missing in 31% of the lots" and "the prices indicated in the rest of the lots are known to be unreliable, as mentioned in several reports on TED data quality"—but does not investigate *why* they are unreliable or identify fixed nominal amounts as a specific failure mode. The European Court of Auditors' Special Report 28/2023 identified structural deficiencies in e-procurement implementation across member states but focused on process compliance rather than data field reliability. The OECD's Methodology for Assessing Procurement Systems (MAPS, 2018) provides a framework for evaluating procurement system quality, including data integrity, but focuses on institutional assessments rather than field-level statistical auditing.


## NEU 8

TED records identify contracting authorities and suppliers through free-text name fields with substantial variation in spelling and formatting. A two-stage entity resolution algorithm is applied: normalization (lowercasing, legal suffix stripping, Unicode standardization) followed by fuzzy string matching (rapidfuzz library, `token_sort_ratio`, threshold = 85). This reduces 8,046 unique buyer names to 4,902 canonical entities (39.1% reduction) and 38,541 supplier names to 23,198 entities (39.8% reduction). Manual validation of 100 randomly sampled merge pairs yields 86% precision (Wilson 95% confidence interval, CI, [77.9%, 91.5%]). Full methodological details, error analysis, and threshold sensitivity results are reported in Appendix D.


## NEU 9

Seven integrity indicators are constructed following the DIGIWHIST methodology (Fazekas & Kocsis, 2020) for the components shared with the CRI, extended by three indicators that the CRI does not contain, with modifications for temporal normalization and entity resolution. Each indicator produces a score between 0 (no anomaly signal) and 1 (maximum anomaly signal). The composite integrity score is the equally weighted arithmetic mean of all computable indicators, following DIGIWHIST's approach of avoiding subjective weighting schemes. Equal weighting is adopted as a convention rather than a validated choice—Fazekas and Kocsis (2020) describe the CRI as "a simple arithmetic average of its components"—and Section 4.9 reports how sensitive the composite ranking is to it, in particular to the inclusion of the value-dependent indicators.


## NEU 10

The framework was designed as an eight-indicator scheme and reduced to seven by merging two redundant indicators, as summarized below. Four of the eight components re-implement CRI red flags (single bidder, decision period, procedure type, no call for tenders), one corresponds to the contract-modification indicator of the OpenTender deployment (contract amendments), and three are extensions that the CRI does not contain (repeat winner, price anomaly, contract splitting; §4.8, Table 12). The original index positions are retained as computational identifiers (e.g., ind_8) to preserve consistency with the released code, configuration files, and replication data; consequently there is no separate indicator labeled ind_7 in this scheme.


## NEU 11

| Original eight-indicator design (origin) | This framework (7 indicators) |


## NEU 12

| Indicator 1 — single bidder (CRI) | ind_1 single bidder |


## NEU 13

| Indicator 2 — short decision period (CRI) | ind_2 short deadline |


## NEU 14

| Indicator 3 — procedure type + Indicator 7 — no call for tenders (CRI) | ind_3 procedure transparency (merged via max) |


## NEU 15

| Indicator 4 — repeat winner (extension) | ind_4 repeat winner |


## NEU 16

| Indicator 5 — price anomaly (extension, value-based) | ind_5 price anomaly |


## NEU 17

| Indicator 6 — contract splitting (extension, value-based) | ind_6 contract splitting |


## NEU 18

| Indicator 8 — contract amendments (OpenTender contract modification) | ind_8 contract amendments (label retained) |


## NEU 19

5. **Price anomaly** (ind_5): Z-score of log-transformed contract value within CPV group and half-year cohort. This is *not* a Benford's-Law test: Benford's Law examines the frequency distribution of leading digits across many values, whereas this indicator measures whether a *single* contract's value is an outlier relative to the distribution of comparable contracts—specifically, the standardized deviation of log(VALUE_EURO) from the mean of its CPV-group × half-year cohort, so that both unusually high and unusually low values (including near-zero placeholders) produce extreme scores. The contract value thus enters directly as the quantity being assessed, which is precisely why a fabricated placeholder value distorts this indicator (Section 4.5). In the initial specification (v1.0), all non-null VALUE_EURO values entered the computation. The placeholder filter (VALUE_EURO < 100 EUR → not-a-number, NaN) was introduced in scoring v1.2 as a direct consequence of the findings reported in Section 4; see Section 4.5 for the cascade analysis motivating this change.


## NEU 20

To determine whether these values originate from national e-procurement systems (input artifact) or from TED's data processing pipeline (export artifact), a stratified random sample of 20 records was drawn with VALUE_EURO = 0.01, stratified by award year. For each record, the original TED XML notice was retrieved via the TED application programming interface (API) and its `VAL_TOTAL` field was inspected. In all 20 cases, the XML source already contained the 0.01 value, confirming that for these records the value was present in the submitting national system rather than inserted by TED's export pipeline (Table 2). The exact 95% confidence interval (Clopper-Pearson, chosen for its conservative coverage at small n) for the input-artifact proportion is [83.2%, 100.0%]. A robustness check excluding the five records from a single dominant buyer (Stadt Leipzig) yielded identical results on the remaining 15 (15/15 input artifact, CI [77.3%, 100%]).


## NEU 21

**Direct pathway 1 (indicator 5, price anomaly):** Records with VALUE_EURO < 100 EUR are excluded from Z-score computation and scored as NaN. This is the correct response—a placeholder value cannot be meaningfully compared to genuine contract values. However, it reduces indicator coverage for affected records, so their composite scores rest on fewer indicators.


## NEU 22

**Direct pathway 2 (indicator 6, contract splitting):** The splitting algorithm searches for clusters of contracts from the same buyer that sum to near the EU threshold. In scoring v1.2 the placeholder filter excludes these records from the cluster computation and their score remains 0; in scoring v1.1 they entered the cluster sums with negligible weight and likewise scored 0. Either way, splitting cannot be assessed for the 13.8% of all records affected (16.5% of records with non-null values), whether or not it occurred.


## NEU 23

**Coverage effect (composite score):** When indicator 5 returns NaN for placeholder records, the composite score is computed from fewer indicators—six instead of seven. For these records (13.8% of all lot records; 14.6% of scored notices) the composite therefore rests on fewer indicators and different effective weights, without any visible error. The coverage effect is not a contamination of indicator values but a silent change in what the score measures, which affects ranking-based analyses; whether it lowers measurement quality cannot be established without an external criterion (§4.9, §5.5).


## NEU 24

The value-independent indicators are nonetheless also high within this top-50 selection (single bidder mean 0.920, repeat winner 0.929), which might appear to contradict Table 8, where placeholder and non-placeholder records show no global difference on these indicators (Cohen's d = −0.004 and −0.025). The resolution is conditioning on the upper tail, not a contradiction: among all open-procedure records, placeholder and non-placeholder records are nearly indistinguishable on single bidder (0.466 vs. 0.483) and repeat winner (0.466 vs. 0.472); the elevated values appear only in the top-50 subset (Table 9, conditioning panel). A reviewer offered the alternative reading that these records merited attention on process grounds alone and that ind_5 added noise rather than signal. A stratified permutation test asks what process profile the composite would select if the value channel carried no information about it: within strata of CPV group × half-year cohort × missingness pattern, the two value-dependent indicators and the placeholder flag were permuted jointly across records (1,000 draws, seed 20260909, process indicators fixed; 313 single-record strata, holding nine placeholder records but none of the 46 top-50 records, could not be permuted and stay anchored to their observed values; the anchoring therefore does not touch the retention statistics directly and, by keeping the null closer to the observed configuration, works against rejecting it), the composite top 50 was reselected in each draw, and the value-free retention of the selected placeholder records was recorded (a selection null). Every observed retention statistic lies inside the 2.5–97.5% interval of that null: 5 in the value-free top 50 against a null mean of 5.6 [2, 10], p = 0.97; 38 in the top 1% against 39.9 [35, 44], p = 0.56; median percentile 99.84 against 99.80 [99.73, 99.87], p = 0.37. The process profile of the 46 records is thus consistent with what a composite containing the process indicators selects under the null, whether or not the placeholder value carries information; the reviewer's reading can be neither confirmed nor refuted from the top-50 selection, and whether ind_5 adds valid signal outside the placeholder records is addressed in Section 4.9. What the selection does establish is narrower: without the value channel, 5 rather than 46 of these records are in the top 50, and because the composite weights all available indicators equally (§3.3), one inflated value-dependent indicator suffices for that shift. Whether ind_5 belongs in the composite, and at what weight, is the specification question of Section 4.9.


## NEU 25

This raises the question of whether the ind_4 collapse is specific to placeholder removal—which would constitute a placeholder-specific finding—or a generic sensitivity of frequency-based indicators to record deletion of this magnitude. The study tested this with two controls, each removing the same number of records (34,639) and recomputing the full pipeline. Random removal (100 iterations) collapsed ind_4 to the same degree (mean ρ = 0.012, standard deviation, SD, 0.006); matched/fallback non-placeholder removal (15 iterations) likewise collapsed it (mean ρ = 0.003, SD 0.005). For the matched control, each removed record was matched to a placeholder record on buyer, year, CPV division, and procedure type, with progressive key relaxation where an exact cell was exhausted; exact matches accounted for 6,167 of 34,639 removed records and relaxed-key fallbacks for the remainder, so the control approximates rather than exactly reproduces the placeholder records' joint structure. The composite ranking under both controls was comparable to placeholder removal (random ρ = 0.773; matched ρ = 0.770; placeholder ρ = 0.736).


## NEU 26

The second analysis is external. The German bulk export of OpenTender.eu (DIGIWHIST / Government Transparency Institute; CC BY-NC-SA 4.0, used for validation only) publishes tender-level integrity indicators on a 0–100 scale on which 100 denotes no risk (a direction verified empirically on four criteria); of its six indicator types, multiple valid bids is never calculated in the German export (status INSUFFICIENT_DATA or absent). Matching on the Official Journal Supplement (OJS) notice reference links 96,814 of the 98,563 framework notices (98.2%; 90.3% in 2018 to 99.9% in 2022–2023; the unmatched remainder is discussed in §5.5). Table 14 reports the agreement, which is convergent validity against the published system computed on the same TED source, not ground truth. The answer to the reviewer's question is component-wise: the framework closely matches OpenTender's binary single-bidder (Cohen's kappa, κ = 0.909) and procedure-type (κ = 0.933) classifications—strong, not exact, agreement; the graded single-bidder scores correlate less closely (ρ = 0.50, Table 14)—only partly matches its call-for-tender flag (κ = 0.440; OpenTender flags 3,395 notices the framework does not), and does not replicate its decision-period indicator (ρ = −0.036), which takes a single middle value for 72% of calculated records and whose date basis is not exposed in the export. Neither of the two components that disagree consumes the contract value, so neither disagreement bears on the placeholder findings, which enter through ind_5, ind_6, composite coverage, and the value-matched confounder analysis (§4.5). At index level, OpenTender's four-component mean and the framework's composites correlate only weakly (ρ = 0.25–0.34; top-5% overlap 0.42–0.52), as expected when each contains components the other lacks and one shared component does not agree; whether the framework improves or degrades measurement quality cannot be settled by this benchmark and remains open (§5.5).


## NEU 27

The scale of the problem is substantial: 13.8% of German construction procurement records in TED contain placeholder contract values, a rate 6–15× higher than France, Italy, or Spain at the strict < 2 EUR threshold. The contamination is strongly concentrated in German data but present in all four markets studied, rising over the TED study period (approximately 11% in 2018 to 18.5% in 2021–2023), also present in the newer eForms standard (10.5% in DÖE, a different schema and period, with a new 0.00 EUR variant), and—in the DÖE upstream data—appearing across all 42 CPV divisions. Because placeholder values pass standard non-null checks, they silently compromise any value-dependent analysis that uses the TED contract value field directly. Whether widely used systems inherit this contamination depends on their pipelines: the OpenTender.eu benchmark (Section 4.8) shows that in the established system's published export German placeholders appear not as amounts but as missing values, so the exposure falls on analyses that use the TED value fields directly and on any value-dependent indicator built on the CSV; the effect on other systems, such as the European Commission's Single Market Scoreboard, was not tested. In the study's own seven-indicator framework, the cascade is substantial: two indicators directly affected, composite coverage and weighting changed, and confounder effect sizes shifted by 42%. Before the audit method was applied, 46 of the framework's 50 top-scoring open-procedure records (92%) carried placeholder values, and their place in that list was placeholder-driven: without the value channel, 5 of the 46 remain. The framework is the vehicle for that audit, not its contribution: where it departs from the CRI core, it does so through indicators whose validity depends on field quality, and the sensitivity of its ranking to the value channel (Section 4.9) is itself part of the finding.


## NEU 28

## Data Availability Statement


## NEU 29




## NEU 30

The TED CSV Bulk Download data is publicly available under CC BY 4.0 license from the EU Publications Office (https://data.europa.eu/data/datasets/ted-csv). DÖE data is available under dl-de/by-2-0 license from https://oeffentlichevergabe.de/api/notice-exports. The OpenTender.eu bulk export for Germany used in the benchmark of §4.8 (DIGIWHIST / Government Transparency Institute) is available under CC BY-NC-SA 4.0 from https://opentender.eu/de/download; it was used for validation only, is not redistributed, and its SHA-256 checksums are recorded in `data/checksums.sha256`. All analysis code, scoring configuration, entity resolution algorithms, validation scripts, and Jupyter notebooks are available at https://github.com/smarqart-hash/ted-procurement-data-quality (MIT License), archived on Zenodo (DOI: 10.5281/zenodo.19071393; https://zenodo.org/records/19071393). The repository is already public and will remain publicly available after publication. It includes SHA-256 checksums for raw data verification, a complete test suite (573 tests), and step-by-step reproduction instructions. Raw TED XML files can be retrieved via the TED API (https://docs.ted.europa.eu/api/latest/index.html; developer resources at https://ted.europa.eu/en/simap/developers-corner-for-reusers) using the notice IDs provided in the repository.


## NEU 31




## NEU 32

## Ethics Statement


## NEU 33




## NEU 34

This study analyzes publicly available administrative data on institutional procurement processes. No personal data of natural persons is included in the analysis. Entity resolution operates on organizational names (contracting authorities and companies), not individuals. The study was conducted in compliance with GDPR Article 6(1)(f) (legitimate interest). Names of individual public officials mentioned in procurement notices were excluded from all analyses and outputs.


## NEU 35




## NEU 36

## Author Contributions


## NEU 37




## NEU 38

Conceptualization: S.M.; Data curation: S.M.; Formal analysis: S.M.; Investigation: S.M.; Methodology: S.M.; Project administration: S.M.; Resources: S.M.; Software: S.M.; Validation: S.M.; Visualization: S.M.; Writing – original draft: S.M.; Writing – review & editing: S.M. (S.M. = Stefan Marquart, sole author; all roles Lead.)


## NEU 39




## NEU 40

## Funding


## NEU 41




## NEU 42

This research received no external funding.


## NEU 43




## NEU 44

## Use of AI-Assisted Tools


## NEU 45




## NEU 46

The author used Claude Code (Anthropic) as an AI-assisted tool for data-pipeline development, statistical analysis implementation, test construction, and for drafting and editing manuscript text under the author's direction. All research design decisions, analytical interpretations, methodological choices, and conclusions are the author's responsibility; the author verified all content, figures, and numerical statements against the underlying analyses.


## NEU 47




## NEU 48

## Conflicts of Interest


## NEU 49




## NEU 50

The author declares no conflicts of interest.


## NEU 51




## NEU 52

## Supplementary Materials


## NEU 53




## NEU 54

- Analysis code: https://github.com/smarqart-hash/ted-procurement-data-quality (MIT License, archived on Zenodo: DOI 10.5281/zenodo.19071393, https://zenodo.org/records/19071393)


## NEU 55

- Scoring configuration: `config/scoring_v1.2.yaml`


## NEU 56

- Entity resolution validation data: `data/processed/er_validation_*_classified.csv`


## NEU 57

- Figure generation scripts: `paper/figures/fig*.py`


## NEU 58

- All review documents: `docs/review/`


## NEU 59




## NEU 60

---


## NEU 61




## NEU 62

Three validation gates were defined and committed to version control before data analysis. The protocol table below documents the pre-registered pass/fail criteria and is intentionally not part of the numbered results tables (Tables 1–16); the underlying results appear in Tables 2, 4, and 16.
