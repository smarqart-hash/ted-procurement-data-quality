# HANDOVER — Minor Revision R2, Stand nach HOLD-Runde 2026-09-14 (HEAD 4965de7, Tree clean, kein Push)

**Arbeitsort:** Haupt-Checkout `C:/Users/stefa/Documents/Claude Code Test/osint vergabe`, Branch
`revision/paper1-minor-r2`, Tree clean nach Commit dieser Session, KEIN Push. Agent-Worktrees ungeeignet
(`data/processed/` untracked, `docs/` gitignored existieren nur hier).

**Erledigt (Sessions 1–2, Commits 0b98e7c, f001f47, 76e613d, 2c95639):** Text-Block Cluster B+C komplett (§3.3, §4.6
Konzession + Korrektur 1/46→5/46, §4.8 Konvergenz/Shapley/OpenTender-Benchmark Table 14/Ingestion/Candid, §4.9 NEU +
Table 15, §5.3, §5.5 Korrektur + "Composite weighting" + diskriminante Validitaet explizit fehlend, §1/§6 nachgezogen,
Abstract 248 / PSS 117, ER-Tabelle → 16, OCP-Referenz korrigiert, DAS OpenTender). paper-cos STRICT Stationen 4–7 +
Loop 2 + finale R3-Akzeptanz-Linse (ACCEPT ~78 %). Gate-Stand `harden-decision.md` = STEHT.

**Erledigt (Session 3):**
- Wordcount-Entscheidung Stefan: **Stufe 0** (Body 12.850 = +2.091 vs R1; Letter-Note + Supplement-Angebot; Letter Z.15
  von "12,820" auf "12,850" korrigiert). Kein Appendix E, kein Supplement, keine Figure 5.
- Response-Letter als .docx: `paper/submission/response-to-reviewers-R2.docx` (MD5 e0c56965…), erzeugt mit
  `python paper/build_letter_docx.py paper/submission/response-to-reviewers-R2.md paper/submission/response-to-reviewers-R2.docx`
  (python-docx; pandoc fehlt). Roundtrip .md↔.docx textidentisch (3.214 Woerter), 6 Wortlaut-Probes, LibreOffice-Render geprueft.
- R6 Submission-Manifest final (`submission-manifest.md`, Nachtrag Session 3): PDF MD5 9e321a86… == draft.pdf, ein PDF im
  Ordner, Figures MD5 unveraendert, 10 Links live (DÖE-API 400 ohne Query, OpenTender 403 Cloudflare = eingeordnet). PASS.
- `upload-checklist.md`: Portal-Schritte fuer Stefan (IndependAnt → Independent, PDF, Letter .docx, Cover-Letter-Wortlaut,
  Figures nur falls Portal sie nicht behaelt).
- Plan §7/§8/§10 + `format-compliance.md` + Memory `paper1-minor-revision-r2` aktualisiert.
- Separater Slice companion-Repo: Persona `personas/reviewer-datapolicy.md` v1.2 — Linse 5 (Zirkularitaet
  wertabgeleiteter Indikatoren) + Linse 6 (externe Validitaet, improves/replicates/degrades, candid added value),
  Kalibrierungstabelle um R3 Runde 2 ergaenzt.

**Erledigt (Session 3, Teil 2 — Stefan-Freigabe fuer Risiko-Mitigation 1 + 2A):** Headline-Kanal-Pass
`runs/P1-R2-headline-2026-09-10/` (STRICT, V1–V5 blind + Faithfulness): alle 7 Headline-Zahlen reproduziert; gefixt: ρ-0,995-
Attribution (6er-Set → wertfreie Subsets separat berechnet, `scripts/analysis/run_core_rank_stability.py`, Tab. 11 +2 Zeilen),
CEM-Wert-Kovariate offengelegt (§4.5, Tab. 7), App. B G1 FR 2,2 %, DÖE-CI 9,6 %; Tab.-14-Caption "not comparable" + §4.8
Halbsatz. Letter-Abschnitt "Additional verification" (dritte Offenlegung als gleichartig benannt). Neubuild: PDF MD5
**10895a81…** (35 S., nach Abstract-Qualifier), .docx MD5 **5e18fb07…**, Body 12.972, Letter-Note 12,970. Manifest/Checkliste nachgezogen.

**Erledigt (Session 3, Teil 3):** Abstract-Qualifier "framework, used as the audit instrument" (Massnahme 3; 250/250, blinder
Faithfulness-Review PASS); paper-cos Pattern v1.8 + Skill v1.3 (R3 Attributions-Kanal) im companion-Repo (Commit 15e05a0).

**Erledigt (2026-09-14, HOLD-Runde nach externem Codex-Gegencheck):** Figure 1 neu (drei Pfade; Figure_1.png/.pdf im
submission-Ordner ersetzt), §3.3 Herkunft je Indikator, §4.5 Wording, Statements vor References, 8 Abkuerzungen, Letter R3.1b,
Abstract 46/50, Singleton-Satz (V6), App. B, Figures-Tabelle raus, KI-Erklaerung Voll-Offenlegung. PDF MD5 **2bfb928e…** (35 S.),
.docx **53d02a73…**, Body 13,146. Faithfulness blind PASS-WITH-FIXES (1 Fix uebernommen). Details `runs/P1-R2-headline-2026-09-10/harden-decision.md`.

**Offen (nur noch Stefan, manuell):** zusaetzlich: Supplementary-Zeile "All review documents: docs/review/" (nicht oeffentlich) streichen oder veroeffentlichen; Figure 1 im Portal hochladen (neu). Portal-Upload nach `upload-checklist.md`. Danach Memory auf SUBMITTED setzen.
Due 2026-10-09; Verlaengerung nicht noetig.

**Tooling-Notiz:** Codex (`codex-review.sh`) lief am 10.09. 3× leer; Sonnet-Subagenten waren der verlaessliche separate
Akteur. Letter-Konvertierung: python-docx (kein pandoc), Roundtrip-Check im Manifest dokumentiert.

**Naechster Schritt (Stefan, 2026-09-14): frische externe Review-Runde** (Codex-Gegencheck wie am 14.09.) auf HEAD 4965de7.
Koordinations-Session: Befunde gegen Dateien verifizieren (nicht glauben, nicht abwehren), valide Punkte fixen, paper-cos
STRICT (blinde Verifier fuer Zahlen, blinder Faithfulness-Reviewer fuer Textpaare), nach jedem Build Seitenzahl + Tabellen-
Praesenz pruefen (fpdf2-Fallback!), Figure-Selbstchecks laufen im Build, Commit ohne Push. Offene Stefan-Punkte unveraendert:
Supplementary "docs/review/"-Zeile, Portal-Upload inkl. Figure 1.
