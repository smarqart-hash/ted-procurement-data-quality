# Reviewer Reports — DAP-2026-0083

> Decision: **Major Revisions**, 03-Jun-2026. Revision due **02-Aug-2026**.
> Associate Editor: Dr. David Love Opeyemi. Editors-in-Chief: Zeynep Engin, Jon Crowcroft, Stefaan Verhulst.
> Portal: mc.manuscriptcentral.com/dataandpolicy
> Paper: "Silent Placeholder Contamination in EU Procurement Data: A Field-Level Audit of TED Contract Values"

Dies ist die **autoritative Kopie der Original-Reviewer-Kommentare**. Das Cluster-Mapping
und die Response-Strategie leben in `docs/plans/2026-06-03-major-revision-plan.md`.
Die Punkt-fuer-Punkt-Antworten kommen in `response-to-reviewers.md` (anzulegen).

---

## Associate Editor (Dr. David Love Opeyemi)

Novel study, ongoing institutional and data governance challenge in TED. Editorial observations:

1. **Policy significance statement** sollte explizit relevante EU-Policy-Frameworks, Standards
   oder Governing Documents referenzieren. Insbesondere "standard quality checks" in
   identifizierbaren TED-Validierungsprotokollen oder eForms-Provisionen verankern.
2. Klarer **delineieren wo Placeholder-Kontamination empirisch beobachtet** wurde — across
   datasets, countries, systems. Verstaerkt Generalisierbarkeit + praktische Relevanz.
3. In Related Work **"placeholder contamination" in zugaenglichen Begriffen** fuer Policymaker,
   Practitioner, Non-Technical-Leser definieren.
4. **Impersonaler/scholarly Ton** durchgaengig. "we"/"our" → academic objectivity.
5. **Praktische Implikationen** weiter ausfuehren: early-stage tender validation/screening,
   tender evaluation systems, procurement risk management, evidence-based decision-making in
   public infrastructure projects.

## Reviewer 1 (niedrig, "ready for publication with minor revisions")

Well-grounded, timely, original, practically sound. "I myself have been using TED database
without prior examination of the data quality."

**Major:**
- **#1** Author speculates fragmented German e-procurement system causes higher PH rate vs
  centralized FR/IT. Highly speculative, requires further explanation (Reviewer agrees, but
  may propel vivid discussions).

**Minor:**
- **#2** Cascade diagram (Figure 1) is bi-lingual → correct in final version.
- **#3** Ind_7 merged into Ind_3 poorly explained (§3.3). Suggest brief schematic mapping of
  indicators (readership not technical experts).
- **#4** §4.3 Upstream Validation (DÖE): why were these data exports selected (randomly or on
  purpose?) — may jeopardize generalizability. If these were the only ones available, state clearly.
- **#5** Language → camera-ready. Metadata says 'IndependAnt Scholar'. First-person plural throughout.

## Reviewer 2 (niedrig, praezise/technisch)

- **#2.1** Figure 1 (cascade, p.11+24) German labels: "Verzerrte Gewichtung", "Artefakte",
  "Effektgröße instabil" → translate to English. Caption "F1. figure 1" redundant → simplify.
- **#2.2** Author distinguished "version-controlled" from "pre-registered" gates (committed to
  Git before data contact). Confirm repo (currently public) **remains public after publication**.
- **#2.3** Hypothesis qualifier ("we hypothesize ..." §5.2) should also appear in **abstract and
  conclusion** — to prevent reader thinking software-level mechanism is confirmed rather than inferred.
- **#2.4** First recommendation §5.4 (software vendors) relies on mechanism hypothesis → add
  statement that direct platform-level attribution still requires further study, specifically
  "matching notice IDs to submission platform identifiers".
- **#2.5** **Robustness check:** rank correlation of composite scores between seven-indicator and
  eight-indicator (non-merged) specifications across a random sample, to verify the merge does not
  significantly alter composite score distribution (§4.5).
- **#2.6** Methodological clarification: was **spike detection diagnostic** or based on a
  predefined threshold?

## Reviewer 3 (Attachment, mittel, handwerklich)

- **#3.1** Introduction: "Do not include the result of the study in the introduction."
- **#3.2** Related work: define **IS** (Information Systems) in data quality literature at first use.
- **#3.3** Data/Methods: **Table 1 is missing.**
- **#3.4** "Contract amendments (ind_8)": only 7 indicators mentioned → should be ind_7.
- **#3.5** Present data analysis using tables/figures in Data/Methods section.
- **#3.6** Results: **No tables presented. Tables 3 and 10 mentioned but not included.**
- **#3.7** Table/Figure numbering sequence not in order.
- **#3.8** DÖE temporal coverage (6 monthly snapshots / 14 months) thin for trend claims.
- **#3.9** Results section requires full review to better present results. Tables and Figures missing.

## Reviewer 4 (hoch, substanziell — Major Revisions)

Timely, highly relevant, fills important gap. Promising direction. Several substantive issues:

- **#4.1 Selection of indicators.** Price anomaly lacks clear definition (§3.3). Benford's Law?
  How connected to value calculation? Short deadlines could be harmonized with cited papers'
  definitions. Be more explicit, or explore OpenTender portal indicators.
- **#4.2 Main findings effect.** p.10 92%-finding: unclear WHICH indicators drive substantial
  findings. Single bidding, short deadlines, procedure transparency are NOT directly affected by
  value placeholder. Unclear whether contaminated results from cited studies come from aggregating
  or examining indicators separately. Which are most affected? How aggregated, what justification?
  Paper stops short of comparing to existing methodologies.
- **#4.3 Connection with established indicators.** More thorough engagement with established
  indicators (OpenTender portal, cited papers). Introduces measures without situating within
  broader landscape of composite indicators. Separate (sub)section: how indicators relate to/
  complement/diverge from established alternatives, ideally convergent/discriminant validity.
- **#4.4 Data processing and comparing countries.** Are placeholder-value contracts included in
  existing calculations (CRI, OpenTender) or excluded during processing? Selection of comparator
  countries + large discrepancy in total contracts (Italy, Spain) — to what does this relate?
  Include different country thresholds for which tenders are necessary.

## Reviewer 5 (Attachment "Overall Comment", niedrig, positiv)

Great study, relevant, timely. Abstract well-written. Introduction very good.
- **#5.1** Introduction: do not include study results in introduction (dupliziert #3.1).
- **#5.2** Related works: define IS at first use (dupliziert #3.2).
- **#5.3** Table 1 is missing (dupliziert #3.3).
- **#5.4** ind_8 → should be ind_7 (dupliziert #3.4).
- **#5.5** Present analysis using tables/figures (dupliziert #3.5).
- **#5.6** No tables; Tables 3 and 10 mentioned not included (dupliziert #3.6).
- **#5.7** Table/Figure numbering out of order (dupliziert #3.7).
- **#5.8** DÖE 6-snapshot/14-month coverage thin for trends (dupliziert #3.8).
- **#5.9** Results section needs full review; tables and figures missing.

---

## Konsens-Hotspots (mehrfach genannt)

| Thema | Wer |
|---|---|
| **Tabellen fehlen (1, 3, 10)** | R3 (3×), R5 (3×) — staerkster Konsens |
| **Figure 1 bilingual** | AE, R1, R2 |
| **first-person we/our** | AE, R1 |
| **ind_8 bei 7 Indikatoren** | R3, R5 |
| **Intro-Results raus** | R3, R5 |
| **IS definieren** | R3, R5 |
| **DÖE-Coverage duenn** | R3, R5 |
| **Hypothesis-Qualifier (Mechanismus inferiert)** | R2, R4 (implizit), AE |
| **Engagement mit OpenTender/CRI** | R4 (Kern), R2 (Rank-Robustness) |
| **92%-Mechanik / welche Indikatoren** | R4 (Kern) |
