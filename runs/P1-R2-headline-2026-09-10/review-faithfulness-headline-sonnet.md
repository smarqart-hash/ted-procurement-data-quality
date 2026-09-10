# Faithfulness-Review — Headline-Kanal-Pass P1-R2 (Sonnet, STRICT, blind)

Rolle: unabhängiger Faithfulness-Reviewer. Gesehen wurden ausschließlich `review-extract-draft-pairs.md`,
`claim-ledger.md` (Stand: "nach VERIFY V1–V4, V5 offen") und die benannten Stellen in
`response-to-reviewers-R2.md`. Kein Zugriff auf `paper/draft.md` oder weitere `runs/`-Dateien; das
Verzeichnis enthält inzwischen eine `verify-V5-doe-6months.md`, die bewusst NICHT gelesen wurde, um den
Blind-Modus zu wahren — der Befund zu H6 unten basiert also strikt auf dem Ledger-Stand "V5 offen", wie
vorgegeben.

## Kernbefund vorab

Der gravierendste Punkt betrifft nicht ein einzelnes Zeilenpaar, sondern den Abschnitt "Additional
verification" im Letter (siehe unten): Er behauptet pauschal, alle geprüften Headline-Zahlen seien
"reproduced exactly", schließt dabei aber die DÖE-Zahlen (10,5 %, n=4.274/447, 42 CPV-Divisionen, Wilson-CI)
ein — für genau diese Zahlen weist der Ledger (P1-HL-H6) den Status OFFEN (V5 läuft) bzw. für die
6-Monats-Fenster-Größen NOT_ENOUGH_INFO aus. Das ist ein Ledger-Deckungs-Problem, kein Hinweis auf eine
falsche Zahl.

## Zeilenpaare (Faithfulness/Konsistenz)

| Paar | Verdict | Ledger-ID | Begründung |
|---|---|---|---|
| 1 (DÖE Wilson-CI 9,7 %→9,6 %) | CONCERN | P1-HL-H6 | Ledger führt n=4.274/447 und die CI explizit als NOT_ENOUGH_INFO/OFFEN (V3 nutzte 14-Monats-Fenster statt der zitierten 6 Monate; "V5 läuft"). Die Korrektur 9,7→9,6 ist plausibel (deterministische Wilson-Neuberechnung aus n/Anteil), aber im vorgelegten Ledger-Stand nicht durch eine abgeschlossene Verifikation gedeckt. Kein Überclaim in der Zahl selbst, aber die Änderung ist vertrauensvorschüssig vorgenommen, bevor die zugrundeliegende n/Anteil-Zahl bestätigt ist. |
| 2 (CEM-Konfundierung, Quartils-Kovariate) | OK | P1-HL-H3 | Wortlaut deckt sich exakt mit scope_limit: log_value-Quartil als CEM-Kovariate, 100 % der Platzhalter im untersten Quartil, "Komposition vs. Re-Stratifizierung nicht getrennt" entspricht "combines a composition effect ... not separated here". Sauber gehedgt, keine Kausal-Überdehnung. |
| 3 (ρ=0,995 Sechser-Set + Vierer-Set-Zusatz) | OK | P1-HL-H7(a) | "six indicators" (inkl. ind_5/ind_6) = SUPPORTS_EXACT; "four value-free indicators alone give ρ=0.995" deckt sich mit frisch reproduziertem core4 = 0,9952128 (rundet exakt auf 0,995). Quantoren korrekt getrennt (sechs vs. vier). |
| 4 (Kernindikatoren-Set, zwei ρ-Werte) | OK | P1-HL-H7(b)(c)(d) | Nach Edit SUPPORTS_EXACT; "four value-free indicators" (0,995) und "all six indicators excluding ind_4" (0,995) sauber unterschieden, keine Vermischung mehr — genau der Fix, den der Ledger fordert ("Klassischer Kanal-Attributionsfehler"). |
| 5 (CRI-Proxy vs. §4.7-Verweis) | OK | P1-HL-H7 / cross-ref | Verweist konsistent auf "composite of the four value-free indicators, ρ=0.995, Table 11" — gleiche Zahl, gleiche Zuordnung wie Paar 3/4, kein Widerspruch. |
| 6 (Table-14-Satz "Neither component consumes contract value…") | OK, mit Nebenbemerkung | P1-HL-T2 | SUPPORTS_EXACT (cri_proxy.py: kein VALUE_EURO-Zugriff in beiden Komponenten; Pfadliste = §4.5). Der Begriff "value-matched confounder analysis" ist eine neue, im Ledger selbst als abgeleitet markierte Charakterisierung ("stützt sich auf H3-Kanalbefund", nicht wörtlich belegt) — inhaltlich korrekt (CEM matcht u. a. auf Wertquartil), aber eine Bezeichnung, die hier zum ersten Mal so verwendet wird. Kein Fehler, aber eine Stelle, an der ein scharfer Reviewer nach der Quelle des Labels fragen könnte. |
| 7 (CRI-Proxy-Stabilität, §5.5) | OK | P1-HL-H7 | "ρ=0.995 for the four value-free indicators" — konsistent mit Paar 3–5. |
| 8 (Appendix B G1, FR 2,3 %→2,2 %) | OK | P1-HL-H2 | Exakt der im Ledger dokumentierte Fix: "App.-B-Gate-Zeile G1 mischte Schwellen (FR 2.3 = <100-Wert) ... GEFIXT: '(< 2 EUR): DE 13.8% vs FR 2.2%, IT 0.9%, ES 1.6%'". Wortlaut identisch. |
| 9 (Table-7-Caption, Zusatzsatz) | OK | P1-HL-H3 | Gleicher Befund wie Paar 2, nur als Caption-Kurzfassung; keine neue Zahl, keine Abweichung. |
| 10 (Table-11-Zeile "excluding ind_4", Klammerzusatz) | OK | P1-HL-H7(a) | Reine Präzisierung ("six indicators, incl. ind_5 and ind_6"), Zahl unverändert (0,995), SUPPORTS_EXACT. |
| 11–13 (Notes-Absatz Table 11 / neue Tabellenzeilen / Table-14-Caption) | Extraktions-Artefakt, inhaltlich OK | P1-HL-H7, P1-HL-T1 | Diese drei Paare sind kein echtes ALT/NEU aus dem Manuskript, sondern ein Artefakt der zeilenbasierten Diff-Extraktion: Durch das Einfügen zweier neuer Table-11-Zeilen verschieben sich die Zeilennummern, sodass der Notes-Absatz von Table 11 mit einer neuen Tabellenzeile und die alte Table-14-Caption mit dem verschobenen Notes-Text "gepaart" wurden. Die tatsächlichen Änderungen sind unten separat als "Neue Zeile (ohne ALT)" ausgewiesen (Zeilen 99 und 104 im Extract) und wurden dort geprüft: (a) neue Table-11-Zeilen "Composite, four value-free indicators (ind_1,2,3,8)" = 0,995 und "Composite, three process indicators (ind_1,2,3)" = 0,996 — beide SUPPORTS_EXACT gegen die frisch reproduzierten Werte 0,9952128 / 0,9956364 im Ledger (P1-HL-H7); (b) neue Table-14-Caption-Formulierung "not comparable for one (decision period, whose OpenTender value is a single constant for 72% of calculated records)" — SUPPORTS_EXACT gegen P1-HL-T1 (ρ=−0,0365, 72,14 % auf Wert 50,0). Empfehlung: Extraktions-Tool für künftige Kanal-Pässe so anpassen, dass Zeilenverschiebungen durch Einfügungen nicht zu Fehl-Paarungen führen (z. B. Diff auf Absatz-/Zeilen-Hash statt Positions-Index). |

## Letter (response-to-reviewers-R2.md)

Abschnitt "Additional verification following the two corrections" + Tabellenzeile "Additional verification":

- Der Eröffnungssatz ("Both corrections disclosed above arose from the same mechanism…") ist sachlich,
  unpersönlich, ohne Zuschreibung von Vorsatz — passt zum Register.
- PROBLEM: Der Satz "All headline values reproduced exactly from their derivation artifacts" schließt
  ausdrücklich "the DÖE rates (10.5% and 10.7%) and the 42 CPV divisions" ein. Laut vorgelegtem Ledger ist
  P1-HL-H6 für genau diese Fenstergröße (n=4.274/447, 42 Divisionen, 6-Monats-Fenster) NOT_ENOUGH_INFO
  bzw. OFFEN (V5 läuft) — V3 hatte nur das 14-Monats-Fenster reproduziert (10,7 % gepoolt, 45
  Divisionen), nicht die im Manuskript zitierte 6-Monats-Zahl. Die Formulierung "reproduced exactly" ist für
  diese Teilmenge der Zahlen im vorliegenden Beleg-Stand nicht gedeckt — ein Überclaim relativ zum eigenen
  Ledger, nicht notwendigerweise ein Sachfehler.
- Die Tabellenzeile "Additional verification" wiederholt denselben Anspruch ("All values reproduced") mit
  identischem Deckungsproblem für die DÖE-Zahlen.
- Der Bullet "42% CEM shift" ist sauber und deckungsgleich mit Paar 2/9 (P1-HL-H3).
- Der Bullet "Two reporting errors" behauptet die Wilson-CI-Korrektur (9,7 %→9,6 %) als abgeschlossene
  Korrektur — dieselbe Deckungslücke wie oben (P1-HL-H6 OFFEN).
- Die FR-2,3-zu-2,2-%-Korrektur im selben Bullet ist vollständig gedeckt (P1-HL-H2, EXACT).
- Kein inhaltlicher Widerspruch zwischen 2,2 % (Frankreich, App. B) und 9,6 % (DÖE-CI) — zwei getrennte,
  korrekt unterschiedene Korrekturen, keine Vermischung.
- Ton: In der gelesenen Passage selbst keine Selbstbeweihräucherung. Randbeobachtung außerhalb des
  eigentlichen Lese-Auftrags: Beim Grep nach "Additional verification" erschien im Kontextfenster
  unvermeidlich auch Zeile 31 der Summary-of-Changes-Tabelle (R3.2b), die von einem "candid paragraph"
  spricht. Das ist exakt das im Auftrag genannte Vermeidungsmuster ("candid", "credibility" o. ä.). Da diese
  Zeile außerhalb des autorisierten Leseumfangs liegt, wird sie hier nur als Hinweis vermerkt, nicht als
  geprüfter Befund gewertet — zur eigenständigen Prüfung/Korrektur an anderer Stelle empfohlen.

## R3-Blick

Ein methodisch scharfer Reviewer, der die beiden früheren Selbstkorrekturen kennt (ind_6-Abhängigkeit bei
"1 von 46"; ungetestete Ingestion-Annahme bei "existing systems exposed"), würde die dritte Offenlegung
(ρ=0,995-Fehlattribution + CEM-Konfundierung + zwei Reporting-Fehler) vermutlich zwiespältig lesen:

- Stärkend: Der Autor hat eine vollständige Neuherleitung aller Headline-Zahlen aus den Quellskripten
  durchgeführt und dokumentiert für jede Zahl, welche Eingabefelder sie konsumiert — das ist genau die
  Disziplin, die ein Reviewer nach zwei Selbstkorrekturen einfordern würde.
- Schwächend / Risiko: Die neu gefundene ρ=0,995-Fehlattribution ist strukturell derselbe
  Fehlertyp wie die beiden vorherigen Korrekturen (eine Zahl wird der falschen Berechnungs-Teilmenge
  zugeschrieben, ohne dass ein Artefakt die Zuordnung stützt — im Ledger selbst als "genau das R3-Muster"
  bezeichnet, P1-HL-H7). Der einleitende Mechanismus-Satz des Letters bezieht sich aber nur auf die
  ursprünglichen zwei Korrekturen ("Both corrections disclosed above arose from the same mechanism…") und
  ordnet die dritte, während der Verifikation selbst gefundene Fehlattribution nicht ausdrücklich derselben
  Fehlerklasse zu. Das wirkt, als wäre der dritte Fund ein separates, kleineres Problem statt einer dritten
  Instanz desselben Musters — ein scharfer Reviewer könnte das als unvollständige Selbstdiagnose lesen und
  nach einer strukturellen Ursache (z. B. fehlende verpflichtende Artefakt-Zuordnung für jede berichtete
  Zahl) fragen.
- Zusätzlich verstärkt der oben genannte DÖE-Deckungslücke-Punkt dieses Risiko: Eine "Additional
  verification"-Passage, die explizit mit dem Anspruch auftritt, jede Headline-Zahl vollständig
  nachvollzogen zu haben, aber laut eigenem Ledger eine Zahlengruppe noch offen hat, würde von einem
  R3-artigen Reviewer als genau die Art Lücke gelesen, die die vorherigen zwei Korrekturen ausgelöst hat.

## Verdict: PASS-WITH-FIXES

Die Zahlen- und Attributions-Korrekturen selbst sind — mit einer Ausnahme — vollständig und exakt durch den
Ledger gedeckt, sauber gehedgt (keine Kausal-/Quantor-/Populations-Überdehnung), und die drei
Extraktions-Artefakte (Paare 11–13) sind bei Prüfung der tatsächlichen neuen Zeilen ebenfalls exakt gedeckt.
Zwei konkrete Fixes vor Einreichung:

Fix 1 — DÖE-Deckungslücke schließen oder Anspruch abschwächen (Letter, "Additional verification" + Tabellenzeile; ggf. Draft Paar 1):

ALT: "Figures checked: 13.8% (15,983 of 115,494 records), the 6–15× cross-country ratio, the 42% CEM effect-size shift, 46 of 50 (92%), 20 of 20 XML-confirmed records, the DÖE rates (10.5% and 10.7%) and the 42 CPV divisions, and the rank-stability value ρ = 0.995. All headline values reproduced exactly from their derivation artifacts."

NEU (falls V5 bis Einreichung nicht abgeschlossen ist): "Figures checked: 13.8% (15,983 of 115,494 records), the 6–15× cross-country ratio, the 42% CEM effect-size shift, 46 of 50 (92%), 20 of 20 XML-confirmed records, the DÖE rates (10.5% and 10.7%) and the 42 CPV divisions, and the rank-stability value ρ = 0.995. All headline values reproduced exactly from their derivation artifacts, with the exception of the DÖE 6-month-window figures (n = 4,274; 447; the 42 CPV divisions; the Wilson interval), for which re-derivation against the exact reporting window was still in progress at the time of writing and is confirmed separately before final submission."

(Bevorzugt: V5 abschließen und erst danach die uneingeschränkte Formulierung verwenden — das ist im
vorliegenden Beleg-Stand aber nicht bestätigbar, da V5 außerhalb des Leseauftrags lag.)

Fix 2 — Mechanismus-Satz auf den dritten Fund ausweiten (Letter, unmittelbar vor "Figures checked"):

ALT: "Both corrections disclosed above arose from the same mechanism: a number that depended on the contaminated value field without that dependence being visible ("1 of 46" through ind_6; "existing systems ... exposed" through an untested assumption about ingestion)."

NEU: "Both corrections disclosed above, and the ρ = 0.995 attribution found during the verification pass below, arose from the same underlying gap: a reported number depended on a specific computational choice — which indicator set, which value field, which matching covariates — without that dependence being recorded alongside the number ("1 of 46" through ind_6; "existing systems ... exposed" through an untested assumption about ingestion; ρ = 0.995 through an unlabeled indicator subset). The verification pass below closes this gap by tying every headline figure to its derivation artifact and the fields it consumes."

Fix 3 (optional, außerhalb des autorisierten Leseumfangs, nur als Hinweis): Summary-of-Changes-Zeile
R3.2b ("candid paragraph") auf neutrale Beschreibung umstellen, z. B. "new paragraph 'Where the added value
lies' stating explicitly what ind_4/ind_5/ind_6 add" — zur eigenständigen Prüfung, da außerhalb des
Leseauftrags entdeckt.
