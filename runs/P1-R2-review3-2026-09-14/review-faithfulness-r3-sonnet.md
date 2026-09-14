# Blinder Faithfulness-Review Runde 3 (Sonnet, STRICT)

Geprueft: 39 ALT/NEU-Paare aus `alt-neu-paare.md` gegen Evidenzartefakte (`claim-ledger.md`,
`b11_valuefree_rank.json`, `c1c_opentender_benchmark.md`, `befund-verifikation.md`, Code
`scripts/scoring/indicators.py`). `draft.md` und `response-to-reviewers-R2.md` wurden NICHT gelesen.

| Paar-ID | Urteil | Begruendung | Fix-Vorschlag |
|---|---|---|---|
| R3-01 | OK | Mechanik jetzt codetreu: `compute_contract_splitting` bildet den Score aus der Cluster-Summe aller Werte im 60-Tage-Fenster (inkl. eigenem Wert), der Platzhalter selbst bleibt <100 EUR und traegt praktisch keine Information bei. Zahlen exakt: `b11_valuefree_rank.json.value_channel_diagnostics` ind_6-Mittel 0.1256 -> "0.126", Max 0.9901 -> "0.990" ueber die 46 Platzhalter der Top-50. Kernaussage (Splitting nicht beurteilbar) bleibt erhalten. | - |
| R3-02 | OK | "this study's original eight-indicator design" statt "DIGIWHIST index position" deckt sich mit Befund 2a/S33-Ledger (Fehlattribution korrigiert). | - |
| R3-03 | OK | "three extensions" (repeat winner, price anomaly, splitting) matcht Befund 2b und Ledger P1-HL-S33 (drei Erweiterungen, die die CRI nicht enthaelt). | - |
| R3-04 | OK | Diskard-Begruendung jetzt korrekt definitorisch ("fixed nominal entry with no substantive meaning", Section 4.1/4.4) statt statistisch aus Cohen's d abgeleitet; Cohen's-d-Vergleich als deskriptives Diagnostikum reformuliert. Deckt Befund 4. | - |
| R3-05 | OK | "exploratory evidence" stuft Section-4.7-Beleg korrekt als explorativ ab; Unterscheidung Wert vs. Status bleibt erhalten, kein Scope-Verlust. | - |
| R3-06 | OK | Gleiches Korrekturmuster wie R3-04: Gruppenvergleich (4/6 Indikatoren, absolute d unter 0.05) sauber von der Diskard-Begruendung getrennt. | - |
| R3-07 | OK | "discarded as meaningless" statt "informationally safe to discard" - Trennung Wert/Flag bleibt konsistent mit R3-04/06. | - |
| R3-08 | OK | Flank-1-Resolution konsistent umgebaut: Diskard-Begruendung vorangestellt, Cohen's-d-Zahlen (d=+0.190, d=-0.430) unveraendert uebernommen (nicht Gegenstand dieser Runde), Zusatz "these group comparisons do not test the information content of individual amounts" korrekt. | - |
| R3-09 | OK | Adressiert Befund 5 korrekt: Fisher-Anreicherung (33.8% vs. 16.5%) jetzt explizit als deskriptiv/indikator-selektiert markiert, Praemisse "random -> no bias" widerlegt. "shift every value-dependent computation that consumes them" ist eine definitorische Aussage (jede Berechnung, die einen falschen Fixwert konsumiert, wird verschoben), keine neue empirische Zahl; durch ind_5/ind_6/CEM/Coverage an anderer Stelle bereits belegt - kein Ueberclaim. | Optional, konservativer: "every" -> "the" ("shift the value-dependent computations that consume them"). |
| R3-10 | OK | "does not appear there as an amount" exakt durch `c1c_opentender_benchmark.md` gedeckt: finalPrice = TED-Wert 0.0%, finalPrice < 100 EUR 0.0% fuer die 14.276 Platzhalter-Notices; "surfaces as a value-missing flag" durch VALUE_MISSING=96.5% getragen. "Implication ... is direct" korrekt entfernt/abgeschwaecht, Proxy explizit von OpenTenders Produktionsindex abgegrenzt (nicht neu berechnet). Deckt Befund 6. | - |
| R3-11 | OK | "version-controlled pass/fail criteria (Section 3.4)" loest den Widerspruch zu App. B "pre-registered" auf (Befund 10). | - |
| R3-12 | OK | Gleiches Fixmuster, konsistent zu R3-11. | - |
| R3-13 | OK | CPV 85 korrekt von "medical equipment" auf "health services" korrigiert; deckt sich mit Tab. 6 / `fig3_sector_comparison.py` ("Health") und der offiziellen CPV-85-Bezeichnung (Befund 11). | - |
| R3-14 | OK | "European Union (EU)" Erstexpansion; reine Abkuerzungs-Vervollstaendigung (Befund 3, EU im Abstract unexpandiert), kein Informationsverlust. | - |
| R3-15 | OK | Streichung von "silently" ist eine stilistische Straffung an einer Stelle, die den Kernclaim (Platzhalter passieren Non-Null-Checks und fliessen in wertabhaengige Analysen ein) unveraendert laesst; die Kernthese "silent contamination" traegt der Titel plus fruehere Vorkommen, nicht dieses eine Adverb. | - |
| R3-16 | OK | "the" vor "50" entfernt ("46 of 50" statt "46 of the 50") ist rein grammatikalisch, keine inhaltliche Aenderung. | - |
| R3-17 | OK | Abkuerzungs-/Konsistenzpass (Befund 3), keine neuen Claims. | - |
| R3-18 | OK | Gleiches Muster wie R3-17; TED-Definition unveraendert inhaltlich. | - |
| R3-19 | OK | "DIGIWHIST (Digital Whistleblower)" Erstexpansion, deckt Befund 3. | - |
| R3-20 | OK | "contract value (VALUE_EURO)" praezisiert das Feld ohne Bedeutungsaenderung. | - |
| R3-21 | OK | "Open Science Framework (OSF)" Erstexpansion, deckt Befund 3 (OSF unexpandiert). | - |
| R3-22 | OK | Fuegt "retrieved via the TED application programming interface (API)" an der fruehesten Stelle (Gate G2) ein; korrigiert die von Befund 3 monierte Reihenfolge (API vorher erst spaeter expandiert als am Erstauftreten). | - |
| R3-23 | OK | Nutzt nach der vorgezogenen Expansion in R3-22 konsequent die Kurzform "API"; zusammen mit R3-22 ergibt sich korrektes Erstauftreten-vor-Kurzform-Muster. | - |
| R3-24 | OK | "business-term fields BT-195..." erlaeutert das BT-Praefix hinreichend im Kontext (Befund 3). | - |
| R3-25 | OK | "confounder analysis (hypothesis H4, joint bidding; Appendix C)" verankert H4 explizit statt unerklaert stehen zu lassen (Befund 3), kein Bedeutungsverlust. | - |
| R3-26 | OK | "Article 6(1)(f) of the General Data Protection Regulation (GDPR)" expandiert GDPR bei Erstnennung (Befund 3). | - |
| R3-27 | OK | Zahlen exakt: Germany 13.8% vs. France 2.2%, Italy 0.9%, Spain 1.6% (< 2 EUR, population-level) = Ledger P1-HL-H2 nach Fix ("DE 13.8% vs FR 2.2%, IT 0.9%, ES 1.6%"), nur Laendernamen statt Kuerzel ausgeschrieben. | - |
| R3-28 | OK | "Entity-resolution precision" expandiert "ER" (Befund 3), Kennzahl unveraendert. | - |
| R3-29 | OK | Tabellenkopf "PH rate" -> "placeholder rate", reine Abkuerzungs-Aufloesung. | - |
| R3-30 | OK | Gleiches Muster wie R3-29. | - |
| R3-31 | OK | "Mean (PH)"/"Mean (non-PH)" -> ausgeschrieben; keine Zahlenaenderung. | - |
| R3-32 | OK | "(PH -> NaN)" -> "(placeholder -> NaN)"; konsistent mit der in R3-01 verifizierten Ausschlussmechanik (v1.2-Filter). | - |
| R3-RM1 | OK | Alle README-Zahlen gegen Ledger exakt: 13.8%/16.5% = P1-HL-H1; Germany 13.8/France 2.2/Italy 0.9/Spain 1.6 = P1-HL-H2 (gefixter Wert); "20/20 ... confirmed in source XML" = P1-HL-H5; CEM-ATE -0.446 -> -0.260 (42%) = P1-HL-H3 (41.71% korrekt gerundet); "46 of 50 ... scoring v1.1" = P1-HL-H4, jetzt korrekt versionsskopiert (loest das in MEMORY.md dokumentierte Scoring-Versions-Risiko des alten unskopierten "92%"-Werts). "Two of seven integrity indicators consume the value directly" deckt sich mit Ledger P1-HL-T2/S45c. Die ersatzlos gestrichene "92%"-Zeile ist keine Faktenluecke, da dieselbe Information (46/50, jetzt versionsskopiert) erhalten bleibt. | - |
| R3-RM2 | OK | Zitat-Korrektur (Decarolis 2022 -> Decarolis et al. 2020 + Open Contracting Partnership 2024); im bereitgestellten Evidenzbestand keine Quelle zur Zitatpruefung enthalten, daher nur formal plausibel, nicht gegen Primaerquelle verifizierbar in dieser Runde. | Bibliografische Korrektheit ggf. separat pruefen (ausserhalb dieses Evidenzbestands). |
| R3-RM3 | OK | Linkwechsel data.europa.eu/.../ted-csv -> ted.europa.eu/.../developers-corner-for-reusers; konsistent mit dem bereits dokumentierten TED-Link-Fix-Praezedenzfall (MEMORY.md, 2026-06-17), keine inhaltliche Aussage veraendert. | - |
| R3-RM4 | OK | Gleicher Linkwechsel wie R3-RM3, konsistent. | - |
| R3-CL1 | OK | Loest den in Befund 8 dokumentierten Widerspruch ("nur falls nicht uebernommen" vs. HOLD-Nachtrag "jetzt doch hochladen") auf: NEU verlangt durchgaengig unbedingtes Hochladen/Ersetzen von Figure_1.png. | - |
| R3-CL2 | OK | Gleiches Fixmuster wie R3-CL1, konsistent (Figure 2-4 bleiben bedingt). | - |
| R3-CL3 | OK | Dokumentiert die Aufloesung explizit ("kein Widerspruch mehr"); reine Prozessnotiz, keine Fachclaims betroffen. | - |

## Gesamtverdict: PASS

Keine PROBLEM- oder CONCERN-Faelle gefunden. Alle Zahlen-Aenderungen (R3-01, R3-27, R3-RM1) stimmen
exakt mit den Evidenzartefakten (Claim-Ledger, b11-JSON, c1c-Benchmark) ueberein. Alle
Framing-Korrekturen (R3-04 bis R3-10) loesen die vier inhaltlichen Befunde (Splitting-Mechanik,
Indikator-Herkunft, "safe to discard"-Ueberclaim, Lead-Pair-Zufaelligkeitspraemisse) ohne neue
ungedeckte Claims oder Scope-Verluste. Die Abkuerzungs-/Sprachpass-Aenderungen (R3-11 bis R3-32) sind
durchgaengig additive Klarstellungen ohne Bedeutungsverschiebung. Einzige Anmerkung (nicht blockierend):
R3-09s "every value-dependent computation" liesse sich mit "the" statt "every" noch etwas konservativer
formulieren, ist aber als definitorische Aussage durch die im Manuskript belegten Faelle (ind_5, ind_6,
Composite-Coverage, CEM) gedeckt.
