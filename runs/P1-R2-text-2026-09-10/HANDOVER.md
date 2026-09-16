# CONTINUATION 2026-09-16 — Stefans Durchsicht der heutigen Edits in Letter und Manuskript

**Arbeitsort:** Haupt-Checkout `C:/Users/stefa/Documents/Claude Code Test/osint vergabe`, Branch `revision/paper1-minor-r2`,
HEAD = Commit der Durchsicht vom 16.09. (nach 2abec45), Tree clean. Agent-Worktrees ungeeignet (data/, docs/ nur hier); Subagenten schreiben per Bash-Heredoc mit
absolutem Pfad in den Haupt-Checkout (Write-Tool blockt dort; Skript-Erfolgsmeldung ist kein Beleg — Dateizustand per grep pruefen).
**Revisionsbranch NIE pushen:** Commit 4ee6ca3 enthaelt die unredigierten Entity-Mappings (Kontaktdaten). Public-Sync laeuft nur ueber
kuratierte Branches (`public/sync-2026-09-16` = f2acd17, gepusht; Worktree `.claude/worktrees/public-sync`).

**Durchsicht 16.09. ERLEDIGT (Stefan-Freigabe):** einziger Befund = Summary-Tabelle nannte die ER-Reproduzierbarkeits-Offenlegung nicht → Change-/Location-Zelle "Additional verification" ergaenzt (R3G-01 in `alt-neu-paare.md`, blind PASS), .docx neu (MD5 **c30966f639ec…**, Roundtrip 3,778 == 3,778, 5 Probes), Checkliste/Manifest nachgezogen. Manuskript/PDF unveraendert (ab170436…). Kein Push.

**Urspruengliche Aufgabe der Fortsetzung (erledigt):** Stefan geht die heutigen Aenderungen in `paper/submission/response-to-reviewers-R2.md` und
`paper/draft.md` noch einmal durch. Ziel ist Lesen/Freigeben, nicht Neuschreiben; bei jeder Textaenderung gilt der Build-Ablauf unten.

## Diffs auf einen Blick
- Manuskript (7 Stellen, 5+/9− Zeilen): `git diff b02af97 HEAD -- paper/draft.md`
- Letter (Endredaktion −18 % + 3 Absaetze): `git diff 6a3baea HEAD -- paper/submission/response-to-reviewers-R2.md`;
  ALT-Snapshot komplett: `runs/P1-R2-review3-2026-09-14/letter-ALT-6a3baea.md`
- Alle ALT/NEU-Paare mit IDs: `runs/P1-R2-review3-2026-09-14/alt-neu-paare.md` (Abschnitte "Nachtrag Layout", "Nachtrag
  Reproduzierbarkeit" R3E-01…03 inkl. b/c-Varianten, R3F-01/02)

## Heutige Manuskript-Edits (draft.md)
| Stelle | Aenderung | Grund | Evidenz / Review |
|---|---|---|---|
| App. C (Z.~437) | Markdown-Liste → Aufzaehlungssatz (a)–(d), Wortlaut unveraendert | Liste ohne Leerzeile renderte als " - "-Fliesstext; fpdf2-Bullet-Fallback vermeiden | Selbstreview, PDF S. 26 angesehen |
| DAS (Z.316) | "573 tests" → "692 tests" | pytest --collect-only 692 | Codex-Punkt 5 |
| DAS (Z.316) | Zenodo: Konzept-DOI 10.5281/zenodo.19071392 + Versions-DOI dieser Revision 10.5281/zenodo.22793891 | 19071393 war die Versions-DOI v1 (Zenodo-API geprueft); Release v1.1.0 am 16.09. | R3F-01 |
| Supplementary (Z.340) | Versions-DOI 19071393 → Konzept-DOI | Konsistenz mit DAS | Codex-Punkt 4 |
| §5.5 "Entity resolution precision" (Z.278) | neuer Absatzteil: Clustering war hash-seed-abhaengig (`list(set(names))`); Re-Runs: entity-unabhaengige Indikatoren exakt, je entity-basiertem Indikator 98.0–99.7 %, Composite 96–97 %, ρ ≥ 0.99, 46/50 in den zwei v1.1-Re-Runs; Score-Dateien archiviert; Clustering jetzt order-independent | Reproduktionslaeufe fuer das Public-Repo | `repro-entity-resolution-2026-09-16.md`; blind `review-faithfulness-r3e-sonnet.md` PASS-WITH-FIXES (Fixes uebernommen: ρ-Grenze 0.99, Scope "two v1.1 re-runs", sorted-Fix nachgewiesen) |
| §4.5 (Z.170) | "mean splitting score **in the archived v1.1 scores** was 0.126 (maximum 0.990)" | Zahl ist realisierungsabhaengig (Re-Runs 0.144 / 0.094) | R3E-02 blind OK |
| §3.4 (Z.114) | unveraendert: zitiert bewusst 19071393 (Gates sind in v1 archiviert) | – | – |

Stand: Body 13,446 (`wc -w` §1–§6 bis DAS; Stufe 0, Letter-Note "10,760 → 13,440"), Abstract 250/250, PSS 118/120.
PDF `paper/submission/Marquart_2026_PlaceholderContaminationTED.pdf` MD5 **ab170436ed3db3b9fe9d325444dc2519** == draft.pdf, 36 S., Tabellen 1–16.

## Heutige Letter-Edits (response-to-reviewers-R2.md)
1. **Endredaktion nach zwei externen Sprach-Reviews** (4,646 → ~3,700 W.): Selbstkommentierung ("candid", "sharpen rather than
   weaken", "tested directly rather than argued against", "rather than claiming more than the evidence supports") raus; Prozess-Chronik
   ("second/third/further pass", Abkuerzungslisten, 4-pt-Detail) raus; R2-Zusicherung auf "Thank you."; "consistent with the paper's
   thesis"-Satz nach der OpenTender-Ruecknahme ersetzt durch "The earlier claim was unsupported and has been withdrawn."; Retentions-
   Wiederholungen gestrichen; "the author" → "I" (bewusste Entscheidung fuer den Brief; Manuskript bleibt impersonal); Zaehlfehler
   "three imprecisions" vs vier Bullets beseitigt; drei 60+-Wort-Saetze geteilt; Signatur "Stefan Marquart" (war beim Kuerzen verloren,
   blind gefunden). Blind: `review-letter-cut-sonnet.md` — 0 Zahlen verloren, 0 neue Claims.
2. **R1-Antwort** auf drei Ergebnissaetze gekuerzt (Abkuerzungen im Abstract/Body definiert; Tabellen-/Appendix-Kuerzel ausgeschrieben;
   Standardcodes belassen). **Summary-Tabelle** gestrafft (Location-Zelle "Additional verification" vollstaendig).
3. **"Additional verification"**: Struktur = Gap-Erklaerung, drei Bullets (ρ 0.995, CEM-Kovariate, zwei Berichtsfehler), dann ein
   Absatz "Older passages and Figure 1" (jede Korrektur einmal, keine Prozesshistorie); neuer Absatz Reproduzierbarkeits-Limitation
   (identisch zu §5.5 skaliert) + Satz zur neuen Zenodo-Version (R3F-02).
4. Wordcount-Note Z.13: "10,760 → 13,440 words" (Checkliste Cover-Letter-Feld identisch).
Stand: .docx `paper/submission/response-to-reviewers-R2.docx` MD5 **c30966f639ec…** (nach R3G-01; davor 6c8ac887e260…), Roundtrip 3,778 == 3,778 (Build
`python paper/build_letter_docx.py <md> <docx>`).

## Public-Repo / Archiv (erledigt 16.09.)
origin/main = f2acd17 (63 Dateien; Code, Tests, README Path A/B, eingefrorene Score-Parquets, kontaktdaten-redigierte Mappings,
v1.1-Config; kein paper/, runs/, docs/). Release v1.1.0 → Zenodo **10.5281/zenodo.22793891**. Freigabepruefung
`review-public-sync-final-sonnet.md` FREIGABE; Tests 689 passed / 3 skipped. Rest: Notebook-Planpfad-Referenzen vor Push entfernt.

## Falls Stefan Aenderungen wuenscht — Ablauf
1. Edit in `paper/draft.md` bzw. Letter-.md (Python-Edit-Skript im Scratchpad; keine Bash-Heredocs mit Backslashes; danach grep-Verifikation).
2. Textaenderung mit Zahl → blinder Sonnet-Verifier (Claim + Evidenzquelle, Set/Population aus dem Skript); Textaenderung ohne Zahl →
   blinder Faithfulness-Review der ALT/NEU-Paare (`alt-neu-paare.md` fortschreiben, neue IDs R3G-…).
3. Build `python paper/build_pdf.py` (fpdf2) → Seitenzahl (36) + "Table 1."…"Table 16." im PDF-Text pruefen → nach
   `paper/submission/Marquart_2026_PlaceholderContaminationTED.pdf` kopieren (Viewer schliessen!) → MD5 abgleichen.
   Letter: .docx neu bauen + Roundtrip. Abstract hart 250, PSS ≤ 120; Body = Stufe 0 (Letter-Note anpassen, wenn Body sich aendert).
4. `upload-checklist.md` MD5-Zeilen, `submission-manifest.md` Nachtrag, dieses HANDOVER, Memory `paper1-minor-revision-r2`.
5. Commit (Conventional, Trailer `Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>`), `git diff --check`. KEIN Push des Revisionsbranches.
   Aenderungen an Code/README, die oeffentlich werden sollen → in `.claude/worktrees/public-sync` per `git checkout revision/paper1-minor-r2 -- <pfad>`
   uebernehmen, Scope pruefen, Push nur mit Stefans Wort; danach ggf. Release v1.1.1.

## Offen (Stefan)
Portal-Upload nach `upload-checklist.md`: PDF ab170436…, .docx c30966f6…, Figure_1.png ersetzen (c0cd499f…), Affiliation "Independent",
Cover-Letter-Feld = Wordcount-Note. Danach Memory auf SUBMITTED setzen. Due 2026-10-09.

---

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

**Naechster Schritt (Stefan): Portal-Upload** nach `upload-checklist.md` (PDF ab170436ed3d…, .docx c30966f639ec…, Figure 1 ersetzen!). Public-Repo + Zenodo v1.1.0 sind erledigt — Portal-Upload ist der letzte offene Schritt.
**Erledigt (2026-09-16, Teil 4):** Public-Sync Runde 3 — Mappings kontaktdaten-redigiert publiziert (without_ph bit-identisch), README Path A/B, v1.1-Config getrackt, §5.5/Letter praezisiert, Z.340 Konzept-DOI.
**Erledigt (2026-09-16, Teil 3):** Reproduzierbarkeit Entity Resolution: `list(set)`-Reihenfolge → ind_4/6/8 lauf-abhaengig; Fix `sorted()`, `--entity-mapping`, fuenf eingefrorene Artefakte (Score-Parquets + Mappings) im Replikationspaket, §5.5-Limitation + Letter-Absatz; Evidenz `runs/P1-R2-review3-2026-09-14/repro-entity-resolution-2026-09-16.md`.
**Public-Repo (Stefan-Entscheidung):** `origin/main` ist sauber (kein paper/, runs/, keine Reviewer-Texte) aber 57 Commits zurueck; DAS verspricht den Code.
Sync-Branch `public/sync-2026-09-16` = Commit **f2acd17** — **GEPUSHT 2026-09-16** (origin/main 3d225cc → f2acd17, Stefan-Freigabe) (Worktree `.claude/worktrees/public-sync`, ein Commit auf origin/main 3d225cc, 61 Dateien (inkl. redigierte Mappings, v1.1-Config, publish/redact-Scripts), Fast-Forward): README, scripts/ (ohne `scripts/utils/depersonalize_draft.py`), tests/, config/, pyproject, requirements, .gitignore, data/checksums.sha256, notebooks/09. NICHT: paper/, runs/, docs/, Reviewer-Texte. Nach Push: GitHub-Release v1.1.0 → Zenodo neue Versions-DOI (Konzept-DOI 19071392 bleibt im DAS gueltig; Versions-DOI optional nachtragen). Push erfolgt; Release v1.1.0 angelegt; Zenodo-Versions-DOI 10.5281/zenodo.22793891 im DAS eingetragen (PDF ab170436…). Falls noch eine externe Runde: gleicher Ablauf wie Runde 3.

**Historisch — Ablauf Runde 3 (war: Naechster Schritt 2026-09-14): frische externe Review-Runde** (Codex-Gegencheck wie am 14.09.) auf HEAD 4965de7.
Koordinations-Session: Befunde gegen Dateien verifizieren (nicht glauben, nicht abwehren), valide Punkte fixen, paper-cos
STRICT (blinde Verifier fuer Zahlen, blinder Faithfulness-Reviewer fuer Textpaare), nach jedem Build Seitenzahl + Tabellen-
Praesenz pruefen (fpdf2-Fallback!), Figure-Selbstchecks laufen im Build, Commit ohne Push. Offene Stefan-Punkte unveraendert:
Supplementary "docs/review/"-Zeile, Portal-Upload inkl. Figure 1.
