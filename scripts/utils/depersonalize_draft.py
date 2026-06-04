"""A3 — Cluster A: ersetzt first-person-plural (we/our) durch Singular-Autor-Stil.

Exakte Phrasen-Ersetzung (kein Regex-Pattern), damit Grammatik glatt bleibt und
Literatur-Titel / AI-Disclosure / Zitate NICHT getroffen werden. Idempotent: jede
Ersetzung trifft nur die alte Fassung; mehrfaches Ausfuehren ist sicher.

AUSGENOMMEN (bewusst NICHT ersetzt):
- Z.296 Literatur-Titel "Detecting data errors: Where are we and what needs to be done?"
- AI-Disclosure (nutzt "the author" — bereits korrekt)
- Cover Letter: separat behandelt (eigene Datei)
"""

from __future__ import annotations

import sys
from pathlib import Path

# (alt, neu) — vollstaendige, eindeutige Fragmente. Reihenfolge irrelevant (kein Overlap).
REPLACEMENTS: list[tuple[str, str]] = [
    # Abstract
    ("**Methods.** We develop a three-stage field audit method",
     "**Methods.** This paper develops a three-stage field audit method"),
    ("Before detection, 92% of top-scoring anomalies in our framework were",
     "Before detection, 92% of top-scoring anomalies in the study's framework were"),
    ("We provide reproducible diagnostics and open analysis code.",
     "Reproducible diagnostics and open analysis code are provided."),
    # Policy Significance
    ("We show that 13.8% of German construction contract values in TED are",
     "This study shows that 13.8% of German construction contract values in TED are"),
    ("We recommend mandatory use of the existing eForms",
     "This study recommends mandatory use of the existing eForms"),
    # Intro
    ("We show that 13.8% of German construction procurement records",
     "This study shows that 13.8% of German construction procurement records"),
    ("In our own integrity scoring framework, we discovered the problem only after",
     "In the study's own integrity scoring framework, the problem emerged only after"),
    ("Our contribution is threefold. First, we develop a transferable three-stage audit method",
     "This paper's contribution is threefold. First, it develops a transferable three-stage audit method"),
    ("Second, we apply this method to document a data quality failure",
     "Second, it applies this method to document a data quality failure"),
    ("Third, we demonstrate the downstream consequences through a cascade analysis",
     "Third, it demonstrates the downstream consequences through a cascade analysis"),
    ("Section 3 describes our dataset, audit methodology",
     "Section 3 describes the dataset, audit methodology"),
    # Related Work
    ("an approach we adopt in this study.", "an approach adopted in this study."),
    ('This creates what we term "silent data corruption"',
     'This creates what this paper terms "silent data corruption"'),
    ("Our three-stage audit method could be applied to verify whether UK",
     "This three-stage audit method could be applied to verify whether UK"),
    ("documented the closest analogue to our finding:",
     "documented the closest analogue to the present finding:"),
    # Data and Methods
    ("The lot-vs-notice distinction is immaterial for our analysis:",
     "The lot-vs-notice distinction is immaterial for the present analysis:"),
    ("We apply a two-stage entity resolution algorithm:",
     "A two-stage entity resolution algorithm is applied:"),
    ("We construct seven integrity indicators following the DIGIWHIST",
     "Seven integrity indicators are constructed following the DIGIWHIST"),
    ("Before analyzing results, we defined three validation gates",
     "Before analyzing results, three validation gates were defined"),
    ("We use the term \"version-controlled\" rather than \"pre-registered\"",
     "The term \"version-controlled\" is used rather than \"pre-registered\""),
    # Results 4.1-4.4
    ("export artifact), we drew a stratified random sample of 20 records",
     "export artifact), a stratified random sample of 20 records was drawn"),
    ("For each record, we retrieved the original TED XML notice",
     "For each record, the original TED XML notice was retrieved"),
    ("or an EU-wide phenomenon, we analyzed the complete TED CSV bulk data",
     "or a broader phenomenon, the complete TED CSV bulk data was analyzed"),
    ("These population-level results revise our initial XML-based finding",
     "These population-level results revise the initial XML-based finding"),
    ("Moreover, we identified a new placeholder type absent from historical",
     "Moreover, a new placeholder type was identified, absent from historical"),
    ("cross-sector phenomenon, we analyzed DÖE data across all 42 CPV divisions.",
     "cross-sector phenomenon, DÖE data was analyzed across all 42 CPV divisions."),
    # Cascade / downstream
    ("confounder analysis):** We tested whether joint bidding",
     "confounder analysis):** This study tested whether joint bidding"),
    ("informationally destructive—we compared indicator distributions",
     "informationally destructive—indicator distributions were compared"),
    ("To further assess the practical consequences, we conducted a systematic hypothesis sweep",
     "To further assess the practical consequences, a systematic hypothesis sweep was conducted"),
    ("The proxy is therefore a methodologically faithful approximation on our data,",
     "The proxy is therefore a methodologically faithful approximation on the present data,"),
    ("To illustrate transferability, we applied the distributional spike check",
     "To illustrate transferability, the distributional spike check was applied"),
    ("placeholders is beyond our current scope but would further validate",
     "placeholders is beyond the present scope but would further validate"),
    ("This hypothesis is consistent with our finding that French, Italian",
     "This hypothesis is consistent with the finding that French, Italian"),
    ("submission platforms—a valuable extension beyond our current scope.",
     "submission platforms—a valuable extension beyond the present scope."),
    ("the gap is in implementation, at least within the months we observe.",
     "the gap is in implementation, at least within the months observed."),
    ("In our hypothesis sweep (Appendix C), three of six hypotheses",
     "In the hypothesis sweep (Appendix C), three of six hypotheses"),
    ("we have not, however, tested the input interfaces of these platforms directly.",
     "the input interfaces of these platforms were not, however, tested directly."),
    # Discussion / Limitations
    ("(14% false positive rate in our validation).",
     "(14% false positive rate in the validation)."),
    ("Several limitations qualify our findings.",
     "Several limitations qualify these findings."),
    ("This means we cannot rule out that true precision is substantially below our target.",
     "This means true precision cannot be ruled out as substantially below the target."),
    ("below-threshold procurement, which we cannot assess.",
     "below-threshold procurement, which cannot be assessed here."),
    ("notices (a separate compliance issue), our sample is not representative",
     "notices (a separate compliance issue), the sample is not representative"),
    ("Our temporal-baseline normalization (half-year cohorts) partially addresses this concern, but we cannot fully disentangle",
     "The temporal-baseline normalization (half-year cohorts) partially addresses this concern, but pandemic effects cannot be fully disentangled from"),
    ("Our findings reveal a data quality taxonomy", "This study reveals a data quality taxonomy"),
    ("software engineering question beyond our scope.",
     "software engineering question beyond the present scope."),
    # Conclusion
    ("In our own seven-indicator framework, the cascade is substantial:",
     "In the study's own seven-indicator framework, the cascade is substantial:"),
    ("Before we applied our audit method, 92% of top-scoring anomalies in our framework were",
     "Before the audit method was applied, 92% of top-scoring anomalies in the framework were"),
    ("The three-stage audit method we present—spike detection",
     "The three-stage audit method presented here—spike detection"),
    ("Specifically, we call on the maintainers of OpenTender",
     "Specifically, this paper calls on the maintainers of OpenTender"),
    ("We encourage researchers using TED data to apply these diagnostics",
     "Researchers using TED data are encouraged to apply these diagnostics"),
    # Related Work (Runde 2)
    ('database literature.** Our concept of "silent data corruption" connects',
     'database literature.** The concept of "silent data corruption" advanced here connects'),
    ("metrics that would classify placeholder-contaminated fields as high-quality. Our findings suggest that such frameworks",
     "metrics that would classify placeholder-contaminated fields as high-quality. These findings suggest that such frameworks"),
    ("when indicators are correlated. Saisana and Tarantola (2002) recommended sensitivity analysis and uncertainty quantification as standard practice for composite indices. Our study provides an empirical demonstration",
     "when indicators are correlated. Saisana and Tarantola (2002) recommended sensitivity analysis and uncertainty quantification as standard practice for composite indices. This study provides an empirical demonstration"),
    # Data and Methods (Runde 2)
    ("We analyze all contract award notices (CANs) published in TED",
     "This study analyzes all contract award notices (CANs) published in TED"),
    ("preserve consistency with the released code, configuration files, and replication data; consequently there is no separate indicator labeled ind_7 in our scheme.",
     "preserve consistency with the released code, configuration files, and replication data; consequently there is no separate indicator labeled ind_7 in this scheme."),
    ("missing call for tenders, which exhibited Pearson r = 0.84 in our data—exceeding",
     "missing call for tenders, which exhibited Pearson r = 0.84 in the present data—exceeding"),
    ("placeholders) produce extreme scores. The contract value thus enters directly as the quantity being assessed, which is precisely why a fabricated placeholder value distorts this indicator (Section 4.5). In our initial specification (v1.0),",
     "placeholders) produce extreme scores. The contract value thus enters directly as the quantity being assessed, which is precisely why a fabricated placeholder value distorts this indicator (Section 4.5). In the initial specification (v1.0),"),
    # Gate G1 (Runde 2)
    ("rates invisible at n = 50. We report both the original XML results and the population analysis",
     "rates invisible at n = 50. Both the original XML results and the population analysis are reported"),
    # Results (Runde 2)
    ("(all p < 0.001). We retain the XML-level verification (Section 4.1) as evidence",
     "(all p < 0.001). The XML-level verification (Section 4.1) is retained as evidence"),
    ("which was mandated from October 2023. We retrieved all CPV-45 notices",
     "which was mandated from October 2023. All CPV-45 notices were retrieved"),
    ("(Cramér's V = 0.357). We conclude that placeholder contamination is a system-wide problem",
     "(Cramér's V = 0.357). Placeholder contamination is, on this evidence, a system-wide problem"),
    ("10.7% placeholder rate strengthens rather than weakens our argument:",
     "10.7% placeholder rate strengthens rather than weakens the argument:"),
    ("worth retaining as a separate data-quality covariate. We frame this association as exploratory:",
     "worth retaining as a separate data-quality covariate. This association is framed as exploratory:"),
    ('an identical normalization basis. We make no claim that Germany lies in a "normal range,"',
     'an identical normalization basis. No claim is made that Germany lies in a "normal range,"'),
    # Discussion (Runde 2)
    ("(non-null values that are genuine). We recommend that researchers report both metrics.",
     "(non-null values that are genuine). Researchers are encouraged to report both metrics."),
    ("**Silent contamination extends beyond VALUE_EURO.** Our three-stage audit method",
     "**Silent contamination extends beyond VALUE_EURO.** The three-stage audit method"),
    ("would further validate the method's transferability. We encourage other researchers to apply",
     "would further validate the method's transferability. Other researchers are encouraged to apply"),
    ("through the DÖE/BKMS (Bekanntmachungsservice) intermediary hub. We hypothesize that mandatory value fields",
     "through the DÖE/BKMS (Bekanntmachungsservice) intermediary hub. This paper hypothesizes that mandatory value fields"),
    ("**Temporal trends suggest the problem is worsening.** Our time series analysis (Figure 4)",
     "**Temporal trends suggest the problem is worsening.** The time series analysis (Figure 4)"),
    ("**Adversarial review should be methodological standard.** Our study employed systematic adversarial self-review",
     "**Adversarial review should be methodological standard.** This study employed systematic adversarial self-review"),
    ("This process prevented three false findings from reaching publication (Appendix A). We recommend that procurement transparency studies adopt",
     "This process prevented three false findings from reaching publication (Appendix A). Procurement transparency studies should adopt"),
    ("Based on our findings, we propose five concrete recommendations",
     "Based on these findings, five concrete recommendations are proposed,"),
    ("with structured reasons. This mechanism should be mandated when contract values are not disclosed, replacing the current practice of entering placeholder values. Our DÖE analysis shows that this mechanism exists",
     "with structured reasons. This mechanism should be mandated when contract values are not disclosed, replacing the current practice of entering placeholder values. The DÖE analysis shows that this mechanism exists"),
    ("(for TED and DÖE operators). Our data shows that the placeholder problem is also present",
     "(for TED and DÖE operators). The present data shows that the placeholder problem is also present"),
    # Limitations (Runde 2)
    ("**Sectoral scope.** Our primary analysis covers only CPV division 45",
     "**Sectoral scope.** The primary analysis covers only CPV division 45"),
    ("representing an estimated 60% of EU construction procurement volume. We checked these four markets comprehensively;",
     "representing an estimated 60% of EU construction procurement volume. These four markets were checked comprehensively;"),
    ("for below-threshold procurement, which cannot be assessed here. Our research identified no nationwide historical source",
     "for below-threshold procurement, which cannot be assessed here. This research identified no nationwide historical source"),
    ("**No external validation of integrity scores.** Our integrity scoring framework follows",
     "**No external validation of integrity scores.** The integrity scoring framework follows"),
    ("at the field level—documenting the prevalence, origin, and downstream effects of placeholder contamination. We do not analyze whether placeholders are concentrated",
     "at the field level—documenting the prevalence, origin, and downstream effects of placeholder contamination. This study does not analyze whether placeholders are concentrated"),
    ("the legal basis for value withholding under §39(6) VgV. We flag buyer-level and supplier-level placeholder analyses",
     "the legal basis for value withholding under §39(6) VgV. Buyer-level and supplier-level placeholder analyses are flagged"),
    ("Our analysis code, scoring configuration, and audit protocols are publicly available",
     "The analysis code, scoring configuration, and audit protocols are publicly available"),
    # Appendix (Runde 2)
    ("We conducted systematic adversarial review after each analytical step, identifying five potential lines of criticism",
     "Systematic adversarial review was conducted after each analytical step, identifying five potential lines of criticism"),
    # Runde 3 — Reststellen
    ("We could not run the published OpenTender pipeline itself:",
     "The published OpenTender pipeline itself could not be run here:"),
    ("upward bias in anomaly scores. We estimate approximately 440 buyer clusters",
     "upward bias in anomaly scores. An estimated 440 buyer clusters"),
    ("falls below the threshold—a marginal result that we flag as a substantive limitation",
     "falls below the threshold—a marginal result flagged as a substantive limitation"),
    ("We report the result transparently and quantify the downstream impact of potential false positive merges",
     "The result is reported transparently and the downstream impact of potential false positive merges is quantified"),
    ("We conducted a systematic hypothesis sweep testing nine structural and contextual factors",
     "A systematic hypothesis sweep tested nine structural and contextual factors"),
    ("We classified 100 randomly sampled merge pairs (50 buyers, 50 suppliers),",
     "100 randomly sampled merge pairs (50 buyers, 50 suppliers) were classified,"),
]


def main() -> int:
    path = Path("paper/draft.md")
    text = path.read_text(encoding="utf-8")
    misses = []
    for old, new in REPLACEMENTS:
        if old in text:
            text = text.replace(old, new, 1)
        elif new not in text:  # weder alt noch neu -> Fragment stimmt nicht
            misses.append(old[:60])
    path.write_text(text, encoding="utf-8")
    if misses:
        print(f"WARN {len(misses)} Fragmente nicht gefunden (Wortlaut pruefen):")
        for m in misses:
            print(f"  - {m}")
        return 1
    print(f"OK {len(REPLACEMENTS)} Ersetzungen angewandt (oder bereits angewandt).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
