# HANDOVER — Minor Revision R2, Stand nach Review-Runde 3 2026-09-14 (Tree clean nach Commit dieser Session, kein Push)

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

**Erledigt (2026-09-14, Review-Runde 3 nach zweitem externem Codex-Gegencheck auf 4965de7):** 11/11 Befunde valide (`runs/P1-R2-review3-2026-09-14/befund-verifikation.md`):
§4.5 v1.1-Splitting-Satz war FALSCH ("likewise scored 0"; V7 blind: 46 PH mean 0.126 / max 0.990 → korrigiert, Ledger P1-R3-S45d ersetzt S45a),
Herkunft §3.3/§4.8 (drei Extensions dieser Studie), systematischer Abkuerzungs-Token-Scan (EU/DIGIWHIST/API/OSF/GDPR/BT + PH/ER/Laendercodes;
Abstract 250, PSS 118), "safe to discard"-Framing (§4.5/§4.7/App. A → Wert verworfen wegen fehlender Bedeutung, d-Vergleiche deskriptiv),
App. A Flank 5 deskriptiv, §4.8 Proxy-Reichweite, Figure 1 v2.1 druckgross (8 in/9 pt/160 mm → ~7 pt), Upload-Checkliste (Figure 1 IMMER
ersetzen), README Key Findings (TED-Link: 16.09. auf data.europa.eu zurueck, beide Links live), App. B "version-controlled", CPV 85 "health services". Faithfulness blind PASS (39 Paare) +
PASS-WITH-FIXES (4; CONCERN = Blind-Artefakt, begruendet verworfen). PDF MD5 e7e3a190… (36 S., Tabellen 1–16), .docx 3d707558…
(Roundtrip 4,685), Figure_1.png c0cd499f…, Body 13,290 (Letter-Note "10,760 → 13,290") — durch Runde 3c ueberholt, s. u. Details `runs/P1-R2-review3-2026-09-14/harden-decision.md`.

**Erledigt (2026-09-14, Runde 3c — dritter Codex-Gegencheck auf 8ca4813: "wissenschaftlich APPROVE"):** IT/AI/ELViS/BOAMP/PLACE/ANAC/Simog
definiert (Plattformnamen per Web-Quelle bestaetigt), "at most six rather than seven", §5.5-Ueberschrift "Limited direct test", README-Methodik
(CRI-Name, 3+1+3 = 7, ind_2 ohne "legal minimum thresholds", CEM = Sensitivitaetscheck), Letter R1 nachgezogen. Faithfulness blind PASS-WITH-FIXES
(1 CONCERN uebernommen). PDF MD5 **4533a4ea…** (36 S.), .docx **4e061b42…** (Roundtrip 4,707), Body 13,314 (Letter-Note "10,760 → 13,310").

**Erledigt (2026-09-14):** Supplementary-Zeile `docs/review/` auf Stefans Entscheidung gestrichen → PDF MD5 **737cf584…** (36 S.).

**Erledigt (2026-09-16):** Tabellen-Layout (Zellen linksbuendig, Abstand vor/nach Tabellen), App.-C-Liste als Satz, README-TED-Link zurueck auf data.europa.eu (beide live). draft.pdf MD5 **224f0ed9d8e0…** (36 S.). Submission-Kopie nachgeholt (Commit 83d4f65), MD5 identisch.

**Erledigt (2026-09-16, Teil 2):** Letter-Endredaktion (−20 %, "I", Selbstkommentierung/Prozess-Chronik raus, blind PASS-WITH-FIXES umgesetzt) → .docx **933391ed2111…**; DAS: 692 Tests, Konzept-DOI 10.5281/zenodo.19071392 → PDF **2faa40fdfdd0…** (36 S.). Public-Sync Runde 2: depersonalize_draft.py ausgeschlossen, Reste neutralisiert, `compute_scores.py --config/--exclude-placeholders/--output`, Requirements + README-Reproduktionspfad (`python -m`), Testzahl 692.

**Naechster Schritt (Stefan): Portal-Upload** nach `upload-checklist.md` (PDF ab170436ed3d…, .docx 6c8ac887e260…, Figure 1 ersetzen!). Public-Repo + Zenodo v1.1.0 sind erledigt — Portal-Upload ist der letzte offene Schritt.
**Erledigt (2026-09-16, Teil 4):** Public-Sync Runde 3 — Mappings kontaktdaten-redigiert publiziert (without_ph bit-identisch), README Path A/B, v1.1-Config getrackt, §5.5/Letter praezisiert, Z.340 Konzept-DOI.
**Erledigt (2026-09-16, Teil 3):** Reproduzierbarkeit Entity Resolution: `list(set)`-Reihenfolge → ind_4/6/8 lauf-abhaengig; Fix `sorted()`, `--entity-mapping`, fuenf eingefrorene Artefakte (Score-Parquets + Mappings) im Replikationspaket, §5.5-Limitation + Letter-Absatz; Evidenz `runs/P1-R2-review3-2026-09-14/repro-entity-resolution-2026-09-16.md`.
**Public-Repo (Stefan-Entscheidung):** `origin/main` ist sauber (kein paper/, runs/, keine Reviewer-Texte) aber 57 Commits zurueck; DAS verspricht den Code.
Sync-Branch `public/sync-2026-09-16` = Commit **f2acd17** — **GEPUSHT 2026-09-16** (origin/main 3d225cc → f2acd17, Stefan-Freigabe) (Worktree `.claude/worktrees/public-sync`, ein Commit auf origin/main 3d225cc, 61 Dateien (inkl. redigierte Mappings, v1.1-Config, publish/redact-Scripts), Fast-Forward): README, scripts/ (ohne `scripts/utils/depersonalize_draft.py`), tests/, config/, pyproject, requirements, .gitignore, data/checksums.sha256, notebooks/09. NICHT: paper/, runs/, docs/, Reviewer-Texte. Nach Push: GitHub-Release v1.1.0 → Zenodo neue Versions-DOI (Konzept-DOI 19071392 bleibt im DAS gueltig; Versions-DOI optional nachtragen). Push erfolgt; Release v1.1.0 angelegt; Zenodo-Versions-DOI 10.5281/zenodo.22793891 im DAS eingetragen (PDF ab170436…). Falls noch eine externe Runde: gleicher Ablauf wie Runde 3.

**Historisch — Ablauf Runde 3 (war: Naechster Schritt 2026-09-14): frische externe Review-Runde** (Codex-Gegencheck wie am 14.09.) auf HEAD 4965de7.
Koordinations-Session: Befunde gegen Dateien verifizieren (nicht glauben, nicht abwehren), valide Punkte fixen, paper-cos
STRICT (blinde Verifier fuer Zahlen, blinder Faithfulness-Reviewer fuer Textpaare), nach jedem Build Seitenzahl + Tabellen-
Praesenz pruefen (fpdf2-Fallback!), Figure-Selbstchecks laufen im Build, Commit ohne Push. Offene Stefan-Punkte unveraendert:
Supplementary "docs/review/"-Zeile, Portal-Upload inkl. Figure 1.
