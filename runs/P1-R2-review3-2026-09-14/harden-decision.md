# Harden-Decision — Review-Runde 3 (externer Codex-Gegencheck auf 4965de7, 2026-09-14)

mode: STRICT — V7 blinder Sonnet-Verifier (Claim + Code + Parquet, kein Manuskript), zwei blinde Faithfulness-Reviews (39 + 4 ALT/NEU-Paare, kein draft.md/Letter). Codex nicht eingesetzt.
Befund-Verifikation: `befund-verifikation.md` — 11/11 Punkte valide (Tabelle Befund → Ist → Urteil).

## Dispositionen
| Punkt | Fix | Evidenz / Ledger |
|---|---|---|
| 1 §4.5 v1.1 "likewise scored 0" | Mechanik korrigiert: Platzhalter bleiben in v1.1 in den Cluster-Rechnungen, Score aus Nachbar-Summe; 46 Top-50-PH mean 0.126 / max 0.990; nach V7-Hinweis Satz 4 praezisiert (eigener Wert negligibel in der Summe, Schwelle > 5 Mio EUR) | V7 SUPPORTS_EXACT (Zahlen) / WITH_LIMITS (Satz 4) → P1-R3-S45d; ersetzt P1-HL-S45a (REFUTES) |
| 2 Herkunft | §3.3 "this study's original eight-indicator design"; §4.8 "three extensions … repeat-winner, price-anomaly, contract-splitting" | P1-R3-S33b |
| 3 Abkuerzungen (R1) | Systematischer Scan aller Grossbuchstaben-Token (`abbrev_scan.py`, Scratchpad): EU (Abstract/PSS/Body), DIGIWHIST, API (Gate G2), OSF, GDPR, BT-Praefix, VALUE_EURO-Erstnennung, H4-Verweis; Tabellen-/Appendix-Kuerzel PH/ER/DE-FR-IT-ES/VALUE ausgeschrieben; Standard-Codes (EUR, UK, DOI, ORCID, COVID-19, CC BY, MIT, SHA-256, AI) belassen. Abstract 250/250 (2 Woerter Kompensation: "silently" 2. Vorkommen, "the"), PSS 118/120. Letter R1 nachgezogen | P1-R3-ABS3; Faithfulness R3-14…R3-32 OK |
| 4 "safe to discard" | §4.5/§4.7/App. A: Wert verworfen wegen fehlender sachlicher Bedeutung (§4.1/§4.4); Cohen's-d = deskriptiver Gruppenvergleich, testet nicht Informationsgehalt einzelner Betraege | P1-R3-F45 |
| 5 App. A Flank 5 | Lead-Pair-Anreicherung deskriptiv (indikator-selektiert, vgl. §4.6); Praemisse "random → harmless" verworfen; Assoziationsaussage auf explorativen within-buyer-Vergleich §4.7 gestuetzt | P1-R3-A5 |
| 6 §4.8 Proxy-Reichweite | Mittelwert-Shift beim Proxy belassen; OpenTender-Produktionsindex "not recomputed"; Export-Befund (kein Betrag, value-missing-Flag) benannt | P1-R3-P48 (c1c) |
| 7 Figure 1 Lesbarkeit | v2.1: 8 × 7.4 in, 9-pt, Einbettung 160 mm (build_pdf F1) → ~7.1 pt; Selbstcheck OK; PNG + PDF-Seite 12 angesehen (Boxen getrennt, kein Ueberlauf) | P1-R3-F1b |
| 8 Upload-Checkliste | Figure-1-Anweisung oben + Schritt 4 ersetzt ("immer hochladen und ersetzen"); MD5-Zeilen aktualisiert | – |
| 9 README | Key Findings auf Manuskript-Stand, TED-Link (16.09. korrigiert: data.europa.eu ist live und DAS-Erstlink; README wieder darauf, API-Seite ergaenzt), Decarolis 2020; docs/review-Zeile bleibt Stefan-Entscheidung | Faithfulness R3-RM1 OK |
| 10 "pre-registered" App. B | → "version-controlled (§3.4)" / "outside the version-controlled gates" | – |
| 11 CPV 85 | "health services (CPV 85)" == Tab. 6 / Fig. 3 "Health" | – |

## Reflex-Gates
- R1 Primaerquelle: **PASS** — V7 frisch aus Code + Parquet; c1c/H-Ledger fuer alle uebrigen Zahlen; keine Zahl aus Erinnerung.
- R2 Inferenz: **PASS** — Gruppenvergleiche jetzt deskriptiv; Assoziation nur "exploratory"; Proxy-Aussage auf Proxy begrenzt.
- R3 Attributions-Kanal: **PASS** — Set (46 PH der v1.1-OPE-Top-50), Feld (ind_6 aus Cluster-Summe), Population im Text benannt.
- R4 Darstellung: **PASS** — Figure 1 gegen neuen §4.5-Text gelesen (Pfad A sagt nichts Falsches ueber ind_6 in v1.1); Fig. 3/Tab. 6 "Health" == Text; Tab. 8 (v1.2-Basis, "force ind_6 to 0") == Text; Bild + PDF-Seite angesehen.
- R5 Formal: Abstract 250 (hart PASS), PSS 118 (PASS), Body 13,290 (weich FAIL, Stufe 0 gedeckt, Letter-Note aktualisiert).
- R6 Submission: **PASS** — `submission-manifest.md` Nachtrag Runde 3 (PDF e7e3a190… == draft.pdf, 36 S., Tabellen 1–16; .docx 3d707558…; Figure_1 c0cd499f…).

## Review-Findings und Disposition
- Faithfulness 39 Paare (`review-faithfulness-r3-sonnet.md`): **PASS**, 0 PROBLEM/0 CONCERN; optionaler Weichmacher fuer R3-09 nicht uebernommen (Aussage ist definitorisch: Berechnungen, die den Wert konsumieren).
- Nachtrag 4 Paare (`review-faithfulness-r3b-sonnet.md`): **PASS-WITH-FIXES** — CONCERN L1 ("EU im Abstract unbelegt") **nicht uebernommen**: R3-14 IST die Abstract-Zeile 17 ("European Union (EU) procurement integrity research", grep 1 Treffer; der blinde Reviewer konnte die Zeilenzuordnung nicht sehen).
- V7 Nebenbefund: v1.1-Cluster-Summe enthaelt den eigenen Platzhalterwert (Z.376) → Satz 4 praezisiert (R3-01b, blind OK).

## Verdict
unverified_claims: 0 · ungemappte_saetze: 0 · scope_drift: 0 · Grafik-Selbstcheck: PASS
gesamt: **STEHT** (STRICT). Offen nur Stefan: Supplementary-Zeile docs/review/; Portal-Upload (Figure 1 ersetzen); Public-Scope des Branches vor Push (README-Fix wird erst mit Push sichtbar).
Prozesslehre: (1) "likewise scored 0" ueberlebte Code-Lesung + Faithfulness — Code-Lesung ohne Datenprobe ist kein Zahlenbeleg; V7 haette schon in der HOLD-Runde laufen muessen. (2) Abkuerzungs-Check als Token-Scan, nicht als Liste aus dem Gedaechtnis.

## Nachtrag Runde 3c (dritter Codex-Gegencheck auf 8ca4813: "wissenschaftlich APPROVE", 3 redaktionelle Restpunkte + 2 optionale)
Alle gegen Dateien verifiziert, alle valide: IT (Z.57), AI (Z.332), ELViS (Z.238), BOAMP/PLACE/ANAC/Simog (Z.240) unexpandiert; README-Methodik ("Composite Risk Indicator" = falscher Name, "legal minimum thresholds" ohne Code-Grundlage — `indicators.py` compute_short_deadline = Tage DT_AWARD−DT_DISPATCH, Z-Score); optional "six instead of seven" → "at most six rather than seven", §5.5-Ueberschrift → "Limited direct test …". Fixes R3C-01…06, RM1…RM3 (+RM1b), L1 in `alt-neu-paare.md`.
Blinder Faithfulness (`review-faithfulness-r3c-sonnet.md`, Sonnet mit Web-Verifikation der Plattformnamen): **PASS-WITH-FIXES** — 9/10 OK; CONCERN RM1 (4+1+3 ≠ 7 ohne Merge-Hinweis) **uebernommen** (RM1b: "three re-implement four red flags … merged into one").
Stand: PDF MD5 **4533a4ea…** (36 S.), .docx **4e061b42…** (Roundtrip 4,707), Body 13,314, Abstract 250, PSS 118. Verdict **STEHT** (STRICT).
Offen (Stefan): Supplementary-Zeile `docs/review/` (Z.348) — Codex empfiehlt streichen; Portal-Upload; Push-Scope.

## Nachtrag (2026-09-14): Supplementary-Zeile `docs/review/` auf Stefans Entscheidung gestrichen → PDF MD5 **737cf584…** (36 S.). Offen nur noch Portal-Upload + Push-Scope.

## Nachtrag 2026-09-16 (Stefan: Formatierung S. 5 / Public-Repo)
- Tabellen: Blocksatz in Zellen + fehlender Abstand vor Tabellen waren fpdf2-Defaults, keine Konvention → `<td align="left">`, `ln(2)` vor/nach Tabellen. App. C: Markdown-Liste ohne Leerzeile rendert als Fliesstext → Satz (a)–(d), Wortlaut unveraendert (R3D-01, Selbstreview; keine inhaltliche Aenderung). draft.pdf MD5 **224f0ed9d8e0…** (36 S.).
- README-Link: data.europa.eu ist live (200) und DAS-Erstlink — Runde-3-Begruendung "toter Link" war falsch, korrigiert (README zurueck, API-Seite ergaenzt). Lehre: Link-Status per curl pruefen, nicht aus Memory.
- Public-Repo: sauber (keine Reviewer-Texte auf origin/main), aber stale. Kuratierter Push (README, scripts/, tests/, config/, pyproject) ohne `paper/submission/reviewer-reports*`, `response-to-reviewers*`, `runs/` → Stefan-Entscheidung; zusaetzlich neue Zenodo-Version, damit die DAS-Archivzusage die §4.8/§4.9-Scripts deckt.

## Nachtrag 2026-09-16 (Letter-Endredaktion + Public-Sync Runde 2)
- Letter: zwei externe Reviews (Sprache/Redundanz) → alle 8 Punkte verifiziert und umgesetzt (Details Manifest). Register-Wechsel "the author" → "I" ist eine bewusste Entscheidung fuer den Brief (Manuskript bleibt impersonal; R1-Letter hatte "the author"). Blind PASS-WITH-FIXES, beide Fixes uebernommen. PDF **2faa40fdfdd0…**, .docx **933391ed2111…**.
- Public-Sync: Codex-HOLD auf f3a91ac, 5/5 valide (Kuration, v1.1-Reproduzierbarkeit, Requirements/Reihenfolge, DOI-Verwechslung, Testzahl). Alle gefixt auf dem Revisionsbranch; Sync-Branch wird neu aufgesetzt (kein Loesch-Commit in der oeffentlichen Historie). Lehre: eigene DOI-Aussage ohne API-Check war falsch — Zenodo-Metadaten per API pruefen, nicht aus dem Gedaechtnis.

## Nachtrag 2026-09-16 (Reproduzierbarkeit Entity Resolution)
Beim Reproduktionstest fuer den Public-Sync zeigte sich, dass die archivierten v1.1-/v1.2-Scores fuer die drei entity-basierten Indikatoren nicht bit-exakt reproduzierbar sind (Ursache `list(set(names))`, hash-seed-abhaengige Merge-Reihenfolge). Disposition: Code deterministisch (sorted), eingefrorene Artefakte ins Replikationspaket, Limitation in §5.5 + Letter, §4.5-Zahlen als archivierte Werte qualifiziert. Headline-Befunde unberuehrt (46/50, entity-unabhaengige Indikatoren exakt, ρ ≥ 0.994). Evidenz `repro-entity-resolution-2026-09-16.md`. PDF **07796ad3…**, .docx **862157a3…**. Verdict nach blindem Check der R3E-Paare.
Blind R3E PASS-WITH-FIXES → sorted()-Fix war NICHT in der Datei (Skript-Meldung falsch) → erneut angewendet + verifiziert; ρ-Grenze 0.99, Top-50-Aussage auf v1.1 begrenzt. PDF **28c8e304…**, .docx **b2cb314e…**. Verdict **STEHT** (STRICT).

## Nachtrag 2026-09-16 (Public-Sync Runde 3): Kontaktdaten in Mappings → redigiert publiziert (Ethics-Erklaerung eingehalten), README Path A/B, §5.5 praezisiert, Z.340 Konzept-DOI, Reste weg. PDF **42c427c7…**, .docx **e6b92c8c…**. Verdict **STEHT** (STRICT).
