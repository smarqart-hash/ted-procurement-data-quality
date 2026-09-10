# Claim-Extraktion-Audit — R2 geaenderte Abschnitte (2026-09-10)

Rolle: blinder Claim-Extraktor. Nur `draft-changed-sections.md` gelesen (kein Ledger, keine Messartefakte, keine Plaene).

Gesamtzahl extrahierter Claims: 136

## Claim-Tabelle

| id | abschnitt | claim_text | typ | qualifier_im_text | risiko |
|---|---|---|---|---|---|
| E001 | §3.3 | Seven integrity indicators are constructed following the DIGIWHIST methodology (Fazekas & Kocsis, 2020), with modifications for temporal normalization and entity resolution. | spec | keiner | LOW |
| E002 | §3.3 | Each indicator produces a score between 0 (no anomaly signal) and 1 (maximum anomaly signal). | spec | keiner | LOW |
| E003 | §3.3 | The composite integrity score is the equally weighted arithmetic mean of all computable indicators, following DIGIWHIST's approach of avoiding subjective weighting schemes. | spec/literatur | keiner | MED |
| E004 | §3.3 | Equal weighting is adopted as a convention rather than a validated choice. | normativ | convention rather than validated choice | LOW |
| E005 | §3.3 | Fazekas and Kocsis (2020) describe the CRI as "a simple arithmetic average of its components". | literatur | direktes Zitat | LOW |
| E006 | §3.3 | Section 4.9 reports how sensitive the composite ranking is to it, in particular to the inclusion of the value-dependent indicators. | normativ | keiner | LOW |
| E007 | §4.6 | The cumulative effect of placeholder contamination on downstream analysis is substantial. | inferenz | keiner | MED |
| E008 | §4.6 | In the initial exploratory analysis - before implementing the value filter (scoring v1.1) - the 50 highest-scoring records by composite integrity score among open-procedure contracts were examined. | spec | keiner | LOW |
| E009 | §4.6 | Of these, 46 (92%) contained placeholder values (44 at 0.01 EUR, 1 at 0.10 EUR, 1 at 1.00 EUR). | stat | keiner | LOW |
| E010 | §4.6 | Open-procedure contracts were a natural diagnostic population because they constitute 90.6% of all records, and the top 50 are a tail an analyst would plausibly inspect first. | mechanismus | plausibly | MED |
| E011 | §4.6 | this is therefore the population in which contamination, if present, would most directly mislead an analyst. | inferenz | if present | MED |
| E012 | §4.6 | This 92% figure reflects the specific diagnostic step that revealed the placeholder problem; it is not a general claim about all anomaly detection but demonstrates how silent contamination concentrates in the upper tail. | normativ | not a general claim | LOW |
| E013 | §4.6 | A per-indicator decomposition of these 50 records identifies which indicators produce the inflated scores (Table 9). | spec | keiner | LOW |
| E014 | §4.6 | One reviewer correctly noted that three of the indicators - single bidder, short deadline, procedure transparency - do not use contract value and therefore cannot be mechanically distorted by a placeholder. | mechanismus | correctly noted / by construction | LOW |
| E015 | §4.6 | that a fabricated nominal value yields an extreme price-anomaly score is not an empirical discovery but an analytic consequence of the indicator's definition, since ind_5 is the standardized log contract value and 0.01 EUR ... must lie in the tail. | mechanismus | not an empirical discovery, analytic consequence | LOW |
| E016 | §4.6 | What this section documents is the reach of that guaranteed effect: how many records it moves, how far, and that no filter caught it. | normativ | keiner | LOW |
| E017 | §4.6 | Price anomaly has the highest mean in the top 50 (0.959). | stat | keiner | LOW |
| E018 | §4.6 | Recomputing the open-procedure ranking on a value-free composite of the five process indicators leaves 5 of the 46 placeholder records in the top 50, 14 in the top 100, and 38 in the top 500 and in the top 1% (rank <=936 of 93,619), median rank percentile 99.84. | stat | keiner | LOW |
| E019 | §4.6 | The previous version of this manuscript reported that only 1 of the 46 remains when ind_5 alone is removed; that six-indicator composite is not value-free, because ind_6 still uses the placeholder value and lies below the record's own process mean for 41 of the 46 records. | stat/mechanismus | Selbstkorrektur, begruendet | LOW |
| E020 | §4.6 | The five-indicator figure replaces it. | normativ | keiner | LOW |
| E021 | §4.6 | The process indicators carry these records into the upper percentile of the diagnostic population; the placeholder value carries them from there into the top 50 - a shift within a priority list, not the creation of process anomalies. | mechanismus | a shift ..., not the creation of ... | MED |
| E022 | §4.6 | The value-independent indicators are nonetheless also high within this top-50 selection (single bidder mean 0.920, repeat winner 0.929), which might appear to contradict Table 8 (Cohen's d = -0.004 and -0.025). | stat | keiner | LOW |
| E023 | §4.6 | The resolution is conditioning on the upper tail, not a contradiction: among all open-procedure records, placeholder and non-placeholder records are nearly indistinguishable on single bidder (0.466 vs. 0.483) and repeat winner (0.466 vs. 0.472); elevated values appear only in the top-50 subset. | stat/inferenz | not a contradiction | LOW |
| E024 | §4.6 | A reviewer offered the alternative reading that these records merited attention on process grounds alone and that ind_5 added noise rather than signal. | normativ | reviewer-zugeschrieben | LOW |
| E025 | §4.6 | A stratified permutation test (1,000 draws ...) places every observed retention statistic inside the 2.5-97.5% interval of the null: 5 in value-free top 50 vs null mean 5.6 [2,10] p=0.97; 38 in top 1% vs 39.9 [35,44] p=0.56; median percentile 99.84 vs 99.80 [99.73,99.87] p=0.37. | stat | keiner | LOW |
| E026 | §4.6 | The process profile of the 46 records is thus fully accounted for by conditioning on a composite that contains the process indicators - a property of the selection mechanism, not of the placeholder records - and the reviewer's reading can be neither confirmed nor refuted from the top-50 selection. | inferenz | cannot be confirmed nor refuted | MED |
| E027 | §4.6 | What the selection does establish is narrower: without the value channel, 5 rather than 46 of these records are in the top 50, and because the composite weights all available indicators equally, one inflated value-dependent indicator suffices for that shift. | inferenz | keiner | LOW |
| E028 | §4.6 | Whether ind_5 belongs in the composite, and at what weight, is taken up in Section 4.9. | normativ | keiner | LOW |
| E029 | §4.6 | a systematic hypothesis sweep was conducted testing nine structural and contextual factors against integrity scores, and examined six investigative leads generated through exploratory analysis. | spec | keiner | LOW |
| E030 | §4.6 | Three of six leads fell entirely after statistical hardening - each traceable to placeholder contamination or base-rate artifacts rather than genuine procurement irregularities. | stat/inferenz | keiner | MED |
| E031 | §4.6 | These false leads illustrate a practical consequence of silent contamination: it generates plausible-looking analytical leads that consume research resources and risk misleading policy conclusions. | mechanismus | keiner | HIGH |
| E032 | §4.6 | The full hypothesis sweep results (Table 10) and lead investigation details are reported in Appendix C. | normativ | keiner | LOW |
| E033 | §4.8 | A reviewer asked how the seven-indicator framework relates to established composite risk indicators ... and whether placeholder records are included in or excluded from such systems and what effect that has. | normativ | keiner | LOW |
| E034 | §4.8 | Two questions must be separated: (i) conceptual alignment of the indicators, and (ii) the empirical sensitivity of an established-style index to placeholder contamination. | normativ | keiner | LOW |
| E035 | §4.8 | three core process indicators of this framework map onto four established CRI components: single bidder and decision period map one-to-one, and the merged procedure-transparency indicator covers procedure type and no call for tenders; contract amendments correspond to the contract-modification indicator. | spec | keiner | LOW |
| E036 | §4.8 | The framework therefore shares three core process indicators plus contract modification with the established system. | inferenz | keiner | LOW |
| E037 | §4.8 | The framework diverges in two respects: merges procedure type and no-call via the maximum (avoids documented r=0.840 redundancy), and adds two extensions - repeat-winner and contract-splitting. | spec | keiner | LOW |
| E038 | §4.8 | only price anomaly and contract splitting use contract value, and only these are mechanically exposed to placeholder contamination. | mechanismus | by construction | LOW |
| E039 | §4.8 | The CRI-core components are value-independent and therefore structurally insensitive to placeholder values. | mechanismus | keiner | LOW |
| E040 | §4.8 | This structural prediction is confirmed empirically. | inferenz | keiner | MED |
| E041 | §4.8 | Computing a documented CRI proxy ... on the German data, and then removing only the placeholder records, shifts the mean CRI proxy negligibly, from 0.2312 to 0.2257 (-0.0055), with coverage essentially unchanged (92.5% to 91.5%). | stat | keiner | LOW |
| E042 | §4.8 | This is consistent with the value-independent rank-stability results of §4.7, where the core process indicators are near-perfectly stable under placeholder removal (composite rho = 0.995). | stat/inferenz | keiner | LOW |
| E043 | §4.8 | a value-independent process CRI of the OpenTender type is barely affected by placeholder contamination at the index level, whereas value-dependent indicators (price anomaly, splitting) are the locus of the damage - precisely the cascade this paper documents. | inferenz | keiner | HIGH |
| E044 | §4.8 | The proxy is a methodologically faithful approximation on the present data, not a replication of OpenTender's production index. | normativ | not a replication | LOW |
| E045 | §4.8 | Three caveats bound the cross-country reading of Table 13. | normativ | keiner | LOW |
| E046 | §4.8 | the cross-country levels are exploratory only: the single-bidder component is normalized within each country, so cri_mean is a country-internal relative quantity and a cross-country level ranking is not a confirmatory finding. | normativ | exploratory only | LOW |
| E047 | §4.8 | the defensible comparison is Germany versus Germany-without-placeholders, which shares an identical normalization basis. | spec | keiner | LOW |
| E048 | §4.8 | No claim is made that Germany lies in a 'normal range,' as no statistical test of such bounds was conducted. | normativ | no statistical test conducted | LOW |
| E049 | §4.8 | the proxy keeps procedure type and no-call as two separate components; this deliberate deviation slightly raises composite scores for the ~2% of negotiated-with-publication awards but is constant across countries. | stat/spec | keiner | LOW |
| E050 | §4.8 | Italy (n=9,096) and Spain (n=8,182) are far smaller than France (n=149,228) because EU/TED inclusion thresholds and national publication practices differ, and national sub-threshold reporting for CPV 45 varies. | stat/mechanismus | keiner | LOW |
| E051 | §4.8 | The cross-country counts therefore reflect differing reporting regimes rather than a sampling bias introduced by this study. | inferenz | keiner | MED |
| E052 | §4.8 | For small CPV groups the single-bidder component falls back to a binary score (Italy 0.6%, Spain 0.4% of records affected - negligible). | stat | keiner | LOW |
| E053 | §4.8 | A reviewer further asked what the indicators beyond the shared core add and whether ... the framework improves upon, replicates, or degrades the measurement quality of the CRI. | normativ | keiner | LOW |
| E054 | §4.8 | a four-component CRI proxy correlates with the framework's three-indicator core at Spearman rho=0.967 on 97,406 reliable notices, with the five-indicator process composite at 0.789, and with the published seven-indicator composite at 0.748. | stat | keiner | LOW |
| E055 | §4.8 | This convergence is by construction - the core re-implements CRI components - and is not validity evidence; its use is diagnostic. | normativ/mechanismus | by construction, not validity evidence | LOW |
| E056 | §4.8 | a Shapley attribution over all 24 orderings identifies repeat winner (ind_4) as the largest driver (-0.167) and price anomaly (ind_5) as the second-largest (-0.059); contract splitting (-0.002) and contract amendments (+0.009) are negligible in rank correlation, though ind_6 does reduce top-5% overlap (-0.070). | stat/inferenz | attribution convention (folgt) | MED |
| E057 | §4.8 | These values are an attribution convention, not additive shares, and the pattern is unchanged on non-placeholder notices. | normativ | attribution convention, not additive shares | LOW |
| E058 | §4.8 | The German bulk export of OpenTender.eu publishes tender-level integrity indicators on a 0-100 scale on which 100 denotes no risk (a direction verified empirically on four criteria). | spec | keiner | LOW |
| E059 | §4.8 | of its six indicator types, multiple valid bids is never calculated in the German export (status INSUFFICIENT_DATA or absent). | spec | keiner | LOW |
| E060 | §4.8 | Matching on the OJS notice reference links 96,814 of the 98,563 framework notices (98.2%; 90.3% in 2018 to 99.9% in 2022-2023). | stat | keiner | LOW |
| E061 | §4.8 | Table 14 reports the agreement, which is convergent validity against the published system computed on the same TED source, not ground truth. | normativ | not ground truth | LOW |
| E062 | §4.8 | the framework replicates OpenTender's single-bidder (kappa=0.909) and procedure-type (kappa=0.933) flags, partly replicates its call-for-tender flag (kappa=0.440; OpenTender flags 3,395 notices the framework does not), and does not replicate its decision-period indicator (rho=-0.03). | stat | keiner | LOW |
| E063 | §4.8 | [decision-period] takes a single middle value for 72% of calculated records and whose date basis is not exposed in the export. | stat | keiner | LOW |
| E064 | §4.8 | At index level the two systems are not comparable (rho=0.25-0.34; top-5% overlap 0.42-0.52) ... whether the framework improves or degrades measurement quality cannot be settled by this benchmark and remains open. | inferenz | cannot be settled, remains open | LOW |
| E065 | §4.8 | The benchmark also tests an assumption the previous version of this manuscript stated without evidence: that an established system ingests the placeholder values. It does not. | inferenz | Selbstkorrektur | LOW |
| E066 | §4.8 | For the 14,276 matched placeholder notices, OpenTender's final price is empty in 97.8% of cases, never equals the TED value, and is never below 100 EUR; the value-missing flag is set for 96.5% of placeholder notices against 1.4% of regular ones, whose final price equals the TED value in 89.8% of cases. | stat | keiner | LOW |
| E067 | §4.8 | The established pipeline does not carry 0.01 EUR forward as an amount; it loses it as a missing value - consistent with the missing-value characterisation in prior TED data-quality work. | inferenz | keiner | LOW |
| E068 | §4.8 | This is the silent failure in a second form: the fabricated value disappears rather than propagates, and its only trace is a flag that reads as a data-quality signal, not an integrity signal. | mechanismus | reads as data-quality signal, not integrity signal | MED |
| E069 | §4.8 | The framework is not offered as an improvement on the CRI; it is the vehicle for the audit ... is the contribution. | normativ | keiner | LOW |
| E070 | §4.8 | the two drivers of that divergence - repeat winner, which depends on name quality and is fragile to record deletion, and price anomaly, which depends on the quality of the value field - are data-quality findings, not construct-validity findings. | mechanismus | data-quality findings, not construct-validity findings | MED |
| E071 | §4.8 | A user who extends a process-based CRI with value-dependent flags inherits the exposure this paper documents; the audit makes that exposure visible. | inferenz | keiner | MED |
| E072 | §4.9 | if one indicator is mechanically linked to a raw input field while the others capture procedural signals, does it belong in the composite, and is equal weighting appropriate? | normativ | keiner | LOW |
| E073 | §4.9 | Four specifications were compared on scoring v1.2 (Table 15): (a) published seven-indicator mean; (b) six without ind_5; (c) five value-free without ind_5 and ind_6; (d) two-tier composite 50:50. | spec | keiner | LOW |
| E074 | §4.9 | v1.2 sets ind_5 to NaN and ind_6 to 0 for all 14,379 placeholder notices; effective weights vary by record; primary comparison uses complete-case population (63,268 notices, 64.2%), which excludes the 10,533 notices with null contract value. | spec/stat | keiner | LOW |
| E075 | §4.9 | removing ind_5 changes the ranking appreciably (rho=0.901; top-1% overlap 63%), the value-free composite more so (rho=0.883; 57%), and the two-tier variant differs most in the extreme tail (top-50 overlap 0.34) despite the highest overall correlation (rho=0.922). | stat | keiner | LOW |
| E076 | §4.9 | ind_5 is not redundant with the process indicators - its rank correlation with the value-free process composite is low (rho=0.028) - and it is the strictly highest single indicator for 6.5% of top-1% records (5.4% in the population), so it acts through the average rather than as the single maximum. | stat/inferenz | keiner | LOW |
| E077 | §4.9 | On the full reliable population under the published skip-NaN rule the correlations lie in the same range (rho=0.938, 0.924, 0.896), but weighting and missingness change together there, so that comparison is reported for completeness only. | stat | reported for completeness only | LOW |
| E078 | §4.9 | Two conclusions follow. | normativ | keiner | LOW |
| E079 | §4.9 | ind_5 carries a rank-relevant signal with low rank correlation to the process indicators, and the validity of that signal depends entirely on the quality of the value field: on genuine values it is a price-outlier measure, on a placeholder a deterministic artifact. | mechanismus | keiner | LOW |
| E080 | §4.9 | the variants show how much the ranking depends on the specification, not which specification is right; no external criterion validates any weighting here. | normativ | not which specification is right | LOW |
| E081 | §4.9 | Retaining ind_5 reproduces the audited specification; it does not endorse its inclusion or equal weighting in operational risk screening. | normativ | keiner | LOW |
| E082 | §4.9 | For screening use, value-dependent indicators should be reported as a separate dimension alongside a process composite, so that a field-quality failure cannot silently re-rank a process-based list; the weighting question is left explicitly open. | normativ | keiner | LOW |
| E083 | §4.9 | among the integrity indicators calculated in the German OpenTender export, none uses the contract value as an input, whereas practitioner guidance lists value-based flags such as tender value above/below category average, unreasonably low or high line items, and award-versus-final-amount differences (Open Contracting Partnership, 2024, R016/R017/R031/R059). | literatur/spec | keiner | LOW |
| E084 | §4.9 | The audit shows what that channel costs when the field is contaminated. | normativ | keiner | MED |
| E085 | §5.3 | Value-dependent indicators are a distinct measurement class. | normativ | keiner | MED |
| E086 | §5.3 | An indicator that is a transformation of a raw field - price anomaly is the standardized contract value - inherits the field's quality as its validity: on genuine values it measures an outlier, on a placeholder it returns a deterministic extreme. | mechanismus | keiner | LOW |
| E087 | §5.3 | Process indicators derived from coded fields (procedure type, bid counts, dates) have no such coupling. | mechanismus | keiner | LOW |
| E088 | §5.3 | Reporting the two classes separately rather than averaging them keeps a field-quality failure from silently re-ranking a process-based list. | normativ | keiner | LOW |
| E089 | §5.5 | The previous version of this manuscript argued that existing systems such as the DIGIWHIST CRI, OpenTender.eu, and the Single Market Scoreboard are exposed to placeholder contamination wherever they ingest the affected TED value fields. | normativ | Selbstreferenz, vorherige Version | LOW |
| E090 | §5.5 | For OpenTender.eu this is now tested and does not hold: its published pipeline loses placeholder values as missing rather than carrying them forward as amounts. | inferenz | keiner | LOW |
| E091 | §5.5 | The exposure documented here applies to analyses that compute value-dependent measures directly from the TED CSV value fields - this study's own framework and any analysis that treats VALUE_EURO as genuine. | inferenz | keiner | MED |
| E092 | §5.5 | OpenTender's production index was not recomputed with and without a placeholder filter; ... 2,917 award references in 2023 use an identifier format outside the OJS pattern and cannot be keyed to the TED CSV. | spec/stat | not recomputed | LOW |
| E093 | §5.5 | The documented CRI proxy remains an approximation; its process-based core ranking is highly stable under value-unusable-record removal (rho=0.995), and the instability in this study's own composite is confined to the frequency-based repeat-winner extension. | stat/inferenz | remains an approximation | LOW |
| E094 | §5.5 | The equal weighting of the seven indicators follows the CRI convention and has no external validation. | spec | keiner | LOW |
| E095 | §5.5 | The specification variants of §4.9 show how far the ranking moves when the value-dependent indicators are removed or separated; they establish rank sensitivity, not which specification is correct, and no criterion independent of the data was available to adjudicate. | inferenz | establish sensitivity, not correctness | LOW |
| E096 | §5.5 | whether the framework improves upon, replicates, or degrades the established measure is answered component-wise in §4.8 and remains open at index level. | normativ | remains open | LOW |
| E097 | §6 | Standard analytical pipelines handle a null value correctly. | mechanismus | keiner | MED |
| E098 | §6 | A placeholder that mimics a genuine entry is the harder case: it passes every quality check and silently enters every downstream computation. | mechanismus | keiner | HIGH |
| E099 | §6 | This study has documented such a failure in the EU's primary procurement database and provided the tools to detect it. | normativ | keiner | LOW |
| E100 | §6 | 13.8% of German construction procurement records in TED contain placeholder contract values, a rate 6-15x higher than France, Italy, or Spain at the strict <2 EUR threshold. | stat | keiner | LOW |
| E101 | §6 | The contamination is strongly concentrated in German data but present in all four markets studied, rising over the TED study period (approximately 11% in 2018 to 18.5% in 2021-2023). | stat | keiner | LOW |
| E102 | §6 | also present in the newer eForms standard (10.5% in DOE, a different schema and period, with a new 0.00 EUR variant), and - in the DOE upstream data - appearing across all 42 CPV divisions. | stat | keiner | LOW |
| E103 | §6 | Because placeholder values pass standard non-null checks, they silently compromise any value-dependent analysis built on TED data. | mechanismus | keiner | HIGH |
| E104 | §6 | the OpenTender.eu benchmark shows that the established system does not ingest German placeholders as amounts but loses them as missing values, so the exposure falls on analyses that use the TED value fields directly ...; the effect on other systems, such as the European Commission's Single Market Scoreboard, was not tested. | inferenz | was not tested | LOW |
| E105 | §6 | In the study's own seven-indicator framework, the cascade is substantial: two indicators directly affected, composite score reliability reduced, and confounder effect sizes shifted by 42%. | stat | 'reliability reduced' ohne eigene Zahl | MED |
| E106 | §6 | Before the audit method was applied, 92% of top-scoring anomalies in the framework were placeholder-driven artifacts. | stat | keiner | LOW |
| E107 | §6 | The framework is the vehicle for that audit, not its contribution ... the sensitivity of its ranking to the value channel is itself part of the finding. | normativ | keiner | LOW |
| E108 | §6 | The three-stage audit method presented here - spike detection, cross-country benchmarking, upstream triangulation - is transferable to any TED field and any member state. | inferenz | keiner | HIGH |
| E109 | §6 | Researchers using TED data are encouraged to apply these diagnostics and to report placeholder prevalence alongside their findings. | normativ | keiner | LOW |
| E110 | §6 | The technical solutions are straightforward. | normativ | keiner | MED |
| E111 | §6 | Input validation in e-procurement software - as suggested by Italy's much lower rate of 0.9% (a cross-country gradient consistent with, but not direct proof of, a software-validation effect; the platform interfaces were not tested here) - could reduce the problem at source. | mechanismus | not direct proof, not tested | LOW |
| E112 | §6 | The eForms unpublished mechanism (BT-195 through BT-198) provides the institutional framework for handling legitimately withheld values. | spec | keiner | LOW |
| E113 | §6 | What is needed is not new technology but consistent implementation of existing standards. | normativ | keiner | LOW |
| E114 | §6 | this paper calls on the maintainers of OpenTender.eu and the DIGIWHIST CRI to document how German placeholder values are handled - the benchmark indicates they are dropped as missing - and on the Publications Office of the EU to implement automated placeholder detection in the TED quality assurance pipeline. | normativ | keiner | LOW |
| E115 | Tab9 | Per-indicator decomposition of the 50 highest-scoring open-procedure records (pre-filter diagnostic, scoring v1.1). | spec | keiner | LOW |
| E116 | Tab9 | in the post-filter model (v1.2) placeholder records receive NaN for price anomaly and 0 of these 50 records remain placeholders (46 to 0). | stat | keiner | LOW |
| E117 | Tab9 | Means are computed over non-NaN records (n_valid). Indicators are sorted by mean. | spec | keiner | LOW |
| E118 | Tab9 | the value-free figure is the one reported in §4.6, because ind_6 still uses the placeholder value in scoring v1.1. | spec | keiner | LOW |
| E119 | Tab9 | placeholders in the top 50 are 46/50 under v1.1 (pre-filter) and 0/50 under v1.2 (post-filter). | stat | keiner | LOW |
| E120 | Tab9 | without price anomaly (ind_5) only, 1 of the 46 remains; on the value-free five-indicator composite, 5 of the 46 remain in top 50, 14 in top 100, 38 in top 500/top 1% (rank<=936), median percentile 99.84. | stat | keiner | LOW |
| E121 | Tab14 | Population: 95,659 jointly covered reliable notices; OpenTender indicators transformed to risk=(100-value)/100; Panel C covers all matched notices with non-null TED value. | spec | keiner | LOW |
| E122 | Tab14 | Panel A: Single bid kappa=0.909 (n=82,263, 98.1% agreement); Procedure type kappa=0.933 (99.5%); Call-for-tender kappa=0.440 (95.6%); Decision period rho=-0.036; Advertisement period no counterpart; Multiple valid bids never calculated (n=0). | stat | keiner | LOW |
| E123 | Tab14 | Panel B composites (n=82,579): CRI proxy rho=0.341/tau=0.266/top1%=0.597/top5%=0.517; Process composite rho=0.278; Published composite rho=0.254. | stat | keiner | LOW |
| E124 | Tab14 | Panel C: Placeholder (n=14,276) final price empty 97.8%, =TED value 0.0%, <100 EUR 0.0%, VALUE_MISSING flag 96.5%; Regular (n=72,141) empty 5.5%, =TED value 89.8%, <100 EUR 0.0%, flag 1.4%. | stat | keiner | LOW |
| E125 | Tab14 | OpenTender flags 3,395 notices the framework does not, the framework 258 that OpenTender does not. OpenTender's decision-period indicator equals 50 for 72% of calculated records. Across all 96,814 matched notices, none of the 70,139 final prices present is below 100 EUR. | stat | keiner | LOW |
| E126 | Tab15 | Primary population: complete case (n=63,268, 64.2%); Secondary: all reliable notices (n=97,406) where effective number of averaged indicators is 7 for 65.0%, 6 for 22.7%, 5 for 2.8%, 4 for 9.6%. | stat | keiner | LOW |
| E127 | Tab15 | (b) six indicators rho=0.901/tau=0.749/top50=0.66/top1%=0.631/top5%=0.662 [complete case]; (c) five value-free rho=0.883...; (d) two-tier rho=0.922... [plus corresponding rows for 'all reliable' population]. | stat | keiner | LOW |
| E128 | Tab15 | Variant (a) is the published composite (reference; identical to the released integrity_index with zero deviation across 98,563 notices). Top-1%=632 (complete case)/974 (all reliable). ind_5 vs value-free process composite rho=0.028; ind_5 strictly highest for 41/632 top-1% notices (6.5%; 12.8% incl. ties) vs 5.4% in population. | stat | keiner | LOW |
| E129 | DataAvail | The TED CSV Bulk Download data is publicly available under CC BY 4.0 license from the EU Publications Office (https://data.europa.eu/data/datasets/ted-csv). | spec | keiner | MED |
| E130 | DataAvail | DOE data is available under dl-de/by-2-0 license from https://oeffentlichevergabe.de/api/notice-exports. | spec | keiner | MED |
| E131 | DataAvail | The OpenTender.eu bulk export for Germany used in the benchmark of §4.8 is available under CC BY-NC-SA 4.0 from https://opentender.eu/de/download; it was used for validation only, is not redistributed, and its SHA-256 checksums are recorded in data/checksums.sha256. | spec | keiner | MED |
| E132 | DataAvail | All analysis code, scoring configuration, entity resolution algorithms, validation scripts, and Jupyter notebooks are available at https://github.com/smarqart-hash/ted-procurement-data-quality (MIT License), archived on Zenodo (DOI: 10.5281/zenodo.19071393; https://zenodo.org/records/19071393). | spec | keiner | MED |
| E133 | DataAvail | The repository is already public and will remain publicly available after publication. | normativ | keiner | LOW |
| E134 | DataAvail | It includes SHA-256 checksums for raw data verification, a complete test suite (573 tests), and step-by-step reproduction instructions. | stat/spec | keiner | LOW |
| E135 | DataAvail | Raw TED XML files can be retrieved via the TED API using the notice IDs provided in the repository. | spec | keiner | LOW |
| E136 | Ref | Open Contracting Partnership. (2024). Red flags in public procurement: A guide to using data to detect and mitigate risks. | literatur | keiner | LOW |

## Befunde (a)/(b)/(c)

### (a) Cross-Section-Inkonsistenzen (gleicher Sachverhalt, unterschiedliche Zahl/Qualifier)

- **a1 — Zwei rho-Werte fuer scheinbar denselben Vergleichstyp.** §4.8 (interne Analyse, E054) nennt fuer 'vier-Komponenten-CRI-proxy vs. framework's five-indicator process composite' rho = 0.789 (intern berechnet, ohne OpenTender-Rohdaten). Table 14 Panel B (E123) nennt fuer denselben benannten Vergleichstyp ('CRI proxy (four core components)' vs. 'Process composite (five value-free indicators)') rho = 0.278 — dort aber gegen die echten publizierten OpenTender-Werte. Beide Zahlen sind fuer sich genommen korrekt dokumentiert (unterschiedliche Vergleichsgegenstaende: intern-konstruiert vs. extern-publiziert), der Text stellt diesen Unterschied fuer einen Leser, der nur die Zahlen vergleicht, aber nicht explizit klar — Verwechslungsrisiko zwischen 'interner Reimplementierungs-Korrelation' und 'externer Benchmark-Korrelation'.
- **a2 — Unterschiedliche Nenner fuer 'Matching-Population'.** §4.8 Fliesstext (E060): 'links 96,814 of the 98,563 framework notices (98.2%)'. Table-14-Caption (E121): 'Population: 95,659 jointly covered reliable notices'. Die Differenz von 1.155 Notices (96,814 vs. 95,659) wird im vorliegenden Ausschnitt nicht explizit verbrueckt (vermutlich zusaetzlicher 'reliable'-Filter), bleibt fuer den Leser aber unerklaert stehen.
- **a3 — Unbelegte Einzelzahl in der Conclusio.** §6 (E105): 'confounder effect sizes shifted by 42%' taucht in den gelieferten Abschnitten (§4.6/§4.8/§4.9) an keiner Stelle mit korrespondierender Herleitung/Zahl auf; ebenso 'composite score reliability reduced' ohne eigene Zahl im selben Satz. Nicht zwingend falsch, aber im gegebenen Textausschnitt nicht querverifizierbar.
- **a4 — Explizite Selbstkorrektur (zur Vollstaendigkeit, kein verstecktes Problem).** §4.6 (E019) und Tabelle 9 (E120) fuehren bewusst zwei Zahlen fuer denselben Sachverhalt: 'previous version: 1 of 46' vs. 'replacement figure: 5 of 46' — als Korrektur klar benannt und an beiden Stellen konsistent erklaert. Keine Handlung noetig, nur dokumentiert.

### (b) Stellen, die wie Widerlegung des Reviewers klingen statt Konzession

- **b1 — §4.6, Permutationstest-Absatz (rund um E024-E026).** Nach der Wiedergabe der Reviewer-Alternativlesart ('these records merited attention on process grounds alone and that ind_5 added noise rather than signal') folgt eine mehrsaetzige statistische Argumentation, die im Duktus wie eine Zurueckweisung wirkt ('places every observed retention statistic inside the ... null', 'fully accounted for by conditioning on a composite that contains the process indicators — a property of the selection mechanism, not of the placeholder records'), bevor der Absatz mit der formalen Neutralitaetsklausel schliesst ('can be neither confirmed nor refuted from the top-50 selection'). Der argumentative Schwerpunkt liegt auf Widerlegung, die explizite Schlussformel behauptet Neutralitaet — Spannung zwischen Ton und Selbstqualifikation, sollte im Review gegen den Ledger geprueft werden, ob das beabsichtigt ist.
- Keine weiteren Stellen in diesem Ausschnitt identifiziert, an denen eine Reviewer-Konzession stattdessen wie eine Widerlegung wirkt; die uebrigen Reviewer-Antworten (§4.8 Table-14-Absatz, §4.9, §5.5 bullet 1) formulieren offene bzw. eingeschraenkte Ergebnisse mit expliziten Qualifiern ('cannot be settled', 'remains open', 'no external criterion validates').

### (c) Formulierungen, die Korruption/Betrug/Verdacht implizieren (verboten)

- Keine Treffer fuer 'corrupt', 'fraud', 'suspicious', 'bribery', 'collusion' im gesamten Ausschnitt.
- **Grenzfall:** §4.6 (im Kontext von E030) 'genuine procurement irregularities' (verworfene investigative Leads werden von 'genuine procurement irregularities' abgegrenzt). 'Irregularities' ist kein explizit verbotener Begriff, liegt semantisch aber naeher an Fehlverhalten als die erlaubten Begriffe 'integrity signal'/'risk'/'anomaly'. Zur Pruefung markiert.
- Alle sonstigen einschlaegigen Stellen verwenden korrekt zulaessige Begriffe: 'risk' (als Teil des etablierten Fachbegriffs 'Corruption Risk Index' aus der zitierten Literatur, nicht eigene Wertung), 'anomaly' (durchgaengig), 'integrity signal' (E068 explizit korrekt abgegrenzt: 'a flag that reads as a data-quality signal, not an integrity signal').

## Zaehlung je Typ

| typ | anzahl |
|---|---:|
| inferenz | 17 |
| literatur | 2 |
| literatur/spec | 1 |
| mechanismus | 16 |
| normativ | 35 |
| normativ/mechanismus | 1 |
| spec | 22 |
| spec/literatur | 1 |
| spec/stat | 2 |
| stat | 29 |
| stat/inferenz | 6 |
| stat/mechanismus | 2 |
| stat/spec | 2 |

## Zaehlung je Risiko

| risiko | anzahl |
|---|---:|
| HIGH | 5 |
| MED | 23 |
| LOW | 108 |

**Gesamt: 136 Claims.**
