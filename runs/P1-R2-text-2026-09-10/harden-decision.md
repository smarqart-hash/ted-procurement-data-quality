# Harden-Decision — P1-R2 Text-Block (Cluster B + C), 2026-09-10

mode: STRICT — VERIFY-BRIEF (3 separate Checker, 2026-09-10 vormittags), VERIFY-DRAFT (separater Sonnet-Checker, nur Claim + Quelle), REVIEW-Blind-Extraktion (separater Sonnet-Extraktor, nur Draft-Auszug), Reviewer-Linse (Codex gpt-6-astra, reviewer-datapolicy-Persona, R3-Text als Kontext), Faithfulness (Sonnet-Subagent als Fallback nach 2 Codex-Leerlaeufen; separater Akteur, nur Diff + Auszug + Reviewer-Text).

## Reflex-Gates
- R1 Primaerquelle: **PASS** — alle 27 C-Claims und 25 NC-Claims mit `checked_against` (JSON-Pfad/Skript-Zeile/Volltext-Datum); OCP-2024-Titel per PDF-Titelseite selbst gegengeprueft (HTTP 200, 2026-09-10); C027 bewusst nur Querverweis.
- R2 Inferenz/Stratifizierung: **PASS** — Mechanismus-/Label-Claims konsistent qualifiziert: Permutationsnull 'consistent with the selection null' (nicht 'fully accounted for'), Shapley 'signed contributions … not intrinsic shares', OpenTender 'in the published export … which processing step … not visible', Feldqualitaet 'necessary (not sufficient) condition', Replikation 'binary … classifications', 'not ground truth', 'by construction'. rho 0,03 = 'low rank correlation' (nicht 'independent'); 6,5 % ohne Dominanz-Schluss; drei Populationen getrennt (OPE/v1.1, Complete-Case, reliable/v1.2).
- R3 Volltext/Ableitung: **PASS** — Stat aus JSON-Ableitungsartefakten (b11/b11b/b12/c1/c1b/c1c), Zitate aus Volltext (Fazekas & Kocsis 2020 accepted manuscript; OCP 2024 PDF S. 39/40/54/82).
- R4 Darstellung + Grafik-Selbstcheck: **PASS** — `viz-coverage.md`: Table 14/15 E2E gegen JSON (0 Abweichungen), Bild angesehen; Render-Defekt (fpdf2-Kursiv-Leak) gefixt in `paper/build_pdf.py`; Prosa-Faelle begruendet; Figures unveraendert (MD5 identisch).
- R5 Formale Constraints: **PASS (hart)** / FAIL (weich, gedeckt) — `format-compliance.md`: Abstract 250 (Trim 256→250 ohne Inhaltsaenderung), PSS 118, Pflichtsektionen, CRediT 12 Terms, Abkuerzungen (OJS, κ neu definiert); Body 12.628 vs Guideline ~8.000 (weich) mit Letter-Begruendung; Plan-Budget ~700 ueberschritten (+1.869) → Stefan-Entscheidung (Plan §8).
- R6 Submission-Mechanik: siehe `submission-manifest.md` — **PASS** (MD5 4c4bcaeb… == draft.pdf; 9 DAS-/Referenz-Links live geprueft, 2 eingeordnete 4xx).

## Coverage-Gate
- Alle Final-Saetze in `final-claim-coverage.md` gemappt: **PASS** (136/136 Spans; 57 auf C-/NC-IDs, 58 R1-Bestand, 21 normativ/Framing/Querverweis).
- Alle Ledger-Verweise text-identisch/paraphrase-aequivalent: **PASS** (Paraphrasen = dokumentierte Codex-Fix-Verengungen; keine Erweiterung).
- SUPPORTS_WITH_LIMITS-Claims tragen scope_limit im Text: **PASS** (C019 §4.8 ii; C020 §5.5; C021 §4.9; C024 §4.8 iii + Table-14-Caption; C026 §4.9). Qualifier: C014, C016, C023 im Satz.

## Review-Findings und Disposition
- Codex reviewer-datapolicy R3-Linse (`review-codex-reviewer-datapolicy-R3lens.md`): 5 PROBLEM + 5 CONCERN → alle 10 als Textfixes uebernommen (`fix_draft3.py`): Permutationsnull, Extensions-Zaehlung, Single-Bidder binaer, 92 %-Satz §6, Feldqualitaet notwendig/nicht hinreichend, Export-Mechanismus, 'every downstream computation' (§6 + §1), Shapley-Wortlaut, Einzelmaximum-Schluss, Widerlegungs-Duktus. 3.1a/3.1c/3.2b OK; 'Explizit Fehlendes': OK.
- Blind-Extraktion (`claim-extraction-audit.md`, 136 Claims; `ledger-reconciliation.md`): 5 HIGH → 2 korrigiert (E098, E103), 3 R1-Bestand unveraendert (E031, E043, E108); Befund (b) durch Codex-Fix erledigt; (a)/(c) keine Aenderung.
- VERIFY-DRAFT (`verify-draft-nc-ledger.md`): 25/25 SUPPORTS_EXACT; Restrisiko Tie-Breaking der Top-k-Overlaps in b12 (nicht separat gemessen; c1b-Analogon max. 0,0021) — nicht aussagerelevant bei 2–3 Dezimalen.
- Faithfulness (`review-faithfulness-sonnet.md`): PASS-WITH-FIXES (OK 15 / CONCERN 5 / PROBLEM 1 / Ueberclaim 0 / Ton 0). Disposition: PROBLEM '2,917 in 2023' = OpenTender-seitige Zaehlung (c1c meta 2023 n_award_refs_unparsed), jetzt im Text als solche benannt und vom 98,2 %-Match abgegrenzt; CONCERN 'replicates' → 'closely matches … strong, not exact, agreement' (Draft + Letter); CONCERN Kern-Terminologie → 'three-indicator process core'; CONCERN §6-Aufruf → naeher am R1-Wortlaut ('re-evaluate how German placeholder values are represented'); CONCERN OCP-Codes → durch C026 (Volltext S. 39/40/54/82) und eigene PDF-Lesung gedeckt, keine Aenderung; CONCERN Abstract-Qualifier ('all four markets') → keine Aenderung (Limit 250 exakt, Kontext im Abstract disambiguiert: 'German construction … against France, Italy, and Spain').

## Verdict
unverified_claims: 0
ungemappte_saetze: 0
scope_drift: 0 (Faithfulness: 0 Ueberclaim, 0 Inkonsistenz nach Fixes; §6-Aufruf bewusst als Konsequenz der §5.5-Korrektur, nahe am R1-Wortlaut gehalten)
gesamt: **STEHT** (STRICT). Textblock B+C submissionsreif; Wordcount-Budget-Ueberschreitung ist Stefan-Entscheidung, kein Gate.

## Offen (nicht Gate-relevant, Stefan)
- Wordcount-Budget (Plan §8): Stufe 0 vs Appendix E vs Supplement.
- Portal: Metadaten "IndependAnt Scholar" → "Independent"; Upload Manuskript-PDF + `response-to-reviewers-R2.md` (ggf. als .docx konvertieren wie R1).
- Persona `reviewer-datapolicy` um R2-Linse (Zirkularitaet wertabgeleiteter Indikatoren; improves/replicates/degrades; candid added value) ergaenzen — separater Slice im companion-Repo.

## Hinweis
Der Faithfulness-Input `draft-diff-vs-HEAD.patch` ist nicht committet (Patch-Kontextzeilen scheitern an `git diff --check`); reproduzierbar per `git diff 6c1aec9 <dieser Commit> -- paper/draft.md`.

## Loop 2 (2026-09-10, auf Stefan-Freigabe): vier weitere Review-Schleifen
- **Ganzes-Paper-Konsistenz** (`review-loop2-whole-paper-consistency.md`, Sonnet): 4 HIGH / 1 MED / 1 LOW → alle gefixt: Abstract "placeholder artifacts" → "owed their rank to placeholder values"; PSS "value-dependent policy analyses" → "analyses that use the value field directly"; §1 "any value-dependent ranking … potentially compromised" begrenzt + §4.8-Verweis; **Table-13-Note "value-independent indicators individually at ρ ≥ 0.987" war seit R1 numerisch falsch** (ind_8 0.827, ind_4 0.0003) → korrigiert; §5.4 Rec 5 "dominate top-anomaly rankings" → "re-order the top of an anomaly ranking". Zusaetzlich §1 Z.37 "artifacts … rather than genuine procurement irregularities" → 46/50 + wertkanalgetrieben. Abstract auf 248, PSS auf 117 (Portal-Puffer).
- **Naiver Erstleser** (`review-loop2-naive-reader.md`, Sonnet): Lesbarkeit 4–6/10; Kernfragen (i)/(iii)/(v) JA, (ii)/(iv) TEILWEISE. Fixes: "value-free composite" und "selection null" eingefuehrt, Permutations-Mega-Satz geteilt, Shapley in einem Halbsatz erklaert, "skip-NaN rule" → Klartext, Table-14-Caption mit Lesehilfe. Nicht uebernommen: Streichung der Revisions-Offenlegung ("previous version …") — vom Response-Letter referenziert, fuer R3 noetig.
- **Statistik-Linse** (`review-loop2-stats-lens-sonnet.md`, Sonnet mit reviewer-datapolicy-Persona; Codex 3. Leerlauf): OK 11 / CONCERN 9 / PROBLEM 1. Fixes: 313 Singleton-Strata (9 PH) + Seed im Text; Shapley-Sequenzstabilitaet (ρ-Ordnung stabil, Top-5 %-Spanne ind_5 −0.206…+0.030) benannt; Complete-Case = "more completely reported segment"; "rank-relevant signal" → "not redundant … materially reshapes the ranking; whether … valid information or noise cannot be established from rank correlation alone"; "not comparable at index level" → "correlate only weakly" (Draft + Letter); PROBLEM 4e (ρ −0.03 vs −0.036) bereits durch Loop 4 gefixt. Nicht uebernommen: CIs fuer κ/ρ bei n ≈ 80k (Breite < 0.01, ohne Aussagerelevanz), n je 2×2-Zelle (in c1c-Artefakt), Tie-Regel-Satz (Sensitivitaet ≤ 0.002).
- **Letter-vs-Manuskript** (`review-loop2-letter-vs-manuscript.md`, Sonnet): 33/35 MATCH; Fixes: "Cohen's kappa, κ"; Table-13-Caption grenzt "vier Proxy-Komponenten" von "drei Kern + Modification" ab; ρ −0.036 in Text und Letter; veralteter Header "Word Count Target: 6,000–8,000" entfernt; **diskriminante Validitaet** explizit als nicht geliefert in §5.5 + Letter; Schwellenwert-Nebenbemerkung R3 im Letter aufgegriffen; "strengthening of the thesis"-Framing durch nuechterne Korrektur ersetzt.
- Neubuild, MD5 == draft.pdf; Body 12.823 (`wc -w`, +2.064 vs R1-Stand); Abstract 248; PSS 117. Verdict bleibt **STEHT** (STRICT); Wordcount-Entscheidung bleibt bei Stefan.

## Final: R3-Akzeptanz-Linse auf f001f47 (`review-final-r3-acceptance-lens.md`, Sonnet mit Persona, als R3)
11/12 Teilforderungen ADRESSIERT, (b) Schwellenwert nur im Letter → jetzt Halbsatz in §4.6 ¶2; 3 MINOR (Laenge; Schwellenwert; Bias-Richtung der 313 Anker-Strata → Halbsatz ergaenzt: wirkt gegen Verwerfung der Null), 3 Anmerkungen (Selbstkorrektur-Muster; Composite bleibt Headline-Traeger — Abstract-Halbsatz verworfen, Limit; diskriminante Validitaet 'bequem' begruendet — steht so). Verdict ACCEPT, geschaetzt ~78 %; groesste Restunsicherheit: Laenge/Redaktion. Gate-Stand unveraendert STEHT.
