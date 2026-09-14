# Upload-Checkliste R2 — DAP-2026-0083.R1 (Stefan, Portal manuell)

Portal: https://mc.manuscriptcentral.com/dataandpolicy → Author Center → "Manuscripts with Decisions" → **Create a Revision** fuer DAP-2026-0083.R1. Due 2026-10-09.

## Vorab (lokal, Repo-Stand `revision/paper1-minor-r2`)
- [ ] Manuskript-PDF: `paper/submission/Marquart_2026_PlaceholderContaminationTED.pdf` — MD5 `2bfb928e00e1` (35 Seiten; `md5sum` gegen paper/draft.pdf pruefen). Vor Upload einmal `md5sum` gegen diese Zeile.
- [ ] Response-Letter: `paper/submission/response-to-reviewers-R2.docx` — MD5 `53d02a73f723`. (.md ist SSOT; .docx textidentisch, Roundtrip-Check im Manifest.)
- [ ] Figures: `paper/submission/Figure_1..4.png` (Figure_1 NEU (MD5 c08151334bab), 2–4 unveraendert). **Nur hochladen, falls das Portal die R1-Figures nicht in die Revision uebernimmt** — beim "Create a Revision"-Schritt pruefen, ob Figure 1–4 bereits als Files gelistet sind.

## Portal-Schritte
1. **Step 1 (Title/Abstract/Keywords):** Abstract aus `paper/draft.md` Z.17 einfuegen (exakt 250 W, Limit 250 — Portal-Zaehler pruefen) — Portal-Feld gegen PDF-Abstract lesen, nicht den R1-Text stehen lassen (CPV/DÖE jetzt im Abstract expandiert, R1-Punkt).
2. **Step 2 (Authors & Institutions):** Affiliation **"IndependAnt Scholar" → "Independent Scholar"** korrigieren (Typo nur im Portal-Feld, Manuskript korrekt).
3. **Step 3 (Details/Comments):**
   - **Response to Reviewers:** `response-to-reviewers-R2.docx` hochladen (Feld "Response to Decision Letter" o. ae.).
   - **Cover Letter / Comments to Editor:** die Wordcount-Note aus der Letter-Einleitung einfuegen (Wortlaut unten).
   - **Author Contributions (CRediT):** 12 Terms, "Term: Initials", identisch mit der Manuskript-Sektion (AE-Auflage).
   - **Funding / Conflicts:** wie R1 ("none").
4. **Step 4 (File Upload):**
   - Main Document: `Marquart_2026_PlaceholderContaminationTED.pdf` (Designation "Main Document"). Alte Version im Portal **ersetzen**, nicht zusaetzlich behalten.
   - Figures: nur falls nicht uebernommen (s. o.), Designation "Figure".
   - Keine Supplementary-Datei (Stufe-0-Entscheidung; Supplement nur auf Editor-Wunsch, im Letter angeboten).
5. **Step 5 (Review & Submit):** Portal-PDF-Proof oeffnen; Seite 1 (Titel/Abstract), Table-14/15-Seiten und Referenzen (OCP 2024) stichprobenartig lesen; dann Submit.
6. Nach Submit: Bestaetigungs-Mail + neue Manuscript-ID (voraussichtlich DAP-2026-0083.R2) in `paper/submission/` notieren; Memory `paper1-minor-revision-r2` auf "SUBMITTED <Datum>" setzen.

## Cover-Letter-Feld — Wortlaut (aus `response-to-reviewers-R2.md` Z.15)

> The revised manuscript is longer than the previous version (body text approximately 10,760 → 13,140 words by whitespace count, excluding references and appendices; Data & Policy guideline approximately 8,000, stated as a guideline rather than a strict limit). The increase is confined to the sections that answer Reviewer 3 (§4.6, §4.8, §4.9, §5.5) and to the cross-references those answers require (§3.3, §5.3, §6). The author would gladly move the specification-variant and benchmark detail (§4.9 second paragraph, Tables 14–15 notes) to Supplementary Material if the editor prefers; the reviewer-facing statements would remain in the main text. The abstract remains within the 250-word limit and the Policy Significance Statement within 120 words.

Optional davor: "Dear Dr. Opeyemi, please find attached the revised manuscript and the point-by-point response for DAP-2026-0083.R1 (Minor Revisions, 9 September 2026)."

## Nicht hochladen
`reviewer-reports-*.md`, `Cover_Letter.md` (R1), `response-to-reviewers.md/.docx` (R1), `_archive/`.

## Nachtrag 2026-09-14 (HOLD-Runde)
- [ ] **Figures jetzt DOCH hochladen**, mindestens Figure 1 (neu gezeichnet); Figure 2–4 unveraendert.
- [ ] Supplementary-Zeile "All review documents: docs/review/" vor Upload entscheiden (streichen oder Ordner veroeffentlichen) — derzeit nicht im oeffentlichen Repo.
- [ ] Cover-Letter-Wortlaut: Zahl jetzt "10,760 → 13,140 words".
