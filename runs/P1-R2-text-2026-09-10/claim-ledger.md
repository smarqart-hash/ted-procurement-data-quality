# Claim-Ledger — P1-R2 (Text-Block Cluster B + C) — Stand VERIFY-BRIEF 2026-09-10

mode: STRICT — drei separate Checker (V1 stat B, V2 stat C, V3 literatur), nur Claim + Quelle, kein Draft.
Claim-Wortlaut: siehe `claims-to-verify.md` (identische IDs). Ergebnis: 21 SUPPORTS_EXACT / 5 SUPPORTS_WITH_LIMITS / 0 REFUTES / 1 NOT_ENOUGH_INFO.

| id | typ | evidenz_quelle | checked_against | status | scope_limit (PFLICHT-Text im Draft) | qualifier_required | attribution | cross_section | notiz |
|----|-----|----------------|-----------------|--------|--------------------------------------|--------------------|-------------|---------------|-------|
| P1-R2-C001 | stat | b11 json | n_orig/n_ph_orig/n_nonph_orig/n_null_orig/n_ope; ph_top50_valuefree_rank.py L253 | SUPPORTS_EXACT | – | nein | direkt | §4.6 (92%) | |
| P1-R2-C002 | stat | b11 json | score_5_valuefree.placeholder.budget_counts; budget_thresholds.top_1pct=936 | SUPPORTS_EXACT | – | nein | direkt | | |
| P1-R2-C003 | stat | b11 json | percentile_distribution.median/min; rank_distribution.median/max | SUPPORTS_EXACT | – | nein | direkt | | |
| P1-R2-C004 | stat | b11 json | score_6_wo_ind5 budget_counts; value_channel_diagnostics n_ind6_dilutes=41/lifts=5 | SUPPORTS_EXACT | – | nein | direkt | §4.6 Z.184 (KORREKTUR) | "unter Prozess-Mittel" = six_score < five_score |
| P1-R2-C005 | stat | b11 json | value_channel_diagnostics.indicator_means | SUPPORTS_EXACT | – | nein | direkt | | |
| P1-R2-C006 | stat | b11b json | stratified.* observed/null.mean/q025/q975/p_two_sided; permute_within_strata L199-221 | SUPPORTS_EXACT | – | nein | direkt | | |
| P1-R2-C007 | stat | b11b json | stratified.n_ph_in_top50 | SUPPORTS_EXACT | – | nein | direkt | | |
| P1-R2-C008 | stat | b12 json | data_verification; reference_check | SUPPORTS_EXACT | – | nein | direkt | §3.3 Z.82 | |
| P1-R2-C009 | stat | b12 json | selection_P1_vs_total; n_value_null=10533; indicators.py L292 | SUPPORTS_EXACT | – | nein | direkt | | Null-Ausschluss aus Code+Werten belegt |
| P1-R2-C010 | stat | b12 json | populations.P1_complete_case.comparisons | SUPPORTS_EXACT | – | nein | direkt | | |
| P1-R2-C011 | stat | b12 json | populations.P2_reliable_skipna.comparisons; effective_weights | SUPPORTS_EXACT | – | nein | direkt | | |
| P1-R2-C012 | stat | b12 json | ind5_vs_process_composite_P1_nonplaceholder | SUPPORTS_EXACT | – | nein | direkt | | "geringe Rangkorrelation", NICHT "unabhaengig" (Codex-Messreview 3) |
| P1-R2-C013 | stat | b12 json | dominance_top_1pct | SUPPORTS_EXACT | – | nein | direkt | | nicht als "keine Dominanz" lesen (Codex-Messreview 3) |
| P1-R2-C014 | stat | c1 json | populations.all_reliable.composites; cri_convergence.py L211-221 | SUPPORTS_EXACT | – | ja: "convergence by construction, not validity evidence" | direkt | §4.8 | |
| P1-R2-C015 | stat | c1 json | populations.all_reliable.component_pairs | SUPPORTS_EXACT | – | nein | direkt | | |
| P1-R2-C016 | stat | c1b json | shapley.spearman_rho per_extension (+ranges); top_5pct_overlap | SUPPORTS_EXACT | – | ja: "attribution convention, not additive shares" | direkt | | keine Prozentanteile formulieren |
| P1-R2-C017 | stat | c1b json | ind_5.marginals preceding=[] / [ind_8,ind_4,ind_6] | SUPPORTS_EXACT | – | nein | direkt | | |
| P1-R2-C018 | stat | c1b json | non_placeholder shapley block | SUPPORTS_EXACT | – | nein | direkt | | |
| P1-R2-C019 | stat | probe_2019 json indicator_types; c1c scale_verification | 6 INTEGRITY-Typen; 4 Verdicts all_verified | SUPPORTS_WITH_LIMITS | "MULTIPLE_VALID_BIDS is never calculated in the German export (status INSUFFICIENT_DATA or absent)" statt "INSUFFICIENT_DATA throughout" | nein | direkt | | 84,2% INSUFFICIENT_DATA, 15,8% Eintrag fehlt |
| P1-R2-C020 | stat | c1c json match.*; extraction_per_year.2023.n_award_refs_unparsed | 98.2%, 90.3–99.9%, 2917 | SUPPORTS_WITH_LIMITS | Zuschreibung "eForms identifier format" NICHT im JSON belegt → Draft: "2,917 award references in 2023 use an identifier format outside the OJS pattern and cannot be keyed to the TED CSV" (ohne eForms-Attribution oder mit "consistent with eForms identifiers" als Hypothese) | nein | direkt | §5.5 | |
| P1-R2-C021 | stat/spec | probe_2019 indicator_types; extract_opentender_de.py L40-52 | 6 INTEGRITY-Typen, keiner preisbasiert; TRANSPARENCY_VALUE_MISSING einzige wertbezogene | SUPPORTS_WITH_LIMITS | "among the integrity indicators calculated in the German OpenTender export" — NICHT "DIGIWHIST has no value-based indicator" (Code enthaelt LotCostOverrun-Plugin, Sekundaerquelle) | nein | direkt | §4.8/§4.9 | |
| P1-R2-C022 | stat | c1c json populations.all_reliable.components; scale_verification.decision_period | n=95659; kappa 0.909/0.933/0.440; rho 0.934/−0.034; 72.1% | SUPPORTS_EXACT | – | nein | direkt | §4.8 | |
| P1-R2-C023 | stat | c1c json composites ot_integrity_core4 | rho 0.341/0.278/0.254; n 82579; top-5% 0.42–0.52 | SUPPORTS_EXACT | – | ja: "convergent validity against the published system, not ground truth" | direkt | | |
| P1-R2-C024 | stat | c1c json placeholder_ingestion; opentender_benchmark.py L512-548 | 97.8%/0.0%/0 <100; 96.5% (n=13,862 calc.) vs 1.4% (n=68,382 calc.); 89.8%/5.5%; 70,139/0 | SUPPORTS_WITH_LIMITS | Nenner nennen: "among notices with a calculated TRANSPARENCY_VALUE_MISSING status (13,862 placeholder / 68,382 regular)" | nein | direkt | §4.8, §5.5 Z.268 (KORREKTUR), §6 | Headline-Befund; unabhaengig nachgerechnet (Master, Parquet) |
| P1-R2-C025 | literatur | Fazekas & Kocsis 2020 | akzeptiertes Manuskript, Cambridge Repository (Volltext), 2026-09-10: "each 'red flag' is weighted equally making CRI a simple arithmetic average of its components" | SUPPORTS_EXACT | – | nein | "laut Fazekas & Kocsis (2020)" | §3.3 Z.82 | VoR paywalled, Preprint inhaltsgleich |
| P1-R2-C026 | literatur | OCP 2024 Red-Flags-Guide | Volltext-PDF OCP2024-RedFlagProcurement-1.pdf, 2026-09-10: R016 (S.39), R017 (S.40), R031 (S.54), R059 (S.82) wertbasiert; R018/R003 prozessbasiert | SUPPORTS_WITH_LIMITS | Terminologie: "value-based flags such as tender value above/below category average, unreasonably low or high line items, and award-versus-final-amount differences (OCP 2024, R016/R017/R031/R059)" — NICHT "abnormally low/high prices". **NEBENBEFUND:** Referenzeintrag Z.332 traegt den 2016-Titel ("Red flags for integrity: A guide for analysis using open contracting data"); korrekter 2024-Titel: "Red flags in public procurement: A guide to using data to detect and mitigate risks", URL s.o. → Referenz korrigieren (Citation-Fix, in Response-Letter offenlegen) | nein | "laut OCP (2024)" | Referenzliste Z.332; §3.3 (ind_8-Zitat) | |
| P1-R2-C027 | literatur | Csáki & Prier 2018; Prier et al. 2018 | Volltexte 2026-09-10 nicht zugaenglich (Springer-Login, Inderscience 403); nur Abstracts | NOT_ENOUGH_INFO (frisch) | – | – | – | §2 Z.51 | In R1 per Stefan-geliefertem Volltext verifiziert (Memory `paper-revision-status`, Citation-Audit 2026-06-04: Csáki&Prier = missing values, keine Fixed-Nominal-Platzhalter). **Draft-Regel:** KEIN neuer Claim ueber diese Quellen; §4.8 verweist nur auf §2 ("consistent with the missing-value characterisation in prior TED data-quality work, §2"). |

## Offene Aktionen fuer DRAFT
1. C004 → Z.184 korrigieren: "1 of 46" beruht auf dem 6er (ind_6 traegt Platzhalterwert); durch wertfreien 5er (5/46 Top-50, 38/46 Top-1%) ersetzen ODER beide nennen mit Erklaerung.
2. C024 → §5.5 Z.268 korrigieren: OpenTender ingestiert Platzhalter NICHT als Betrag; Exposition gilt fuer TED-CSV-Direktnutzer.
3. C026 → Referenz Z.332 (OCP 2024) Titel+URL korrigieren; in Response-Letter als Citation-Korrektur offenlegen.
4. C019/C020/C021/C024 → scope_limit-Text WOERTLICH in den Draft.
5. C014/C016/C023 → Qualifier ("by construction", "attribution convention", "not ground truth") im Satz selbst.
6. C027 → kein neuer Claim; nur Querverweis §2.
