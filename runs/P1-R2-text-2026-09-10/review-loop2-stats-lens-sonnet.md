# Reviewer-DataPolicy — Trigger-Modus: Statistik-Linse auf §4.6/§4.8/§4.9, Table 14/15

**Rolle:** reviewer-datapolicy (Persona-Quelle: companion/personas/reviewer-datapolicy.md), Linsen
Inferenz-Grenze / Variablen-Belegkette / Robustheit / Feld-Einordnung. Trigger-Modus, tief auf die 5
benannten Punkte. Read-Only, Belegfuehrung geprueft, keine SQL-Reproduktion (Zahlen wurden gegen die
angegebenen Measurement-Dateien abgeglichen, nicht neu berechnet).

**Gelesen:** loop2-stats-extract.md (Section 4.6, 4.8, 4.9, Table 14/15), b11b_permutation_null.md,
c1b_shapley.md, b12_composite_variants.md, c1c_opentender_benchmark.md.

**Vorbefund (positiv, einmalig genannt):** Praktisch alle im Manuskripttext zitierten Zahlen (Permutations-
p-Werte, Shapley-Werte, Composite-rho/tau/Overlap, kappa, rho-Ranges) liessen sich exakt bis auf
Rundung auf die Measurement-Dateien zurueckverfolgen -- bis auf eine Ausnahme (Punkt 4e). Das ist eine
saubere Belegkette ueber vier separate Analyse-Artefakte.

---

## Punkt 1 -- Permutationstest (Section 4.6, Absatz 3 vs. b11b)

**1a. Null-Spezifikation** -- OK
Fundstelle: loop2-stats-extract.md Section 4.6 Absatz 3 vs. b11b_permutation_null.md Abschnitt "Design".
Die Textbeschreibung (die zwei wertabhaengigen Indikatoren und das Platzhalter-Flag gemeinsam permutiert,
Prozessindikatoren fix, Composite-Top-50 in jedem Zug neu selektiert; Strata CPV x Halbjahr x
Missingness) deckt sich wortgetreu mit dem b11b-Design (Tripel ind_5/ind_6/is_placeholder gemeinsam
permutiert, Strata CPV5 x Halbjahr x Missingness-Muster, Identitaets-Check reproduziert die Paper-Top-50
exakt). Kein Fix noetig.

**1b. 313 Ein-Record-Strata (9 Platzhalter) bleiben unpermutiert -- muss das in den Text?** -- CONCERN
Fundstelle: b11b_permutation_null.md Abschnitt "Strata" (313 Strata = 313 Records, davon 9 Platzhalter)
vs. loop2-stats-extract.md Section 4.6 Absatz 3 (keine Erwaehnung).
Fuer ca. ein Fuenftel der 46 Platzhalter-Records ist das Tripel in jeder Permutation identisch mit dem
Beobachtungswert, weil ihre Strata Groesse 1 haben; das verengt die effektive Randomisierung fuer genau
diese Records und damit potenziell die Null-Varianz, ohne dass der Text das offenlegt.
Fix-Wortlaut (englisch): "Of the 1,998 occupied strata, 313 (313 records, 9 of them placeholders) had
size 1 and could not be permuted; for these records the null is anchored to the observed triple by
construction, narrowing the effective randomization for roughly one-fifth of the 46 placeholder records."

**1c. Power-Frage -- ist die Null so gebaut, dass sie praktisch nie verworfen wuerde?** -- OK
Fundstelle: loop2-stats-extract.md Section 4.6 Absatz 3 (Null-Mittel 5.6 [2,10]; 39.9 [35,44]; 99.80
[99.73,99.87]) vs. b11b_permutation_null.md Tabelle "Stratifizierte Null".
Der Text berichtet die Null-Intervalle direkt mit, nicht nur den p-Wert; ein Leser kann daraus selbst
ableiten, welche Abweichung noch als signifikant gegolten haette (ein Wert von 15-20 statt 5 waere klar
ausserhalb [2,10] gelegen), das ist eine implizite, aber ausreichende Power-Transparenz fuer diesen
deskriptiven Zweck. Kein Fix zwingend; optional koennte ein Satz die minimale detektierbare Abweichung
explizit benennen, ist aber kein Defekt.

**1d./1e. Inferenzstaerke "consistent with the selection null" + "neither confirmed nor refuted"** -- OK
Fundstelle: loop2-stats-extract.md Section 4.6 Absatz 3, letzter Satz vor "What the selection does
establish...". Alle vier Kenngroessen liegen nahe am Null-Mittel (nicht nur irgendwo im Intervall), die
Formulierung "consistent with" (nicht "confirms") und "neither confirmed nor refuted" sind fuer einen
Non-Rejection-Befund mit nur moderater Power korrekt kalibriert -- das ist genau die R2-Falle
(Inferenz-Verfall), die hier vermieden wird. Kein Fix.

**Teilverdict Punkt 1:** CONCERN (getragen allein von 1b).

---

## Punkt 2 -- Shapley (Section 4.8 vs. c1b)

**2a. "signed contributions ... under an attribution convention -- sum to total, not intrinsic shares"** -- OK
Fundstelle: loop2-stats-extract.md Section 4.8, Absatz "A reviewer further asked..." vs. c1b_shapley.md
Kopf-Grenze (Shapley-Werte sind eine Attributionskonvention, keine additiven Prozentanteile; nur ihre
Summe ist per Konstruktion gleich der Gesamtdifferenz). Textformulierung ist eine korrekte, hinreichend
praezise Uebersetzung dieser Grenze. Kein Fix.

**2b. "largest / second-largest driver" bei Interaktionsspannen bis 0.24 -- haltbar?** -- OK
Fundstelle: loop2-stats-extract.md Section 4.8 vs. c1b_shapley.md Tabelle (b), Population A: ind_4
Shapley rho = -0.1671 [min -0.1984, max -0.1352]; ind_5 Shapley rho = -0.0589 [min -0.0761, max -0.0399].
Die im Review-Auftrag genannte Spanne bis 0.24 bezieht sich auf die Top-5%-Overlap-Shapley-Werte, nicht
auf die rho-Werte, auf denen die "largest/second-largest driver"-Aussage beruht. Fuer rho ueberlappen die
Wertebereiche von ind_4 und ind_5 nicht (ind_4 min -0.135 liegt immer noch deutlich unter ind_5 max
-0.040), die Rangfolge ist also pfadunabhaengig robust. Die Aussage traegt fuer das, was sie behauptet.
Kein Fix zwingend.

**2c. Sollte die Spanne in den Text?** -- CONCERN
Fundstelle: c1b_shapley.md Tabelle (b) (Spanne rho ind_4 0.0632 / ind_5 0.0362; Spanne Top-5% ind_4
0.236 / ind_5 0.236, davon ind_5 min -0.206 bis max +0.030 -- Vorzeichenwechsel je nach Reihenfolge) vs.
loop2-stats-extract.md Section 4.8 (keine Nennung von Spannen oder Pfadabhaengigkeit).
Der Text nennt nur die Shapley-Mittelwerte, nicht dass (a) die rho-Rangfolge robust ist und (b) der
Top-5%-Beitrag von ind_5 je nach Reihenfolge sogar das Vorzeichen wechselt -- das ist genau die Art
Robustheits-Information, die ein methodischer Reviewer zu einer pfadabhaengigen Zerlegung erwartet.
Fix-Wortlaut (englisch): "The rho ordering is robust to sequence: ind_4's marginal contribution never
exceeds -0.135 and ind_5's never exceeds -0.040 across all 24 orderings, so the largest/second-largest
ranking holds path-independently. The top-5% overlap contributions are less stable -- ind_5 ranges from
-0.206 to +0.030 depending on which extensions precede it -- so that comparison should be read as a mean
tendency, not a robust ordering."

**Teilverdict Punkt 2:** CONCERN (getragen allein von 2c; die Kernaussagen 2a/2b tragen bereits).

---

## Punkt 3 -- Composite-Varianten (Section 4.9 vs. b12)

**3a. Complete-Case als Primaerpopulation -- Selektionseffekt hinreichend als Grenze benannt?** -- CONCERN
Fundstelle: loop2-stats-extract.md Section 4.9 Absatz 1 ("the primary comparison therefore uses the
complete-case population ... which contains no placeholder notices by construction and also excludes the
10,533 notices with null contract value") vs. b12_composite_variants.md Abschnitt "Selektionsstatistik P1".
Die Zusammensetzung (0% Platzhalter, Ausschluss NULL-Werte, 64.2% aller Notices) ist korrekt benannt --
das erfuellt die Belegkette (Linse 2). Was fehlt, ist eine explizite Framing-Aussage, dass P1 damit
systematisch das transparentere/vollstaendiger berichtete Segment ist und die Spezifikations-Sensitivitaet
moeglicherweise nicht auf das komplette (inkl. lueckenhafte) Datenset generalisiert; die P2-Zahlen werden
zwar mitgefuehrt, aber explizit als "reported for completeness only" abgewertet, ohne dass der Leser eine
klare Aussage bekommt, wie sich das auf die Generalisierbarkeit der P1-Schlussfolgerung auswirkt.
Fix-Wortlaut (englisch): "Because complete-case records are, by construction, drawn from the more
completely reported segment of the data, the specification-sensitivity findings reported here describe
that segment; the all-reliable population (Table 15, secondary) is broadly consistent in magnitude but
conflates weighting with missingness and cannot serve as an independent generalization check."

**3b. "rank-relevant signal with low rank correlation to the process indicators" aus rho 0.028 (P1) plus
rho 0.901 (Variante b) -- sauber abgeleitet?** -- CONCERN
Fundstelle: loop2-stats-extract.md Section 4.9 Absatz 2, Satz 1 vs. b12_composite_variants.md ("ind_5 vs.
Prozess-Composite (c) ... rho = 0.0283" und Variante (b) rho = 0.9013).
Die beiden Zahlen belegen korrekt zwei getrennte, messbare Tatsachen: (i) ind_5 ist nicht redundant mit
dem Prozess-Composite (niedriges rho), (ii) das Entfernen von ind_5 aendert das Ranking merklich (rho
0.901 kleiner 1). Das Wort "signal" behauptet aber mehr, als diese Zahlen tragen -- eine niedrige
Korrelation mit dem Prozess-Composite plus ein Ranking-Effekt bei Entfernung sind ebenso mit reinem,
unkorreliertem Rauschen vereinbar wie mit validem Preis-Anomalie-Signal; genau diese Unentscheidbarkeit
steht im unmittelbar folgenden Satz ("no external criterion validates any weighting here"). Die erste
Aussage ("carries a ... signal") laeuft damit der eigenen Hedging-Aussage im zweiten Satz zuvor -- eine
kleine Inferenz-Verfall-Stelle innerhalb desselben Absatzes (M3).
Fix-Wortlaut (englisch): "First, ind_5 is not redundant with the process indicators (Spearman rho = 0.028
against the value-free composite) and materially reshapes the ranking when included (rho = 0.901 against
the six-indicator composite without it); whether that shift reflects valid price-anomaly information or
uncorrelated noise cannot be established from rank correlation alone, and a genuine (non-placeholder)
value is a necessary, not sufficient, condition for the former."

**3c. Kendall/Top-k mit Ties: aussagerelevant?** -- OK
Fundstelle: loop2-stats-extract.md Table 15 vs. b12_composite_variants.md Tabellen P1/P2.
Kendall tau und Top-50/1%/5%-Overlap laufen konsistent mit dem rho-Muster (monoton in derselben
Reihenfolge ueber alle vier Varianten), sie sind keine Redundanz, sondern zeigen zusaetzlich, dass sich
der Rangunterschied in der Spitze (Top-50, 0.34-0.66) staerker auswirkt als im Gesamtbild (rho 0.88-0.92)
-- das ist inhaltlich informativ und stuetzt die "tail matters more"-Aussage im Text. Zur Tie-Regel selbst
siehe Punkt 5d (dort als generische Luecke behandelt, nicht hier dupliziert).

**Teilverdict Punkt 3:** CONCERN (3a + 3b).

---

## Punkt 4 -- OpenTender-Benchmark (Section 4.8, Table 14 vs. c1c)

**4a. kappa auf binaer vs. Spearman auf graduiert -- klar getrennt und korrekt interpretiert?** -- OK
Fundstelle: loop2-stats-extract.md Section 4.8, Absatz "The second analysis is external" ("closely
matches ... binary single-bidder (Cohen's kappa = 0.909) ... the graded single-bidder scores correlate
less closely (rho = 0.50)") vs. c1c_opentender_benchmark.md Panel A/B.
Das ist der methodisch schwierigste Punkt der ganzen Benchmark-Sektion, und der Text loest ihn korrekt:
eine starke Uebereinstimmung im binaeren Cut kann mit einer schwaecheren Korrelation der zugrundeliegenden
graduierten Werte koexistieren, weil die Binarisierung Information wegschneidet -- der Text behauptet das
nicht nur, sondern zeigt es an genau diesem Indikatorpaar. Positiv hervorzuheben, kein Fix.

**4b. "not comparable at index level" aus rho 0.25-0.34 -- belegt oder nur plausibel?** -- CONCERN
Fundstelle: loop2-stats-extract.md Section 4.8 letzter Absatz vor "The benchmark also tests..." vs.
c1c_opentender_benchmark.md Panel B (Composites gegen ot_integrity_core4: rho 0.341 / 0.278 / 0.254).
Die Zahlen selbst (rho 0.25-0.34, schwach-moderate positive Korrelation) tragen eine Aussage ueber die
Staerke des Zusammenhangs, nicht per se ein kategorisches "nicht vergleichbar" -- das ist eine
Interpretation der Groessenordnung, keine direkt abgelesene Tatsache. Der Satz haengt sich sprachlich
zwischen "belegt" und "plausibel"; die unmittelbar folgende Einordnung ("cannot be settled by this
benchmark and remains open") ist die eigentlich belegte Aussage, waehrend "not comparable" vorwegnimmt,
was erst der Folgesatz absichert.
Fix-Wortlaut (englisch): "At index level the two composites correlate only weakly (rho = 0.25-0.34;
top-5% overlap 0.42-0.52) -- as expected given each contains components the other lacks and the one
shared core diverges -- so whether the framework improves or degrades measurement quality relative to
OpenTender cannot be settled by this benchmark and remains open (Section 5.5)."

**4c. Ingestion-Panel: reicht "in the published export" als Inferenzgrenze?** -- OK
Fundstelle: loop2-stats-extract.md Section 4.8 letzter Absatz ("Which processing step removes the value
is not visible from the export") vs. c1c_opentender_benchmark.md Abschnitt "Platzhalter-Ingestion-Check".
Das ist die praezise richtige Grenze -- der Text behauptet nicht, WARUM OpenTender den Wert verliert
(Pipeline-Schritt unbekannt), sondern nur DASS er im Export als Missingness erscheint. Genau die
Unterscheidung, die Linse 1 verlangt. Kein Fix.

**4d. Fehlt eine Nennung, dass Population A (reliable) und Panel C (alle Matches) verschiedene n haben?** -- OK
Fundstelle: loop2-stats-extract.md Table-14-Caption ("Population: 95,659 jointly covered reliable
notices ... Panel C covers all matched notices with a non-null TED value") vs. c1c_opentender_benchmark.md
Population A (n=95,659) und Ingestion-Panel (n=96,814 gesamt, Platzhalter+Regulaer+Null-Gruppen).
Die Caption benennt den Populationsunterschied explizit und korrekt (Panel A/B = reliable, Panel C = alle
non-null-TED-Matches); die konkrete Panel-C-Fallzahl (14,276 plus 72,141 gleich 86,417) ist aus den
Zeilen summierbar, aber nicht als eigene Zahl in der Caption genannt. Marginale Praezisionsluecke, kein
eigenstaendiges CONCERN, siehe optionaler Fix unter 5c.

**4e. Zahlen-Inkonsistenz: decision-period rho** -- PROBLEM
Fundstelle: loop2-stats-extract.md Section 4.8 ("does not replicate its decision-period indicator (rho =
minus 0.03)") vs. Table 14 Panel A eigene Zeile ("Decision period | Short deadline (ind_2) | 80,016 | -- |
-- | minus 0.036") vs. c1c_opentender_benchmark.md (decision_period_vs_ind_2 rho gleich minus 0.0365;
decision_period_vs_cri_decision_period rho gleich minus 0.0341).
Der Fliesstext nennt rho gleich minus 0.03, die zugehoerige Tabellenzeile im selben Manuskript zeigt minus
0.036 (rundet korrekt auf minus 0.04, nicht auf minus 0.03); minus 0.03 entspraeche stattdessen der
zweiten, im Fliesstext nicht benannten Vergleichsgroesse (cri_decision_period, minus 0.0341). Ich kann vom
Fliesstext-Wert nicht eindeutig auf eine der beiden Messgroessen zurueckrechnen, ohne zu raten -- das ist
genau die Belegketten-Luecke, die Linse 2 verbietet (Rueckwaerts-Nachvollziehbarkeit ohne Raten).
Fix-Wortlaut (englisch): "does not replicate its decision-period indicator (rho = -0.04 against the
framework's short-deadline indicator, Table 14), which takes a single middle value for 72% of calculated
records" -- oder, falls die CRI-Proxy-Komponente gemeint war, den Tabellenwert auf -0.034 korrigieren und
explizit als "against the CRI-proxy decision-period component" kennzeichnen statt "ind_2".

**Teilverdict Punkt 4:** PROBLEM (getragen von 4e; 4b als zusaetzliches CONCERN).

---

## Punkt 5 -- Fehlende Angaben, die ein methodischer Reviewer verlangen wuerde

**5a. Unsicherheitsangaben/CI fuer kappa und rho bei n ungefaehr 80k** -- CONCERN
Fundstelle: Table 14/15 durchgaengig (Punktschaetzer ohne CI).
Bei n zwischen 63,268 und 98,563 sind die Stichproben-Unsicherheiten fuer rho und kappa klein (fuer
Spearman-rho naeherungsweise SE ungefaehr 1 durch Wurzel aus n-3, bei n=80k also deutlich unter 0.01), so
dass CIs die Schlussfolgerungen kaum veraendern wuerden -- aber ihr Fehlen zwingt den Leser, das selbst
abzuschaetzen.
Fix-Wortlaut (englisch): "Given n between 63,000 and 98,000 per comparison, sampling uncertainty on the
reported Spearman rho and Cohen's kappa values is small (approximate 95% CI width under 0.02 in all
cases); the magnitudes discussed above, not their sampling error, are the binding constraint on
interpretation."

**5b. Seed** -- CONCERN
Fundstelle: b11b_permutation_null.md Kopf (Seed 20260909) vs. loop2-stats-extract.md Section 4.6
(Seed nicht erwaehnt).
Der Seed ist im Measurement-Artefakt dokumentiert, aber nicht im Manuskripttext -- fuer Reproduzierbarkeit
eines stochastischen Tests sollte er dort (oder im Methodenteil per Verweis auf das Replikationspaket)
stehen.
Fix-Wortlaut (englisch): "Permutations used a fixed random seed (20260909); code and seed are in the
replication package."

**5c. n je Zelle** -- CONCERN (niedrige Prioritaet)
Fundstelle: c1c_opentender_benchmark.md Panel-A-Kontingenztafeln (beide ja/nur OT/nur wir/beide nein)
vs. loop2-stats-extract.md Table 14 (nur Agreement% plus kappa, keine 2x2-Zellen).
Die zugrundeliegenden 2x2-Zaehlungen existieren im Measurement-Artefakt, tauchen aber nicht im
Manuskript auf; fuer kappa bei ungleicher Praevalenz (call-for-tender: 1,545 beide-ja vs. 3,395
nur-OT) macht das einen Unterschied fuer die Interpretierbarkeit, den der Leser sonst erraten muss.
Fix-Wortlaut (englisch): "The underlying 2x2 counts (both-yes / OT-only / framework-only / both-no) for
each kappa are reported in the replication materials; for call-for-tender publication, OpenTender flags
markedly more notices than the framework (3,395 vs. 258), which the low kappa (0.440) partly reflects."

**5d. Tie-Regel** -- CONCERN (niedrige Prioritaet)
Fundstelle: c1b_shapley.md Abschnitt "(d) Tie-Sensitivitaet" (max Diff 0.0004 bis 0.0021 zwischen
nlargest keep first und rank method min) vs. loop2-stats-extract.md (Top-k-Overlaps in Table 14/15 ohne
Nennung der Tie-Konvention).
Die Sensitivitaet ist nachweislich klein und aendert keine Schlussfolgerung, aber die verwendete Regel
selbst wird im Manuskript nicht benannt.
Fix-Wortlaut (englisch): "Top-k overlaps use rank(method='min') with ties included at the boundary;
sensitivity to the alternative nlargest(keep='first') convention is at most 0.002 (top-1%) and 0.0004
(top-5%) across all tested compositions and does not change any reported comparison."

**5e. Mehrfachvergleiche** -- bewusst kein CONCERN
Fundstelle: Section 4.6 (4 Kenngroessen x 2 Nullen), Section 4.8 (6 Komponentenpaare plus 6
Composite-Paare x 2 Populationen), Section 4.9 (3 Varianten x 2 Populationen).
Das sind deskriptive Robustheits-/Benchmark-Checks, keine auf Signifikanz hin optimierten
Einzelhypothesen-Tests, und alle Permutations-p-Werte sind ohnehin nicht signifikant (keine gepickte
Signifikanz, die eine Korrektur retten muesste). Eine formale Mehrfachvergleichs-Korrektur waere hier
stilistische Ueberkorrektur, kein methodischer Mangel. Kein Fix.

**Rundung** -- OK
Durchgaengig konsistente 2-3-stellige Rundung, keine Abweichung ausser dem unter 4e benannten Fall.

---

## Gesamtverdict

**CONCERN** (nicht BLOCK). Die statistische Substanz aller vier Analysen ist solide und -- bis auf eine
Stelle (4e) -- praezise auf die Measurement-Artefakte rueckverfolgbar; keiner der Kernbefunde
(Permutations-Null-Konsistenz, Shapley-Rangfolge, Composite-Spezifikationssensitivitaet, OpenTender-
Konvergenz) ist falsch dargestellt. Die offenen Punkte sind durchweg Disclosure- und Praezisions-Luecken
(unpermutierte Einzel-Strata, fehlende Interaktionsspannen, ein zu starkes Wort "signal", eine zu
kategorische Formulierung "not comparable", fehlender Seed/CI-Hinweis/Tie-Regel) plus ein einzelner
numerischer Nachvollziehbarkeits-Defekt (decision-period rho, Punkt 4e), der vor Submission korrigiert
werden sollte.

**Zaehlung:** OK 11 | CONCERN 9 | PROBLEM 1 (von 21 gepruften Teilpunkten).

- OK: 1a, 1c, 1d/1e, 2a, 2b, 3c, 4a, 4c, 4d, 5e, Rundung
- CONCERN: 1b, 2c, 3a, 3b, 4b, 5a, 5b, 5c, 5d
- PROBLEM: 4e

**Nicht durch diese Linse geprueft (LOW, andere Instanz):** ob die statistischen Verfahren selbst
(Permutationstest-Implementierung, Shapley-Berechnung, kappa/rho-Bibliotheksfunktionen) korrekt
implementiert sind, ist SQL/Code-Repro-Territorium, nicht Belegfuehrungs-Pruefung -- das wurde hier nicht
verifiziert, nur die Konsistenz zwischen Manuskripttext und den bereits vorliegenden Measurement-Outputs.
