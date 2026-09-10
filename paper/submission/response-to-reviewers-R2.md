# Response to Reviewers — DAP-2026-0083.R1

**Manuscript:** Silent Placeholder Contamination in EU Procurement Data: A Field-Level Audit of TED Contract Values
**Author:** Stefan Marquart
**Decision:** Minor Revisions (9 September 2026)

---

Dear Dr. Opeyemi and Reviewers,

Thank you for the second round of review. Reviewer 2 is satisfied with the previous revision; Reviewer 1 asks for consistent definition of abbreviations; Reviewer 3 raises two substantive points about the price-anomaly indicator (ind_5) and about the framework's relation to the DIGIWHIST Corruption Risk Index (CRI). The author is grateful for Reviewer 3's comments in particular: both points sharpen the paper's argument rather than weaken it, and both are now addressed with new analyses and, where the previous version overstated, with explicit corrections.

The most consequential changes are: (1) §4.6 now concedes at the outset that an extreme ind_5 score for a fabricated value is an analytic consequence of the indicator's definition, and reports the reach of that effect on a value-free composite and against a selection-corrected permutation null; (2) a new §4.9 compares four composite specifications on clean data and states the paper's position on ind_5 and equal weighting; (3) §4.8 adds an internal convergence analysis with a Shapley attribution and an external benchmark against the published OpenTender.eu integrity indicators for Germany (new Table 14), including a direct test of whether the established system ingests the placeholder values; (4) a candid paragraph in §4.8 states where the paper's added value lies relative to the CRI. Two statements of the previous version are corrected as a result and disclosed below (§4.6 "1 of 46" and §5.5 "existing systems ... exposed"), together with one reference correction. Because both corrections arose from the same mechanism—a figure that depended on the contaminated value field without that dependence being visible—the author additionally re-derived every headline figure of the manuscript from its source script and checked each for such a dependence; all headline values reproduced, and three attribution or reporting imprecisions found in that pass—one of them of the same kind as the two corrections—are corrected and listed below ("Additional verification").

The revised manuscript is longer than the previous version (body text approximately 10,760 → 12,970 words by whitespace count, excluding references and appendices; Data & Policy guideline approximately 8,000, stated as a guideline rather than a strict limit). The increase is confined to the sections that answer Reviewer 3 (§4.6, §4.8, §4.9, §5.5) and to the cross-references those answers require (§3.3, §5.3, §6). The author would gladly move the specification-variant and benchmark detail (§4.9 second paragraph, Tables 14–15 notes) to Supplementary Material if the editor prefers; the reviewer-facing statements would remain in the main text. The abstract remains within the 250-word limit and the Policy Significance Statement within 120 words.

All section references below refer to the revised manuscript.

---

## Summary of Changes

| Reviewer / Point | Issue | Change | Location |
|---|---|---|---|
| R1 | Define abbreviations at first occurrence in abstract and body | CPV and DÖE now expanded at first use in the abstract as well as in the body; CRI, TED, eForms, ECA, OPE, CAN and other abbreviations checked for first-use definition; "CRI" used consistently as the abbreviation of Corruption Risk Index | Abstract; §1–§4 |
| R2 | Satisfied | No change requested | — |
| R3.1a | Extreme ind_5 for placeholders is an analytic inevitability, not a discovery | Conceded explicitly; §4.6 now documents the *reach* of the guaranteed effect, not the effect itself | §4.6 ¶2 |
| R3.1b | Records may have merited attention on process grounds alone; ind_5 may add noise | Value-free five-indicator ranking (5/46 in top 50, 38/46 in top 1%) and stratified permutation test; reviewer's reading stated as neither confirmable nor refutable from the top-50 selection; previous "1 of 46" corrected | §4.6 ¶2–3; Table 9 |
| R3.1c | Does ind_5 belong in the composite; is equal weighting appropriate | New §4.9 with four specification variants on complete-case and full populations (Table 15); explicit position; new limitation | §3.3; §4.9; §5.5 "Composite weighting"; §5.3 |
| R3.2a | Only three CRI flags shared | Counting made consistent: three core process indicators plus contract modification shared; indicators beyond the three-indicator core named explicitly | §4.7, §4.8, Tables 12–13 |
| R3.2b | What do ind_4/ind_5/ind_6 add | Shapley attribution of the divergence from the CRI proxy (repeat winner largest driver, price anomaly second); candid paragraph "Where the added value lies" | §4.8 |
| R3.2c | No convergent/discriminant validity against an external benchmark; improves/replicates/degrades unclear | External benchmark against published OpenTender.eu indicators (98.2% match): component-wise answer; index-level correlation weak and the improves/degrades question stated as open | §4.8; Table 14; §5.5 |
| AE | Author contributions in CRediT format | Section rewritten as "Term: Initials" for 12 CRediT terms | Author Contributions |
| Self-correction 1 | §4.6 previously stated that only 1 of 46 placeholder records remains in the top 50 without ind_5 | The six-indicator composite behind that figure still contained ind_6, which used the placeholder value in scoring v1.1; replaced by the value-free five-indicator figure (5 of 46), with the reason stated | §4.6 ¶2; Table 9 |
| Self-correction 2 | §5.5 previously stated that existing systems are exposed wherever they ingest the TED value fields | Tested for OpenTender.eu and found not to hold in its published export (placeholders appear as missing, not as amounts); exposure now scoped to analyses that use the TED CSV value fields directly | §4.8; §5.5; §6 |
| Additional verification | Author-initiated re-derivation of all headline figures after the two corrections | All values reproduced; three imprecisions corrected: ρ = 0.995 attributed to the value-free core but computed on six indicators (value-free subsets now computed and reported); CEM matches on log-value quartiles, so the 42% shift combines composition and re-stratification (now stated); Appendix B gate G1 mixed thresholds for France (2.3% → 2.2%) and the DÖE Wilson interval lower bound was 9.7% instead of 9.6% | §4.5, §4.7, §4.8, §5.5, Table 7, Table 11, Appendix B, §4.3 |
| Citation correction | Open Contracting Partnership (2024) reference carried the title of the 2016 guide | Title and URL corrected to the 2024 guide ("Red flags in public procurement: A guide to using data to detect and mitigate risks") | References |

---

## Reviewer 1

**R1 — Ensure the abbreviated words in the abstract and the body of the study are defined at their first occurrence.**

*Response.* Thank you. The abstract is now self-contained: "Common Procurement Vocabulary (CPV)" and "Datenservice Öffentlicher Einkauf (DÖE)" are expanded at first use in the abstract, independently of their body definitions. In the body, every abbreviation was checked for definition at first occurrence (TED, CPV, DÖE, eForms, CRI, ECA, OPE, CAN, IS, XML); the Corruption Risk Index is now abbreviated consistently as "CRI" throughout. Two new abbreviations introduced in this revision (κ for Cohen's kappa; OJS for the Official Journal Supplement notice reference) are defined where they first appear.

*Change.* Abstract; §1–§4 (first-use definitions).

---

## Reviewer 2

**R2 — The author has addressed all the initial comments. I am satisfied with the revision.**

*Response.* Thank you. No further changes were requested; the additions made in response to Reviewer 3 do not alter the sections Reviewer 2 reviewed, beyond the cross-references noted above.

---

## Reviewer 3

**R3.1a — The price anomaly indicator (ind_5) is the standardized contract value; that fabricated values produce extreme ind_5 scores is an analytic inevitability that follows from the definition, not an empirical novelty. §4.6 documents what the formula guarantees rather than uncovering a latent property of the data.**

*Response.* The reviewer is right, and the manuscript now says so at the outset rather than presenting the mechanism as a finding. §4.6 states that an extreme price-anomaly score for a fabricated nominal value is "not an empirical discovery but an analytic consequence of the indicator's definition", and reframes what the section contributes: the *reach* of that guaranteed effect—how many records it moves, how far, and that no filter caught it. The previous wording ("the dominant driver") has been removed. The reviewer's further observation—that above-threshold-only publication, as in Germany, narrows the cohort distribution and places a nominal value even further from it—is correct and reinforces the point; it is consistent with the above-threshold limitation already stated in §5.5. The framing is consistent with the paper's overall claim, which is not that ind_5 behaves surprisingly but that a guaranteed distortion of this size passed the standard completeness checks and entered a published-style composite unnoticed.

*Change.* §4.6 ¶2 (rewritten).

**R3.1b — The final paragraph of §4.6 shows that records moved into the upper tail by ind_5 also carry high scores on the value-independent process indicators. A plausible interpretation is that these records merited attention on process grounds alone, and that ind_5 added noise rather than signal.**

*Response.* This alternative reading was tested directly rather than argued against, and the answer is budget-dependent. The open-procedure ranking was recomputed on a value-free composite of the five process indicators (excluding both value-dependent indicators, ind_5 and ind_6). Of the 46 placeholder records in the original top 50, 5 remain in the top 50, 14 in the top 100, and 38 in the top 500 and in the top 1% of 93,619 open-procedure notices (median rank percentile 99.84). The process indicators therefore carry these records into the upper percentile; the placeholder value carries them from there into the top 50. For a top-1% inspection budget the reviewer's reading holds; for the top-50 list the paper reported, it does not.

Whether the high process profile of these 46 records is a property of placeholder records or simply of having been selected by a composite that contains the process indicators was then tested with a stratified permutation null (1,000 draws; strata of CPV group × half-year cohort × missingness pattern; the value-dependent indicators and the placeholder flag permuted jointly, process indicators fixed, top 50 reselected in each draw). Every observed retention statistic lies inside the null interval (e.g., 5 in the value-free top 50 against a null mean of 5.6 [2, 10]; median percentile 99.84 against 99.80 [99.73, 99.87]). The manuscript therefore states that the process profile is consistent with what the composite selects under the null, and that the reviewer's reading can be neither confirmed nor refuted from the top-50 selection. What the selection does establish is narrower and is now stated as such: without the value channel, 5 rather than 46 of these records are in the top 50.

In preparing this analysis the author found that the figure reported in the previous version—"only 1 of the 46 placeholder records remains in the top 50" when ind_5 is removed—rested on a six-indicator composite that still contained contract splitting (ind_6), which in scoring v1.1 used the placeholder value and lies below the record's own process mean for 41 of the 46 records. That figure therefore carried the placeholder effect forward through ind_6 and understated process-based retention. It has been replaced by the value-free five-indicator figure, with the reason stated in §4.6 and in the Table 9 note. The author apologises for the imprecision and is grateful that the reviewer's question exposed it.

*Change.* §4.6 ¶2–3 (rewritten; value-free ranking; permutation null; correction disclosed); Table 9 caption and leave-one-out note.

**R3.1c — This raises the more fundamental question of whether ind_5 belongs in the composite at all, or at minimum whether equal weighting is appropriate when one indicator is mechanically linked to a raw input variable while the others capture procedural signals. A clearer engagement with the circularity of this argument is needed.**

*Response.* A new subsection, §4.9 "Composite Specification and the Value Channel", engages with this question on clean data (scoring v1.2, Table 15). Four specifications are compared: the published seven-indicator mean; six indicators without ind_5; five value-free indicators without ind_5 and ind_6; and a two-tier composite that averages a process dimension and a value dimension separately and combines them 50:50. Because the composite is the mean of the computable indicators and v1.2 sets ind_5 to NaN for placeholder records, the primary comparison uses the complete-case population (63,268 notices with all seven indicators computable, which contains no placeholders by construction); the full reliable population is reported for completeness with the caveat that weighting and missingness change together there. On clean records, removing ind_5 changes the ranking appreciably (Spearman ρ = 0.901 against the published composite; top-1% overlap 63%), ind_5 has low rank correlation with the process composite (ρ = 0.028), and it is the strictly highest single indicator for 6.5% of top-1% records. These results show how much the ranking depends on the specification, not which specification is right; no external criterion was available to validate any weighting, and this is now stated as a limitation ("Composite weighting", §5.5).

The manuscript now takes an explicit position. Retaining ind_5 reproduces the audited specification; it does not endorse its inclusion or equal weighting in operational risk screening. For screening use, the paper recommends reporting value-dependent indicators as a separate dimension alongside a process composite, so that a field-quality failure cannot silently re-rank a process-based list, and leaves the weighting question explicitly open. §3.3 now states that equal weighting is adopted as a convention (Fazekas and Kocsis, 2020, describe the CRI as "a simple arithmetic average of its components") and points to §4.9; §5.3 adds the methodological implication that value-dependent indicators are a distinct measurement class whose validity is bounded by the quality of the underlying field. The author did not re-estimate the paper's other results under an alternative composite, because the paper's contribution is the audit of the field, and the audited specification is the one whose contamination the paper documents.

*Change.* New §4.9 and Table 15; §3.3 (one sentence); §5.3 (new bullet); §5.5 (new limitation "Composite weighting").

**R3.2a — The mapping in Table 12 reveals that only 3 of the CRI red flags are shared between the two frameworks.**

*Response.* The count is now stated consistently throughout: the framework shares three core process indicators with the CRI (single bidder, decision period, and the merged procedure-transparency indicator, which covers the CRI components procedure type and no call for tenders) plus contract modification, which corresponds to the contract-modification indicator of the OpenTender deployment. The four indicators beyond the three-indicator core (contract amendments, repeat winner, contract splitting, price anomaly) are named explicitly where the divergence from the CRI proxy is decomposed (§4.8). The previous version used "three" in §4.7 and "four" in §4.8, which was confusing; the wording is now the same in §4.7, §4.8 and the Table 12–13 captions.

*Change.* §4.7, §4.8, Table 12–13 captions (wording aligned).

**R3.2b — If the core of the framework is built on three CRI components, the natural question is what the remaining indicators add; ind_5 introduces circularity concerns and ind_6 is acknowledged as producing a cascade artifact. The author should discuss more candidly where the added value lies relative to the CRI.**

*Response.* Two additions answer this. First, §4.8 now quantifies where the framework diverges from a documented CRI proxy: the three-indicator core correlates with the proxy at ρ = 0.967 (by construction, since the core re-implements CRI components; this is not validity evidence), and a Shapley attribution over all 24 orderings of the four indicators beyond the core identifies repeat winner (ind_4) as the largest driver of the divergence (−0.167) and price anomaly (ind_5) as the second-largest (−0.059), with contract splitting and contract amendments negligible in rank correlation (contract splitting matters only for top-5% overlap). These are signed contributions under an attribution convention, not intrinsic shares.

Second, a paragraph headed "Where the added value lies" states the contribution candidly: the framework is not offered as an improvement on the CRI; it is the vehicle for the audit, and the audit is the contribution. The indicators beyond the CRI core are exactly where the framework diverges from the established measure, and the two drivers of that divergence—repeat winner, which depends on name quality and is fragile to record deletion (§4.7), and price anomaly, which depends on the quality of the value field (§4.6, §4.9)—are data-quality findings rather than construct-validity findings; contract splitting adds the cascade artifact of Table 8. The conclusion has been aligned with this statement. The reviewer's observation that the circularity and cascade issues become central if the contribution rests on ind_5 and ind_6 is accepted; the manuscript now makes clear that the contribution rests on the audit, not on those indicators.

*Change.* §4.8 (internal convergence and Shapley attribution; "Where the added value lies"); §6.

**R3.2c — Without convergent or discriminant validity evidence against an external benchmark, the reader cannot determine whether the framework improves upon, merely replicates, or potentially degrades the measurement quality of the established CRI for the subset of indicators they share.**

*Response.* An external benchmark was added. The German bulk export of OpenTender.eu—the public deployment of the DIGIWHIST indicators—carries tender-level integrity indicators; matching on the OJS notice reference links 96,814 of the 98,563 framework notices (98.2%). The agreement is reported in a new Table 14 and is described as convergent validity against the published system computed on the same TED source, not as ground truth. The answer to the reviewer's question is component-wise: the framework closely matches OpenTender's binary single-bidder (κ = 0.909) and procedure-type (κ = 0.933) classifications (strong, not exact, agreement), only partly matches its call-for-tender flag (κ = 0.440; OpenTender flags 3,395 notices the framework does not), and does not replicate its decision-period indicator (ρ = −0.036), whose date basis is not exposed in the export. At index level the two composites correlate only weakly (ρ = 0.25–0.34), as expected when each contains components the other lacks and one shared component does not agree. To keep the reading of Table 14 from overstating either direction, the caption now describes the decision-period comparison as "not comparable" rather than "absent" (OpenTender's value is a single constant for 72% of calculated records), and §4.8 notes that neither of the two disagreeing components consumes the contract value, so neither disagreement bears on the placeholder findings. Whether the framework improves upon or degrades the established measure therefore cannot be settled by this benchmark; the manuscript says so in §4.8 and §5.5 rather than claiming more than the evidence supports. The reviewer also mentioned discriminant validity; the author must be candid that none is offered, because the data contain no criterion that a valid integrity score should be uncorrelated with, and §5.5 now states this explicitly.

The benchmark also allowed a direct test of a statement the previous version made without evidence—that existing systems are exposed to placeholder contamination "wherever they ingest the affected TED value fields" (§5.5). For OpenTender.eu this does not hold in its published export: for the 14,276 matched placeholder notices the final price is empty in 97.8% of cases, never equals the TED value and is never below 100 EUR, and the value-missing flag is set for 96.5% of placeholder notices against 1.4% of regular notices. The placeholder therefore surfaces in the established system as missingness, not as an amount; which processing step removes it is not visible from the export. §5.5 and §6 have been corrected accordingly: the documented exposure applies to analyses that compute value-dependent measures directly from the TED CSV value fields, and the effect on other systems (e.g., the Single Market Scoreboard) remains untested. The author reports this as a correction of the previous claim; it is consistent with the paper's thesis in that the fabricated value disappears rather than propagates, leaving only a transparency flag, but the earlier statement was made without evidence and is withdrawn.

The OpenTender.eu data (DIGIWHIST / Government Transparency Institute, CC BY-NC-SA 4.0) were used for validation only, are not redistributed, and are documented with checksums in the Data Availability Statement. One limitation is noted: on the OpenTender side, 2,917 award references in its 2023 export use an identifier format outside the OJS pattern and cannot be keyed to the TED CSV.

*Change.* §4.8 (external benchmark; placeholder ingestion); new Table 14; §5.5 (corrected and extended); §6; Data Availability Statement.

---

## Associate Editor

**AE — Author Contributions section in CRediT format (taxonomy term first, then initials).**

*Response.* The section has been rewritten in the requested format, listing the twelve CRediT terms declared in the submission system, each followed by the author's initials.

*Change.* Author Contributions.

---

## Additional verification following the two corrections

Both corrections disclosed above, and the ρ = 0.995 attribution found in the pass described here, arose from the same gap: a reported number depended on a specific computational choice—which indicator set, which value field, which matching covariates—without that dependence being recorded alongside the number ("1 of 46" through ind_6; "existing systems ... exposed" through an untested assumption about ingestion; ρ = 0.995 through an unlabelled indicator subset). The author therefore re-derived every headline figure of the manuscript from its source script and, for each, recorded which input fields it consumes and whether any of them is the contaminated field. Figures checked: 13.8% (15,983 of 115,494 records), the 6–15× cross-country ratio, the 42% CEM effect-size shift, 46 of 50 (92%), 20 of 20 XML-confirmed records, the DÖE rates (10.5% and 10.7%) and the 42 CPV divisions, and the rank-stability value ρ = 0.995. All headline values reproduced exactly from their derivation artifacts. The pass found no error in a headline figure, but three imprecisions in how figures were attributed or reported, corrected in this version:

- **ρ = 0.995 (§4.7, §4.8, §5.5, Table 11).** The value was computed on the six indicators excluding ind_4—a set that still contains the value-dependent ind_5 and ind_6—whereas the text attributed it to the value-free process core. The value-free subsets were computed separately with the same method: four value-free indicators ρ = 0.995, three process indicators ρ = 0.996. Table 11 now reports all three, and each text passage names the set behind its number. The conclusion is unchanged; the attribution was not supported by an artifact before.
- **42% CEM shift (§4.5, Table 7).** The confounder analysis matches on quartiles of log contract value, so every placeholder record falls into the lowest value quartile; the 42% shift therefore combines a composition effect with a re-stratification of that quartile. This is now stated, together with the fact that the two components are not separated.
- **Two reporting errors.** Appendix B (gate G1) listed the French comparator rate at the < 100 EUR threshold (2.3%) in a row otherwise at < 2 EUR (correct: 2.2%; Table 4 and all prose occurrences were already correct), and §4.3 reported the DÖE Wilson interval as [9.7%, 11.4%] where the lower bound is 9.6%.

## Citation correction

During the verification of the newly cited practitioner guidance (§4.9), the author found that the reference "Open Contracting Partnership (2024)" in the previous version carried the title and URL of the 2016 guide ("Red flags for integrity: A guide for analysis using open contracting data"), whereas the 2024 document cited is "Red flags in public procurement: A guide to using data to detect and mitigate risks". The reference entry has been corrected to the 2024 title and its published URL; the in-text citations are unchanged. No analytical claim depended on this entry.

*Change.* References.

---

The author thanks the Associate Editor and the reviewers for a review process that has improved the paper at each round, and remains available for any further clarification.

Stefan Marquart
