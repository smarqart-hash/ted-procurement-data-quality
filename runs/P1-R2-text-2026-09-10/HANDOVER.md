# HANDOVER — Minor Revision R2, Fortsetzung in frischer Session (2026-09-10)

**Arbeitsort:** Haupt-Checkout `C:/Users/stefa/Documents/Claude Code Test/osint vergabe`, Branch
`revision/paper1-minor-r2` (HEAD 3a29aa0, clean). KEIN Agent-/Session-Worktree: `data/processed/`
(untracked) und `docs/` (gitignored) existieren nur hier. Falls die Session in einem Worktree startet:
`cd` in den Haupt-Checkout und dort arbeiten; Worktree ungenutzt lassen.

**Stand:** Alle Messungen (b11, b11b, b12, c1, c1b, c1c) committet (3a89a81, 6106d4a). Cluster A
(Abkuerzungen, CRI-Benennung, Zaehl-Konsistenz, CRediT) im Manuskript (3a29aa0). paper-cos STRICT
Stationen 1-3 fertig: `claim-ledger.md` mit 27 Claims (21 EXACT / 5 WITH_LIMITS / 0 REFUTES /
1 NOT_ENOUGH_INFO). Entscheidungen Plan §6 alle getroffen (ind_5 bleibt; OpenTender-Benchmark JA als
C1c gelaufen; ~700 Woerter Budget; "three core process indicators plus contract modification").

**Naechste Stationen:** DRAFT → VERIFY-DRAFT → REVIEW → HARDEN (R4/R5/R6) + Response-Letter R2.
Vollstaendiger Auftragstext = Chip-Prompt (spawn_task 2026-09-10) — inhaltsgleich zusammengefasst:
1. Lies Plan `docs/plans/2026-09-09-minor-revision-r2-plan.md`, Reviewer-Report
   `paper/submission/reviewer-reports-DAP-2026-0083-R1.md`, Ledger + `claims-to-verify.md`,
   Mess-MDs in `runs/P1-R2-measurements-2026-09-09/`, Codex-Messreview (Sprachdisziplin),
   paper-cos SKILL/Pattern/Templates.
2. DRAFT: §4.6 Konzession + Z.184-Korrektur (6er→wertfreier 5er: 5/46, 38/46) + Permutationsnull;
   §4.9 NEU (Varianten, Tab.14, Position "audited specification"); §4.8 Ergaenzung (C1/C1b Shapley,
   OpenTender-Benchmark Tab.15, Platzhalter-Ingestion, Candid-Absatz); §5.5 Z.268-Korrektur +
   "Composite weighting"; §3.3/§5.3/§6 Saetze; DAS OpenTender; Referenz Z.332 (OCP 2024 Titel/URL).
   scope_limit-Texte der WITH_LIMITS-Claims woertlich; C027 nur §2-Querverweis.
3. Response-Letter `paper/submission/response-to-reviewers-R2.md` inkl. Offenlegung der zwei
   Selbstkorrekturen + OCP-Referenzfix.
4. VERIFY-DRAFT/REVIEW mit separaten Sonnet-Subagenten (general-purpose, NICHT builder) bzw. Codex.
5. HARDEN: final-claim-coverage, viz-coverage, format-compliance (Guidelines frisch), submission-manifest
   (PDF-Build `python paper/build_pdf.py`, Kopie + MD5, DAS-Links live), harden-decision mode STRICT.
Gates vor Commit: `git diff --check`, Build laeuft. Kein Push/PR (Stefan-Gate). Due 2026-10-09.
