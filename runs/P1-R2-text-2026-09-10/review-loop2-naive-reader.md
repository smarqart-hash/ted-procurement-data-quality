# Naive-Reader Review — §4.6-4.9 (Paper 1, "Silent Placeholder Contamination")

**Rolle:** Policy-Analyst, quantitative Grundbildung, kein Composite-Indikator-Spezialist, kein Vorwissen zum Paper.
**Gelesen:** Abstract, §3.3, §4.6, §4.7, §4.8, §4.9, Tables 9, 12, 13, 14, 15.
**Datum:** 2026-09-10

---

## 1. Linearer Durchgang — Hauptaussage pro Absatz, Stolperstellen, unerklärte Begriffe

### §4.6 Impact on Downstream Analysis

| Abs. | Hauptaussage (1 Satz) |
|---|---|
| 1 | In der ungefilterten Vorversion (v1.1) waren 46 von 50 Top-Scores (92 %) reine Platzhalter-Artefakte, nicht echte Auffälligkeiten. |
| 2 | Rechnet man die Top-50-Rangliste ohne die wertabhängigen Indikatoren neu, bleiben nur noch 5 der 46 Platzhalter-Datensätze in den Top 50 (eine gegenüber einer früheren Manuskriptversion korrigierte Zahl). |
| 3 | Dass die "sauberen" Indikatoren (single bidder, repeat winner) innerhalb der Top-50 ebenfalls hoch sind, ist kein Widerspruch zum globalen Nullbefund, sondern ein Tail-Conditioning-Effekt — ein Permutationstest bestätigt das. |
| 4 | Ein breiterer Hypothesen-Sweep zeigt, dass Platzhalter-Kontamination auch falsche Forschungs-Leads erzeugt hat (3 von 6 fielen nach Härtung weg). |

**Stolperstellen:**
- Abs. 2: Der Satz "The previous version of this manuscript reported that only 1 of the 46 remains…" setzt voraus, dass der Leser die Revisionsgeschichte des Manuskripts kennt. Für einen echten Erstleser (der nie eine frühere Version gesehen hat) wirkt das wie ein interner Notizzettel, der versehentlich im Fließtext gelandet ist — er versteht nicht, warum zwei verschiedene Zahlen (1 vs. 5) im selben Absatz für scheinbar dieselbe Sache stehen, bis er den Nebensatz zweimal liest.
- Abs. 2: Der Satz mit "5 … in the top 50, 14 … in the top 100, and 38 in the top 500 and in the top 1%" verlangt Rückblättern zu Table 9, um die Zahlen zu verankern (Tabellen liegen laut Dateistruktur ans Ende verschoben) — echte Navigations-Reibung.
- Abs. 3: Der Permutationstest-Satz ist ein einziger, durch Semikola verketteter Superlativ-Satz mit Methode + drei Ergebniszeilen. Musste zweimal gelesen werden, um Methode von Ergebnis zu trennen.

**Unerklärte/spät erklärte Begriffe:**
- "value-free composite" — nie als fester Terminus definiert, nur durch Aufzählung der fünf Prozessindikatoren illustriert. Erschließbar, aber nicht sauber benannt.
- "selection null" (Ende Abs. 3) — taucht genau einmal auf ("inside the 2.5–97.5% interval of this selection null"), wird nirgends als Begriff eingeführt. Ohne Statistik-Hintergrund unklar, was "selection null" als Objekt ist (die Nullverteilung aus dem Permutationsverfahren).
- "scoring v1.1" vs. "v1.2" — wird als bekannt vorausgesetzt; für den Erstleser, der nur §3.3 kennt, ist der Versionsunterschied (wann welcher Filter griff) erst nach Rückblättern zu §3.3 klar.

### §4.7 Rank Robustness and Indicator Sensitivity

| Abs. | Hauptaussage |
|---|---|
| 1 | Jetzt wird nicht nur der Top-50-Rand, sondern das gesamte Ranking untersucht: Was passiert mit der vollen Notice-Rangliste, wenn alle wertunbrauchbaren Datensätze (Platzhalter + echte Nulls) entfernt werden? |
| 2 | Die Gesamt-Rangliste ist moderat instabil (ρ = 0,736); Ursache ist fast ausschließlich ein einziger Indikator (repeat winner, ind_4), der praktisch kollabiert (ρ = 0,0003), während die anderen sechs fast stabil bleiben. |
| 3 | Zufalls- und Matched-Control-Löschungen derselben Anzahl Datensätze kollabieren ind_4 genauso stark — die Instabilität ist also generisch (Löschung großer Datenmengen), nicht platzhalter-spezifisch. |
| 4 | Fazit: repeat winner ist strukturell fragil gegenüber Datenlöschung, der Rest des Indikatorensets ist robust — praktische Warnung für Screening-Tools. |
| 5 | Ein separater Check zeigt, dass die Design-Entscheidung, zwei CRI-Komponenten zu einem Indikator zu verschmelzen, das Ranking kaum verändert (ρ = 0,998). |
| 6 | Zwei zusätzliche Checks: (a) der numerische Platzhalter-Wert selbst trägt keine Zusatzinformation; (b) explorativ (nicht validiert) korreliert der Platzhalter-Status selbst innerhalb desselben Auftraggebers mit höherem Prozess-Risiko. |

**Stolperstellen:**
- Abs. 2, letzter Satz (Klammer): Dieser Satz ist inhaltlich der wichtigste im ganzen Vierer-Block, aber sprachlich am leichtesten zu überlesen — siehe Abschnitt 3(i) unten. Er korrigiert scheinbar eine falsche erste Lese-Intuition ("ρ = 1.000 heißt sicher unbeschädigt"), aber genau diese falsche Intuition entsteht zuerst beim Lesen des Haupttextes, bevor die Klammer sie auflöst.
- Abs. 6: "CRI proxy" wird hier zum ersten Mal im Fließtext verwendet ("a documented CRI proxy (four core process indicators following Fazekas & Kocsis, 2020)") — die vollständige Herleitung/Tabelle (Table 13) kommt erst in §4.8. Kurzdefinition in Klammern reicht knapp zum Weiterlesen, aber ein Erstleser weiß an dieser Stelle noch nicht, dass gleich ein ganzer Abschnitt (§4.8) davon handelt.
- Abs. 5 wirkt wie ein Fremdkörper — kommt unvermittelt nach dem ind_4-Fazit, ohne Übergangssatz, der erklärt, warum diese Frage jetzt gestellt wird.

**Unerklärte Begriffe:** "matched/fallback non-placeholder removal", "progressive key relaxation" (Abs. 3) — technisch beschrieben, aber ohne Zusammenfassung à la "kurz: wir haben ähnliche echte Datensätze gesucht und ersatzweise gelöscht".

### §4.8 Relation to Established Composite Indicators

| Abs. | Hauptaussage |
|---|---|
| 1 | Die Sektion beantwortet eine Reviewer-Frage: Wie verhält sich das 7-Indikator-Framework zum etablierten DIGIWHIST CRI / OpenTender, und was passiert mit Platzhaltern in solchen Systemen? |
| 2 | Drei Kernindikatoren sind wertunabhängig und damit strukturell immun gegen Platzhalter; nur die zwei "Extensions" (repeat winner, price anomaly) sind wertabhängig bzw. fragil. |
| 3 | Empirisch bestätigt: Ein CRI-Proxy verändert sich kaum, wenn man Platzhalter entfernt (0,2312→0,2257) — etablierte wertunabhängige Indizes sind vom Kernproblem praktisch nicht betroffen. |
| 4 | Drei Einschränkungen relativieren den Länder-Vergleich in Table 13 (Normierung, bewusste Abweichung von der Original-CRI-Struktur, unterschiedliche Meldegrundgesamtheiten). |
| 5 | Zwei interne Analysen zeigen, welche der vier zusätzlichen Indikatoren die Korrelation zum CRI-Proxy am stärksten drücken: repeat winner am meisten, price anomaly an zweiter Stelle (Shapley-Zerlegung). |
| 6 | Externer Vergleich mit dem publizierten OpenTender.eu-Export: starke Übereinstimmung bei zwei Komponenten, schwache/keine bei zwei anderen, auf Indexebene kaum vergleichbar — offene Frage, ob das Framework besser/schlechter misst. |
| 7 | Test einer früheren, unbelegten Manuskript-Annahme: Nimmt OpenTender den Platzhalter-Wert als echten Betrag? Nein — er erscheint dort als fehlender Wert (Missingness), nicht als verzerrte Zahl. |
| 8 | Klarstellung ("Where the added value lies"): Das Framework soll den CRI NICHT verbessern; es ist nur das Vehikel für den Audit — der eigentliche Beitrag ist die Aufdeckung der Platzhalter-Kontamination selbst. |

**Stolperstellen (stärkste im gesamten Vierer-Block):**
- Abs. 5: "a Shapley attribution over all 24 orderings" — kein Glossar-Satz, was eine Shapley-Zerlegung ist oder warum 24 (= 4!) Reihenfolgen. Für einen Policy-Analysten ohne Spieltheorie-Hintergrund komplett unklar, warum diese Methode gewählt wurde.
- Abs. 6: Dichtester Absatz im gesamten gelesenen Material — sieben+ Statistik-Werte (κ = 0,909 / 0,933 / 0,440; ρ = −0,03; ρ = 0,25–0,34; 96.814/98.563 = 98,2 %; 90,3 %→99,9 %) in Fließtext ohne visuelle Gliederung, obwohl eine Tabelle (Table 14) mit genau diesen Zahlen existiert. Musste den Absatz dreimal lesen, um zu trennen: Komponentenebene (gut) vs. Indexebene (schlecht) vs. Matching-Rate (Datenqualität der Verknüpfung selbst).
- Abs. 1, 5, 7: Die wiederholte Formulierung "A reviewer asked…" / "the previous version of this manuscript stated…" — dreimal in §4.6-4.8 — baut eine implizite Zwei-Ebenen-Struktur auf (Antwort an Reviewer UND Erstleser-Text gleichzeitig), die für jemanden ohne Review-Historie stilistisch fremd wirkt, auch wenn inhaltlich nachvollziehbar.

**Unerklärte Begriffe:** "Shapley attribution" (nie erklärt), "OJS" (wird korrekt bei Ersterwähnung ausgeschrieben — kein Problem), "convergent validity" (Abs. 6 Tabellen-Caption, im Fließtext implizit benutzt, nicht selbst definiert, aber aus Kontext erschließbar).

### §4.9 Composite Specification and the Value Channel

| Abs. | Hauptaussage |
|---|---|
| 1 | Vier Zusammensetzungs-Varianten (a–d) des Composite-Scores werden auf einer "sauberen" Teilmenge (keine fehlenden Indikatoren) verglichen; das Entfernen von ind_5 verändert das Ranking spürbar — ind_5 ist nicht redundant zu den übrigen Indikatoren. |
| 2 | Fazit: ind_5 trägt echtes Signal, aber nur bei echten Werten (bei Platzhaltern ist es deterministisch Artefakt); das Paper positioniert sich bewusst NICHT dazu, ob/wie ind_5 gewichtet werden sollte, sondern empfiehlt, wertabhängige Indikatoren separat auszuweisen. |

**Stolperstellen:**
- Abs. 1: "under the published skip-NaN rule" — dieser Begriff wird als bekannt vorausgesetzt, aber innerhalb der gelesenen Abschnitte (Abstract, §3.3, §4.6-4.9) nirgends definiert. Vermutlich in §3.4 (Version-Controlled Validation Gates) erklärt — aber das war NICHT Teil der Leseauflage, also für den Erstleser in dieser Rolle ein echtes Loch.
- Abs. 1: Die Zahlenkaskade (63.268 = 64,2 %; 10.533 Null-Value-Notices; ρ = 0,901/0,883/0,922 für b/c/d; jeweils zwei Populationen "complete case" vs. "all reliable") verlangt sorgfältiges Mitzählen, welche Zeile zu welcher Variante/Population gehört — genau das leistet zum Glück Table 15 gut.

**Positiv:** Dieser Abschnitt ist der am klarsten strukturierte der vier — die Buchstaben (a)-(d) geben dem Leser einen Anker, den er beim Lesen von Table 15 wiederfindet.

---

## 2. Lesbarkeits-Bewertung (1-10) je Abschnitt

| Abschnitt | Score | Begründung |
|---|---|---|
| §4.6 | **5/10** | Klarer, einprägsamer Einstieg (92 %-Befund), aber Abs. 2-3 sind dicht, enthalten unangekündigte Revisionshistorie ("previous version of this manuscript") und einen Mega-Satz zum Permutationstest, der Methode und Ergebnis ungegliedert verkettet. |
| §4.7 | **6/10** | Der klarste der vier Abschnitte — sauberer Argumentationsbogen (Befund → Robustheits-Check → Kontrollen → Fazit), aber der wichtigste Satz (ρ=1.000-Klarstellung) ist als Nebensatz-Klammer versteckt, und "CRI proxy" wird vor seiner eigentlichen Einführung benutzt. |
| §4.8 | **4/10** | Dichtester und anspruchsvollster Abschnitt: unerklärter Fachbegriff (Shapley), ein Absatz mit über sieben Statistik-Werten in Fließtext ohne Tabellen-Verweis-Entlastung, drei separate "a reviewer asked"/Revisions-Einschübe. Endet aber mit einem klaren, fett hervorgehobenen Fazit-Absatz. |
| §4.9 | **6/10** | Gut strukturiert durch die (a)-(d)-Buchstaben, die sich in Table 15 wiederfinden; ein unerklärter Begriff ("skip-NaN rule") und eine dichte Zahlenkaskade in Abs. 1 drücken den Score. Klares, bewusst offen gehaltenes Fazit in Abs. 2. |

### Die drei am schwersten zu parsenden Sätze im Gesamttext

**1. (§4.6, Abs. 2)**
> "Recomputing the open-procedure ranking on a value-free composite of the five process indicators (single bidder, short deadline, procedure transparency, repeat winner, contract amendments) leaves 5 of the 46 placeholder records in the top 50, 14 in the top 100, and 38 in the top 500 and in the top 1% (rank ≤ 936 of 93,619), with a median rank percentile of 99.84."

*Warum schwer:* Vier verschiedene Schwellen (Top 50, Top 100, Top 500, Top 1 %) werden in einem Satz aneinandergereiht, wobei "Top 500" und "Top 1 %" so verbunden sind ("and in"), dass unklar bleibt, ob es sich um dieselbe Menge (Koinzidenz: beide Schwellen enthalten dieselben 38 Datensätze) oder zwei getrennte Zählungen handelt.

*Umformulierung (inhaltlich identisch):*
> "Recomputing the open-procedure ranking on this value-free composite leaves 5 of the 46 placeholder records in the top 50 and 14 in the top 100. Further out, 38 of the 46 fall within the top 500 — which, at this population size (93,619 records), coincides with the top 1% (rank ≤ 936) — for a median rank percentile of 99.84."

**2. (§4.6, Abs. 3)**
> "A stratified permutation test (1,000 draws; strata of CPV group × half-year cohort × missingness pattern; the two value-dependent indicators and the placeholder flag permuted jointly, process indicators fixed, composite top 50 reselected in each draw) finds every observed retention statistic inside the 2.5–97.5% interval of this selection null: 5 in the value-free top 50 against a null mean of 5.6 [2, 10], p = 0.97; 38 in the top 1% against 39.9 [35, 44], p = 0.56; median percentile 99.84 against 99.80 [99.73, 99.87], p = 0.37."

*Warum schwer:* Ein einziger, durch Semikola verketteter Satz enthält Methode (Design des Permutationstests), Ergebnis-Typ (Nullverteilung) und drei separate Ergebniszeilen mit je drei Zahlen — insgesamt über 15 Einzelwerte in einem Satz.

*Umformulierung:*
> "To test this, a stratified permutation test was run (1,000 draws, stratified by CPV group × half-year cohort × missingness pattern). In each draw, the two value-dependent indicators and the placeholder flag were permuted jointly while the process indicators were held fixed, and the top-50 composite was reselected. Every observed retention statistic fell inside the resulting null distribution's 95% interval: 5 records in the value-free top 50 (null mean 5.6, range [2,10], p = 0.97); 38 in the top 1% (null mean 39.9, range [35,44], p = 0.56); and a median percentile of 99.84 (null 99.80, range [99.73,99.87], p = 0.37)."

**3. (§4.8, Abs. 5)**
> "The gap between core and full composite (Δρ = −0.219) arises from the four indicators beyond that three-indicator process core (contract amendments, repeat winner, contract splitting, price anomaly), and a Shapley attribution over all 24 orderings identifies repeat winner (ind_4) as the largest driver (−0.167) and price anomaly (ind_5) as the second-largest (−0.059); contract splitting (−0.002) and contract amendments (+0.009) are negligible in rank correlation, though ind_6 does reduce top-5% overlap (−0.070), so its effect shows in the tail rather than in the overall rank order."

*Warum schwer:* Ein unerklärter Fachbegriff (Shapley-Zerlegung, "24 orderings" ohne Herleitung als 4!) trägt die gesamte Kausalaussage; der Satz verschachtelt zusätzlich eine Ausnahme-in-der-Ausnahme (ind_6 negligible in rank correlation, ABER relevant im Tail) in einem Nebensatz.

*Umformulierung:*
> "The gap between core and full composite (Δρ = −0.219) arises from the four indicators beyond that three-indicator process core (contract amendments, repeat winner, contract splitting, price anomaly). A Shapley attribution — a method that splits a combined effect fairly among contributing factors, computed here over all 4! = 24 possible orderings of these four indicators — attributes most of the gap to two of them: repeat winner (ind_4, −0.167) and price anomaly (ind_5, −0.059). Contract splitting (−0.002) and contract amendments (+0.009) contribute negligibly to the overall rank correlation. Contract splitting does, however, reduce agreement specifically within the top 5% of records (−0.070) — its effect appears in the extreme tail rather than in the ranking as a whole."

---

## 3. Kernfrage

**(i) Räumt der Autor ein, dass ind_5 bei Platzhaltern zwangsläufig extrem wird?**
→ **JA.** Explizit und unmissverständlich formuliert: *"that a fabricated nominal value yields an extreme price-anomaly score is not an empirical discovery but an analytic consequence of the indicator's definition, since ind_5 is the standardized log contract value and 0.01 EUR in a cohort of contracts in the millions must lie in the tail (§3.3)"* (§4.6, Abs. 2). Diese Einräumung kommt früh im Abschnitt, ist unzweideutig formuliert und wird sogar als "conceded at the outset" markiert.

**(ii) Kommt an, was "5 of 46" gegenüber "38 of 46" bedeutet?**
→ **TEILWEISE.** Beide Zahlen stehen im Text (§4.6, Abs. 2, s. Zitat oben), und der interpretierende Folgesatz existiert: *"The process indicators carry these records into the upper percentile of the diagnostic population; the placeholder value carries them from there into the top 50—a shift within a priority list, not the creation of process anomalies."* Das ist die korrekte, nuancierte Botschaft (Prozessindikatoren allein reichen, um die 46 in die generelle Spitzengruppe zu heben; erst der Platzhalterwert hebt sie in die absolute Top-50). Problem: Dieser Interpretations-Satz folgt direkt auf die oben als "schwer zu parsen" identifizierte Zahlenkaskade (Sätze 1 und 2 aus Abschnitt 2), sodass ein Leser, der bei den Zahlen bereits kognitiv erschöpft ist, den entscheidenden Einordnungssatz leicht überliest oder nicht mit den Zahlen verknüpft.

**(iii) Was sagt das Paper zu "gehört ind_5 in den Composite"?**
→ **JA** (die Position selbst kommt klar an, auch wenn die Position "bewusst offen" ist). §4.9, Abs. 2: *"Retaining ind_5 reproduces the audited specification; it does not endorse its inclusion or equal weighting in operational risk screening. For screening use, value-dependent indicators should be reported as a separate dimension alongside a process composite … the weighting question is left explicitly open."* Das ist eine explizite, unmissverständliche Nicht-Festlegung — ein Erstleser erkennt, dass das Paper sich bewusst nicht positioniert, und erhält eine konkrete Praxisempfehlung (separate Ausweisung statt Ausschluss oder Beibehaltung).

**(iv) Was ergibt der OpenTender-Vergleich, und was nicht?**
→ **TEILWEISE.** Inhaltlich ist alles da: starke Übereinstimmung bei zwei Komponenten (κ = 0,909 / 0,933), schwache/keine bei zwei anderen (κ = 0,440; ρ = −0,03), keine Vergleichbarkeit auf Indexebene (ρ = 0,25–0,34), und ein expliziter Schlusssatz: *"whether the framework improves or degrades measurement quality cannot be settled by this benchmark and remains open"* (§4.8, Abs. 6). Der Schlusssatz selbst ist klar. Das Problem ist der Weg dorthin: Der Absatz, der zu diesem Schluss führt, ist der dichteste im gesamten gelesenen Material (s. Bewertung oben) — ein Erstleser, der die Einzelwerte nicht sauber Komponentenebene/Indexebene zuordnet, kann leicht mit einem zu positiven ("stimmt weitgehend überein") oder zu negativen ("stimmt gar nicht überein") Gesamteindruck aus dem Absatz gehen, statt der eigentlich intendierten differenzierten Botschaft.

**(v) Wo liegt der Beitrag des Papers gegenüber dem CRI?**
→ **JA.** Klar, prominent (fett) und explizit platziert am Ende von §4.8: *"The framework is not offered as an improvement on the CRI; it is the vehicle for the audit; and the audit—identification, prevalence, origin, and downstream reach of fixed nominal placeholders in a field that every value-dependent indicator consumes—is the contribution."* Dieser Absatz beantwortet die Frage direkt, unmissverständlich und mit gutem Signposting ("Where the added value lies").

---

## 4. Sind Tables 14 und 15 ohne Fließtext verständlich (Caption reicht)?

**Table 14: NEIN, nicht ohne Fließtext.**
Die Caption erklärt solide, WAS gemessen wird (Populationsgrößen, Skalentransformation 0–100→Risiko, was κ vs. ρ vergleicht, was Panel C abdeckt). Was fehlt: die interpretierende Einordnung ("so what"). Aus Caption/Notes allein ist nicht ersichtlich,
- ob κ = 0,909 als "starke Übereinstimmung" zu werten ist (das steht nur im Fließtext, §4.8 Abs. 6),
- dass die Gesamtaussage ist "component-wise stark, index-wise nicht vergleichbar, Frage bleibt offen" (dieser Schlusssatz existiert nur im Fließtext),
- dass Panel C beweist, dass OpenTender den Platzhalter als Missingness statt als falschen Betrag verarbeitet — und was das für die frühere (jetzt korrigierte) Manuskript-Annahme bedeutet (nur in §4.8, Abs. 7 erklärt).
Ohne den Fließtext liest sich Table 14 als bloße Zahlensammlung ohne erkennbare Kernbotschaft.

**Table 15: Fast — deutlich besser als Table 14, aber nicht vollständig.**
Die Caption ist ungewöhnlich gut: Sie nennt die vier Varianten (a)-(d), beide Populationen mit Größen, und liefert sogar den zentralen Interpretationshinweis selbst: *"The table reports sensitivity of the ranking to the specification, not evidence for any weighting."* Die Notes ergänzen die Korrelation ind_5/Prozess-Composite (ρ = 0,028) und den Anteil, für den ind_5 der höchste Einzelindikator ist. Was in Caption/Notes fehlt: die eigentliche inhaltliche Schlussfolgerung aus §4.9 Abs. 2 — dass ind_5 echtes Signal trägt, aber nur bei echten Werten, und dass das Paper eine separate Ausweisung statt einer Gewichtungsentscheidung empfiehlt. Ein Leser, der nur die Tabelle sieht, erfährt die Zahlen und die Warnung "keine Gewichtungsempfehlung", aber nicht die positive Handlungsempfehlung (separate Dimension für Screening).

---

## 5. Gesamturteil

**Würde ein Associate Editor diese vier Abschnitte als "klar" durchwinken?**
Eher **nein** in der aktuellen Form — nicht wegen inhaltlicher Mängel (die Argumentation ist sorgfältig, die Vorbehalte sind vorbildlich transparent gemacht), sondern wegen kumulativer Lesbarkeits-Reibung: mehrere extrem dichte Einzelsätze (s. Abschnitt 2), ein unerklärter Fachbegriff (Shapley), ein im Fließtext nie definierter Begriff ("skip-NaN rule") und wiederholte, für einen Erstleser irritierende Sichtbarkeit der Revisionsgeschichte ("a reviewer asked", "the previous version of this manuscript…" — dreimal). Ein AE mit Fokus auf Klarheit würde §4.8 (insbesondere Abs. 5-6) und die drei zitierten Sätze wahrscheinlich mit einem "please simplify for readability" zurückspielen, auch wenn er inhaltlich nichts beanstandet.

**Wo ist die Länge gerechtfertigt?**
- Die drei Robustheits-Checks in §4.7 (Zufalls-Kontrolle, Matched-Kontrolle, Merge-Sensitivität) sind knapp und notwendig, um den zentralen Befund (ind_4-Kollaps ist generisch, nicht platzhalterspezifisch) glaubwürdig zu machen — keine Kürzung ohne Informationsverlust möglich.
- Die drei Vorbehalte in §4.8 Abs. 4 ("First… Second… Third…") sind bereits vorbildlich knapp und klar gegliedert — Länge ist hier Präzision, kein Ballast.
- Die explizite Nicht-Festlegung in §4.9 Abs. 2 ist bewusst vorsichtig formuliert und sollte nicht gekürzt werden, da genau diese Vorsicht der Kern der methodischen Ehrlichkeit des Papers ist.

**Wo könnte ohne Informationsverlust gekürzt werden?**
- §4.6, Abs. 2: Der Satz *"The previous version of this manuscript reported that only 1 of the 46 remains when ind_5 alone is removed; that six-indicator composite is not value-free, because in scoring v1.1 contract splitting (ind_6) still uses the placeholder value and lies below the record's own process mean for 41 of the 46 records, carrying the placeholder effect forward. The five-indicator figure replaces it."* — diese Passage ist reine Revisionsbuchhaltung (frühere Version vs. jetzige Version) und kann für einen Erstleser vollständig entfallen oder in eine Fußnote wandern; Table 9 dokumentiert die "1 von 46 (nicht wertfrei)"-Zahl bereits in ihrer eigenen Notiz redundant.
- §4.8, Abs. 1 und Abs. 7: Die Formulierungen *"A reviewer asked how…"* und *"The benchmark also tests an assumption the previous version of this manuscript stated without evidence"* könnten neutral umformuliert werden (z. B. "A natural question is how…", "This assumption — that…—does not hold"), ohne dass der Erkenntnisgehalt sinkt; die Reviewer-Attribution trägt für den Leser keine zusätzliche Information.
- §4.8, Abs. 5: Die Formulierung *"These values are signed contributions to Δρ under an attribution convention—they sum to the total but are not intrinsic shares—"* ist eine methodische Absicherung, die für den Erstleser kaum verständlich ist und ohne Erklärung des Shapley-Konzepts selbst wenig Zusatznutzen stiftet; entweder das Shapley-Konzept in einem Halbsatz erklären oder diese Feinheit in eine Fußnote/den Appendix verschieben.
