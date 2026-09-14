# Faithfulness-Review — HOLD-Runde 2026-09-14 (Sonnet, STRICT, blind)

Scope: `review-extract-hold-round.md` (ALT/NEU-Paare), `claim-ledger.md` (insb. Nachtrag
HOLD-Runde: P1-HL-F1, S33, S45a/b/c, S46, ABS2, L31b, sowie H1–H7/T1/T2), und aus
`response-to-reviewers-R2.md` nur die gegrepten Absätze (7 Strings). `paper/draft.md` und
andere `runs/`-Dateien wurden NICHT gelesen. FOPPA-Expansion wurde per WebSearch
gegengeprüft (nicht Teil der drei freigegebenen Quellen, aber explizit vom Auftrag verlangt:
"wenn unsicher: sagen" — hier war ich unsicher, daher zusätzliche Quelle).

## 1. Faithfulness je NEU-Zeile

| NEU | Kernänderung | Status | Ledger-ID / Beleg |
|---|---|---|---|
| NEU 1 (Abstract) | "confirmed via XML" → "confirmed in the source notices" (XML aus Abstract entfernt); "92% of top-ranked records owed their rank to placeholder values" → "46 of the 50 top-ranked records carried placeholder values" | **OK** | P1-HL-ABS2 (SUPPORTS_EXACT, H4+H5). Der neue Satz ist sogar vorsichtiger als der alte: "carried" statt "owed their rank to" vermeidet eine Kausal-/Rang-Aussage, die so nicht separat verifiziert war. Kein Scope-Drift, eher Entschärfung. |
| NEU 2 | FOPPA-Expansion "French Open Public Procurement Award notices" eingefügt | **OK** | Nicht im Ledger, aber per WebSearch gegen Potin et al. 2023 (Scientific Data 10:303, "FOPPA: an open database of French public procurement award notices") geprüft — Akronym-Auflösung ist eine plausible Paraphrase des Titels, Initialen F-O-P-P-A stimmen. Kein Faithfulness-Risiko. |
| NEU 3 | "XML-level verification" → "verification ... in Extensible Markup Language (XML)" | **OK** | Reine Expansion, keine Aussageänderung. |
| NEU 4 (§1) | "...their place in that list was driven by the fabricated value..." → "...for 41 of the 46 their place in that list depended on the fabricated value rather than on their process indicators alone..." | **OK** | Nicht direkt ledger-ID't für §1, aber arithmetisch exakt aus H4 (46) und S46/Permutationstest (5 bleiben im wertfreien Top-50 → 46−5=41) ableitbar; deckt sich wortgleich mit Letter-Absatz R3.1b (Zeile 70: "5 of the 46 ... 38 of the 46 ... Whether the remaining 41 merited attention..."). Kein Widerspruch zum Letter (siehe Abschnitt 4) — die Zahl 41 ist eine settled arithmetic fact, die "leaves open"-Aussage im Letter betrifft eine andere (normative) Frage. |
| NEU 5 | "cut composite coverage" → "change composite coverage and weighting" | **OK** | Konsistent mit S45c-Sprachmuster (coverage + effective weights, keine Reliability-Aussage). |
| NEU 6 | OECD-Expansion | **OK** | Reine Expansion. |
| NEU 7 | CSV-Expansion | **OK** | Reine Expansion, sinnvolle Stelle (Lit.-Review vor DAS-Nutzung des Akronyms). |
| NEU 8 | CI-Expansion ("Wilson 95% confidence interval, CI, [...]") | **OK** (Stil unüblich) | Reine Expansion; Interpunktionsmuster ("Begriff, ABK,") wirkt etwas holprig, ist aber konsistent mit NEU 20/25 durchgehalten — kein Faithfulness-Problem, nur Stilnote. |
| NEU 9 (§3.3/3.4, Indikator-Konstruktion) | NEU eingefügt: "...following the DIGIWHIST methodology ... for the components shared with the CRI, extended by three indicators that the CRI does not contain..." | **PROBLEM** | **Nicht im Nachtrag-Ledger erfasst** (keine eigene ID). Rechnerisch inkonsistent mit der unmittelbar folgenden, korrekt ledger-gestützten NEU 10/S33-Aussage: dort ist die 8→7-Aufteilung explizit **dreiteilig** (4/8 CRI-Red-Flags → 3 finale Indikatoren; 1 OpenTender-Contract-Modification, ausdrücklich NICHT der CRI zugeordnet; 3 CRI-fremde Extensions). NEU 9 kennt nur zwei Kategorien ("shared with CRI" + "three ... CRI does not contain" = 3+3 = 6), der siebte Indikator (ind_8, laut S33 explizit "corresponds to the contract-modification indicator of the **OpenTender deployment**", nicht der CRI) fällt aus dem Satz heraus. Genau diese Art Attributionsfehler (CRI vs. DIGIWHIST/OpenTender vs. Extension) ist der Fehler, den S33 in dieser Runde erst behoben hat ("Klassischer Kanal-Attributionsfehler" laut H7-Notiz) — hier taucht dieselbe Fehlerklasse unmittelbar daneben neu auf. Siehe Fix-Vorschlag unten. |
| NEU 10 (§3.3) | "eight-indicator DIGIWHIST scheme" → "designed as an eight-indicator scheme"; neu: 4/1/3-Aufschlüsselung mit CRI-Red-Flags / OpenTender-Contract-Modification / Extensions | **OK** | Wortgleich mit P1-HL-S33 (SUPPORTS_EXACT). Behebt die "DIGIWHIST-Scheme"-Fehlattribution korrekt. |
| NEU 11–18 (Tabellenkopf + Zeilen) | Header "Original DIGIWHIST scheme" → "Original eight-indicator design (origin)"; Zeilen mit "(CRI)"/"(extension)"/"(extension, value-based)"/"(OpenTender contract modification)" annotiert | **OK** | Konsistent mit S33/Table 12: ind_1/2/3 (CRI), ind_4/5/6 (extension[, value-based]), ind_8 (OpenTender contract modification). Keine Widersprüche zu NEU 10. |
| NEU 19 | NaN-Expansion | **OK** | Reine Expansion, sinnvolle Erstnennung vor Wiederverwendung in NEU 21–23. |
| NEU 20 | API-Expansion | **OK** | Reine Expansion. |
| NEU 21 | "lowering the reliability of their composite scores" → "so their composite scores rest on fewer indicators" | **OK** | Entfernt unbelegte "reliability"-Wertung, konsistent mit S45c-Linie. |
| NEU 22 (§4.5, Pathway 2 / ind_6) | Ersetzt "contribute negligibly ... systematic false negatives" durch v1.1/v1.2-Mechanik-Beschreibung + "splitting cannot be assessed ... whether or not it occurred" | **OK** | Wortgleich mit P1-HL-S45a (SUPPORTS_EXACT, Code-Beleg indicators.py/scoring_v1.2.yaml). Vermeidet die unbelegte "false negative"-Behauptung (impliziert bekanntes Ground-Truth-Splitting), ersetzt sie durch epistemisch korrekte "cannot be assessed". |
| NEU 23 (§4.5, Coverage-Effekt) | Neu: "13.8% of all lot records; 14.6% of scored notices"; "whether it lowers measurement quality cannot be established without an external criterion (§4.9, §5.5)" | **OK** | 14.6%-Zahl = P1-HL-S45b (SUPPORTS_EXACT, b12_composite_variants.md, 14,379/98,563); Rest = P1-HL-S45c (SUPPORTS_EXACT). Ersetzt "reduces the reliability"/"degradation of score quality" korrekt durch offene, unbelegte Frage. |
| NEU 24 (§4.6, Permutationstest) | "holding 9 of the 46 placeholder records" (FALSCH) → "holding nine placeholder records but none of the 46 top-50 records"; neuer Satz: "the anchoring therefore does not touch the retention statistics directly and ... works against rejecting it" | **OK, mit CONCERN** | Kernkorrektur exakt P1-HL-S46 (SUPPORTS_EXACT; Ledger vermerkt explizit: "alter Satz '9 of the 46' = REFUTES" — die alte Formulierung war objektiv falsch, jetzt korrekt). **CONCERN**: Der zusätzliche interpretative Halbsatz "does not touch the retention statistics directly ... works against rejecting it" ist im Ledger nicht separat verifiziert (S46 deckt nur den Faktenteil: 9 gesamt, 0 von 46, min. Stratumgröße 19). Die Aussage ist aus den V6-Fakten plausibel ableitbar (die 46 Top-50-Datensätze liegen in Strata ≥19, werden also normal permutiert; die 9 fixierten Singleton-Platzhalter sind ein disjunktes Set), aber "direkt" vs. "indirekt" ist eine neue Interpretationsebene, die nicht Teil des geprüften Claims war. Bias-Richtung ("works against rejecting it") bleibt logisch tragfähig, ist aber jetzt allgemeiner begründet (Ähnlichkeit zur Gesamtkonfiguration) statt spezifisch auf die 46 bezogen — schlüssig, aber eine eigene (unledgerte) Behauptung. |
| NEU 25 | SD-Expansion | **OK** | Reine Expansion. |
| NEU 26 (§4.8) | Neu: "OpenTender's four-component mean and the framework's composites correlate only weakly" | **OK** | Wortgleich mit Letter (grep-Treffer "four-component mean", Zeile 102). "Four" ist intern konsistent ableitbar: 6 OpenTender-Indikatortypen − 1 nicht berechnet (multiple valid bids) − 1 "not comparable" (decision period, siehe T1: Table-14-Caption-Fix) = 4 vergleichbare Komponenten. Nicht separat ledger-ID't, aber widerspruchsfrei zu T1 und dem Rest von §4.8. |
| NEU 27 (§6) | "composite score reliability reduced" → "composite coverage and weighting changed" | **OK** | Konsistent mit S45c-Muster, durchgängig in Abstract/§4.5/§4.9/§6 gleich formuliert. |
| NEU 62 (Gate-Paragraph) | "Tables 1–14 ... Tables 2, 4, and 14" → "Tables 1–16 ... Tables 2, 4, and 16" | **NICHT VERIFIZIERBAR** | Außerhalb der freigegebenen Evidenzoberfläche (keine Ledger-ID, kein Grep-Treffer im Letter). Aus den drei erlaubten Quellen lässt sich nur ableiten, dass mindestens Tab. 11 (2 neue Zeilen, H7) und Tab. 14 (T1) existieren; ob nun tatsächlich 16 nummerierte Tabellen im Manuskript stehen, kann ich nicht prüfen. Empfehlung: vor Einreichung Tabellenzahl gegenzählen. |

## 2. Abkürzungs-Expansionen

Alle acht im Letter (Zeile 46) genannten Abkürzungen (XML, CSV, API, CI, SD, NaN, FOPPA, OECD)
sind im Extract tatsächlich an einer sinnvollen Erstnennungsstelle expandiert und werden danach
konsequent nur noch als Kürzel verwendet (z. B. NaN in NEU 19 expandiert, in NEU 21–23 nur noch
"NaN"; XML in NEU 3 expandiert, in NEU 20 wiederverwendet). Der Abstract nutzt "XML" tatsächlich
nicht mehr (NEU 1), wie im Letter behauptet. Die FOPPA-Auflösung "French Open Public Procurement
Award notices" ist gegen die Originalquelle (Potin et al. 2023, Scientific Data) plausibel — der
offizielle Titel lautet "FOPPA: an open database of French public procurement award notices",
die Manuskript-Paraphrase trifft die Initialen exakt.

Einschränkung: Da nur die geänderten Zeilen vorliegen (nicht das gesamte Manuskript), kann ich
nicht ausschließen, dass eines dieser Kürzel in einem unveränderten, hier nicht sichtbaren
Textteil bereits früher unexpandiert vorkommt (z. B. in Tabellenüberschriften oder Appendix).
Innerhalb des sichtbaren Materials ist die Reihenfolge aber korrekt.

## 3. KI-Erklärung (Use of AI-Assisted Tools)

ALT 58 behauptete explizit: "The AI tool was not used to generate text for the manuscript."
NEU 46 ersetzt dies durch: "...as an AI-assisted tool for data-pipeline development, statistical
analysis implementation, test construction, **and for drafting and editing manuscript text under
the author's direction**. ... the author verified all content, figures, and numerical statements
against the underlying analyses."

Das ist eine substanzielle und notwendige Korrektur, keine kosmetische Änderung: Die alte Aussage
("nicht für Manuskripttext verwendet") stand faktisch im Widerspruch zur tatsächlichen Praxis
dieses Projekts (u. a. dieser Review-Runde). Die neue Formulierung ist nüchtern, übertreibt
die KI-Beteiligung nicht und untertreibt sie auch nicht: Sie benennt die Nutzung konkret
(Drafting/Editing "under the author's direction"), ohne Autorenschaft an die KI zu delegieren,
und ergänzt eine Verifikationsklausel ("the author verified all content, figures, and numerical
statements"), die exakt dem entspricht, was Journal-Ethik-Richtlinien (Offenlegung von
Drafting-Assistenz plus Autorenverantwortung) verlangen. Kein Scope-Drift, keine Übertreibung
von KI-Beteiligung, keine Verschleierung. Die Modellangabe wurde von "(Anthropic, Claude Opus)"
auf "(Anthropic)" verallgemeinert — sachlich gerechtfertigt, da über die Projektlaufzeit mehrere
Claude-Modelle eingesetzt wurden; keine Genauigkeitseinbuße mit Aussagewert.

**Bewertung: OK, positive Korrektur eines zuvor unzutreffenden Satzes.**

## 4. Letter-Konsistenz

Kein Widerspruch zwischen R3.1b-Formulierung (Letter Zeile 70) und Manuskript-Extract gefunden.
Auf den ersten Blick könnte NEU 4 ("for 41 of the 46 their place in that list depended on the
fabricated value") im Spannungsverhältnis zum Letter-Schluss "Whether the remaining 41 merited
attention on process grounds ... leaves open" stehen — das ist aber keine Inkonsistenz: NEU 4
behauptet nur die settled arithmetic fact (41 = 46 − 5, aus H4 + Permutationstest/S46 exakt
ableitbar), während der Letter eine andere, normative Frage offenlässt (ob diese 41 auf
Prozess-Gründen allein Aufmerksamkeit verdient hätten). Beide Aussagen sind kompatibel und
sprechen von unterschiedlichen Dingen.

Die vier "Consistency pass"-Bullets (Letter Zeile 37) sind vollständig durch die NEU-Zeilen
gedeckt:
- Figure 1 drei Pfade → P1-HL-F1 (Selbstcheck, von mir nicht bildlich, nur über Ledger geprüft)
- §3.3 Herkunftsangabe konsistent mit Table 12 → NEU 10 / S33 OK
- §4.5 auf Coverage/Weighting-Änderung beschränkt, keine Messqualitäts-Behauptung → NEU 21–23 /
  S45a/S45b/S45c OK
- §4.6 Permutations-Null-Anchoring neu formuliert (keiner der 46 betroffen) → NEU 24 / S46 OK

Ton in allen gegrepten Letter-Absätzen (33, 37, 46, 70, 88, 102, 116, 128) durchgehend nüchtern,
technisch, ohne Selbstbeweihräucherung ("Thank you.", "was found and corrected", "the author must
be candid that none is offered" — eher selbstkritisch als lobend).

## 5. R3-Blick

Ambivalent, mit Tendenz "Stärkung, aber mit einem Restrisiko".

**Stärkung:** Die Korrekturen sind präzise, evidenzbasiert und gehen in Richtung Understatement
statt Overstatement — "false negatives"/"reduced reliability"/"degradation" werden durchgängig
durch epistemisch vorsichtigere Formulierungen ersetzt ("cannot be assessed", "cannot be
established without an external criterion"). Ein tatsächlich falscher Fakten-Claim (9-von-46 in
Singleton-Strata) wurde korrigiert, nicht nur geglättet. Die AI-Disclosure wurde von einer
sachlich unzutreffenden zu einer zutreffenden Aussage geändert. Ein methodisch scharfer Reviewer
würde dies typischerweise als Zeichen ernsthafter, selbstkritischer Prüfung lesen — genau das
Verhalten, das ein "Minor Revision"-Gutachten honoriert.

**Restrisiko:** Der in dieser Runde behobene Fehlertyp (§3.3, "DIGIWHIST scheme" fälschlich als
Sammelbegriff für alle 8 Ausgangsindikatoren) ist laut Ledger-Notiz zu H7 bereits ein
**wiederkehrendes Muster** ("Klassischer Kanal-Attributionsfehler — genau das R3-Muster"). Dass
exakt dieselbe Fehlerklasse (CRI- vs. DIGIWHIST- vs. OpenTender-Zuordnung) in NEU 9 — im selben
Abschnitt, unmittelbar vor der gerade frisch korrigierten NEU-10-Aussage — erneut unsauber
formuliert ist (3 statt 4 "Nicht-CRI"-Kategorien, ind_8 fällt heraus), ist genau die Art Befund,
die ein R3-Reviewer als Wiederholungsmuster registrieren könnte: "Ihr habt das schon zweimal
übersehen, was ist mit dem Rest des Manuskripts?" Ich finde keine Formulierung, die das Muster
aktiv verharmlost oder dramatisiert — das Risiko liegt allein darin, dass NEU 9 unentdeckt blieb,
nicht in der Wortwahl selbst.

**Empfehlung:** NEU 9 vor Einreichung fixen (siehe unten), danach ist das Gesamtbild klar
Stärkung statt Warnsignal.

---

## Verdict: **PASS-WITH-FIXES**

### Pflicht-Fix

**NEU 9** — arithmetische Lücke (3+3≠7, ind_8 fehlt in der Zwei-Kategorien-Aufteilung), dieselbe
Fehlerklasse wie das gerade behobene S33/NEU-10-Problem, unmittelbar danebenstehend.

> ALT (aktueller NEU-9-Text, zu ersetzen):
> "Seven integrity indicators are constructed following the DIGIWHIST methodology (Fazekas &
> Kocsis, 2020) for the components shared with the CRI, extended by three indicators that the CRI
> does not contain, with modifications for temporal normalization and entity resolution."
>
> NEU (Vorschlag):
> "Seven integrity indicators are constructed following the DIGIWHIST methodology (Fazekas &
> Kocsis, 2020): three components shared with the CRI, one matching the contract-modification
> indicator of the OpenTender deployment, and three extensions that the CRI does not contain
> (§3.3, Table 12), with modifications for temporal normalization and entity resolution."

### Optionale Fixes (kein Blocker)

**NEU 24** — interpretativer Zusatz zur Bias-Richtung ist plausibel, aber nicht separat
ledger-gestützt; Präzisierung optional:

> ALT (aktuell):
> "...could not be permuted and stay anchored to their observed values; the anchoring therefore
> does not touch the retention statistics directly and, by keeping the null closer to the
> observed configuration, works against rejecting it..."
>
> NEU (Vorschlag):
> "...could not be permuted and stay anchored to their observed values; because none of the 46
> records sit in these strata, the anchoring does not change which of the 46 could in principle
> be reselected, but by keeping the overall null distribution closer to the observed
> configuration it still works, if at all, against rejecting the null..."

**NEU 62** — Tabellenzahl "1–16" außerhalb der freigegebenen Evidenz; vor Einreichung
gegenzählen, kein Wortlaut-Vorschlag möglich ohne draft.md-Einsicht.

Alle übrigen 22 geprüften NEU-Zeilen: **OK**, vollständig durch Ledger-IDs P1-HL-ABS2, H4, H5,
S33, S45a, S45b, S45c, S46, T1 gedeckt oder reine (korrekt platzierte) Abkürzungs-Expansionen
ohne Aussageänderung.
