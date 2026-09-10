# Adversarial Faithfulness Review - R2 Draft vs. R1 (DAP-2026-0083.R1)
Reviewer: separate actor (Sonnet), paper-cos REVIEW station. Scope: draft-diff-vs-HEAD.patch and
draft-changed-sections.md against reviewer-reports-DAP-2026-0083-R1.md, plus unchanged Abstract/1/4.7/
Table 12/13 captions in paper/draft.md. No measurement artifacts or ledger consulted.

## Findings

OK | Abstract Z.19 (hunk 1) | Wording trim only; abstract lands at exactly 250 words and no finding or number changes. | none needed.

CONCERN | Abstract Z.19 (hunk 1) | Dropping "largest EU construction" leaves "all four markets" without its qualifier at first mention in that sentence, a small precision loss under an "ohne Inhaltsanderung" trim instruction, though context elsewhere disambiguates. | If a word is available, restore the qualifier or write "all four construction markets."

OK | Section 1, one sentence (hunk 2) | "silently enters every downstream computation" to "silently enters any downstream computation that uses the field directly" is exactly the intended 1/6 walk-back of "every," made necessary by the new 4.8 OpenTender finding. Consistent with the unchanged Abstract phrase "silently enter value-dependent analyses" and with the parallel edit in 6. | none needed.

OK | Section 3.3, paragraph 1 (hunk 3) | New sentence concedes equal weighting is "a convention rather than a validated choice" and forward-references 4.9; answers R3's weighting question without overclaiming resolution. | none needed. Low-confidence aside: the Fazekas and Kocsis quotation cannot be verified against source from files provided here.

OK | Section 4.6, para 2 (hunk 4, "1 of 46" to "5 of 46") | Correction disclosed transparently: "The previous version of this manuscript reported that only 1 of the 46 remains... that six-indicator composite is not value-free... The five-indicator figure replaces it." Replacement numbers (5/46 top-50, 14/46 top-100, 38/46 top-500 and top-1 percent, median percentile 99.84, n=93,619) are identical between body text and Table 9 caption/leave-one-out row. | none needed.

OK | Section 4.6, para 2 (hunk 4, circularity concession) | "A related point is conceded at the outset: that a fabricated nominal value yields an extreme price-anomaly score is not an empirical discovery but an analytic consequence of the indicator's definition... What this section documents is the reach of that guaranteed effect" directly concedes R3's circularity point without arguing back. Tone is concessive, not defensive. | none needed.

OK | Section 4.6, para 3 (hunk 5, permutation test) | Replaces the old causal claim ("co-occurs with but does not cause high process scores") with a stratified permutation null (1,000 draws) and explicitly refuses to over-read it: "the reviewer's reading can be neither confirmed nor refuted from the top-50 selection." Correct guard against permutation-null-as-proof. | none needed.

CONCERN | Section 4.8, external-benchmark paragraph (hunk 6) | "the framework replicates OpenTender's binary single-bidder (kappa = 0.909) and procedure-type (kappa = 0.933) classifications" uses "replicates" for strong-but-not-identical agreement, followed by "partly replicates" (kappa=0.440) and "does not replicate" (rho=-0.03) as a graded scale. Defensible but "replicates" unqualified risks reading as exact reproduction. | Reword to "closely matches (kappa = 0.909/0.933)" or add a one-clause caveat that kappa indicates strong, not exact, agreement.

OK | Section 4.8, Shapley paragraph (hunk 6) | "These values are signed contributions to Delta-rho under an attribution convention - they sum to the total but are not intrinsic shares" is the exact guard against reading Shapley values as literal shares. Arithmetic verified: -0.167 - 0.059 - 0.002 + 0.009 = -0.219 = Delta-rho (0.967 - 0.748) exactly; 3 core + 4 beyond-core indicators = 7 = full framework count. | none needed.

CONCERN | Section 4.8 Shapley paragraph vs. Section 4.7 (hunk 6) | New text calls contract amendments one of "the four indicators beyond that core (contract amendments, repeat winner, contract splitting, price anomaly)," while Section 4.7 (unchanged) labels the same combination "The core indicator set - three process indicators... plus contract modification." Numerically both agree (core = 3 process indicators; contract amendments is a separate 4th shared-with-CRI item, not one of the two true extensions), but "core" is used with two different scopes across the two sections, which a cross-referencing reader could read as contradictory. | In the new sentence use "three-indicator process core (excluding contract amendments)" once, or cross-reference Section 4.7's "core indicator set" label to clarify both denote the same three indicators.

PROBLEM | Section 5.5, "No direct test against existing scoring systems" bullet (draft.md ~line 284) | "2,917 award references in 2023 use an identifier format outside the OJS pattern and cannot be keyed to the TED CSV" is hard to reconcile with Section 4.8's own match statistics: total unmatched framework notices across all six years (2018-2023) = 98,563 - 96,814 = 1,749, and Section 4.8 states the match rate was "99.9% in 2022-2023" (near-total matching, implying very few unmatched in 2023 specifically). A 2023-only unmatched count of 2,917 exceeds the entire six-year unmatched pool by about 67 percent and contradicts the stated 99.9% 2022-2023 match rate, unless "2,917 award references" refers to a different population (e.g. OpenTender's own 2023 export records rather than the 98,563 TED-derived framework notices) - but the sentence gives no such disambiguation and reads as describing the same match discussed two sentences earlier. | Either verify the 2,917 figure and its population against the underlying match script/log and correct the number, or state explicitly that it is a separate OpenTender-side count (e.g. "2,917 OpenTender-published award references for 2023, a separate count from the TED-notice match above, use...") so the two statistics cannot be read as contradicting each other.

CONCERN | Section 4.9, practitioner-guidance sentence (hunk 6) | "(Open Contracting Partnership, 2024, R016/R017/R031/R059)" cites specific red-flag codes that cannot be verified against the source from the files available in this review's scope. | Confirm the four code identifiers against the actual OCP 2024 guide before submission.

OK | Section 4.9 (new section) | All reported figures cross-check against Table 15 exactly: (b) rho=0.901/top-1pct=63 pct matches table 0.901/0.631; (c) rho=0.883/57 pct matches 0.883/0.573; (d) rho=0.922, top-50 overlap 0.34 matches table; all-reliable row (b,c,d) = 0.938/0.924/0.896 with "two-tier variant lowest rather than highest" correctly flips vs. the complete-case ordering; ind_5-process-composite rho=0.028 and "6.5 percent of top-1 percent... 5.4 percent in the population" match the Table 15 note exactly. | none needed.

OK | Section 4.9, "position taken is accordingly restricted" paragraph | "Retaining ind_5 reproduces the audited specification; it does not endorse its inclusion or equal weighting" plus the separate-value-dimension recommendation are exactly the audited-specification position and separate-dimension recommendation named in the intended scope - pre-authorized, not scope drift. Position is appropriately non-committal on which weighting is correct. | none needed.

OK | Section 4.8, "Where the added value lies" paragraph (hunk 6) | Candid, non-defensive: "The framework is not offered as an improvement on the CRI... A user who extends a process-based CRI with value-dependent flags inherits the exposure this paper documents." No belittling of the reviewer, no overclaim of superiority or inferiority to the CRI. | none needed.

OK | Section 5.3, new bullet "Value-dependent indicators are a distinct measurement class" | Restates the Section 4.9 finding without adding new numbers or claims beyond what 4.9 supports. | none needed.

OK | Section 5.5, "Composite weighting" new limitation bullet | "they establish rank sensitivity, not which specification is correct, and no criterion independent of the data was available to adjudicate" is properly hedged; matches the intended-scope new-limitation item. | none needed.

CONCERN | Section 6 Conclusion, "technical solutions" paragraph (draft.md ~line 313) | The call-to-action changes from "re-evaluate their German data quality" (R1) to "document how German placeholder values are handled... so that users do not read the resulting value-missing rate as a transparency signal" (R2). Not explicitly named in the intended-scope bullet list, and reads as a new, more specific policy ask rather than a pure correction. It is a defensible consequence of the Section 4.8 finding (the old "re-evaluate data quality" ask is now stale, since German placeholders surface as missingness rather than corrupting OpenTender's own values) - flagged for author awareness, not as a clear violation. | Confirm with the author this specific new ask was intended R2 scope; if not, revert to a narrower correction that stays closer to a pure walk-back of the superseded R1 sentence.

OK | Section 6 Conclusion, 92 percent / 5-of-46 paragraph | "46 of the framework's 50 top-scoring open-procedure records (92%) carried placeholder values, and their place in that list was placeholder-driven: without the value channel, 5 of the 46 remain" - the 1-of-46 to 5-of-46 correction is fully propagated to the Conclusion, not left stale. DIGIWHIST CRI is dropped from the explicit "widely used systems" list in favor of OpenTender.eu plus Single Market Scoreboard; not a drift, since OpenTender.eu is defined earlier as the CRI's public deployment, so covering it covers the CRI implicitly. | none needed.

OK | Table 9 caption plus leave-one-out row (hunk) | Caption and both leave-one-out figures (1/46 ind_5-only, 5/46 value-free with 14/46 top-100, 38/46 top-500/top-1pct, median percentile 99.84) match the Section 4.6 body text exactly, including the explicit note that ind_6 is "still value-dependent in v1.1" explaining why the 1-of-46 figure is retained as a labeled superseded statistic rather than deleted. | none needed.

OK | Table renumbering (Tables 14 to 16 for entity resolution, new Tables 14/15 inserted) | Verified via full-document grep: every in-text reference (Table 14 for OpenTender agreement, Table 15 for composite variants, Table 16 for entity resolution threshold sensitivity in the Appendix) matches its caption; no stale reference to the old numbering found anywhere in draft.md. | none needed.

OK | Data Availability Statement (hunk) | Adds the OpenTender.eu bulk export source with license (CC BY-NC-SA 4.0), non-redistribution note, and checksum pointer - matches intended scope, no overclaim about redistribution rights. | none needed.

OK | Reference list, Open Contracting Partnership (2024) entry (hunk) | Title and URL corrected - matches intended-scope OCP-2024 reference correction; purely bibliographic, no content claim change. | none needed.

OK | TERMINOLOGIE scan (all hunks) | No instance found in the new/changed text of corruption, fraud, or suspicion attributed to specific records, buyers, or suppliers; "Corruption Risk Index" used only as the DIGIWHIST proper name, as permitted. | none needed.

## Category tally
- OK: 15
- CONCERN: 5 (abstract qualifier drop; "replicates" wording precision; Section 4.7/4.8 "core" terminology scope; OCP red-flag codes unverifiable; Conclusion call-to-action rewording beyond named scope)
- PROBLEM: 1 (Section 5.5 "2,917 award references in 2023" arithmetically inconsistent with Section 4.8's 98.2%/99.9% match-rate statistics)
- INKONSISTENZ (category C) beyond the above: none found in the Abstract/Section 1/Section 4.7/Table 12/13 cross-checks specified in the brief.
- UEBERCLAIM (category B): none found - both the permutation-test and Shapley passages explicitly self-limit against the two overclaim patterns named in the brief (permutation null as proof; Shapley values as literal shares).
- TON (category D): none found - all new text concedes rather than rebuts R3.

## Overall verdict: PASS-WITH-FIXES

The R2 draft faithfully executes the intended scope: it concedes the ind_5 circularity point R3 raised, discloses and corrects the "1 of 46" to "5 of 46" error transparently, adds the permutation-test and Shapley analyses with correct self-limiting language against the two named overclaim patterns, and the new Section 4.8/4.9 material is numerically self-consistent against Tables 9/14/15 in every case checked. One PROBLEM blocks a clean PASS: the "2,917 award references in 2023" figure in Section 5.5 needs reconciliation against Section 4.8's match-rate statistics before submission - as written the two passages describe mutually incompatible unmatched-record counts for the same year. The five CONCERN items are lower-stakes wording/terminology precision issues that do not change any finding but should be tightened.
