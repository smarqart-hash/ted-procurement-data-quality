# R3-Akzeptanz-Linse — DAP-2026-0083, Revisionsrunde 2

**Meta (Deutsch).** Rolle: Reviewer 3, Data & Policy, zweite Revisionsrunde. Haltung laut Persona-Kalibrierung
(`companion/personas/reviewer-datapolicy.md`) und Reviewer-Report: wohlgesonnen, methodisch scharf, vorherige
Empfehlung "minor revisions" mit zwei Punkten als "core of the argument". Gelesen: eigener Report R1
(`paper/submission/reviewer-reports-DAP-2026-0083-R1.md`), revidierter Auszug
(`runs/P1-R2-text-2026-09-10/final-r3-lens-extract.md`), Antwortschreiben
(`paper/submission/response-to-reviewers-R2.md`). Keine Mess-Artefakte, kein Ledger konsultiert — Bewertung
stuetzt sich ausschliesslich auf die drei genannten Texte. Gutachten-Text folgt unten auf Englisch, wie im
echten Peer-Review-Register.

---

## Part 1 -- Sentence-by-sentence disposition of my own report

### Paragraph 1 (ind_5 / circularity)

**(a) "the finding ... is not an empirical novelty, but ... an analytic inevitability that follows directly
from the indicator's definition."**
- Status: **ADRESSIERT**
- Manuscript: Section 4.6, paragraph 2 -- "a fabricated nominal value yields an extreme price-anomaly score is not an
  empirical discovery but an analytic consequence of the indicator's definition, since ind_5 is the
  standardized log contract value and 0.01 EUR in a cohort of contracts in the millions must lie in the
  tail (Section 3.3)."
- Letter: R3.1a -- concession stated explicitly, "the dominant driver" wording removed.
- Ueberzeugt: **ja.** The concession is stated at the outset, not hedged into a subordinate clause, and the
  section is reframed around reach rather than discovery. This is exactly the correction I asked for.

**(b) the threshold aside (Germany publishes only above a threshold, narrowing the cohort and pushing a
nominal value further into the tail).**
- Status: **TEILWEISE ADRESSIERT**
- Manuscript: not visible as an explicit sentence in the excerpt I have (Section 4.6 paragraph 2 states the general
  inevitability but does not spell out the above-threshold/cohort-narrowing mechanism). The letter asserts
  this is "consistent with the above-threshold limitation already stated in Section 5.2" -- a section outside my
  excerpt, so I cannot verify the wording myself.
- Letter: R3.1a, second sentence.
- Ueberzeugt: **teilweise.** I accept the author's characterization in good faith, but this was my own
  aside, not the paper's core claim, so I don't weight it heavily. I would still prefer one explicit clause
  tying the threshold-truncation mechanism to the tail-extremity argument in Section 4.6 itself, since that is
  where the inevitability claim is made.

**(c) "these records merited attention on process grounds alone, and ... ind_5 was adding noise rather than
signal."**
- Status: **ADRESSIERT**
- Manuscript: Section 4.6, paragraph 3 -- value-free five-indicator retention (5/46 top-50, 38/46 top-1%) plus a stratified
  permutation null (1,000 draws); every observed retention statistic falls inside the null interval; the
  text states plainly that "the reviewer's reading can be neither confirmed nor refuted from the top-50
  selection."
- Letter: R3.1b, full response with the same numbers and design.
- Ueberzeugt: **ja.** This is the strongest single piece of the revision -- the alternative reading was
  tested rather than argued against, the design (strata permutation, anchored singleton strata disclosed)
  is transparent, and the conclusion is honestly bounded rather than oversold in either direction.

**(d) "whether ind_5 belongs in the composite at all."**
- Status: **ADRESSIERT**
- Manuscript: new Section 4.9, explicit position -- "Retaining ind_5 reproduces the audited specification; it does
  not endorse its inclusion or equal weighting in operational risk screening."
- Letter: R3.1c.
- Ueberzeugt: **ja.** A real position is taken instead of a non-committal shrug.

**(e) "whether equal weighting is appropriate when one indicator is mechanically linked to a raw input
variable while the others capture procedural signals."**
- Status: **ADRESSIERT**
- Manuscript: Section 4.9, four specification variants compared (Table 15); recommendation to report value-
  dependent indicators as a separate dimension rather than average them into one score; weighting question
  left explicitly open with reasons given (no external criterion available).
- Letter: R3.1c.
- Ueberzeugt: **ja**, with a caveat noted in Part 2 below (leaving the question open is the right call
  given the data, but it does mean the composite used throughout the rest of the paper is unchanged).

**(f) "a clearer engagement with the circularity of this argument needs more substantiated attention."**
- Status: **ADRESSIERT**
- Manuscript/Letter: the combination of (a), (c), (d), (e) above.
- Ueberzeugt: **ja.** Taken together this is materially more than "clearer engagement" -- it is a new
  empirical test (permutation null) plus a new specification analysis (Section 4.9), not just better prose.

### Paragraph 2 (CRI relation)

**(g) "only 3 of the CRI red flags ... are shared between the two frameworks."**
- Status: **ADRESSIERT**
- Manuscript: Section 4.7 / Section 4.8 / Table 12-13 now use one consistent count -- "three core process indicators plus
  contract modification."
- Letter: R3.2a -- discloses that the previous version said "three" in Section 4.7 and "four" in Section 4.8; now aligned.
- Ueberzeugt: **ja.**

**(h) "what the remaining indicators add" (ind_4, ind_5, ind_6).**
- Status: **ADRESSIERT**
- Manuscript: Section 4.8, Shapley attribution over the 4 possible orderings of the non-core indicators identifies
  repeat winner (ind_4) as the largest driver of divergence from the CRI proxy (-0.167), price anomaly
  (ind_5) second (-0.059), contract splitting and contract amendments negligible in rank correlation (ind_6
  matters only for top-5% overlap).
- Letter: R3.2b.
- Ueberzeugt: **ja.** This is a genuine quantitative answer to "what do they add," properly caveated as
  signed contributions under an attribution convention, not intrinsic shares.

**(i) "ind_5 introduces circularity concerns while ind_6 produces a methodological cascade artifact ...
If the distinctive contribution rests on ind_5 and ind_6, the circularity and cascade issues
become central rather than peripheral."**
- Status: **ADRESSIERT**
- Manuscript: Section 4.8, "Where the added value lies" -- states plainly that the framework is not offered as an
  improvement on the CRI, that it is "the vehicle for the audit," and that the two drivers of divergence
  from the CRI core (repeat winner, price anomaly) "are data-quality findings, not construct-validity
  findings."
- Letter: R3.2b, second half.
- Ueberzeugt: **ja.** This is the single most important sentence-level change in the revision -- it takes my
  point exactly as intended (the circularity/cascade issues are not a footnote, they are what the paper's
  own extensions are made of) and states it without hedging.

**(j) "Without convergent or discriminant validity evidence against an external benchmark, the reader
cannot determine whether the framework improves upon, merely replicates, or potentially degrades the
measurement quality of the established CRI."**
- Status: **ADRESSIERT**
- Manuscript: new Table 14, external benchmark against the published OpenTender.eu export (98.2% match),
  component-wise agreement (kappa = 0.909 single-bidder, kappa = 0.933 procedure type, kappa = 0.440 call-for-tender,
  rho = -0.036 decision period), index-level correlation weak (rho = 0.25-0.34).
- Letter: R3.2c.
- Ueberzeugt: **ja**, this is real external validation data, not a proxy stand-in, and the agreement pattern
  is reported honestly (strong on two components, weak/absent on two, weak at index level).

**(k) "improves/replicates/degrades" the CRI.**
- Status: **ADRESSIERT, but left explicitly open** -- this is the correct outcome given the evidence, not a
  dodge.
- Manuscript: Section 4.8 -- "whether the framework improves or degrades measurement quality cannot be settled by
  this benchmark and remains open (Section 5.5)."
- Letter: R3.2c.
- Ueberzeugt: **ja.** I asked a question that a single benchmark of non-overlapping composites cannot
  answer, and the author says so instead of manufacturing a conclusion. That is the right scientific
  response to an unanswerable-as-posed question.

**(l) "I would encourage the authors to discuss more candidly where the added value of their framework lies
relative to the CRI."**
- Status: **ADRESSIERT**
- Manuscript: Section 4.8, "Where the added value lies" paragraph (see (i) above); Conclusion (Section 6) aligned to the
  same framing ("The framework is the vehicle for that audit, not its contribution").
- Letter: R3.2b.
- Ueberzeugt: **ja.**

---

## Part 2 -- Residual concerns (new to this round)

**MINOR -- manuscript length.** Body text is now approximately 12,820 words against the journal's approximately 8,000-word guideline
(60% over), driven almost entirely by the material answering me (Sections 4.6, 4.8, 4.9, 5.5). The author already
offers in the cover letter to move the Section 4.9 specification-variant detail and the Table 14/15 notes to
Supplementary Material. I would take that offer up -- the reviewer-facing substance (permutation null,
Shapley attribution, OpenTender benchmark, specification comparison) needs to stay somewhere citable, but
the main text does not need every robustness table inline.

**MINOR -- threshold-truncation point not written into the text itself.** See (b) above. The letter agrees
with my aside but I cannot confirm from the excerpt that Section 5.2 (or 4.6) actually states the mechanism in
those terms. One explicit sentence would close this.

**MINOR -- permutation-null anchoring.** 9 of the 46 placeholder records sit in 313 singleton strata (CPV
group x half-year x missingness pattern) that cannot be permuted and are held at their observed
configuration. This is a defensible practical necessity given sparse strata, but the manuscript does not
say which direction this biases the null (conservative toward retaining the null, or the reverse). A
one-sentence characterization would strengthen an otherwise well-designed test.

**Anmerkung -- two disclosed self-corrections this round.** The "1 of 46" retention figure and the "existing
systems ... exposed wherever they ingest the affected TED value fields" claim are both withdrawn and
replaced with tested figures. This is exactly the right way to handle an error found under review pressure,
and I read it as a credibility asset, not a liability -- but it is the second round in which a clean,
narratively convenient number turned out to route through an unaudited channel (ind_6 carrying the
placeholder forward; an untested assumption about OpenTender's ingestion). I would ask the author to give
the paper's other headline figures (the 42% confounder-effect shift, the 92% pre-filter figure, the
6-15x cross-country ratio) one more pass with the same adversarial posture before production, not because I
doubt any specific one, but because the pattern that produced both corrections is the paper's own thesis
applied to itself.

**Anmerkung -- composite still used for the paper's own headline numbers.** The "Where the added value lies"
paragraph candidly states that ind_4/ind_5/ind_6 are data-quality rather than construct-validity
contributions, while the abstract's and conclusion's own headline statistics (composite coverage, the 42%
confounder shift, the 92%-then-corrected pre-filter framing) still run through the same seven-indicator
composite. I do not think this is a contradiction -- the composite is the deliberately-flawed instrument the
audit is built around, not a claimed-valid risk score -- but a reader who stops at the abstract could come
away crediting the framework with more measurement validity than the body now claims for it. One clarifying
half-sentence in the abstract or Policy Significance Statement (something to the effect that the framework
is the audit's instrument, not a validated risk index) would preempt that misreading.

**Anmerkung -- discriminant validity waived by definitional argument.** Section 5.5 states no discriminant-validity
evidence is offered "because the data contain no criterion that a valid integrity score should be
uncorrelated with." Defensible, but a construct-irrelevant covariate (notice language, submission weekday,
contracting-authority name length) would have served as a cheap minimal discriminant check. Not required for
acceptance, but an easy strengthening if the authors want one more validity data point in a future version.

None of the above rises to MAJOR. All are refinements to an already-substantive response, not blocking
issues.

---

## Part 3 -- Verdict

**Verdict: ACCEPT** (the six residual points above are offered as optional strengthening, not conditions).

Both points I flagged as "core of the argument" in the previous round have been met with genuine new
analysis rather than rhetorical softening: the ind_5 circularity concession is stated up front and its
practical reach is measured against a proper permutation null that tests my own alternative reading
honestly, and the CRI relationship is now quantified two ways (an internal Shapley attribution and an
external OpenTender benchmark) with a candid statement of where the framework's added value does and does
not lie. Two self-corrections were disclosed unprompted rather than smoothed over, which is exactly the
conduct I want to see under review pressure. The unresolved question -- whether ind_5 carries real signal
beyond its mechanical relationship to a contaminated field -- is left open with reasons rather than forced to
a false resolution, which is the correct outcome given what the data can support, not a deflection. My
remaining comments (length, one traceability gap on the threshold point, a footnote on the permutation
design) are the kind of thing I would flag as "please consider before typesetting," not as grounds to see the
manuscript again.

**Probability a real R3 with this profile gives ACCEPT: approximately 78%.**

**Biggest residual uncertainty:** whether a conscientious R3 who called these points "core of the argument"
signs off from an extract alone, or insists on seeing the full revised manuscript (particularly the complete
Section 5.2 threshold discussion and the full Section 5.5 limitations list) before converting to ACCEPT rather than one
more "minor revision" pass -- and, separately, whether the approximately 60%-over-guideline length triggers an editorial
(not reviewer-driven) request to trim regardless of content sign-off.
