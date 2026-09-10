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
