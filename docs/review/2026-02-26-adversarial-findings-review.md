# Adversarial Findings Review — OSINT Vergabe

> **Datum:** 2026-02-26
> **Reviewer:** Adversarial Review (Claude)
> **Geprueft:** 7 Kern-Findings aus Cluster-Report, Deepdive-Report und Memos
> **Scoring-Version:** v1.1 (Erstbefunde) / v1.2 (nach Platzhalter-Filter)
> **Datenbasis:** 98.563 Bauvergaben (CPV 45), Deutschland, 2018-2023, TED-Daten

---

## Methodik des Reviews

Jedes Finding wird geprueft gegen:

1. **Base-Rate-Problem:** Wuerde man das Ergebnis auch bei Zufallsdaten erwarten?
2. **Ecological Fallacy:** Wird von Aggregaten auf Einzelfaelle geschlossen?
3. **Survivorship Bias:** Was fehlt im Datensatz?
4. **Confounding:** Gibt es offensichtliche Alternativerklraerungen?
5. **Multiple Comparisons:** Bei 16 Bundeslaendern x 7 Indikatoren = 112 Vergleichen — wie viele "Anomalien" erwarten wir zufaellig?
6. **Datenqualitaet:** Wie robust sind die zugrundeliegenden Felder?
7. **Effektstaerke:** Ist der Unterschied praktisch relevant?
8. **Kausalitaet vs. Korrelation:** Was wird implizit kausal behauptet?

---

## Finding 1: "388 Splitting-Cluster mit Schwellenwert-Naehe"

**Behauptung:** 388 Cluster gleicher Buyer+CPV innerhalb 60-Tage-Fenster, deren Summe 0-1.3% neben dem EU-Schwellenwert liegt. Top-Beispiel: ABD Suedbayern 5.350.863 EUR (0.0% Abweichung). "Am naechsten an smoking gun."

### Verdict: WACKELT

### Staerkstes Gegenargument: Base-Rate nicht berechnet

Das zentrale Problem: **Es fehlt eine Null-Hypothese.** Wie viele Cluster wuerden wir erwarten, wenn Auftragswerte zufaellig verteilt waeren?

Rechnung: Bei 98.563 Records mit ~4.900 Buyern, 60-Tage-Fenstern und CPV-Gruppierung entstehen tausende potenzielle Cluster. Die relevante Frage ist: Wie wahrscheinlich ist es, dass die Summe zufaellig in die Naehe des Schwellenwerts faellt?

Der Schwellenwert liegt bei ~5.35 Mio EUR. Eine Proximity-Toleranz von 1.3% entspricht einem Band von ~70.000 EUR. Bei typischen Auftragswerten im Bereich 200k-5 Mio EUR und zufaelliger Summierung werden viele Cluster zufaellig in dieses Band fallen. **Ohne eine Permutationsanalyse oder Monte-Carlo-Simulation, die die erwartete Anzahl von Zufalls-Clustern berechnet, ist die Zahl 388 nicht interpretierbar.**

Zusaetzlich: Der Code in `compute_contract_splitting()` sucht innerhalb eines 60-Tage-Fensters nach ALLEN Records des gleichen Buyers + CPV. Das Fenster ist gleitend — jeder Record oeffnet ein neues Fenster. Bei Buyern mit regelmaessiger Vergabetaetigkeit (z.B. monatlich) entsteht automatisch Clustering, das nichts mit Splitting zu tun hat.

**Verschaerfend:** TED erfasst nur Vergaben OBERHALB des EU-Schwellenwerts. Echtes Splitting muesste die Summe UNTER den Schwellenwert druecken — aber solche Vergaben sind in TED unsichtbar. Die 388 Cluster zeigen Summen KNAPP UEBER dem Schwellenwert, was bedeutet: Diese Vergaben wurden als EU-Oberschwellenvergaben gemeldet. Echtes Splitting wuerde genau das Gegenteil bewirken — die Teile waeren unter dem Schwellenwert und NICHT in TED.

Das ABD-Suedbayern-Beispiel (5.350.863 EUR bei Schwellenwert 5.350.000) zeigt: Die Summe liegt 863 EUR UEBER dem Schwellenwert. Das ist kein Splitting-Versuch — denn ein erfolgreicher Splitter haette die Vergaben so aufgeteilt, dass keine davon ueber dem Schwellenwert landet und in TED auftaucht. Was wir sehen, ist vermutlich Zufall oder Bunching von OBEN (Projekte werden auf Schwellenwerthoehe dimensioniert, um das EU-Verfahren zu durchlaufen).

### Was fehlt fuer Robustheit

- **Monte-Carlo-Simulation:** Wie viele Cluster bei gleicher Werteverteilung, aber zufaelligem Timing?
- **Permutationstest:** Buyer-Labels permutieren, erwartete Cluster-Anzahl berechnen
- **Richtungsanalyse:** Sind die Cluster systematisch UNTER dem Schwellenwert (was Splitting waere) oder DARUEBER (was gegen Splitting spricht)?
- **Kontrollgruppe:** Gleiche Analyse mit random CPV-Gruppen statt echten — wie viele Cluster entstehen?
- **Effektstaerke:** Vergleich observed vs. expected Cluster-Dichte im Schwellenwert-Band

### Empfehlung

**NICHT als "smoking gun" kommunizieren.** Die 388 Cluster koennten fast vollstaendig Base-Rate-Artefakte sein. Vor jeder weiteren Verwendung: Monte-Carlo-Simulation implementieren, die die Null-Verteilung schaetzt. Nur Cluster, die signifikant ueber der erwarteten Rate liegen, sind investigativ verwertbar. Die Richtungslogik (TED = nur Oberschwelle) muss explizit adressiert werden.

---

## Finding 2: "Bremen-Anomalie"

**Behauptung:** Bremen hat den hoechsten Mean Score aller Bundeslaender (0.287 vs. Bund 0.231, +24%). Treiber: Preisanomalie-Indikator 0.637 (2.5x Bund). Persistent nach OPE-only-Kontrolle. 31.6% Platzhalter-Werte.

### Verdict: WACKELT (stark)

### Staerkstes Gegenargument: Multiple Comparisons + Platzhalter-Kontamination

**Problem 1 — Multiple Comparisons:** Bei 16 Bundeslaendern und einem normalen Score ist IMMER eines das hoechste. Die Frage ist nicht "Gibt es ein hoechstes?", sondern "Ist der Abstand signifikant?". Bremen liegt bei 0.287, Baden-Wuerttemberg bei 0.250. Die Differenz von 0.037 Punkten bei einer Standardabweichung von 0.091 auf Einzelrecord-Ebene ist klein. Bei Aggregation ueber mehrere tausend Records ist die Standardabweichung des Means natuerlich viel kleiner — aber genau das macht den Test empfindlich fuer systematische Verzerrungen.

Formaler: Bei 16 unabhaengigen Vergleichen und alpha=0.05 erwarten wir 0.8 falsch-positive Signifikante. Bei korrelierter Score-Struktur (alle Indikatoren messen aehnliche Konstrukte) erhoeht sich das weiter. **Ohne Bonferroni-Korrektur oder FDR-Kontrolle ist der Bremen-Befund nicht belastbar.**

**Problem 2 — Platzhalter-Kontamination:** Der Deepdive hat selbst identifiziert, dass Bremen 31.6% Platzhalter-Werte hat — den hoechsten Anteil aller Bundeslaender. Der Preisanomalie-Indikator (0.637) treibt den Score. Platzhalter-Werte (VALUE_EURO < 100) werden in v1.2 gefiltert, aber die Frage bleibt: **Was passiert mit Bremens Score nach dem v1.2-Filter?**

Das Notebook `06_v12_reanalysis.ipynb` berechnet regionale Deltas v1.1 vs v1.2, aber die konkreten Ergebnisse liegen nicht als Output vor. Wenn der Filter den Bremen-Effekt eliminiert, ist der Befund ein reines Datenartefakt. Wenn er persistent ist, wird er staerker. **Der Review muss die v1.2-Zahlen explizit pruefen, bevor der Befund kommuniziert wird.**

**Problem 3 — Ecological Fallacy:** "Bremen hat ein Preisproblem" impliziert, dass Bremer Auftraggeber systematisch ueberhoeht vergeben. Aber der Mean Score ist ein Aggregat. Es koennten 5 Auftraggeber mit extremen Preisanomalien den gesamten Bremen-Score treiben, waehrend die restlichen 95% unauffaellig sind. Die Top-5-Buyer-Liste (Immobilien Bremen erscheint zweimal wegen Schreibvarianten) deutet genau darauf hin.

**Problem 4 — Kleine Stichprobe:** Bremen ist das kleinste Bundesland. Wie viele Vergaben hat Bremen im Datensatz? Die Stichprobengroesse bestimmt die Varianz des Means. Bei kleinem n schwankt der Mean staerker, und Ausreisser haben ueberproportionalen Einfluss. Ein einzelner Buyer mit vielen Platzhalter-Vergaben kann den gesamten Landes-Score verzerren.

### Was fehlt fuer Robustheit

- **Bonferroni-korrigierter p-Wert** oder Bootstrap-Konfidenzintervall fuer den regionalen Mean
- **v1.2-Ergebnis explizit:** Bremen-Score nach Platzhalter-Filter — faellt er in den Normalbereich?
- **Buyer-Level-Analyse:** Wie viele Bremer Buyer treiben den Score? Ist es ein Buyer-Effekt oder ein Landes-Effekt?
- **Effektstaerke nach Platzhalter-Bereinigung:** Cohen's d zwischen Bremen und Bund NACH Filter
- **Stichprobengroesse** explizit berichten: n fuer Bremen vs. NRW oder Bayern

### Empfehlung

**NICHT als "Bremen hat ein Problem" kommunizieren**, bevor drei Dinge geklaert sind: (1) Wie gross ist der Effekt NACH v1.2-Filter? (2) Wie viele Buyer treiben ihn? (3) Ueberlebt der Effekt eine Bonferroni-Korrektur? Wenn Bremen n=500 hat und 3 Buyer den Score treiben, ist das kein Landes-Befund, sondern ein Buyer-Befund.

---

## Finding 3: "OPE-Paradox — 2.755 offene Verfahren im Top-5%"

**Behauptung:** 2.755 offene Verfahren (OPE) liegen im Top-5%-Score. Preisanomalie 3.9x erhoehrt. "Offene Verfahren schuetzen nicht automatisch."

### Verdict: FAELLT (in der starken Form)

### Staerkstes Gegenargument: Mathematisch trivial + Artefakt-dominiert

**Problem 1 — Mathematisch trivial:** 90.6% aller Vergaben sind OPE. Das Top-5%-Perzentil umfasst ~4.928 Records. Wenn OPE proportional vertreten waeren, stuenden 4.465 OPE-Vergaben im Top-5%. Gefunden wurden 2.755 — das sind WENIGER als erwartet. OPE-Vergaben sind im Top-5% also UNTERREPRAESENTIERT (2.755/4.928 = 55.9% vs. erwartet 90.6%).

Die Behauptung "2.755 ist bemerkenswert" ignoriert die Base Rate. Bemerkenswert waere es, wenn OPE im Top-5% UEBERREPRAESENTIERT waere. Das Gegenteil ist der Fall. Korrekt formuliert: "OPE-Vergaben sind im Top-5% deutlich unterrepraesentiert (56% statt erwartet 91%), aber die absolute Zahl ist gross genug fuer eine Treiber-Analyse."

**Problem 2 — Artefakt-dominiert:** Der Deepdive hat selbst gezeigt: 46 von 50 Top-OPE-Anomalien (92%) sind Datenartefakte (VALUE_EURO = 0.01). Der 3.9x-Faktor bei Preisanomalie wird massiv durch Platzhalter-Werte aufgeblasen. Wie viele der 2.755 OPE-Anomalien haben VALUE_EURO < 100? Wenn die Artefakt-Rate aehnlich wie bei den Top-50 ist, waeren ~2.500 der 2.755 Muell.

**Problem 3 — Tautologie:** Offene Verfahren haben per Definition einen niedrigen Verfahrenstransparenz-Score (OPE = 0.0). Damit faellt 1/7 der Scoring-Gewichtung weg. Um trotzdem ins Top-5% zu kommen, MUESSEN die anderen Indikatoren ueberkompensieren. Der "3.9x Preisanomalie"-Befund ist also teilweise ein Artefakt der Score-Architektur: OPE-Vergaben, die ins Top-5% schaffen, MUESSEN ueberdurchschnittliche Preisanomalien haben, weil der Verfahrensart-Indikator bei 0.0 liegt.

### Was fehlt fuer Robustheit

- **Verhaeltnis-Berechnung:** OPE-Anteil im Top-5% vs. OPE-Anteil gesamt (Underrepresentation quantifizieren)
- **Artefakt-Rate in der Gesamtgruppe:** Wie viele der 2.755 haben VALUE_EURO < 100?
- **v1.2-Neuberechnung:** Wie viele OPE-Anomalien bleiben nach Platzhalter-Filter?
- **Mechanische Analyse:** Score-Dekomposition fuer OPE zeigen, dass der Transparenz-Indikator bei 0 liegt und der Preis-Indikator kompensieren MUSS

### Empfehlung

**Das "OPE-Paradox" in der starken Form zurueckziehen.** Die korrekte Aussage ist: "OPE-Vergaben sind im Top-5% deutlich unterrepraesentiert. Die wenigen, die es schaffen, werden primaer durch Preisanomalien getrieben — wobei ein Grossteil dieser Preisanomalien auf Platzhalter-Werte zurueckzufuehren ist." Das ist eine Datenqualitaets-Aussage, kein investigativer Befund.

---

## Finding 4: "432 auffaellige Buyer-Supplier-Paare"

**Behauptung:** 432 Paare mit >= 3 gemeinsamen Vergaben und Mean-Score >= 0.35. Prominente Beispiele: Deutsches Museum + Alpha Grundbesitz (45 Vergaben, Score 0.447), SBH Hamburg + Otto Wulff (17 Vergaben, 121.7 Mio EUR).

### Verdict: WACKELT

### Staerkstes Gegenargument: Schwelle willkuerlich + Confounding durch Rahmenvertraege

**Problem 1 — Willkuerliche Schwellen:** Die Parameter min_count=3 und min_score=0.35 sind nicht theoretisch motiviert. Bei 98.563 Records und tausenden Buyer-Supplier-Paaren entsteht bei jeder Schwelle eine Trefferliste. Die 432 Paare sind ein Produkt der gewaehlten Parameter, nicht einer inhaltlichen Grenze. Bei min_count=5 und min_score=0.40 waeren es vielleicht 80 Paare. Bei min_count=2 und min_score=0.30 vielleicht 2.000.

**Problem 2 — Repeat Winners sind normal:** Im oeffentlichen Bauwesen sind Rahmenvertraege und Wiederholungsauftraege Standard. Ein Buyer, der ein Gebaeudeportfolio unterhaaelt, beauftragt wiederholt den gleichen Haustechniker. Das ist kein Integritaetsproblem, sondern wirtschaftlich sinnvoll. Die Methodik unterscheidet nicht zwischen "wiederholter Zuschlag wegen Rahmenvertrag" und "wiederholter Zuschlag wegen Absprache". Beide erzeugen identische Muster.

**Problem 3 — Score-Treiber unklar:** Das Beispiel "Deutsches Museum + Alpha Grundbesitz: 45 Vergaben, Score 0.447" sagt nichts ueber den Treiber. Ist der Score hoch wegen Repeat Winner (trivialerweise, da 45 Vergaben an denselben Supplier)? Dann ist die Paar-Erkennung zirkulaer: Wir suchen Paare mit hohem Score, und der Score ist hoch WEIL es ein Paar ist.

Die Berechnung in `find_suspicious_pairs()` aggregiert den Mean-Score aller gemeinsamen Vergaben. Der Score enthaelt `ind_4_repeat_winner`, der genau das misst, wonach wir filtern. Das ist ein **Zirkularitaets-Problem:** Wir identifizieren Paare mit hohem Score, wobei der Score hoch ist, weil es Paare sind.

**Problem 4 — Inkonsistente Zahlen:** Im Memo steht "432 auffaellige Buyer-Supplier-Paare". Im Deepdive-Report steht "626 auffaellige Buyer-Supplier-Paare (>= 3 gemeinsame Vergaben, Mean-Score >= 0.30)". Im Cluster-Report zeigt die Top-Tabelle andere Zahlen. Die Schwellen variieren zwischen den Dokumenten (0.30 vs. 0.35). Das deutet auf ad-hoc Parameterwahl hin.

### Was fehlt fuer Robustheit

- **Zirkularitaets-Pruefung:** Score OHNE ind_4_repeat_winner neu berechnen — wie viele Paare bleiben auffaellig?
- **Rahmenvertrag-Kontrolle:** Paare identifizieren, bei denen Wiederholung durch Rahmenvertraege erklaerbar ist (z.B. gleiche CPV-Division, regelmaessige Zeitintervalle)
- **Schwellen-Sensitivitaet:** Tabelle mit Treffer-Anzahl bei verschiedenen (min_count, min_score)-Kombinationen
- **Benchmark:** Wie viele Paare mit >= 3 Vergaben gibt es insgesamt? 432 von wie vielen?

### Empfehlung

**Die Paar-Analyse hat explorativen Wert, aber die Zahl "432" ist nicht belastbar.** Sie ist ein Produkt willkuerlicher Schwellen und eines zirkulaeren Score-Designs. Fuer die Kommunikation: (1) Score ohne ind_4 berechnen, um Zirkularitaet zu eliminieren. (2) Rahmenvertraege als Alternativerkaerung explizit adressieren. (3) Nur Paare hervorheben, bei denen MEHRERE Indikatoren (nicht nur Repeat Winner) auffaellig sind.

---

## Finding 5: "446 Non-COVID Temporal-Shifts"

**Behauptung:** 446 Buyer zeigen Score-Spruenge > 0.1 zwischen Halbjahren, die nicht in COVID-Perioden fallen.

### Verdict: WACKELT (schwach)

### Staerkstes Gegenargument: Base-Rate + kleine Stichproben pro Halbjahr

**Problem 1 — Base-Rate:** 1.908 Buyer haben Score-Spruenge. Davon 446 Non-COVID mit Delta > 0.1. Bei 1.908 Buyern mit jeweils bis zu 11 Halbjahres-Uebergaengen (2018-H1 bis 2023-H2) sind das ~20.000 potenzielle Spruenge. Die Wahrscheinlichkeit, dass der Mean-Score zwischen zwei Halbjahren um > 0.1 schwankt, ist bei kleinen Stichproben betraechtlich. Wenn ein Buyer 10 Vergaben pro Halbjahr hat und der Score zwischen 0.1 und 0.5 variiert, reichen 2-3 extreme Records fuer einen Sprung > 0.1.

**Problem 2 — Kleine Stichproben:** Die Funktion `detect_buyer_score_shifts()` erfordert min_tenders=10 INSGESAMT, nicht pro Halbjahr. Ein Buyer mit 10 Vergaben in 6 Jahren hat im Durchschnitt 0.83 Vergaben pro Halbjahr. Der Mean-Score eines Halbjahres mit 1-2 Vergaben ist extrem instabil. Die Beispiele bestaetigen das: "Amt Parchimer Umland" hat ein Delta von -0.413 — das koennte ein einziger Record sein.

**Problem 3 — COVID-Definition zu eng:** COVID-Perioden sind als 2020-H1 bis 2021-H2 definiert. Aber COVID-Folgeeffekte (Lieferkettenprobleme, Preissteigerungen) reichen bis 2022-H2. Die 446 "Non-COVID"-Shifts koennten teilweise COVID-Spaetfolgen sein.

### Was fehlt fuer Robustheit

- **Mindest-n pro Halbjahr:** Nur Spruenge zaehlen, bei denen beide Halbjahre mindestens 5 Vergaben haben
- **Permutationstest:** Buyer-Records zeitlich permutieren, erwartete Shift-Verteilung berechnen
- **COVID-Puffer:** Sensitivitaetsanalyse mit erweiterter COVID-Periode (bis 2022-H2)
- **Effektstaerke:** Wie viele Shifts ueberleben n_min >= 10 pro Halbjahr?

### Empfehlung

**Methodisch solide als explorative Analyse, aber die Zahl 446 ist inflationiert durch kleine Stichproben.** Empfehlung: Filter auf min_tenders >= 5 pro Halbjahr verschaerfen. Vermutlich bleiben <50 belastbare Non-COVID-Shifts uebrig. Diese waeren tatsaechlich investigativ interessant. Das Beispiel "Stadt Frankfurt, Gruenflaechenamt" (Delta +0.353) ist ein guter Kandidat fuer Einzelfallpruefung, WENN die Stichprobe pro Halbjahr ausreichend gross ist.

---

## Finding 6: "Frankfurt am Main — hoechste Stadt (Score 0.384)"

**Behauptung:** Frankfurt am Main hat unter allen Staedten (>= 100 Vergaben) den hoechsten Mean Score (0.384).

### Verdict: FAELLT

### Staerkstes Gegenargument: Multiple Comparisons + Sicherheitsbehoerden-Effekt

**Problem 1 — Multiple Comparisons (massiv):** Bei der Stadt-Analyse werden alle Staedte mit >= 100 Vergaben verglichen. Das sind vermutlich 30-50 Staedte. Bei 50 unabhaengigen Vergleichen ist es statistisch ERWARTET, dass eine Stadt 2-3 Standardabweichungen ueber dem Mean liegt. Frankfurt liegt bei 0.384 vs. Bund 0.231, Differenz 0.153. Bei einer Score-Standardabweichung von 0.091 und n=100+ Records ist diese Differenz statistisch signifikant — aber das gilt fuer jede grosse Stichprobe. Ohne Bonferroni-Korrektur (alpha = 0.05/50 = 0.001) ist die Aussage "Frankfurt ist auffaellig" nicht belastbar.

**Problem 2 — Frankfurt = Sicherheitsbehoerden + Finanzsektor:** Frankfurt beherbergt die EZB, die Bundesbank, die BaFin und zahlreiche Sicherheitsbehoerden. Der Cluster-Report zeigt, dass die Bundesbank allein einen Mean Score von 0.495 hat. Wenn Frankfurt 100-200 Vergaben hat und die Bundesbank 50 davon beitraegt, treibt ein einzelner Buyer den gesamten Stadt-Score. Das ist kein Frankfurt-Effekt, sondern ein Bundesbank-Effekt.

**Problem 3 — Ecological Fallacy:** "Frankfurt hat Score 0.384" suggeriert, dass Frankfurter Vergaben generell auffaelliger sind. In Wahrheit koennte es 3 Auftraggeber mit hohen Scores sein, waehrend die restlichen 20 unauffaellig sind. Ohne Buyer-Level-Dekomposition ist der Stadt-Befund wertlos.

### Was fehlt fuer Robustheit

- **Bonferroni-korrigierter Test** ueber alle Staedte
- **Buyer-Dekomposition:** Welche Buyer in Frankfurt treiben den Score?
- **Frankfurt OHNE Bundesbank:** Score nach Ausschluss von Sicherheitsbehoerden
- **Konfidenzintervall** fuer den Mean Score

### Empfehlung

**Als eigenstaendiges Finding komplett zurueckziehen.** Es ist ein Artefakt von (1) Multiple Comparisons und (2) der Bundesbank-Konzentration. Wenn Frankfurt nach Ausschluss von Sicherheitsbehoerden und nach Bonferroni-Korrektur immer noch auffaellig ist, kann es wiederaufgenommen werden. Bis dahin: nicht kommunizieren.

---

## Finding 7: "Datenartefakt-Problem — 19.7% VALUE_EURO < 100 EUR"

**Behauptung:** 19.7% der Records haben VALUE_EURO < 100 EUR, was als wahrscheinliche Platzhalter-Werte identifiziert wurde. 46 von 50 Top-OPE-Anomalien sind durch diese Platzhalter getrieben.

### Verdict: HAELT

### Staerkstes Gegenargument: Der Schwellenwert 100 EUR ist willkuerlich

Das Datenartefakt-Finding ist das staerkste im gesamten Projekt. Es wurde empirisch entdeckt (Top-50-Validierung), quantifiziert (19.7% Betroffenenrate) und systematisch adressiert (Scoring v1.2 mit min_value_eur=100).

Der einzige substanzielle Einwand: **Warum 100 EUR?** Der Schwellenwert ist nicht theoretisch motiviert. VALUE_EURO = 0.01 ist offensichtlich ein Platzhalter. VALUE_EURO = 1.00 auch. Aber was ist mit VALUE_EURO = 99 EUR bei einem EU-Oberschwellenwert-Bauauftrag (>= 5.35 Mio EUR)? Ein Auftragswert von 99 EUR fuer ein Projekt, das mindestens 5.35 Millionen wert sein muss, ist ebenso implausibel. Es gaebe gute Gruende fuer einen deutlich hoeheren Schwellenwert (z.B. 10.000 EUR oder sogar 100.000 EUR — schliesslich sind TED-Bauvergaben per Definition > 5 Mio EUR).

Allerdings ist der konservative Ansatz (100 EUR) methodisch korrekt: Lieber zu wenig filtern als zu viel. Die Dokumentation ist vorbildlich (Config, Changelog, Rationale).

### Was fehlt fuer Robustheit

- **Sensitivitaetsanalyse:** Wie aendert sich der Score bei Schwellenwerten 100 / 1.000 / 10.000 / 100.000?
- **Verteilungsanalyse:** Gibt es einen natuerlichen Break in der VALUE_EURO-Verteilung, der den Schwellenwert motiviert?
- **Vergleich mit EU-Schwellenwert:** TED-Bauvergaben muessen >= 5.35 Mio EUR sein — VALUE_EURO < 100.000 ist per Definition implausibel (es sei denn, es handelt sich um Lot-Werte)
- **Lot-vs-Notice-Problematik:** Sind die niedrigen Werte einzelne Lots innerhalb grosser Notices?

### Empfehlung

**Dies ist der methodisch sauberste Befund und sollte prominent kommuniziert werden.** Er zeigt Selbstkritik und Lernfaehigkeit des Systems. Erweiterung: Sensitivitaetsanalyse mit mehreren Schwellenwerten durchfuehren. Pruefen, ob VALUE_EURO < 100.000 bei Bauauftraegen generell als implausibel gelten sollte (Lot-Frage klaeren).

---

## Gesamtbewertung

### Ranking nach Belastbarkeit

| Rang | Finding | Verdict | Hauptproblem | Belastbarkeit |
|------|---------|---------|--------------|---------------|
| 1 | **F7: Datenartefakt-Problem** | HAELT | Schwellenwert willkuerlich, aber konservativ | **Hoch** |
| 2 | **F5: Temporal-Shifts** | WACKELT (schwach) | Kleine Stichproben pro Halbjahr | **Mittel** |
| 3 | **F4: Buyer-Supplier-Paare** | WACKELT | Zirkularitaet + willkuerliche Schwellen | **Mittel-Niedrig** |
| 4 | **F2: Bremen-Anomalie** | WACKELT (stark) | Platzhalter-Kontamination + Multiple Comp. | **Niedrig** |
| 5 | **F1: Splitting-Cluster** | WACKELT | Fehlende Null-Hypothese + TED-Richtungs-Problem | **Niedrig** |
| 6 | **F3: OPE-Paradox** | FAELLT | Mathematisch trivial + Artefakt-dominiert | **Sehr niedrig** |
| 7 | **F6: Frankfurt** | FAELLT | Multiple Comparisons + Confounding | **Sehr niedrig** |

### Uebergreifende Schwaechen

1. **Fehlende Null-Hypothesen:** Keines der Findings vergleicht systematisch mit einer Zufallserwartung. Es fehlen durchgehend Permutationstests, Monte-Carlo-Simulationen oder Bootstrap-Konfidenzintervalle.

2. **Multiple-Comparisons-Problem nicht adressiert:** Bei 16 Bundeslaendern, 50+ Staedten, 7 Indikatoren und tausenden Buyern sind Hunderte von Vergleichen im Spiel. Ohne formale Korrektur (Bonferroni, Benjamini-Hochberg) sind individuelle "Anomalien" nicht interpretierbar.

3. **Platzhalter-Kontamination durchzieht alles:** Vor v1.2 waren die meisten Top-Findings durch VALUE_EURO-Platzhalter getrieben. V1.2 adressiert das teilweise, aber die Auswirkung auf alle Findings muss explizit quantifiziert werden.

4. **Zirkularitaet im Scoring:** Indikatoren, die ein Merkmal messen (z.B. Repeat Winner), werden in Analysen verwendet, die genau dieses Merkmal suchen (Buyer-Supplier-Paare). Das erhoehrt die Falsch-Positiv-Rate systematisch.

5. **Survivorship Bias durch TED:** Alle Analysen basieren auf Oberschwellenvergaben. Die eigentlich interessanten Faelle (bewusstes Unterschreiten des Schwellenwerts) sind unsichtbar. Das Splitting-Finding ist dadurch fundamental eingeschraenkt.

### Was gut gemacht wurde

- **Selbstkritik:** Das Datenartefakt-Finding zeigt, dass das Projekt fehlerhafte Ergebnisse erkennt und korrigiert
- **Disclaimer:** Konsequente Trennung von "statistische Auffaelligkeit" und "Befund"
- **Kontrollierte Vergleiche:** OPE-only-Analyse fuer Bremen ist methodisch korrekt
- **Entity Resolution:** Richtig implementiert und wirkungsvoll (39% Zusammenfuehrung)
- **Versionierung:** Scoring v1.0 -> v1.1 -> v1.2 mit nachvollziehbarem Changelog

### Drei kritische Empfehlungen

1. **Vor JEDER Kommunikation:** Permutationstest oder Monte-Carlo-Simulation implementieren, die fuer jedes Finding die Null-Verteilung schaetzt. Nur Findings, die signifikant (nach Korrektur) ueber der Zufallserwartung liegen, weiterkommunizieren.

2. **OPE-Paradox und Frankfurt zurueckziehen.** Beide sind methodisch nicht haltbar. Das OPE-Finding ist mathematisch trivial (OPE ist im Top-5% UNTERREPRAESENTIERT), Frankfurt ist ein Bundesbank-Artefakt.

3. **Splitting-Finding umformulieren.** Die 388 Cluster sind kein "smoking gun" — sie koennten Base-Rate-Artefakte sein. Und die TED-Richtungslogik widerspricht der Splitting-Interpretation. Entweder Monte-Carlo-basiert rehabilitieren oder als explorativen Befund downgraden.

---

*Review durchgefuehrt am 2026-02-26. Alle Bewertungen basieren auf der verfuegbaren Code-Basis, Dokumentation und Scoring-Logik. Keine externen Daten verwendet.*
