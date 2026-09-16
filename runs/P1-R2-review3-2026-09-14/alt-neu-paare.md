# ALT/NEU-Paare Runde 3 (Input fuer blinden Faithfulness-Review)

## R3-01 (draft.md)
**ALT:** In scoring v1.2 the placeholder filter excludes these records from the cluster computation and their score remains 0; in scoring v1.1 they entered the cluster sums with negligible weight and likewise scored 0. Either way, splitting cannot be assessed for the 13.8% of all records affected (16.5% of records with non-null values), whether or not it occurred.

**NEU:** In scoring v1.2 the placeholder filter excludes these records from the cluster computation and their score remains 0. In scoring v1.1 they remained in the cluster calculations and could receive positive scores determined by the surrounding cluster: among the 46 placeholder records in the open-procedure top 50, the mean splitting score was 0.126 (maximum 0.990). In neither version does the record's own contract value carry information into its score, so splitting cannot be assessed for the 13.8% of all records affected (16.5% of records with non-null values), whether or not it occurred.

## R3-02 (draft.md)
**ALT:** reflects the original DIGIWHIST index position and is retained for traceability

**NEU:** reflects the position in this study's original eight-indicator design and is retained for traceability

## R3-03 (draft.md)
**ALT:** and it adds two extensions beyond the core CRI—a frequency-based repeat-winner indicator and a contract-splitting indicator.

**NEU:** and it adds three extensions beyond the core CRI—a frequency-based repeat-winner indicator, a price-anomaly indicator, and a contract-splitting indicator.

## R3-04 (draft.md)
**ALT:** To verify that the numeric placeholder *value* does not carry independent integrity information—which would make filtering informationally destructive—indicator distributions were compared between placeholder and non-placeholder records using Cohen's d (Table 8).

**NEU:** The placeholder *value* is discarded as a contract value because it is a fixed nominal entry with no substantive meaning (§4.1, §4.4), not on the basis of a statistical test. As a descriptive diagnostic of how the placeholder-status groups differ, indicator distributions were compared between placeholder and non-placeholder records using Cohen's d (Table 8).

## R3-05 (draft.md)
**ALT:** This confirms that the fabricated numeric value is safe to discard for value-based indicators. It does not, however, imply that placeholder *status* is random: as Section 4.7 shows, whether a record carries a placeholder is itself associated with procedural context and is therefore worth retaining as a separate flag.

**NEU:** These comparisons describe the placeholder-status groups on the process indicators; they do not test whether individual nominal amounts carry information, and they do not imply that placeholder *status* is random: as Section 4.7 shows on exploratory evidence, whether a record carries a placeholder is associated with procedural context and is therefore worth retaining as a separate flag.

## R3-06 (draft.md)
**ALT:** Two complementary checks address whether placeholders carry integrity information. First, as reported in Section 4.5, the numeric placeholder value does not shift four of six indicator distributions (|d| < 0.05), confirming that the fabricated value is safe to discard for value-based indicators.

**NEU:** Two complementary checks address whether placeholder status carries integrity information. First, as reported in Section 4.5, placeholder and non-placeholder records differ negligibly on four of six indicator distributions (|d| < 0.05); this is a descriptive group comparison, and the fabricated value is discarded as a contract value because it has no substantive meaning, not because of this comparison.

## R3-07 (draft.md)
**ALT:** The two results are complementary rather than contradictory: discarding the fabricated *value* is informationally safe for value-based indicators, while the placeholder *flag* itself is,

**NEU:** The two results are complementary rather than contradictory: the fabricated *value* is discarded as meaningless, while the placeholder *flag* itself is,

## R3-08 (draft.md)
**ALT:** **Flank 1: Placeholders ≠ integrity signal.** Counterargument: placeholder records might have genuinely different integrity characteristics, making the VALUE filter informationally destructive. Resolution: Four of six computable indicators show negligible differences between placeholder and non-placeholder records (|Cohen's d| < 0.05); the procedure-transparency difference is small (d = +0.190) and the contract-splitting difference (ind_6, d = -0.430) is a methodological cascade artifact. The fabricated numeric *value* therefore carries no independent integrity information and is safe to discard for value-based indicators. This is distinct from placeholder *status*: §4.7 shows that whether a record carries a placeholder is itself non-random and correlates, within buyer, with procedural-risk context—so the status flag is worth retaining as a separate covariate even though the value is discardable.

**NEU:** **Flank 1: Placeholders ≠ integrity signal.** Counterargument: placeholder records might have genuinely different integrity characteristics, making the value filter informationally destructive. Resolution: The fabricated numeric *value* is discarded as a contract value because it is a fixed nominal entry with no substantive meaning (§4.1, §4.4). Descriptively, four of six computable indicators show negligible differences between placeholder and non-placeholder records (|Cohen's d| < 0.05); the procedure-transparency difference is small (d = +0.190) and the contract-splitting difference (ind_6, d = -0.430) is a methodological cascade artifact. These group comparisons do not test the information content of individual amounts. Placeholder *status* is a separate question: §4.7 reports exploratory within-buyer evidence that whether a record carries a placeholder correlates with procedural-risk context—so the status flag is worth retaining as a separate covariate.

## R3-09 (draft.md)
**ALT:** **Flank 5: Placeholders are randomly distributed.** Counterargument: if placeholders were random, they would not bias analyses. Resolution: placeholder records are 2× overrepresented in investigative lead pairs (33.8% vs. 16.5% baseline among non-null-value records, Fisher's exact p < 0.0001), demonstrating systematic non-random distribution that can bias downstream anomaly detection.

**NEU:** **Flank 5: Placeholders are randomly distributed.** Counterargument: placeholder status might be unrelated to any process context. Two clarifications. First, random placement would not make placeholders harmless: fixed false values shift every value-dependent computation that consumes them (§4.5), wherever they fall. Second, the observation that placeholder records are overrepresented in investigative lead pairs (33.8% vs. 16.5% baseline among non-null-value records, Fisher's exact p < 0.0001) is reported descriptively; because lead pairs are selected on the indicators themselves, this enrichment does not by itself establish non-random placement (the same conditioning is discussed for the top 50 in §4.6). The cautious statement that placeholder status is associated with procedural context rests on the exploratory within-buyer comparison in §4.7.

## R3-10 (draft.md)
**ALT:** The implication for established systems is direct: a value-independent process CRI of the OpenTender type is barely affected by placeholder contamination at the index level, whereas value-dependent indicators (price anomaly, splitting) are the locus of the damage—precisely the cascade this paper documents. The proxy is a methodologically faithful approximation on the present data, not a replication of OpenTender's production index; the published OpenTender indicators themselves are compared with the framework below.

**NEU:** On this proxy, then, the value-independent process components are barely affected by placeholder removal at the mean, whereas the value-dependent indicators (price anomaly, splitting) are the locus of the damage—the cascade this paper documents. The small mean shift is a property of the proxy computed here, not a measurement of OpenTender's production index, which was not recomputed with and without the filter. What the published OpenTender export does show (Table 14, panel C, below) is that the placeholder value itself does not appear there as an amount but surfaces as a value-missing flag.

## R3-11 (draft.md)
**ALT:** documents the pre-registered pass/fail criteria and is intentionally not part

**NEU:** documents the version-controlled pass/fail criteria (§3.4) and is intentionally not part

## R3-12 (draft.md)
**ALT:** Additional quality checks performed but not pre-registered:

**NEU:** Additional quality checks performed outside the version-controlled gates:

## R3-13 (draft.md)
**ALT:** and medical equipment (CPV 85) reaches 46.6%.

**NEU:** and health services (CPV 85) reach 46.6%.

## R3-14 (draft.md)
**ALT:** is the primary source for EU procurement integrity research, yet

**NEU:** is the primary source for European Union (EU) procurement integrity research, yet

## R3-15 (draft.md)
**ALT:** Because placeholders pass non-null checks, they silently enter value-dependent analyses:

**NEU:** Because placeholders pass non-null checks, they enter value-dependent analyses:

## R3-16 (draft.md)
**ALT:** Before detection, 46 of the 50 top-ranked records carried placeholder values.

**NEU:** Before detection, 46 of 50 top-ranked records carried placeholder values.

## R3-17 (draft.md)
**ALT:** **Policy Significance Statement:** The EU's Tenders Electronic Daily (TED) database

**NEU:** **Policy Significance Statement:** The European Union's Tenders Electronic Daily (TED) database

## R3-18 (draft.md)
**ALT:** The Tenders Electronic Daily (TED) database is the European Union's central publication platform for public procurement notices above national thresholds.

**NEU:** The Tenders Electronic Daily (TED) database is the central publication platform of the European Union (EU) for public procurement notices above national thresholds.

## R3-19 (draft.md)
**ALT:** The DIGIWHIST project's Corruption Risk Index (CRI)

**NEU:** The DIGIWHIST (Digital Whistleblower) project's Corruption Risk Index (CRI)

## R3-20 (draft.md)
**ALT:** a single notice may contain multiple lots, each with its own VALUE_EURO.

**NEU:** a single notice may contain multiple lots, each with its own contract value (VALUE_EURO).

## R3-21 (draft.md)
**ALT:** were not deposited with an independent registry (e.g., OSF);

**NEU:** were not deposited with an independent registry (e.g., the Open Science Framework, OSF);

## R3-22 (draft.md)
**ALT:** **Gate G2 (API sample):** Draw a stratified random sample of at least 20 German records with VALUE_EURO = 0.01 and verify the value against the original TED XML source.

**NEU:** **Gate G2 (API sample):** Draw a stratified random sample of at least 20 German records with VALUE_EURO = 0.01 and verify the value against the original TED XML source, retrieved via the TED application programming interface (API).

## R3-23 (draft.md)
**ALT:** was retrieved via the TED application programming interface (API) and its

**NEU:** was retrieved via the TED API and its

## R3-24 (draft.md)
**ALT:** (fields BT-195 through BT-198, with structured reasons)

**NEU:** (business-term fields BT-195 through BT-198, with structured reasons)

## R3-25 (draft.md)
**ALT:** **Causal interpretation.** The H4 confounder analysis (joint bidding) uses

**NEU:** **Causal interpretation.** The confounder analysis (hypothesis H4, joint bidding; Appendix C) uses

## R3-26 (draft.md)
**ALT:** was conducted in compliance with GDPR Article 6(1)(f) (legitimate interest).

**NEU:** was conducted in compliance with Article 6(1)(f) of the General Data Protection Regulation (GDPR) (legitimate interest).

## R3-27 (draft.md)
**ALT:** Population-level (< 2 EUR): DE 13.8% vs FR 2.2%, IT 0.9%, ES 1.6%; all Fisher p < 0.001

**NEU:** Population-level (< 2 EUR): Germany 13.8% vs France 2.2%, Italy 0.9%, Spain 1.6%; all Fisher p < 0.001

## R3-28 (draft.md)
**ALT:** | G3: ER precision | ≥ 85% manual precision |

**NEU:** | G3: Entity-resolution precision | ≥ 85% manual precision |

## R3-29 (draft.md)
**ALT:** | Month | CPV-45 notices | with value | NULL | placeholder | PH rate (of valued) | NULL rate |

**NEU:** | Month | CPV-45 notices | with value | NULL | placeholder | placeholder rate (of valued) | NULL rate |

## R3-30 (draft.md)
**ALT:** | CPV | Sector | N (valued) | placeholder | PH rate (of valued) | Bonferroni 95% CI |

**NEU:** | CPV | Sector | N (valued) | placeholder | placeholder rate (of valued) | Bonferroni 95% CI |

## R3-31 (draft.md)
**ALT:** | Indicator | Mean (PH) | Mean (non-PH) | Diff | p (Bonf.) | Cohen's d | Interpretation |

**NEU:** | Indicator | Mean (placeholder) | Mean (non-placeholder) | Diff | p (Bonf.) | Cohen's d | Interpretation |

## R3-32 (draft.md)
**ALT:** | ind_5 price anomaly | — | 0.232 | — | — | — | not computable (PH → NaN) |

**NEU:** | ind_5 price anomaly | — | 0.232 | — | — | — | not computable (placeholder → NaN) |

## R3-RM1 (README.md)
**ALT:** - **19.7%** contain placeholder values (VALUE_EURO < 100 EUR for contracts > 5.35M EUR)
- **99.4%** of placeholders are exactly 0.01 or 1.00 EUR -- system artifacts, not data
- **Cross-country:** FR/IT/ES show 0% placeholders in random samples
- **Cascade effect:** 1 broken field contaminates 4/7 integrity indicators
- **92%** of initial statistical anomalies were data artifacts


**NEU:** - **13.8%** of all lot records (16.5% of records with a non-null value) carry a placeholder contract value below 100 EUR; 99.4% of them are exactly 0.01 or 1.00 EUR
- **Cross-country (population level, < 2 EUR):** Germany 13.8% vs France 2.2%, Italy 0.9%, Spain 1.6%
- **Origin:** 20/20 sampled records carry the placeholder in the original TED XML notice (input artifact, not an export artifact)
- **Cascade effect:** two of seven integrity indicators consume the value directly (price anomaly, contract splitting); composite coverage drops; a confounder effect size (CEM-ATE) shifts from -0.446 to -0.260 bids (42%) in a sensitivity check
- **46 of 50** top-ranked open-procedure records carried placeholder values before filtering (scoring v1.1)


## R3-RM2 (README.md)
**ALT:** 7. **Contract Amendments** -- based on Decarolis (2022)

**NEU:** 7. **Contract Amendments** -- following Decarolis et al. (2020) and Open Contracting Partnership (2024)

## R3-RM3 (README.md)
**ALT:** 1. Download TED CSV bulk data: <https://data.europa.eu/data/datasets/ted-csv>

**NEU:** 1. Download TED CSV bulk data: <https://ted.europa.eu/en/simap/developers-corner-for-reusers>

## R3-RM4 (README.md)
**ALT:** | [TED](https://data.europa.eu/data/datasets/ted-csv) (European Commission)

**NEU:** | [TED](https://ted.europa.eu/en/simap/developers-corner-for-reusers) (European Commission)

## R3-CL1 (upload-checklist.md)
**ALT:** - [ ] Figures: `paper/submission/Figure_1..4.png` (Figure_1 NEU (MD5 c08151334bab), 2–4 unveraendert). **Nur hochladen, falls das Portal die R1-Figures nicht in die Revision uebernimmt** — beim "Create a Revision"-Schritt pruefen, ob Figure 1–4 bereits als Files gelistet sind.

**NEU:** - [ ] Figures: `paper/submission/Figure_1..4.png`. **Figure_1.png IMMER hochladen und die Portal-Version ersetzen** (Figure 1 ist seit der HOLD-Runde neu gezeichnet und in Runde 3 druckgroesser gesetzt; MD5 siehe Manifest-Nachtrag Runde 3). Figure 2–4 unveraendert: nur hochladen, falls das Portal die R1-Figures nicht in die Revision uebernimmt.

## R3-CL2 (upload-checklist.md)
**ALT:**    - Figures: nur falls nicht uebernommen (s. o.), Designation "Figure".

**NEU:**    - Figures: Figure_1.png hochladen und die alte Portal-Abbildung ERSETZEN (Designation "Figure"); Figure 2–4 nur falls nicht uebernommen (s. o.).

## R3-CL3 (upload-checklist.md)
**ALT:** ## Nachtrag 2026-09-14 (HOLD-Runde)
- [ ] **Figures jetzt DOCH hochladen**, mindestens Figure 1 (neu gezeichnet); Figure 2–4 unveraendert.


**NEU:** ## Nachtrag 2026-09-14 (HOLD-Runde + Runde 3)
- [x] Figure-1-Anweisung oben und in Schritt 4 ersetzt (kein Widerspruch mehr: Figure 1 immer neu hochladen).


## R3-L1 (response-to-reviewers-R2.md)
**ALT:** Two new abbreviations introduced in this revision (κ for Cohen's kappa; OJS for the Official Journal Supplement notice reference) are defined where they first appear.

**NEU:** Two new abbreviations introduced in this revision (κ for Cohen's kappa; OJS for the Official Journal Supplement notice reference) are defined where they first appear. A third, systematic pass over the abstract, headings, body, statements and appendices (every capitalised token checked against its first occurrence) additionally expands EU (abstract, Policy Significance Statement and body), DIGIWHIST, API at its first occurrence in the gate definition of §3.4, OSF, GDPR and the eForms business-term prefix BT, and replaces table and appendix shorthand ("PH", "ER", ISO country codes) with words; standard codes (EUR, DOI, ORCID, COVID-19, licence names) are left unexpanded.

## R3-L2 (response-to-reviewers-R2.md)
**ALT:** | Consistency pass | Older passages and Figure 1 checked against the new analyses | Figure 1 redrawn with three separate pathways (unfiltered v1.1 scoring; filtered v1.2 scoring; value as a CEM matching covariate); §3.3 origin of each indicator stated consistently with Table 12; §4.5 restricted to what is measured (coverage and weighting change, not proven loss of measurement quality); §4.6 permutation-null anchoring restated (none of the 46 records affected) | Figure 1; §3.3; §4.5; §4.6; §1; §6 |

**NEU:** | Consistency pass | Older passages and Figure 1 checked against the new analyses | Figure 1 redrawn with three separate pathways (unfiltered v1.1 scoring; filtered v1.2 scoring; value as a CEM matching covariate) and set at print size; §3.3 and §4.8 origin of each indicator stated consistently with Table 12 (three extensions of this study); §4.5 restricted to what is measured, including the corrected v1.1 mechanics of the splitting indicator; §4.6 permutation-null anchoring restated (none of the 46 records affected); §4.5, §4.7 and Appendix A no longer infer from group comparisons that the value carries no information—the value is discarded because it has no substantive meaning; Appendix A flank 5 reports the lead-pair enrichment descriptively; §4.8 keeps the proxy result with the proxy | Figure 1; §3.3; §4.5; §4.6; §4.7; §4.8; Appendix A; §1; §6 |

## R3-L3 (response-to-reviewers-R2.md)
**ALT:** the nine anchored placeholder records are outside the top 50, and the sentence now says so.

**NEU:** the nine anchored placeholder records are outside the top 50, and the sentence now says so. A further pass over the older passages corrected four remaining points: §4.5 had stated that placeholder records "likewise scored 0" on the splitting indicator in scoring v1.1, whereas in v1.1 they remained in the cluster calculations and could receive positive scores set by the surrounding cluster (mean 0.126, maximum 0.990 among the 46 top-50 placeholder records); §3.3 and §4.8 now consistently name the three extensions of this study (repeat winner, price anomaly, contract splitting); §4.5, §4.7 and Appendix A previously concluded from small group differences that the nominal value "carries no independent integrity information" and is "safe to discard"—the value is now discarded because it is a fixed nominal entry with no substantive meaning, and the group comparisons are reported as descriptive diagnostics; §4.8 no longer transfers the small mean shift of the CRI proxy to "established systems", which were not recomputed, and Appendix A (flank 5) reports the lead-pair enrichment descriptively because lead pairs are selected on the indicators themselves. Figure 1 is also reset at print size (its embedded font had fallen to about 4 pt).

## R3-01b (draft.md, nach V7 WITH_LIMITS)
**ALT:** In neither version does the record's own contract value carry information into its score, so splitting cannot be assessed

**NEU:** In neither version does the record's own contract value inform its score (in v1.1 it enters the cluster sum only as a negligible amount against a threshold above 5 million EUR), so splitting cannot be assessed

# Nachtrag R3C (dritter Codex-Gegencheck auf 8ca4813)

## R3C-01 (paper/draft.md)
**ALT:** the growing literature on data quality in government IT systems (Janssen et al., 2020; Wirtz &

**NEU:** the growing literature on data quality in government information technology (IT) systems (Janssen et al., 2020; Wirtz &

## R3C-02 (paper/draft.md)
**ALT:** The author used Claude Code (Anthropic) as an AI-assisted tool for

**NEU:** The author used Claude Code (Anthropic) as an artificial intelligence (AI)-assisted tool for

## R3C-03 (paper/draft.md)
**ALT:** subreport (ELViS platform), and various Cosinex-based state solutions

**NEU:** subreport (ELViS, Elektronisches Vergabeinformationssystem), and various Cosinex-based state solutions

## R3C-04 (paper/draft.md)
**ALT:** (BOAMP/PLACE in France, ANAC/Simog in Italy)

**NEU:** (in France the official procurement bulletin BOAMP and the state purchasing platform PLACE; in Italy the tender-monitoring system Simog of the national anti-corruption authority ANAC)

## R3C-05 (paper/draft.md)
**ALT:** the composite score is computed from fewer indicators—six instead of seven.

**NEU:** the composite score is computed from fewer indicators—at most six rather than seven.

## R3C-06 (paper/draft.md)
**ALT:** **No direct test against existing scoring systems.** The previous version

**NEU:** **Limited direct test against existing scoring systems.** The previous version

## R3C-RM1 (README.md)
**ALT:** Seven integrity indicators based on the DIGIWHIST Composite Risk Indicator (CRI):

**NEU:** Seven integrity indicators; four re-implement red flags of the DIGIWHIST Corruption Risk Index (CRI), one follows the OpenTender contract-modification indicator, and three are extensions of this study (repeat winner, price anomaly, contract splitting):

## R3C-RM2 (README.md)
**ALT:** 2. **Short Deadlines** -- with legal minimum thresholds

**NEU:** 2. **Short Decision Period** -- days between notice dispatch and contract award, Z-scored within CPV group x procedure type

## R3C-RM3 (README.md)
**ALT:** - Coarsened Exact Matching (CEM) for causal inference

**NEU:** - Coarsened Exact Matching (CEM) confounder analysis (sensitivity check; observed covariates only)

## R3C-L1 (paper/submission/response-to-reviewers-R2.md)
**ALT:** and replaces table and appendix shorthand ("PH", "ER", ISO country codes) with words; standard codes

**NEU:** and replaces table and appendix shorthand ("PH", "ER", ISO country codes) with words; IT, AI and the e-procurement platform names in §5.2 (ELViS, BOAMP, PLACE, ANAC, Simog) are defined or described at first use; standard codes

## R3C-RM1b (README.md, nach Faithfulness-CONCERN)
**ALT:** Seven integrity indicators; four re-implement red flags of the DIGIWHIST Corruption Risk Index (CRI), one follows the OpenTender contract-modification indicator, and three are extensions of this study (repeat winner, price anomaly, contract splitting):

**NEU:** Seven integrity indicators: three re-implement four red flags of the DIGIWHIST Corruption Risk Index (CRI) (procedure type and no call for tenders are merged into one indicator), one follows the OpenTender contract-modification indicator, and three are extensions of this study (repeat winner, price anomaly, contract splitting):

# Nachtrag Layout 2026-09-16

## R3D-01 (draft.md, App. C Liste -> Satz; Wortlaut unveraendert)
**ALT:** Additional quality checks performed outside the version-controlled gates:
- Lot-vs-notice robustness check: 99.4% of placeholder values are exactly 0.01 or 1.00 at both lot and notice level, confirming consistency
- DÖE upstream triangulation: independent confirmation of placeholder persistence in eForms era
- Threshold sensitivity analysis: entity resolution precision at thresholds 80/85/90/95 confirms 85 as balanced choice
- H4 placeholder sensitivity: CEM-ATE with and without placeholders leads to same qualitative conclusion


**NEU:** Additional quality checks performed outside the version-controlled gates: (a) lot-vs-notice robustness check—99.4% of placeholder values are exactly 0.01 or 1.00 at both lot and notice level, confirming consistency; (b) DÖE upstream triangulation—independent confirmation of placeholder persistence in the eForms era; (c) threshold sensitivity analysis—entity resolution precision at thresholds 80/85/90/95 confirms 85 as a balanced choice; (d) H4 placeholder sensitivity—CEM-ATE with and without placeholders leads to the same qualitative conclusion.

# Nachtrag Reproduzierbarkeit 2026-09-16

## R3E-01 (draft.md §5.5, Anhang an 'Entity resolution precision')
**ALT:** The bias direction inflates rather than deflates scores, which is problematic because it generates false anomaly signals rather than suppressing real ones.

**NEU:** The bias direction inflates rather than deflates scores, which is problematic because it generates false anomaly signals rather than suppressing real ones. A second, computational limitation was found while preparing the replication package: the fuzzy-clustering stage iterated over an unordered set of names, so the merge order—and with it the canonical entities behind the three entity-based indicators (repeat winner, contract splitting, amendments)—varied with the hash seed of the run. Re-running the scoring pipeline reproduces the four entity-independent indicators exactly and the entity-based indicators for 96–99% of notices (composite Spearman ρ ≥ 0.994 against the archived scores; 46 of the 50 top-scoring open-procedure records carry placeholders in every re-run), but individual entity-based values differ for the remaining notices. All figures reported here rest on the archived score files, which are part of the replication package; the clustering has since been made order-independent.

## R3E-02 (draft.md §4.5)
**ALT:** among the 46 placeholder records in the open-procedure top 50, the mean splitting score was 0.126 (maximum 0.990).

**NEU:** among the 46 placeholder records in the open-procedure top 50, the mean splitting score in the archived v1.1 scores was 0.126 (maximum 0.990).

## R3E-03 (Letter, Additional verification, neuer Absatz)
**ALT:** –

**NEU:**
While preparing the replication package, a computational limitation of the entity resolution was found and is disclosed in §5.5: the fuzzy-clustering stage iterated over an unordered set of names, so the canonical entities behind the three entity-based indicators varied with the hash seed of the run. Re-running the pipeline reproduces the four entity-independent indicators exactly and the entity-based indicators for 96–99% of notices (composite Spearman ρ ≥ 0.994; 46 of the 50 top-scoring open-procedure records carry placeholders in every re-run). The archived score files on which all reported figures rest are now part of the replication package, and the clustering has been made order-independent.

## R3E-01b/03b (nach blindem Check): 'ρ ≥ 0.994' → 'ρ ≥ 0.99' (0.9939-Lauf der Re-Clustering-Variante eingeschlossen); 'in every re-run' → 'in every re-run of the v1.1 scoring' (Top-50-Metrik nur dort gemessen). PROBLEM des Reviewers bestaetigt: sorted()-Fix fehlte trotz Skript-Meldung in der Datei → erneut angewendet, grep-verifiziert.

## R3E-01c/03c (Runde 3 des Public-Sync-Reviews): '96–99% of notices' → je Indikator 98.0–99.7 %, Composite 96–97 %; 'in every re-run of the v1.1 scoring' → 'in the two v1.1 re-runs examined'. Z.340 Supplementary → Konzept-DOI.

## R3F-01 (DAS, nach Zenodo-Release v1.1.0)
**ALT:** archived on Zenodo (concept DOI 10.5281/zenodo.19071392, which resolves to the latest archived version; https://doi.org/10.5281/zenodo.19071392)

**NEU:** archived on Zenodo (concept DOI 10.5281/zenodo.19071392, which resolves to the latest archived version; the version archived for this revision is 10.5281/zenodo.22793891, https://doi.org/10.5281/zenodo.22793891)

## R3F-02 (Letter, Additional verification)
**ALT:** The archived score files on which all reported figures rest are now part of the replication package, and the clustering has been made order-independent.

**NEU:** The archived score files on which all reported figures rest are now part of the replication package, and the clustering has been made order-independent. The replication package has been updated accordingly and archived as a new Zenodo version (10.5281/zenodo.22793891; the version of the first submission remains available under 10.5281/zenodo.19071393); the Data Availability Statement cites both the concept DOI and this version.

## R3G-01 (Letter, Summary-Tabelle Zeile "Additional verification", 2026-09-16 Durchsicht)
**ALT:** | Additional verification | Re-derivation of all headline figures | All reproduced; ρ = 0.995 attribution, CEM matching covariate, two reporting errors, and older passages including Figure 1 corrected | §1; §3.3; §4.3; §4.5; §4.6; §4.7; §4.8; §5.5; §6; Tables 7, 11; Appendices A–B; Figure 1 |

**NEU:** | Additional verification | Re-derivation of all headline figures | All reproduced; ρ = 0.995 attribution, CEM matching covariate, two reporting errors, and older passages including Figure 1 corrected; entity-resolution reproducibility limitation disclosed and the replication package re-archived | §1; §3.3; §4.3; §4.5; §4.6; §4.7; §4.8; §5.5; §6; Tables 7, 11; Appendices A–B; Figure 1; Data Availability Statement |

Grund: Die Tabellenzeile nannte die dritte Selbst-Offenlegung (ER-Reproduzierbarkeit, §5.5 + DAS/Zenodo v1.1.0) nicht, obwohl der Fliesstext des Abschnitts sie enthaelt.
