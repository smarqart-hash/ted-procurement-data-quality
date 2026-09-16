# Submission-Manifest — P1-R2 (Station 7 HARDEN, R6), 2026-09-10

Build: `python paper/build_pdf.py` (fpdf2 2.8.7; schreibt nur `paper/draft.pdf` + `draft.html`), danach manuelle Kopie nach
`paper/submission/Marquart_2026_PlaceholderContaminationTED.pdf` und MD5-Abgleich. Taxonomie: `Autor_Jahr_Kurztitel.pdf` (seit R1-Resubmit 2026-06-17).

## (a)/(b)/(d)/(e) Upload-Artefakte

| Datei | Rolle | erwarteter Name | Ist-Name | frischer Build? | Status |
|---|---|---|---|---|---|
| paper/submission/Marquart_2026_PlaceholderContaminationTED.pdf | Manuskript (einziges PDF im Ordner) | Marquart_2026_PlaceholderContaminationTED.pdf | identisch | MD5 9e321a86880b3b5dfea296ce78199745 == draft.pdf 9e321a86880b3b5dfea296ce78199745 (Build 2026-09-10 10:47, 34 Seiten) | PASS |
| paper/submission/_archive/Marquart_2026_PlaceholderContaminationTED_R1-resubmit-2026-06-17.pdf | alter Stand (R1-Resubmit), archiviert | _archive/ | identisch (MD5 15543d50…) | – | PASS (kein Stale-Duplikat im Hauptordner) |
| paper/submission/_archive/Marquart_2026_Silent_Placeholder_Contamination_EU_Procurement_Data_.pdf | Erstsubmit-Stand (Maerz) | _archive/ | identisch | – | PASS |
| paper/submission/response-to-reviewers-R2.md | Response Letter R2 (separat) | response-to-reviewers-R2.md | identisch (3.198 Woerter) | – | PASS (Portal-Upload als .docx/.pdf: Stefan konvertiert wie R1) |
| paper/submission/response-to-reviewers.md / .docx | Response Letter R1 (Historie) | – | vorhanden | – | PASS (nicht erneut hochladen) |
| paper/submission/Cover_Letter.md | Cover Letter (R1) | – | vorhanden; R2-Letter enthaelt Wordcount-Note in der Einleitung | – | PASS (kein neuer Cover Letter erforderlich fuer Minor Revision; optional) |
| paper/submission/Figure_1..4.pdf/.png | Figures einzeln | Figure_N.* | vorhanden, MD5 == paper/figures/*.png (b7962b3b…, 73308a96…, eb2d08cd…, cd40ee9e…) | unveraendert (git diff leer) | PASS |
| paper/submission/reviewer-reports-DAP-2026-0083-R1.md | Reviewer-Wortlaut (intern) | – | vorhanden | – | PASS (nicht hochladen) |

## (c) Data-Availability-Links — LIVE-Check (curl -L, UA Mozilla, 2026-09-10)

| Claim/Rolle | Soll-Ziel | Ist-Ziel im Manuskript | HTTP | Status |
|---|---|---|---|---|
| TED CSV Bulk (Datenquelle) | data.europa.eu Datensatzseite | https://data.europa.eu/data/datasets/ted-csv | 200 | PASS |
| TED API Doku | docs.ted.europa.eu | https://docs.ted.europa.eu/api/latest/index.html | 200 | PASS |
| TED Developers Corner | ted.europa.eu SIMAP | https://ted.europa.eu/en/simap/developers-corner-for-reusers | 200 | PASS |
| DÖE Notice-Exports API | oeffentlichevergabe.de API | https://oeffentlichevergabe.de/api/notice-exports | 400 (Endpoint ohne Query-Parameter; Basis-Domain 200) | PASS (eingeordnet: API-Endpoint-400, wie R1-R6 2026-06-17) |
| Code-Repo | GitHub, oeffentlich | https://github.com/smarqart-hash/ted-procurement-data-quality | 200 | PASS |
| Zenodo DOI | DOI-Resolver | 10.5281/zenodo.19071393 → https://zenodo.org/records/19071393 | 200 (Resolver) / 200 (URL) | PASS (DOI+URL paarweise konsistent an 3 Stellen: §3.4, DAS, Supplementary) |
| **OpenTender-Export (NEU)** | opentender.eu Download DE | https://opentender.eu/de/download | 403 `Cf-Mitigated: challenge` (Cloudflare-Turnstile, ganze Domain inkl. Root; Existenz per WebSearch-Treffer "Opentender Germany - Download" und OCP-Data-Registry bestaetigt, VERIFY-DRAFT NC23) | PASS (eingeordnet: Bot-Throttle, kein toter Link; Browser-Zugriff durch Stefan am 2026-09-10 fuer den Download erfolgreich) |
| OCP 2024 Referenz (NEU) | OCP-PDF | https://www.open-contracting.org/wp-content/uploads/2024/12/OCP2024-RedFlagProcurement-1.pdf | 200 (2,0 MB, Titelseite gelesen) | PASS |
| OCP alte URL (entfernt) | – | https://www.open-contracting.org/resources/red-flags-for-integrity/ | 404 | korrekt entfernt |

Checksums: `data/checksums.sha256` enthaelt 7 `opentender/`-Zeilen (Zip + 6 Jahresdateien), im DAS referenziert.

## Loop-2-Nachtrag (2026-09-10 nachmittags)
Neubuild nach Loop-2-Fixes; MD5 e0334ab7… == draft.pdf; Links unveraendert.

## Final-Nachtrag (R3-Akzeptanz-Linse)
Neubuild nach zwei MINOR-Clauses (Schwellenwert-Kohorte, Bias-Richtung Singleton-Strata); MD5 9e321a86… == draft.pdf.

## Verdict R6
Alle Zeilen PASS (zwei 4xx eingeordnet: DÖE-API-Endpoint 400 ohne Query, OpenTender 403 Cloudflare-Challenge). Manuskript-PDF = frischer Build (2026-09-10 10:47), MD5 identisch; alter Stand archiviert; Letter separat; Figures unveraendert. **R6: PASS.**

## Final-Nachtrag Session 3 (2026-09-10, nach Stefan-Entscheidung Wordcount = Stufe 0)

Frischer R6-Durchlauf auf HEAD 2c95639 + Letter-Fix (Z.15 "12,820" → "12,850", weil `wc -w` §1–§6 = 12.850 nach den R3-Linsen-Halbsaetzen).

| Pruefpunkt | Ist | Status |
|---|---|---|
| Genau ein Manuskript-PDF im Ordner | `paper/submission/Marquart_2026_PlaceholderContaminationTED.pdf` (34 Seiten); alte Staende in `_archive/` (R1-Resubmit 2026-06-17, Erstsubmit Maerz) | PASS |
| MD5 == frischer Build | 9e321a86880b3b5dfea296ce78199745 == `paper/draft.pdf` (Build 12:25:35, 24 s nach letzter `draft.md`-Aenderung 12:25:11; `draft.md` seither unveraendert gegen HEAD) | PASS |
| Body-Wordcount | 12.850 (Zeilen 25–313 von `paper/draft.md`, `wc -w`) vs R1-HEAD 6c1aec9 10.759 → +2.091; Entscheidung Stefan 2026-09-10: **Stufe 0** (Letter-Note + Supplement-Angebot, kein Appendix E) | PASS (weich, gedeckt) |
| Figures unveraendert | MD5 `paper/figures/fig{1..4}_*.png` == `paper/submission/Figure_{1..4}.png` (b7962b3b…, 73308a96…, eb2d08cd…, cd40ee9e…) | PASS |
| Letter .md | `response-to-reviewers-R2.md` MD5 fb5af0741f668167c1911cb1e8c7532d (3.214 Woerter normalisiert) | PASS |
| **Letter .docx (NEU)** | `response-to-reviewers-R2.docx` MD5 e0c56965b2af7e4b32a2c49b959367ad; erzeugt per `python paper/build_letter_docx.py <md> <docx>` (python-docx 1.2.0; pandoc nicht installiert); Format wie R1-.docx (US Letter, 1,25"/1,0", Calibri 11, Heading 1/2, Tabelle "Light Grid Accent 1", Spalten 0,9/1,6/2,6/0,9"). Roundtrip-Check: Wortfolge .md (ohne Markup) == Wortfolge .docx, 3.214 == 3.214, IDENTICAL. Wortlaut-Stichprobe (6 Probes, alle gefunden): "10,760 → 12,850 words", "5/46 in top 50, 38/46 in top 1%", "98.2% match", "Minor Revisions (9 September 2026)", "ρ = −0.036", "Cohen's kappa". LibreOffice-Render 8 Seiten, S.1–3 angesehen (Heading, Tabelle, Kursiv/Fett korrekt). | PASS |
| DAS-Links live (curl -L, UA Mozilla, 2026-09-10 ~12:45) | data.europa.eu/ted-csv 200 · docs.ted.europa.eu 200 · SIMAP developers-corner 200 · oeffentlichevergabe.de/api/notice-exports **400** (Endpoint ohne Query; Root → /ui/ 200) · GitHub-Repo 200 · doi.org/10.5281/zenodo.19071393 → zenodo.org/records/19071393 200 · zenodo-URL 200 · opentender.eu/de/download **403** `Cf-Mitigated: challenge` (Cloudflare, ganze Domain) · OCP-2024-PDF 200 (2,08 MB) | PASS (2 eingeordnete 4xx, unveraendert zu R6 vormittags) |

**Verdict R6 (final, Session 3): PASS.** Upload-Schritte fuer Stefan: `upload-checklist.md` (gleicher Ordner).

## Nachtrag Headline-Kanal-Pass (2026-09-10 nachmittags, Run `runs/P1-R2-headline-2026-09-10/`)
Textaenderungen (§4.3 CI, §4.5 + Tab. 7, §4.7/§4.8/§5.5 + Tab. 11 ρ-Attribution, Tab. 14 Caption, §4.8 Halbsatz, App. B G1) → Neubuild.
| Pruefpunkt | Ist | Status |
|---|---|---|
| Manuskript-PDF | `Marquart_2026_PlaceholderContaminationTED.pdf` MD5 **bfd19f1d89e68b23b41e6223e44e824c** == draft.pdf, 35 Seiten (Tab. 11 +2 Zeilen → Umbruch S. 29/30); Tab. 11/14-Seiten angesehen | PASS |
| Body-Wordcount | 12,972 (`wc -w` §1–§6; +122 durch Pass); Letter Z.15 → "10,760 → 12,970" | PASS (weich, Stufe 0) |
| Letter .md | MD5 bf0fac8ae41c35c2ede7949c625e7952 (neuer Abschnitt "Additional verification", Summary-Zeile, R3.2c-Satz, Intro-Satz) | PASS |
| Letter .docx | MD5 **5e18fb0778a7ed79cea17a3d43929c55**, Roundtrip 3,808 == 3,808 IDENTICAL, 5 Probes gefunden | PASS |
| Figures | unveraendert (kein Figure-Edit) | PASS |
| DAS-Links | keine neuen Links; Live-Check ~12:45 gilt | PASS |
| Neues Script | `scripts/analysis/run_core_rank_stability.py` (ruff/black clean) → `runs/P1-R2-headline-2026-09-10/h7_core_rank_stability.json` | PASS |
**R6 nach Headline-Pass: PASS.** `upload-checklist.md` MD5-Zeilen aktualisiert.

## Nachtrag Abstract-Qualifier (2026-09-10, Massnahme 3)
Abstract 250/250 (hart PASS); PDF MD5 **10895a81e33dbc2dd0146e082db38d54** == draft.pdf (35 S.), Qualifier S. 1 bestaetigt. Letter/.docx unveraendert (MD5 5e18fb07…). **R6: PASS.**

## Nachtrag HOLD-Runde (2026-09-14)
| Pruefpunkt | Ist | Status |
|---|---|---|
| Manuskript-PDF | MD5 **2bfb928e00e1** == draft.pdf, 35 Seiten, 0 Build-Warnungen; Statements vor References (S. 22/23); keine interne Figures-Tabelle mehr; Tabellen 1–16 auf S. 26–34 | PASS |
| Figure 1 | `paper/figures/fig1_cascade_flowchart.png` MD5 c08151334bab == `paper/submission/Figure_1.png`; .pdf ebenfalls ersetzt; Figures 2–4 unveraendert | PASS |
| Abstract / PSS / Body | 250 / 117 / 13,146; Letter-Note "10,760 → 13,140" | PASS (weich, Stufe 0) |
| Letter .md / .docx | MD5 4930128e64d3 / **53d02a73f723**, Roundtrip 4,224 == 4,224 | PASS |
| Reviewer-Report intern | AE-Platzierungsvorgabe wortlich ergaenzt | – |
| Offen | Supplementary "All review documents: docs/review/" → Stefan-Entscheidung vor Upload | HOLD (nicht Gate) |
**R6: PASS** (mit einem Stefan-Punkt).

## Nachtrag Review-Runde 3 (2026-09-14, externer Codex-Gegencheck auf 4965de7; Verifikation `runs/P1-R2-review3-2026-09-14/`)
| Pruefpunkt | Ist | Status |
|---|---|---|
| Manuskript-PDF | `Marquart_2026_PlaceholderContaminationTED.pdf` MD5 **e7e3a19072c3933d43051ddc1ddef497** == draft.pdf, **36 Seiten** (+1: Figure 1 jetzt 160 mm breit/hochformatiger), Tabellen 1–16 im PDF-Text vorhanden, 0 Build-Warnungen; Author Contributions + References S. 23 (Statements vor References) | PASS |
| Figure 1 | v2.1 (8 in breit, 9-pt-Schrift, Einbettung 160 mm → ~7.1 pt effektiv; vorher ~4.2 pt); Selbstcheck 12 Kennzahlen == draft.md; `paper/submission/Figure_1.png` MD5 **c0cd499f970ca9fbd07ce03f8a04ca99** == figures-PNG; Figure_1.pdf cd6cfc79…; S. 12 im PDF angesehen | PASS |
| Abstract / PSS / Body | 250 / 118 / 13,290 (`wc -w` §1–§6 bis DAS; +144 durch Runde 3); Letter-Note + Checkliste "10,760 → 13,290" | PASS (weich, Stufe 0) |
| Letter .md / .docx | MD5 f75e919e2ba8 / **3d707558a5870be8045161d48a27ff63**, Roundtrip 4,685 == 4,685, 5 Probes gefunden | PASS |
| README (oeffentlich nach Push) | Key Findings auf Manuskript-Stand (13.8 %/16.5 %, FR 2.2/IT 0.9/ES 1.6, 20/20 XML, 2 direkte Indikatoren + Coverage + CEM 42 %, 46/50 v1.1); TED-Link auf DAS-Link; Decarolis 2020 | PASS (sichtbar erst mit Push = Stefan-Gate) |
| DAS-Links | unveraendert; README nutzt denselben, am 10.09. live geprueften TED-Link | PASS |
| Offen | Supplementary "All review documents: docs/review/" → Stefan | HOLD (nicht Gate) |
**R6 nach Runde 3: PASS** (mit einem Stefan-Punkt). `upload-checklist.md` MD5-Zeilen + Figure-1-Anweisung (immer ersetzen) aktualisiert.

## Nachtrag Runde 3c (2026-09-14, dritter Codex-Gegencheck auf 8ca4813 — "wissenschaftlich APPROVE", redaktionelle Restpunkte)
| Pruefpunkt | Ist | Status |
|---|---|---|
| Manuskript-PDF | MD5 **4533a4ea904a004a6fb39fe57c50ae29** == draft.pdf, 36 Seiten, Tabellen 1–16, 0 Warnungen | PASS |
| Text | IT, AI, ELViS, BOAMP/PLACE/ANAC/Simog beim Erstauftreten definiert/beschrieben (Plattformnamen per Web-Quelle bestaetigt); "at most six rather than seven"; §5.5-Ueberschrift "Limited direct test …" | PASS |
| Abstract / PSS / Body | 250 / 118 / 13,314; Letter-Note + Checkliste "10,760 → 13,310" | PASS (weich, Stufe 0) |
| Letter .md / .docx | MD5 d3d6a18ad7a2 / **4e061b42769260b6ee8b54f487b9088b**, Roundtrip 4,707 == 4,707 | PASS |
| Figures | unveraendert seit Runde 3 (Figure_1 c0cd499f…) | PASS |
| README | Methodik: CRI-Name korrigiert (Corruption Risk Index), Herkunft 3+1+3 = 7, ind_2 als Entscheidungsdauer (Code: keine "legal minimum thresholds"), CEM als Sensitivitaetscheck | PASS (oeffentlich erst mit Push) |
| Offen | Supplementary "All review documents: docs/review/" (Z.348) → Stefan; Codex-Empfehlung: streichen | HOLD (nicht Gate) |
**R6 nach Runde 3c: PASS** (mit einem Stefan-Punkt).

## Nachtrag Supplementary-Zeile (2026-09-14, Stefan: "streiche")
"All review documents: `docs/review/`" aus dem Supplementary-Block entfernt (Ordner gitignored, nicht oeffentlich). Neubuild: PDF MD5 **737cf584131feafec846cf228d979900** == draft.pdf, 36 Seiten, Tabellen 1–16, "docs/review" nicht mehr im PDF-Text. Letter/.docx unveraendert (4e061b42…). **R6: PASS — kein offener Stefan-Punkt mehr ausser Portal-Upload und Push-Scope.**

## Nachtrag Layout + Public-Scope (2026-09-16)
| Pruefpunkt | Ist | Status |
|---|---|---|
| Tabellen-Layout | `build_pdf.py`: `<td align="left">` (fpdf2 2.8.7 setzt Zellen ohne align im Blocksatz → breite Wortluecken), `ln(2)` vor/nach jeder Tabelle (Kopfzeile klebte am Absatz). Seiten 5, 26, 28, 32 angesehen; Tab. 12 passt jetzt auf eine Seite | PASS |
| App. C Liste | Markdown-Liste ohne Leerzeile rendert als " - "-Fliesstext → Aufzaehlungssatz (a)–(d), Wortlaut unveraendert (wie Supplementary-Block; fpdf2-Bullet-Fallback vermeiden) | PASS |
| Manuskript-PDF | draft.pdf MD5 **224f0ed9d8e0bd6753f99016a8c36a42**, 36 Seiten, Tabellen 1–16, 0 Warnungen. Submission-Kopie nachgeholt (Commit 83d4f65), MD5 identisch. | PASS |
| Body / Abstract / PSS | 13,314 / 250 / 118 (Body +4 durch (a)–(d); Letter-Note "13,310" bleibt gueltig) | PASS |
| Letter .docx | unveraendert 4e061b42… | PASS |
| README | TED-Link zurueck auf data.europa.eu (DAS-Erstlink; beide Links live HTTP 200 am 16.09.; Runde-3-Notiz "tot" war falsch), API-Seite ergaenzt | PASS (oeffentlich erst mit Push) |
| Bekannte Restgrenze | fpdf2 kennt kein keep-with-next: eine Tabellen-Caption kann am Seitenende stehen, die Tabelle auf der Folgeseite (z. B. Tab. 5, S. 28/29). Kosmetisch, kein Gate | INFO |
| Public-Repo | `origin/main` = 3d225cc (28.02.): kein `paper/`, kein `runs/`, keine Reviewer-Texte → sauber, aber 57 Commits zurueck: README alt, 24 neue Analyse-Scripts + 13 Tests fehlen, Zenodo-Version ebenfalls aelter als §4.8/§4.9-Analysen. DAS verspricht "All analysis code … available" → vor/bei Einreichung kuratierter Push noetig (Stefan-Gate) | HOLD (Stefan) |
**R6: PASS** (Public-Sync = offener Stefan-Punkt).

## Nachtrag Letter-Endredaktion + Public-Sync Runde 2 (2026-09-16)
| Pruefpunkt | Ist | Status |
|---|---|---|
| Response-Letter | Sprachliche Endredaktion nach zwei externen Reviews: 4,646 → 3,700 Woerter (−20 %); Selbstkommentierung ("candid", "sharpen rather than weaken", "tested directly rather than argued against", "rather than claiming more than the evidence supports"), Prozess-Chronik ("second/third/further pass", Abkuerzungslisten, 4-pt-Detail), R2-Zusicherung, "consistent with the paper's thesis"-Rettung und Retentions-Wiederholungen entfernt; "the author" → "I"; Zaehlfehler "three imprecisions"/vier Bullets beseitigt; drei 60+-Wort-Saetze geteilt (Mittel 34 → 30 Woerter). Blinder Substanz-Check (`review-letter-cut-sonnet.md`): 0 Zahlen verloren, 0 neue Claims; PROBLEM Signatur fehlte → ergaenzt; CONCERN Location-Zelle → ergaenzt | PASS |
| Letter .md / .docx | MD5 abc653b2… / **933391ed21113aaf696ca09add5203b6**, Roundtrip 3,737 == 3,737, Signatur im .docx | PASS |
| Manuskript-PDF | MD5 **2faa40fdfdd02e6d5a4e2ca2ceb63a6a** == draft.pdf, 36 Seiten, Tabellen 1–16. Aenderungen: DAS "573 tests" → "692 tests" (pytest --collect-only); DAS Zenodo-Verweis → **Konzept-DOI 10.5281/zenodo.19071392** (resolves to latest; 19071393 ist die Versions-DOI v1 = Commit 3d225cc — meine fruehere Aussage "19071393 bleibt Konzept-DOI" war falsch, per Zenodo-API korrigiert). §3.4 behaelt 19071393 bewusst (Gates sind in v1 archiviert) | PASS |
| Body / Abstract / PSS | 13,314 / 250 / 118 | PASS |
| Public-Sync Runde 2 (Codex HOLD auf f3a91ac, alle 5 Punkte valide) | (1) `scripts/utils/depersonalize_draft.py` (Manuskriptpassagen) aus dem Sync ausgeschlossen; Reste neutralisiert: Reviewer-Zitat in `ph_top50_valuefree_rank.py`/Runner, "Stefan-Entscheidung", "Minor Revision R2, R3" ×3, lokaler Download-Pfad, "R2 headline channel pass", "R2/D4". (2) v1.1 reproduzierbar: `compute_scores.py --config config/scoring_v1.1.yaml --output …` (neu; vorher kopierte `run_v12_reanalysis.py` nur v1.2 unter v1.1-Namen); `--exclude-placeholders` erzeugt `integrity_scores_without_ph.parquet` (vorher nur in Notebook 09). Reproduktionslaeufe gegen die archivierten Parquets: siehe Nachtrag unten. (3) requirements.in/.txt: pyarrow, PyYAML, networkx, scikit-learn, pytest ergaenzt; README-Reproduktionspfad vom frischen Checkout bis zu den Revisionsanalysen als `python -m`-Aufrufe (Import-Check aller 17 Module OK; `run_top50_breakdown` brauchte Pflicht-Env `OSINT_DATA_ROOT` → Default). (4) DOI korrigiert (s. o.). (5) Testzahl README/Manuskript vereinheitlicht: 692 | PASS (Push weiter Stefan-Gate) |

### Reproduktionslaeufe Public-Sync (2026-09-16)
| Artefakt | Befehl | Ergebnis gegen archiviertes Parquet |
|---|---|---|
| `integrity_scores_without_ph.parquet` (Tabelle 11) | `python -m scripts.scoring.compute_scores --exclude-placeholders --output …` | **bit-identisch**: 73,651 Notices, 0 abweichende Zeilen in allen 7 Indikatoren + Composite, Spearman 1.0. Erster Versuch mit Re-Clustering auf der Teilmenge wich bei ind_4/6/8 ab (1–2 % der Records, ρ 0.994) → Flag wendet jetzt das Gesamtdaten-Entity-Mapping an (wie Notebook 09, das die Datei urspruenglich erzeugte) |
| `integrity_scores_v1.1.parquet` (§4.6, Tab. 9) | `python -m scripts.scoring.compute_scores --config config/scoring_v1.1.yaml --output …` | Lauf gestartet 16.09.; Ergebnis s. u. |

## Nachtrag Reproduzierbarkeit Entity Resolution (2026-09-16)
| Pruefpunkt | Ist | Status |
|---|---|---|
| Befund | `cluster_names` iterierte ueber `list(set(names))` → Merge-Reihenfolge hash-seed-abhaengig → ind_4/6/8 lauf-abhaengig. Vier Vergleichslaeufe (`repro-entity-resolution-2026-09-16.md`): entity-unabhaengige Indikatoren exakt; entity-basierte fuer 98.0–99.7 % der Notices identisch; Composite ρ 0.9943–0.9949; 46/50 in jeder v1.1-Realisierung. without_ph mit festem Mapping bit-identisch | dokumentiert |
| Fix Code | `sorted(set(names))` (deterministisch; tests/utils + tests/scoring 119/119); `compute_scores.py --entity-mapping` | PASS |
| Fix Replikationspaket | fuenf eingefrorene Artefakte (3 Score-Parquets + 2 Mappings, ~10 MB) via .gitignore-Ausnahmen + SHA-256 in `data/checksums.sha256`; README-Absatz | PASS (oeffentlich erst mit Push) |
| Fix Manuskript | §5.5 Limitation (R3E-01), §4.5 Qualifier "in the archived v1.1 scores" (R3E-02); Letter "Additional verification" Absatz (R3E-03); Body 13,438; Letter-Note "10,760 → 13,440" | blind Check laeuft |
| Manuskript-PDF | MD5 **07796ad3bf34e5f07a6e09f777be4121** == draft.pdf, 36 S., Tabellen 1–16 | PASS |
| Letter .md / .docx | MD5 96635665… / **862157a3e17918cc360838293ae36462**, Roundtrip 3,850 == 3,850 | PASS |

### Nachtrag nach blindem Check R3E (2026-09-16)
Blind (`review-faithfulness-r3e-sonnet.md`) PASS-WITH-FIXES: **PROBLEM bestaetigt** — der `sorted(set(names))`-Fix fehlte in `entity_resolution.py`, obwohl das Edit-Skript Erfolg gemeldet hatte (Ursache unklar; erneut angewendet, grep + 119 Tests gruen). CONCERNs uebernommen: "ρ ≥ 0.994" → "ρ ≥ 0.99" (schliesst den 0.9939-Lauf der Re-Clustering-Variante ein); "in every re-run" → "in every re-run of the v1.1 scoring". R3E-02 OK. Final: PDF MD5 **28c8e3046fa1f7bfe635702e4e7f08c7** (36 S., Tabellen 1–16), .docx **b2cb314e288f38f2d2a0fc3eefa1a815** (Roundtrip 3,854), Body 13,438, Letter-Note 13,440. **R6: PASS.**
Prozesslehre: Skript-Erfolgsmeldung ist kein Beleg — Datei-Zustand nach jedem Edit per grep verifizieren (der blinde Reviewer hat den fehlenden Fix gefunden, nicht der Autor).

## Nachtrag Public-Sync Runde 3 (2026-09-16, Codex HOLD auf 7acb2d0 — 4 Punkte, alle valide)
| Punkt | Fix | Status |
|---|---|---|
| Kontaktdaten in Mappings (E-Mail 2+3, Anrede 24+6, Telefon 3+2) — Widerspruch zur Ethics-Erklaerung | Redigierte Fassungen publiziert (`redact_contacts.py`, `publish_entity_mappings.py`), Lookup redigiert Eingangsnamen; without_ph bit-identisch reproduzierbar; Vollmappings lokal (`*_full.parquet`, ignoriert); Checksummen neu | PASS |
| README ueberschreibt eingefrorene Dateien; `config/scoring_v1.1.yaml` fehlte (gitignored) | Path A (Replikation aus eingefrorenen Dateien) / Path B (Neuberechnung nach `data/processed/recompute/`, `resolve_entities --out-dir`); v1.1-Config getrackt (interne Referenzkommentare entfernt); `--matched-iterations 15` fuer Tabelle 11 | PASS |
| §5.5 mischte Einzelindikator- und Composite-Uebereinstimmung; "every re-run" | je Indikator 98.0–99.7 %, Composite 96–97 %, ρ ≥ 0.99; "in the two v1.1 re-runs examined" (Manuskript + Letter) | PASS |
| Supplementary Z.340 alte Versions-DOI; Reste "interner Review-Befund"/Plan-Pfad | Konzept-DOI; alle Reste neutralisiert (grep leer) | PASS |
PDF MD5 **42c427c74830a8541c9f94f9231ee3dd** (36 S., Tabellen 1–16), .docx **e6b92c8c094ca1dacf29797f7751290b** (Roundtrip 3,862), Body 13,446. **R6: PASS.**

## Public-Sync GEPUSHT (2026-09-16)
`public/sync-2026-09-16` = f2acd17 → origin/main (ff von 3d225cc; 63 Dateien). Unabhaengige Freigabepruefung FREIGABE (`review-public-sync-final-sonnet.md`); Tests 689/3 skipped; Notebook-Planpfad-Referenzen vorher entfernt. Offen: Release v1.1.0 → Zenodo-Versions-DOI.

## Release v1.1.0 + Zenodo (2026-09-16)
GitHub-Release `v1.1.0` (Target main f2acd17, per gh auf Stefans Freigabe) → Zenodo automatisch archiviert: **Versions-DOI 10.5281/zenodo.22793891** (Konzept 19071392, related tree/v1.1.0, MIT, 1 Zip). DAS ergaenzt: Konzept-DOI + Versions-DOI dieser Revision. PDF MD5 **ab170436ed3db3b9fe9d325444dc2519** == draft.pdf, 36 S., Tabellen 1–16. Letter nennt die neue Zenodo-Version; .docx **6c8ac887e260…**. **R6: PASS — Replikationspaket oeffentlich, archiviert, im DAS und Letter verlinkt.**

## Durchsicht 16.09. (Stefan-Freigabe, Nachtrag R3G-01)
Stefans Durchsicht der 16.09.-Edits: Manuskript-Diff (7 Stellen) und Letter-Diff freigegeben. Einziger Befund: Summary-Tabelle, Zeile "Additional verification", nannte die dritte Selbst-Offenlegung (ER-Reproduzierbarkeit §5.5, Replikationspaket neu archiviert) nicht, obwohl der Fliesstext sie enthaelt → Change-Zelle um "; entity-resolution reproducibility limitation disclosed and the replication package re-archived", Location-Zelle um "Data Availability Statement" ergaenzt (ALT/NEU R3G-01 in `runs/P1-R2-review3-2026-09-14/alt-neu-paare.md`; blinder Faithfulness-Review Sonnet: PASS, beide Teilclaims gegen draft.md §5.5 Z.278 und DAS Z.316 belegt). Zenodo-DOIs per API gegengeprueft: 19071393 = v1.0.0 (17.03.2026, Erst-Submission), 22793891 = v1.1.0 (16.09.2026), Konzept 19071392. Letter .md 3,865 `wc -w`; .docx neu gebaut: MD5 **c30966f639ecdc0ae7ee1b4df787b7fa**, Roundtrip 3,778 == 3,778 IDENTICAL (Multiset; Tabellen im .docx nach den Absaetzen), 5 Wortlaut-Probes gefunden. PDF unveraendert **ab170436…** == draft.pdf (36 S.). Checkliste Z.7 nachgezogen. **R6: PASS.**
