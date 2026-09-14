# Harden-Decision — P1-R2-headline (Kanal-Pass Headline-Zahlen + Table-14-Umformulierung)

mode: STRICT — fuenf blinde Sonnet-Verifier (V1–V5, nur Claim + Evidenzquelle), ein blinder Faithfulness-Reviewer (nur Zeilenpaare + Ledger + Letter-Abschnitt). Codex nicht eingesetzt (3× Leerlauf am 10.09.).
Ausloeser: R3-Akzeptanz-Linse Part 2 ("pattern … the paper's own thesis applied to itself"); Stefan-Freigabe fuer Massnahmen 1 (Headline-Pass) + 2A (Table-14-Lesart).

## Ergebnis des Passes (7 Headline-Zahlen + 2 neue Saetze)
| Claim | Status vor Edit | Kanal-Befund | Disposition |
|---|---|---|---|
| H1 13,8 % | EXACT | nur VALUE_EURO + Lot-Zaehlung | keine Aenderung |
| H2 6–15× | WITH_LIMITS | App.-B-Gate G1 mischte Schwellen (FR 2.3 = <100-Wert) | App. B G1 → "(< 2 EUR) … FR 2.2%" |
| H3 42 % CEM | WITH_LIMITS | log_value-Quartil ist Matching-Kovariate; alle Platzhalter im untersten Quartil; Komposition vs Re-Stratifizierung nicht trennbar | §4.5 + Tab.-7-Caption offengelegt |
| H4 46/50 | EXACT | v1.1, OPE, Notice-Ebene; Wertabhaengigkeit = Befund (§4.6 konzediert) | keine Aenderung |
| H5 20/20 | EXACT | XML VAL_TOTAL; CI Clopper-Pearson (im Text korrekt benannt) | keine Aenderung |
| H6 DÖE 10,5 %/10,7 %/42 Div. | WITH_LIMITS | Zaehlwerte exakt (6-Monats-Fenster); Wilson-Untergrenze 9.7 → 9.6 | §4.3 Z.152 CI korrigiert |
| H7 ρ 0,995 | (a) EXACT, (b)(c)(d) WITH_LIMITS | **Attributions-Kanalfehler:** 0.995 = 6er-Set inkl. ind_5/ind_6; Text schrieb es dem wertfreien 4er-Core zu, ohne Artefakt | neues Script `run_core_rank_stability.py` (core4 0.9952, core3 0.9956, six 0.9950; n 73,651) → Tab. 11 zwei Zeilen + Note, Z.192/196/208/282/578 Set benannt |
| T1 Tab.-14-Caption | EXACT (72.14 % auf Wert 50) | – | "absent" → "not comparable … single constant for 72%" |
| T2 §4.8 Halbsatz | EXACT (kein VALUE_EURO in beiden Komponenten) | – | eingefuegt |

## Reflex-Gates
- R1 Primaerquelle: **PASS** — jede Ledger-Zeile hat checked_against = frische Ausfuehrung (Parquet/JSON/Script), keine "laut Handover"-Quelle.
- R2 Inferenz/Stratifizierung: **PASS** — H3 traegt scope_limit im Text ("combines … not separated here"); H7 nennt das Indikatorset je Zahl; T2 begrenzt auf "consumes the contract value", keine Kausalaussage.
- R3 Volltext/Ableitung: **PASS** — alle Zahlen aus Ableitungsartefakten (h4_live_results.json, top50 JSON, api CSV, doe zips, random-removal JSON, h7_core_rank_stability.json, c1c JSON).
- R4 Darstellung: **PASS** — Tab. 11: neue Zeilen gegen `h7_core_rank_stability.json` (0.995213 → 0.995, 0.995636 → 0.996), Bild angesehen (S. 29/30); Tab. 14 Caption gegen c1c value_distribution (72.14 %), Bild angesehen (S. 31); Tab. 7 Caption gegen h4 JSON. Keine neue Grafik (Prosa/Tabelle ausreichend; Figure 5 von Stefan verworfen).
- R5 Formale Constraints: PASS (hart) / FAIL (weich, gedeckt) — Body 12,972 (`wc -w` §1–§6, +122 durch diesen Pass); Abstract/PSS unveraendert 248/117; Letter-Note auf "10,760 → 12,970" gezogen.
- R6 Submission-Mechanik: **PASS** — `submission-manifest.md` (Nachtrag Headline-Pass): PDF MD5 bfd19f1d… == draft.pdf (35 Seiten), .docx MD5 5e18fb07… Roundtrip 3,808/3,808 identisch, Links unveraendert seit ~12:45 (kein neuer Link).

## Coverage-Gate
- Alle geaenderten/neuen Saetze in `final-claim-coverage.md` gemappt: **PASS** (15 Draft-Spans + 5 Letter-Spans, 0 ungemappt).
- Ledger-Verweise text-identisch/paraphrase-aequivalent: **PASS**.
- SUPPORTS_WITH_LIMITS tragen scope_limit im Text: **PASS** (H3 §4.5 + Tab. 7).

## Review-Findings und Disposition
- Faithfulness (`review-faithfulness-headline-sonnet.md`, PASS-WITH-FIXES): 12/13 Paare OK. CONCERN Paar 1 (DÖE-CI) beruhte auf Ledger-Stand "OFFEN (V5)" zum Lesezeitpunkt — V5 hat 4,274/447/42 Divisionen exakt und die CI-Korrektur bestaetigt → erledigt, Ledger final. PROBLEM Letter "All headline values reproduced" → nach V5 gedeckt. Fix 2 (Mechanismus-Satz auf die ρ-0.995-Fehlattribution ausweiten) **uebernommen** (Letter-Abschnitt + Intro "one of them of the same kind"). Fix 3 (R3.2b-Zeile "candid paragraph") **nicht uebernommen**: zitiert Reviewer-Wortlaut "more candidly".
- Nebenbefunde ohne Textfolge: h4 subgroup_effects mit/ohne identisch (nicht zitiert); H5 kein End-to-End-Sampling-Runner (Provenienz ueber CSV + Funktionen; §4.4 beschreibt Auswahl); V5: CPV 45 = fuenftniedrigste Division (Text sagt "Rang 38 von 42", kein "second-lowest").

## Verdict
unverified_claims: 0
ungemappte_saetze: 0
scope_drift: 0
gesamt: **STEHT** (STRICT). Dritte Offenlegung im Letter als gleichartiger Fehler benannt; Headline-Werte alle reproduziert.

## Nachtrag: Abstract-Qualifier (Massnahme 3, Stefan-Freigabe 2026-09-10)
- Aenderung Abstract Satz 7: "in a seven-indicator integrity framework they compromise" → "in the seven-indicator framework, used as the audit instrument, they compromise"; Satz 2 "entered instead of" → "instead of"; "a measured confounder effect size" → "a confounder effect size". Abstract exakt 250 (`wc -w` Z.17, hart).
- Evidenz: §4.8 "it is the vehicle for the audit", §6 "The framework is the vehicle for that audit, not its contribution", §4.9 "does not endorse its inclusion or equal weighting" (Ledger P1-HL-A1, SUPPORTS_EXACT, Paraphrase-aequivalent).
- Blinder Faithfulness-Review (Sonnet, nur ALT/NEU-Saetze + Body-Zitate): PASS-WITH-FIXES — Qualifier gedeckt, beide Streichungen ohne Scope-Verlust ("instead of" traegt Ersetzungslogik; "in a sensitivity check" traegt Messwert-Qualifier); Fix = Kommas um den Einschub (0 Woerter) **uebernommen**.
- Neubuild: PDF MD5 **10895a81e33dbc2dd0146e082db38d54** == draft.pdf (35 S.), Qualifier auf S. 1 im PDF-Text bestaetigt. Letter unveraendert (Aussage "abstract remains within the 250-word limit" gilt). Verdict bleibt **STEHT**.

## HOLD-Runde 2026-09-14 (externer Codex-Gegencheck auf 10895a81; Stefan: "erst Figure 1, dann alle Punkte")
Ausloeser: Codex-Review (separater Akteur) mit HOLD — 6 Hauptpunkte + 5 Restpunkte, alle gegen Dateien verifiziert, alle valide (Tabelle in Chat-Protokoll; Entscheidungsmail bestaetigt "Author Contributions … at the end of the main text before the references").
Disposition:
| Punkt | Fix | Evidenz/Ledger |
|---|---|---|
| Figure 1 (stale seit R1: v1.2-Filter → v1.1-Befund, "= artifacts", Composite → CEM) | Neubau `fig1_cascade_flowchart.py` v2: drei Pfade A/B/C; Codex-Nachpraezisierung uebernommen (ind_6 "excluded by the placeholder filter" = Code Z.346; "available indicators only"; "13.8% of all lot records"; B-Ergebnis 46/50 → 0/50 Tab. 9 statt ρ 0.901; "open-procedure"; ATE in bids). Selbstcheck jetzt gegen draft.md (12 Kennzahlen), Bild 3× angesehen; Caption in build_pdf.py; Figure_1.png/.pdf im submission-Ordner ersetzt (MD5 c0815133…) | P1-HL-F1 |
| §3.3 "eight-indicator DIGIWHIST scheme" | Herkunft je Komponente (4 CRI / 1 OpenTender modification / 3 extensions), Tabellenkopf + Zeilen; Satz 1 nach Reviewer-Fix auf "CRI and its OpenTender deployment … neither contains" | P1-HL-S33 |
| §4.5 "false negatives / reliability / degradation" | auf Gemessenes begrenzt (ind_6 v1.1/v1.2-Mechanik aus Code; "fewer indicators and different effective weights"; Messqualitaet offen → §4.9/§5.5); §1 + §6 nachgezogen | S45a/b/c |
| Author Contributions vor References | Statements-Block (DAS, Ethics, Author Contributions, Funding, AI, COI, Supplementary) hinter §6 vor References; interne Figures-Tabelle (Pfade/"DONE") entfernt | Mail + Journal-Seite |
| Abkuerzungen (R1) | XML, CSV, API, CI, SD, NaN, FOPPA, OECD beim Erstauftreten expandiert; Abstract "confirmed in the source notices"; Letter-R1-Antwort korrigiert (XML war faelschlich als geprueft gelistet) | – |
| Letter R3.1b Widerspruch / Abstract "owed their rank" | "38 of the 46 … 5 of the 46 … remaining 41 … leaves open"; Abstract "46 of the 50 top-ranked records carried placeholder values" (250/250); §1 "for 41 of the 46" | L31b, ABS2 |
| Singleton "9 of the 46" | V6 REFUTES (0 der 46 in Singleton-Strata; 9 universumsweit) → "nine placeholder records but none of the 46 top-50 records" | S46 |
| OpenTender-Vier-Komponenten-Mittel | §4.8 + Letter benannt | T1-Kontext |
| App. B Tables 1–14 / 14 | → 1–16 / 16 (16 Tabellen gezaehlt) | – |
| KI-Erklaerung | Voll-Offenlegung (Stefan-Entscheidung): Drafting/Editing unter Autor-Anleitung, Verifikationsklausel | – |
Review: `review-faithfulness-hold-round-sonnet.md` (blind) PASS-WITH-FIXES → PROBLEM §3.3 Satz 1 (ind_8 fehlte in der Zaehlung) **gefixt**; CONCERN Bias-Halbsatz §4.6 belassen (Anker ausserhalb Top 50 → konservativ, logisch aus S46); "Tables 1–16" gegengezaehlt (16). Build-Defekt gefunden und behoben: fpdf2 wirft bei "•" der Supplementary-Liste nach Figure-Einfuegungen (zustandsabhaengig) → Section 6 fiel in Plain-Text-Fallback (29 S., Tabellen weg); Liste als Absaetze, Build sauber (35 S., 0 Warnungen).
Stand: Body 13,146 (`wc -w` §1–§6 bis DAS), Abstract 250, PSS 117; PDF MD5 **2bfb928e00e1…**; .docx MD5 53d02a73… (Roundtrip 4,224 identisch). Verdict **STEHT** (STRICT).
Offen (Stefan): Supplementary-Zeile "All review documents: docs/review/" verweist auf gitignorierten, nicht veroeffentlichten Ordner — vor Upload entscheiden (Zeile streichen oder veroeffentlichen).
Prozesslehre: "Figures unveraendert (MD5 gleich)" wurde in R2 als R4-PASS gewertet; eine unveraenderte Grafik bei geaendertem Text ist ein Stale-Claim → Pattern R4 geschaerft (companion).

## Review-Runde 3 (2026-09-14, externer Codex-Gegencheck auf 4965de7) — siehe `runs/P1-R2-review3-2026-09-14/harden-decision.md`
11/11 Befunde valide und gefixt (§4.5 v1.1-Mechanik = REFUTES auf P1-HL-S45a → P1-R3-S45d via V7; Herkunft §3.3/§4.8; systematischer Abkuerzungs-Scan; "safe to discard"-Framing; App. A Flank 5; §4.8 Proxy-Reichweite; Figure 1 v2.1 druckgross; Checkliste; README; App. B "pre-registered"; CPV 85). PDF MD5 **e7e3a190…** (36 S.), .docx 3d707558…, Body 13,290, Abstract 250, PSS 118. Verdict **STEHT** (STRICT).
