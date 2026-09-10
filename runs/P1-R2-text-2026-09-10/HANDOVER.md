# HANDOVER — Minor Revision R2, Stand nach Session 2 (2026-09-10 nachmittags)

**Arbeitsort:** Haupt-Checkout `C:/Users/stefa/Documents/Claude Code Test/osint vergabe`, Branch
`revision/paper1-minor-r2`, HEAD `76e613d`, Tree clean, KEIN Push. Agent-Worktrees ungeeignet
(`data/processed/` untracked, `docs/` gitignored existieren nur hier).

**Erledigt (Commits 0b98e7c, f001f47, 76e613d):** Text-Block Cluster B+C komplett (§3.3, §4.6 Konzession +
Korrektur 1/46→5/46, §4.8 Konvergenz/Shapley/OpenTender-Benchmark Table 14/Ingestion/Candid, §4.9 NEU + Table 15,
§5.3, §5.5 Korrektur + "Composite weighting" + diskriminante Validitaet explizit fehlend, §1/§6 nachgezogen,
Abstract 248 / PSS 117, ER-Tabelle → 16, OCP-Referenz korrigiert, DAS OpenTender). Response-Letter
`paper/submission/response-to-reviewers-R2.md` fertig und satzweise gegen Manuskript geprueft.
Submission-PDF `paper/submission/Marquart_2026_PlaceholderContaminationTED.pdf` = frischer Build (MD5 9e321a86…),
R1-Stand in `_archive/`. `paper/build_pdf.py`: Font-Reset vor Tabellen (fpdf2-Kursiv-Leak).
paper-cos STRICT Stationen 4–7 + Loop 2 (Ganzes-Paper-Konsistenz, naiver Erstleser, Statistik-Linse,
Letter-Abgleich) + finale R3-Akzeptanz-Linse (ACCEPT ~78 %). Alle Artefakte in `runs/P1-R2-text-2026-09-10/`,
Gate-Stand `harden-decision.md` = STEHT. Plan `docs/plans/2026-09-09-minor-revision-r2-plan.md` §7–§9 aktuell.

**Offen (Stefan-Entscheidungen / manuelle Schritte):**
1. Wordcount: Body 12.850 (`wc -w` §1–§6) = +2.091 vs R1-Stand, Budget war ~700. Optionen Plan §8:
   (a) Stufe 0 wie R1 (Letter-Note steht, Supplement-Angebot drin) — Empfehlung; (b) Appendix E
   (Permutationsdesign, Shapley-Detail, P2-Satz, OCP-Flag-Liste, ≈300–400 W); (c) Supplement.
2. Letter als .docx (R1 ging als .docx hoch) — nach Entscheidung 1, weil Wordcount-Zahl im Letter steht.
3. Portal (mc.manuscriptcentral.com/dataandpolicy, Stefan): Metadaten "IndependAnt Scholar" → "Independent";
   Upload PDF + Letter; Figures unveraendert (nicht neu hochladen noetig, falls Portal sie behaelt).
4. Optional: Budget-Kurve B1.1 (Retention der 46 ueber Top-50/100/500/1 %) als Figure 5 — bewusst verworfen
   (viz-coverage), ~1 h inkl. R4-Selbstcheck, falls gewuenscht.
5. Separater Slice (companion-Repo): Persona `reviewer-datapolicy` um R3-R2-Linsen ergaenzen
   (Zirkularitaet wertabgeleiteter Indikatoren; convergent/discriminant gegen externen Benchmark;
   improves/replicates/degrades; "candid where the added value lies").

**Tooling-Notiz:** Codex (`codex-review.sh`, gpt-6-astra) lief heute 3× leer (0 Bytes, Marker fehlt) —
einmal mit .patch-Input, zweimal ohne; erster Lauf des Tages normal. Sonnet-Subagenten (general-purpose,
nur Claim+Quelle bzw. nur Auszug) waren der verlaessliche separate Akteur. Due 2026-10-09; Verlaengerung
nur, wenn bis 25.09. absehbar noetig — aktuell nicht.
