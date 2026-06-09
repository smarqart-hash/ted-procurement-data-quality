# Response to Reviewers — DAP-2026-0083

**Manuscript:** Silent Placeholder Contamination in EU Procurement Data: A Field-Level Audit of TED Contract Values
**Author:** Stefan Marquart
**Decision:** Major Revisions (3 June 2026)

---

Dear Dr. Opeyemi and Reviewers,

Thank you for the constructive and detailed reviews. The reviewers identified one major
execution-level defect (tables referenced but not printed), several substantive methodological
requests (the mechanism behind the 92% finding, engagement with established composite indicators,
the indicator definitions), and a set of consistent editorial points (tone, the bilingual figure,
the indicator-label confusion). The author is grateful that no reviewer questioned the core
finding; the revision strengthens the evidence behind it and addresses every point raised.

The most consequential changes are: (1) all fourteen tables are now printed in full; (2) two new
results subsections were added — §4.7 (Rank Robustness and Indicator Sensitivity) and §4.8
(Relation to Established Composite Indicators) — which together answer Reviewer 4's central
questions and Reviewer 2's robustness request; (3) the manuscript was converted throughout to an
impersonal scholarly register; (4) the software-origin mechanism is now consistently flagged as
*hypothesized* in the abstract, discussion, and conclusion. In addition, during a systematic
cross-check of all quoted and high-risk references against their primary sources, several citation
details were corrected: two author attributions, one author list, one page range, one conference-
venue name, and one DOI. No analytical claim depended on these details, and the underlying findings
are unaffected; the corrections are reported here in the interest of full transparency.

The revised manuscript is longer than the original submission (body text 6,982 → 10,528 words,
excluding references; Data & Policy guideline ~8,000). The increase reflects reviewer-mandated
additions, not discretionary expansion: the complete table set (R3.3–3.6/3.9, R5), the per-indicator
decomposition in §4.6 and Table 9 (R4.2), the rank-robustness analysis in §4.7 (R2.5), the new
"Relation to Established Composite Indicators" subsection §4.8 with Tables 12–13 (R4.3), the
policy-framework anchoring in §5.3 (AE1), the fifth recommendation for data users (AE5), and the
substantiated federalism/platform mechanism in §5.2 (R1#1, R2.4). These were kept in the main text to
make the revision auditable against each reviewer point. The author recognises this exceeds the
guideline and would gladly move robustness detail and extended methodological notes to Supplementary
Material — which Data & Policy permits — if the editor prefers; all reviewer-mandated responses would
remain in the main text.

All line numbers below refer to the revised manuscript.

---

## Summary of Changes

| Reviewer / Point | Issue | Change | Location |
|---|---|---|---|
| AE1 | Anchor "standard quality checks" to EU frameworks | New paragraph on structural-vs-semantic validation; Reg (EU) 2019/1780 named | §5.3 |
| AE2 | Where is PH observed empirically | Cross-dataset/country/system evidence consolidated | §4.2–4.4, Tables 4–6 |
| AE3 | Define "placeholder contamination" for non-specialists | Plain-language definition added | §2 ¶1 |
| AE4 | Impersonal tone | "we/our" → impersonal throughout (~92 edits) | global |
| AE5 | Expand practical implications | New recommendation for data users (screening / risk hygiene / cross-country caution) | §5.4 Rec 5 |
| R1#1 | Substantiate federalism hypothesis | Added UK/US centralization contrast, explicitly hedged | §5.2 |
| R1#2, R2.1 | Figure 1 bilingual / caption | Labels translated to English; caption simplified | Figure 1 |
| R1#3 | Ind 3/7 merge poorly explained | Schematic 8→7 mapping table added | §3.3 |
| R1#4, F5 | DÖE export selection rationale | Stated as availability-constrained, not random | §4.3 |
| R1#5, A2 | "IndependAnt Scholar" typo, language | Metadata corrected; full language pass | metadata + global |
| R2.2 | Confirm repo stays public | Confirmed with archived Zenodo DOI | Data Availability |
| R2.3 | Hypothesis qualifier in abstract + conclusion | Hedged in both | Abstract, §6 |
| R2.4 | Platform-attribution as future work | Added | §5.2, §5.4 Rec 1 |
| R2.5 | 7-vs-8-indicator rank correlation | ρ = 0.998 reported | §4.7 |
| R2.6 | Spike detection diagnostic? | Clarified as diagnostic, threshold validated post hoc | §4.1 |
| R3.1 | Results in introduction | Quantification reduced; rationale below | §1 |
| R3.2 | Define IS | "Information systems (IS)" spelled out at first use | §2 |
| R3.3–3.6, 3.9 | Tables missing | All 14 tables now printed | Tables section |
| R3.4 | ind_8 with 7 indicators | Explained via mapping table; label retained for replication | §3.3 |
| R3.7 | Numbering out of order | Tables renumbered + figures cited in order (Fig 1 callout in §3.3) | Tables/Figures, §3.3 |
| R3.8 | DÖE coverage thin for trends | Trend now rests on 6-yr TED series; DÖE rise labeled ramp-up artifact | §5.2, §5.5 |
| R4.1 | Price-anomaly definition / Benford | Explicitly *not* Benford; defined; short-deadline harmonized | §3.3 |
| R4.2 | Which indicators drive the 92% | Per-indicator decomposition added | §4.6, Table 9 |
| R4.3 | Engagement with established indicators | New §4.8 + alignment table | §4.8, Tables 12–13 |
| R4.4 | PH in CRI? country sample discrepancy / thresholds | Addressed in §4.8 + sample caveat | §4.8, §4.2 |

---

## Associate Editor (Dr. David Love Opeyemi)

**AE1 — Policy significance statement should reference relevant EU policy frameworks, standards, or governing documents; in particular, anchor "standard quality checks" to identifiable TED validation protocols or eForms provisions.**

*Response.* Agreed. A new paragraph in §5.3 ("Standard quality checks operate at the wrong level")
explains *why* placeholders survive: the validation TED and eForms effectively perform is
structural (well-formedness, data type, permitted code lists), not semantic. A 0.01 EUR value
satisfies every structural constraint, so it passes both the publication-schema validation and the
downstream non-null completeness gate. The eForms standard is named by its legal instrument
(Commission Implementing Regulation (EU) 2019/1780), and the Single Market Scoreboard,
DIGIWHIST CRI, and European Court of Auditors are identified as the affected policy instruments.

*Change.* New paragraph, §5.3; Reg (EU) 2019/1780 added to references; Policy Significance
Statement revised.

**AE2 — Delineate more clearly where placeholder contamination was empirically observed (across datasets, countries, systems).**

*Response.* The empirical observations are now consolidated and tabulated: cross-country prevalence
(Germany, France, Italy, Spain) in Table 4; upstream German eForms platform (DÖE) in Table 5; and
cross-sector prevalence across all 42 CPV divisions in Table 6. The conclusion and abstract state
explicitly that contamination is present across all four largest EU construction markets,
concentrated in Germany, and present in the newer eForms standard.

*Change.* §4.2–4.4 with Tables 4, 5, 6.

**AE3 — Define "placeholder contamination" in accessible terms for policymakers and non-technical readers.**

*Response.* §2 now opens with a plain-language definition before any technical discussion: a
placeholder value is a fixed, nominal number a data provider enters instead of the true amount or
instead of leaving the field empty; unlike a blank, it looks like a genuine figure and is counted
as present by routine completeness checks.

*Change.* §2 ¶1.

**AE4 — Use an impersonal, scholarly tone throughout; convert "we"/"our" to academic objectivity.**

*Response.* The manuscript was converted throughout to impersonal/single-author scholarly register
(approximately 92 instances). The cover letter and AI disclosure deliberately retain "the author"
for the single-author voice, consistent with Data & Policy practice.

*Change.* Global.

**AE5 — Expand practical implications: tender validation/screening, tender evaluation systems, procurement risk management, evidence-based decision-making in public infrastructure.**

*Response.* A fifth recommendation was added in §5.4, addressed to data users (researchers,
auditors, journalists), with three concrete steps: (i) *tender screening* — inspect the value
distribution for fixed nominal spikes rather than relying on non-null checks; (ii) *risk-model
hygiene* — recompute composite scores with placeholders filtered and report results both with and
without; (iii) *cross-country caution* — avoid treating value-based country rankings as comparable,
since placeholder rates vary 6–15× between similar markets. These cover the screening, risk-
management, and evidence-based decision-making use cases the editor identified.

*Change.* §5.4, Recommendation 5.

---

## Reviewer 1

**R1#1 (major) — The fragmented-German-system explanation for the higher placeholder rate is highly speculative and requires further explanation.**

*Response.* The mechanism is now substantiated and explicitly framed as a hypothesis. §5.2
documents the fragmented German e-procurement landscape (DTVP, Vergabe24, subreport, Cosinex-based
systems submitting via the DÖE/BKMS hub) and contrasts it with the more centralized French and
Italian systems and, more sharply, with the single mandated hubs in the UK (Contracts Finder / Find
a Tender Service) and US (FPDS). The paragraph closes by stating that whether these more centralized
systems in fact show lower placeholder rates has not been tested here and remains a hypothesis. The
claim is therefore positioned as a mechanism consistent with the observed gradient, not a
demonstrated cause.

*Change.* §5.2.

**R1#2 — Cascade diagram (Figure 1) is bilingual; correct in final version.**

*Response.* All German labels were translated to English ("Artefakte" → "artifacts", "Effektgröße
instabil" → "effect size unstable", "Verzerrte Gewichtung" → "distorted weighting") and the figure
rebuilt.

*Change.* Figure 1.

**R1#3 — The merge of indicator 7 into indicator 3 is poorly explained (§3.3); suggest a brief schematic mapping.**

*Response.* §3.3 now includes a mapping table showing the original eight-indicator DIGIWHIST scheme
and its reduction to the seven used here (indicators 3 and 7 merged via the maximum to avoid the
documented r = 0.840 redundancy). The empirical equivalence of the merge is further confirmed in
§4.7 (seven- vs eight-indicator ranking ρ = 0.998).

*Change.* §3.3 mapping table; §4.7.

**R1#4 — Why were the DÖE data exports selected — randomly or on purpose? If these were the only ones available, state clearly.**

*Response.* Stated clearly in §4.3: the six monthly exports were spaced at roughly two- to three-
month intervals to cover the full period for which DÖE exports were available, not drawn at random;
because the platform began publishing under the eForms-DE mandate only in October 2023, the window
is constrained by data availability rather than chosen for representativeness. This is revisited in
the limitations (§5.5).

*Change.* §4.3; §5.5.

**R1#5 — Language to camera-ready; metadata says "IndependAnt Scholar"; first-person plural throughout.**

*Response.* The metadata typo was corrected to "Independent" in the Manuscript Central system. A
full language pass was completed and first-person plural removed (see AE4).

*Change.* Metadata; global.

---

## Reviewer 2

**R2.1 — Figure 1 German labels; caption "F1. figure 1" redundant.**

*Response.* Labels translated (see R1#2); caption simplified.

*Change.* Figure 1.

**R2.2 — Confirm the repository remains public after publication.**

*Response.* Confirmed. The repository remains public, and a frozen version is archived on Zenodo
(DOI: 10.5281/zenodo.19071393). The Data Availability statement states this explicitly.

*Change.* Data Availability statement.

**R2.3 — The hypothesis qualifier ("we hypothesize…") should also appear in the abstract and conclusion, to prevent readers treating the software-level mechanism as confirmed.**

*Response.* The software-origin mechanism is now hedged consistently. The abstract states input
validation "could" reduce the problem "as suggested by" the lower comparator rates; the conclusion
now states that established systems "ingest the same TED fields and are therefore potentially
exposed… the actual effect on any given system was not tested here." The mechanism is presented as
inferred throughout, never confirmed.

*Change.* Abstract; §6 (conclusion); consistent with §5.2.

**R2.4 — The first recommendation (software vendors) relies on the mechanism hypothesis; add that direct platform-level attribution requires matching notice IDs to submission platform identifiers.**

*Response.* Added. §5.2 and §5.4 (Recommendation 1) now state that identifying which specific
platforms generate the placeholders would require matching notice identifiers to submission-platform
identifiers, identified as necessary follow-up research.

*Change.* §5.2; §5.4 Recommendation 1.

**R2.5 — Robustness check: rank correlation of composite scores between the seven- and eight-indicator (non-merged) specifications.**

*Response.* Added in §4.7. Reconstructing the alternative eight-indicator specification and
comparing its composite ranking against the published seven-indicator ranking yields near-identical
orderings (Spearman ρ = 0.998, Kendall τ = 0.976, top-50 overlap 88%, n = 98,563). The merge is a
redundancy reduction with no material ranking consequence.

*Change.* §4.7.

**R2.6 — Was spike detection diagnostic or based on a predefined threshold?**

*Response.* Clarified in §4.1: the detection was diagnostic. The spike was first identified from the
histogram of VALUE_EURO (the bimodal concentration at 0.01 and 1.00 EUR); the 100 EUR cutoff was
then validated post hoc by the threshold-sensitivity analysis (Table 3), not chosen in advance.

*Change.* §4.1; Table 3.

---

## Reviewer 3

**R3.1 — Do not include the result of the study in the introduction.**

*Response.* The introduction's quantified results were reduced: the repeated 13.8% figure was
removed from the practical-stakes paragraph, leaving the headline prevalence at first mention and a
single contribution-level statement. A complete removal was weighed against Data & Policy's
convention of previewing the contribution; the author retained a minimal, single statement of the
headline result in the contribution paragraph and removed the redundant in-text repetitions, which
the author hopes meets the reviewer's concern while preserving a readable contribution preview. If
the editor prefers full removal, the author will comply.

*Change.* §1.

**R3.2 — Define IS (Information Systems) at first use.**

*Response.* "Information systems (IS)" is now spelled out at first use in §2.

*Change.* §2.

**R3.3 / R3.5 / R3.6 / R3.9 — Tables missing (Table 1, Tables 3 and 10 mentioned but not included); present analysis using tables in Data/Methods and Results.**

*Response.* This was the most important defect and is fully corrected. All fourteen tables are now
printed in the manuscript (Tables 1–14), including Table 1 (dataset overview), Table 3 (threshold
sensitivity), and Table 11 (rank robustness). The Results section was reviewed in full so that every
referenced table is present and every table is referenced.

*Change.* Tables section (Tables 1–14); §3, §4.

**R3.4 — "Contract amendments (ind_8)": only 7 indicators mentioned; should be ind_7.**

*Response.* The apparent inconsistency is now explained where the indicators are introduced (§3.3).
The framework reduces the original eight-indicator DIGIWHIST scheme to seven by merging indicators 3
and 7; the original index positions are retained as computational identifiers (so the seventh
indicator carries the label ind_8) to preserve exact consistency with the released replication code,
configuration files, and data. Renaming it to ind_7 would break traceability to the published
artifacts. The mapping table makes the gap transparent. The label is therefore retained
deliberately, with the reason stated.

*Change.* §3.3 (mapping table + explanatory sentence).

**R3.7 — Table/Figure numbering sequence not in order.**

*Response.* Both tables and figures now follow strict order of first mention, as requested. The detail
tables (Tables 9–14) were renumbered to the sequence in which they are first cited (the per-indicator
decomposition in §4.6, the hypothesis sweep in §4.6, rank robustness in §4.7, the indicator-mapping and
CRI-proxy tables in §4.8, and the entity-resolution validation in Appendix D), and the table blocks were
physically reordered to match. For the figures, Figure 1 (the cascade mechanism diagram) is now also cited
first: a conceptual reference to it was added at the end of §3.3, where the two value-dependent indicators
are introduced, so that the figure citation order is Figure 1 → 2 → 3 → 4, matching the figure numbering.

*Change.* All detail-table labels (Tables 9–14) and their in-text cross-references updated throughout
§4 and the Tables section; the caption blocks were physically reordered to ascending sequence;
Figure 1 placement clarified.

**R3.8 — DÖE temporal coverage (6 snapshots / 14 months) is thin for trend claims.**

*Response.* Agreed, and the trend claim is now scoped accordingly. The worsening trend rests solely
on the six-year TED time series (§5.2). The apparent rise within the DÖE window (1.7% to 14.4%) is
explicitly labeled a ramp-up artifact of staggered eForms-DE adoption, not a genuine trend, and the
limitations note that six exports over fourteen months are too few to establish a trend
independently.

*Change.* §5.2; §5.5; Table 5 caption.

---

## Reviewer 4

**R4.1 — Price-anomaly indicator lacks a clear definition (§3.3). Is it Benford's Law? How is it connected to value calculation? Short deadlines could be harmonized with cited definitions.**

*Response.* §3.3 now defines the price-anomaly indicator explicitly and states that it is *not* a
Benford's-Law test: Benford examines leading-digit frequency across many values, whereas this
indicator measures whether a single contract's value is an outlier — the standardized deviation of
log(VALUE_EURO) from the mean of its CPV-group × half-year cohort. The contract value enters
directly as the quantity assessed, which is precisely why a fabricated placeholder distorts it. The
short-deadline indicator is harmonized with the cited literature: it is operationalized as the
decision period (dispatch-to-award interval), corresponding to the DIGIWHIST CRI "decision period"
indicator (Fazekas & Kocsis, 2020) and the duration-based red flags of Decarolis et al. (2020),
with the reason for using award-notice dates rather than submission deadlines stated.

*Change.* §3.3 (indicators 2 and 5).

**R4.2 — The 92% finding does not make clear which indicators drive it. Single bidding, short deadlines, and procedure transparency are not directly affected by a value placeholder. Which are most affected? How aggregated, with what justification?**

*Response.* This is addressed directly with a new per-indicator decomposition (§4.6, Table 9). The
reviewer is correct that the three value-independent indicators cannot be mechanically distorted by
a placeholder. The decomposition shows the single value-dependent indicator, price anomaly (ind_5),
is the dominant driver: it has the highest mean in the top-50 (0.959), and when ind_5 is removed and
the ranking recomputed, only 1 of the 46 placeholder records remains in the top 50. The
value-independent indicators are also high in this top-50 subset, but a conditioning analysis shows
this is co-occurrence in the upper tail, not placeholder causation: globally, placeholder and
non-placeholder records are statistically indistinguishable on those indicators (Table 8). The
composite weights all available indicators equally (1/7), so a single inflated value-dependent
indicator is sufficient to lift a record into the upper tail. The justification for equal weighting
follows the DIGIWHIST convention (§3.3).

*Change.* §4.6; Table 9; Table 8.

**R4.3 — More thorough engagement with established indicators (OpenTender portal, cited papers). Situate the framework within the broader landscape; ideally convergent/discriminant validity.**

*Response.* A new subsection, §4.8 (Relation to Established Composite Indicators), was added. It maps
the framework's indicators onto the DIGIWHIST CRI components (Table 12): the four core process
indicators (single bidder, procedure type, no-call, decision period) are shared; the framework
diverges by merging procedure type and no-call and by adding two extensions (repeat winner,
contract splitting). The decisive distinction is value dependence — only price anomaly and contract
splitting use contract value and are therefore exposed to placeholder contamination; the CRI core is
value-independent. This convergence/divergence is demonstrated empirically: a documented CRI proxy
(four core process indicators, Fazekas & Kocsis, 2020, using no contract value) is near-perfectly
stable under placeholder removal (ρ = 0.995, §4.7), and a within-buyer comparison shows placeholder
*status* (not value) is associated with higher procedural risk (Cohen's d = 0.937). The author notes
that §4.8 is an approximation on the present data, not a formal discriminant-validity study against
an external construct; this is stated as a limitation.

*Change.* New §4.8; Tables 12, 13; §4.7.

**R4.4 — Are placeholder-value contracts included in or excluded from existing calculations (CRI, OpenTender)? Selection of comparator countries and the large discrepancy in totals (Italy, Spain) — to what does this relate? Include the different country thresholds.**

*Response.* On inclusion/exclusion: the published OpenTender pipeline could not be run directly
because its cleaning, normalization, and aggregation steps are not fully documented (stated as
future work in §4.8 and §5.5). As an intermediate answer, §4.8 computes a CRI proxy with and without
placeholders and shows the value-independent index is barely affected (mean shift −0.0055), whereas
value-dependent indicators are the locus of damage — so whether a system filters placeholders
matters only for its value-dependent components. On country selection and sample size: the four
largest EU construction markets were chosen; the large N discrepancy (Italy 9,096, Spain 8,182 vs
France 149,228) reflects that the country samples are TED-observed populations, not harmonized
national universes — the EU construction threshold (~5.4M EUR) is common, but national sub-threshold
publication regimes differ, so fewer above-threshold notices reach TED from some member states. This
caveat is stated in §4.2 and the Table 13 notes.

*Change.* §4.8; §4.2 (sample-size caveat); §5.5.

---

## Reviewer 5

Reviewer 5's nine points (Overall Comment attachment) correspond exactly to Reviewer 3's points and
are addressed in the responses above:

| R5 | = R3 | See |
|---|---|---|
| R5.1 | R3.1 | Introduction results |
| R5.2 | R3.2 | Define IS |
| R5.3 | R3.3 | Table 1 / tables printed |
| R5.4 | R3.4 | ind_8 label explained |
| R5.5 | R3.5 | Analysis in tables/figures |
| R5.6 | R3.6 | Tables 3 and 10 printed |
| R5.7 | R3.7 | Numbering convention |
| R5.8 | R3.8 | DÖE coverage / trend scoping |
| R5.9 | R3.9 | Results section reviewed |

The author thanks Reviewer 5 for the positive overall assessment of the abstract and introduction.

---

Sincerely,
Stefan Marquart
