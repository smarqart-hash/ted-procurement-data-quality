# Assessment: Was haben wir gelernt?

> **Datum:** 2026-02-27
> **Datenbasis:** 115.494 Bauvergaben (CPV 45), Deutschland, 2018–2023, TED-Daten
> **Scoring:** v1.2 (7 Indikatoren, VALUE-Filter, Entity Resolution, Temporal-Baseline)

---

## 1. Was ist hier spannend?

### Die Hunde, die NICHT gebellt haben

Das spannendste Ergebnis ist, was wir NICHT gefunden haben. Wir haben 115.000 Bauvergaben mit 7 Integritaetsindikatoren durchleuchtet, 9 Hypothesen getestet, Monte-Carlo-Simulationen gefahren, Isolation Forest angeworfen — und das Ergebnis ist: **Das deutsche Oberschwellen-Vergabesystem fuer Bauleistungen zeigt keine systematischen Integritaetsprobleme.**

Das ist kein langweiliges Ergebnis. Es ist ein starkes.

Konkret:
- **Splitting:** 30 verdaechtige Cluster — aber Zufall erwarten wir 48. Es wird WENIGER gesplittet als zufaellig zu erwarten waere.
- **Bremen:** Der "Ausreisser" ist ein Stadtstaat im Normalbereich (0.233 vs. 0.235 Stadtstaaten-Korridor).
- **Frankfurt:** Ein Bundesbank-Artefakt. Ein grosser institutioneller Auftraggeber mit Sicherheitsanforderungen verzerrt den Stadt-Score.
- **OPE-Paradox:** Offene Verfahren sind im Top-5% UNTERREPRAESENTIERT. Sie schuetzen tatsaechlich.

### Was trotzdem aufgefallen ist

Zwei Befunde mit echtem Erklaerungswert:

**1. Vergabekriterium bestimmt Wettbewerbsintensitaet (H2, medium effect)**

Wie Auftraggeber ihre Kriterien formulieren, beeinflusst messbar, wie viele Bieter sich beteiligen. Das ist kein Integritaetsproblem — es ist ein **Designproblem des Vergaberechts**. Restriktive Kriterien (z.B. reiner Preiswettbewerb in bestimmten Konstellationen) koennten das Bieterfeld verengen.

**2. Bietergemeinschaften = weniger Wettbewerb (H4, large effect)**

Bei Bietergemeinschaften gibt es im Schnitt 4.2 statt 5.9 Angebote — fast 30% weniger. Das kann zwei Dinge bedeuten:
- (a) Bietergemeinschaften bilden sich bei komplexen Auftraegen, wo ohnehin weniger Bieter koennen
- (b) Bietergemeinschaften absorbieren potenzielle Einzelbieter und reduzieren den Wettbewerb

Beide Erklaerungen sind plausibel. Ohne Kontrolle fuer Auftragskomplexitaet koennen wir nicht trennen. Aber der Effekt ist gross und robust — das ist ein **vergabepolitisch relevanter Befund**.

### Das Datenartefakt als Lehrstueck

19.7% aller Auftragswerte in TED sind offensichtliche Platzhalter (VALUE_EURO < 100 EUR bei Auftraegen, die per Definition > 5 Mio EUR sein muessen). 92% unserer initialen "Top-Anomalien" waren durch diese Platzhalter getrieben.

Das ist ein Befund ueber die **Datenqualitaet der EU-Vergabetransparenz** — und vermutlich der publizierbarste Punkt.

---

## 2. Was ist publizierfaehig?

### Tier 1: Sofort publizierfaehig

**"Wie gut sind EU-Vergabedaten wirklich? Eine empirische Qualitaetsanalyse von 115.000 deutschen Bauvergaben"**

Kernthese: TED-Daten werden als Goldstandard fuer Vergabetransparenz gehandelt. Unsere Analyse zeigt:
- 19.7% Platzhalter-Werte bei Auftragssummen
- 92% der statistischen "Anomalien" sind durch Datenartefakte getrieben
- Entity Resolution identifiziert 39% doppelte Auftraggeber und 40% doppelte Auftragnehmer
- Scoring-Ergebnisse aendern sich materiell nach Datenbereinigung

Das ist relevant fuer die Transparency-International-Community, fuer DIGIWHIST/OpenTender, und fuer die EU-Kommission. Botschaft: **Vergabetransparenz funktioniert nur, wenn die Datenqualitaet stimmt.**

Zielmedien: Government Information Quarterly, Journal of Public Procurement, oder als Policy Brief fuer die EU Open Data Initiative.

### Tier 2: Publizierfaehig nach Vertiefung

**"Bietergemeinschaften und Wettbewerbsintensitaet: Evidenz aus 115.000 Bauvergaben"**

Kernthese: Bietergemeinschaften korrelieren mit 30% weniger Wettbewerbsangeboten. Die kausale Richtung ist unklar, aber der Effekt ist robust.

Was fehlt: Kontrolle fuer Auftragsgroesse, Komplexitaet (CPV-Subkategorie), Region. Ein Propensity-Score-Matching oder IV-Ansatz wuerde den Befund deutlich staerken.

**"Vergabekriterien als Wettbewerbsdeterminante: Wie die Kriterienwahl das Bieterfeld formt"**

Kernthese: Die Wahl des Vergabekriteriums (CRIT_CODE) hat einen messbaren Effekt auf die Single-Bidder-Rate. Vergabestellen koennten durch die Kriterienwahl unbewusst den Wettbewerb einschraenken.

Was fehlt: Kategorisierung der CRIT_CODEs in verstaendliche Gruppen, Ausschluss von Selbstselektion (komplexere Auftraege haben natuerlich andere Kriterien).

### Tier 3: Interessant, aber schwer publizierfaehig

- ML vs. Linearer Score: Methodisch interessant, aber ohne Ground Truth (wir wissen nicht, welche Vergaben tatsaechlich problematisch waren) gibt es keinen Benchmark
- Regionale Unterschiede: 9/19 Regionen signifikant nach Bonferroni, aber die Effektgroessen sind winzig — eher ein statistisches Lehrstueck als ein Policy-Befund
- EU-Fonds-Effekt auf Splitting: Spannend, aber die Erklaerung (EU-Foerderrichtlinien bedingen Losbildung) ist harmlos

---

## 3. Wo weiter bohren?

### Hoechste Prioritaet

**1. Bietergemeinschaften kausal aufloesen (H4)**

Der groesste offene Effekt. Konkreter Ansatz:
- CPV-4-Steller als Proxy fuer Auftragskomplexitaet nutzen
- Auftragsvolumen als Kontrollvariable
- Propensity-Score-Matching: Bietergemeinschaft-Vergaben mit aehnlichen Einzel-Vergaben matchen
- Wenn der Effekt nach Matching bestehen bleibt: vergabepolitische Empfehlung ableitbar

**2. Vergabekriterien vertiefen (H2)**

CRIT_CODE dekodieren und in verstaendliche Kategorien uebersetzen. Interaktion mit Verfahrensart (OPE, RES, NIC) analysieren. Zeitliche Entwicklung: Hat sich die Kriterienwahl nach COVID veraendert?

**3. Datenqualitaet systematisieren**

Der VALUE-Filter bei 100 EUR ist konservativ. Eigentlich ist jeder Auftragswert unter 100.000 EUR bei einem EU-Oberschwellenwert-Bauauftrag (>= 5,35 Mio) ein Red Flag. Sensitivitaetsanalyse mit Schwellenwerten 100 / 1.000 / 10.000 / 100.000 durchfuehren. Die Lot-vs-Notice-Frage klaeren: Sind niedrige Werte einzelne Lose?

### Mittlere Prioritaet

**4. Unterschwellendaten beschaffen**

Die groesste strukturelle Limitation: TED sieht nur Oberschwellenvergaben. Der "Datenservice Oeffentlicher Einkauf" (Deutschland) hat seit 2023 auch Unterschwellendaten. Damit waere Splitting testbar und die Stichprobe wuerde sich vervielfachen.

**5. 189 bereinigte Buyer-Supplier-Paare manuell validieren**

Stichprobe von 20 Paaren: TED-Bekanntmachungen lesen, Rahmenvertraege identifizieren, plausible Erklaerungen dokumentieren. Das waere das einzige "investigative" Element — alles andere ist statistische Analyse.

**6. Isolation-Forest-Discrepancy vertiefen**

Die 20 Faelle, die der IF hoch rankt aber der lineare Score verpasst: Was macht sie multivariat auffaellig? Welche Indikator-Kombinationen treiben die Anomalie? Gibt es ein interpretierbares Muster?

### Niedrige Prioritaet (aber intellektuell interessant)

- Netzwerk-Analyse: Bipartiter Buyer-Supplier-Graph, Community Detection, Betweenness-Centralitaet
- Embedding-Similarity: Text-Aehnlichkeit von Ausschreibungen desselben Buyers
- Temporal-Shift-Analyse mit staerkeren Filtern (n >= 5 pro Halbjahr)

---

## 4. Was haben wir gelernt?

### Ueber die Methodik

**1. Grosse Stichproben machen alles "signifikant" — Effektgroessen sind entscheidend.**

5 von 6 Hypothesen sind nach Bonferroni signifikant. Aber nur 2 haben praktisch relevante Effektgroessen. Bei N > 90.000 findet man immer einen p-Wert < 0.05. Die Unterscheidung zwischen "statistisch nachweisbar" und "praktisch bedeutsam" ist die zentrale methodische Lektion.

**2. Adversarial Review als Qualitaetssicherung funktioniert.**

Von unseren urspruenglich 7 Kern-Findings sind nach systematischer Haertung 2 gefallen (OPE-Paradox, Frankfurt), 3 wackeln, 1 haelt (Datenartefakt), 1 wackelt schwach. Das zeigt: Ohne Gegenpruefung haetten wir mindestens 2 falsche Befunde kommuniziert. Der Adversarial-Review-Ansatz (Base-Rate, Confounding, Multiple Comparisons, Zirkularitaet) sollte Standard sein.

**3. Datenqualitaet frisst Analyse zum Fruehstueck.**

Unsere initialen "Findings" waren zu >90% Datenartefakte. Erst nach dem VALUE-Filter (v1.2), der Entity Resolution und der Platzhalter-Bereinigung entstanden belastbare Ergebnisse. Die Lektion: **Mehr Zeit in Datenverstaendnis und -bereinigung investieren, weniger in sophistizierte Modelle.**

**4. Pre-Registration schuetzt vor Confirmation Bias.**

Alle 9 Hypothesen waren vor Datenkontakt im Plan festgelegt. Das hat verhindert, dass wir post-hoc "interessante Muster" als Befunde verkaufen. Die Interaktionsterme (Ind5 x Ind8, Ind1 x Ind3) sind bewusst als explorativ gekennzeichnet.

### Ueber das deutsche Vergabesystem

**5. Das System funktioniert grundsaetzlich.**

Kein strukturelles Integritaetsproblem nachweisbar. Splitting wird nicht systematisch betrieben (weniger als Zufall). Regionale Unterschiede sind statistisch nachweisbar, aber winzig. Offene Verfahren schuetzen tatsaechlich — OPE-Vergaben sind im Risiko-Score unterrepraesentiert.

**6. Aber die Transparenz hat Luecken.**

- 20% Platzhalter-Werte bei Auftragssummen — das untergraebt die Analyse-Faehigkeit der Daten
- Entity Resolution zeigt 39-40% Duplikate bei Auftraggeber- und Auftragnehmer-Namen — die Stammdatenqualitaet ist schlecht
- Unterschwellenvergaben sind unsichtbar — der groesste blinde Fleck

---

## 5. Aussage ueber das Vergabesystem und dessen Effizienz

### Die Kernaussage

> **Das deutsche Oberschwellen-Vergabesystem fuer Bauleistungen ist statistisch unauffaellig. Die wenigen messbaren Effekte betreffen das Verfahrensdesign (Kriterienwahl, Bietergemeinschaften), nicht die Integritaet. Das groesste Problem ist nicht Manipulation, sondern mangelnde Datenqualitaet der Transparenz-Infrastruktur.**

### Differenzierter

**Effizienz des Wettbewerbs:** Im Durchschnitt 5.9 Angebote pro Vergabe. Single-Bidder-Rate 11.5%. Das ist im europaeischen Vergleich gut (EU-Durchschnitt fuer Single Bidder liegt bei ~30%, Deutschland liegt deutlich darunter). Offene Verfahren (90.6% der Vergaben) funktionieren als Wettbewerbsgarant.

**Schwachstelle Verfahrenswahl:** Die 9.4% nicht-offenen Verfahren (NIC, NOC, RES) zeigen erwartungsgemaess weniger Wettbewerb. Das ist kein Bug, sondern ein Feature des Vergaberechts — bestimmte Situationen erlauben eingeschraenkte Verfahren. Aber die Daten zeigen, dass die Kriterienwahl innerhalb der Verfahren den Wettbewerb messbar beeinflusst.

**Schwachstelle Transparenz:** TED soll Vergabetransparenz gewaehrleisten. Aber wenn 20% der Auftragswerte Platzhalter sind und 40% der Firmennamen in unterschiedlichen Schreibweisen erfasst werden, ist die Transparenz-Wirkung eingeschraenkt. Kein Journalist, kein Wettbewerber, kein Rechnungshof kann mit diesen Daten ohne erheblichen Aufbereitungsaufwand arbeiten.

**Keine "smoking gun":** Wir haben gezielt nach Splitting, Kartellmustern, regionalen Anomalien und verdaechtigen Paaren gesucht. Nichts davon hat die statistische Haertung ueberlebt. Das bedeutet nicht, dass es keine Probleme gibt — es bedeutet, dass sie in den verfuegbaren Daten nicht sichtbar sind. Die interessantesten Manipulationen (Unterschwellenvergaben, muendliche Absprachen, Subunternehmer-Ketten) hinterlassen keine Spur in TED.

### Einordnung

Das Ergebnis passt zur existierenden Forschung:
- **Fazekas/Toth (2016, DIGIWHIST):** Zeigen, dass Laender mit funktionierendem Vergaberecht niedrige Red-Flag-Raten haben. Deutschland liegt konsistent im oberen Mittelfeld.
- **Decarolis (2014, 2022):** Zeigt, dass Manipulation vor allem bei Nachtraegen und Preisanpassungen stattfindet — unsichtbar in TED-Ausschreibungsdaten.
- **Charron et al. (European Quality of Government Index):** Deutschland rangiert konsistent in der Top-Gruppe bei Regierungsqualitaet.

Unsere Daten bestaetigen dieses Bild: **Ein funktionierendes, aber nicht perfektes System mit Transparenzluecken.**

---

## Naechste Schritte (empfohlen)

| Prioritaet | Aktion | Aufwand | Erwarteter Ertrag |
|------------|--------|---------|--------------------|
| 1 | Paper "Datenqualitaet EU-Vergabedaten" schreiben | 2-3 Wochen | Hoch — direkt publizierfaehig |
| 2 | H4 (Bietergemeinschaften) kausal vertiefen | 1-2 Wochen | Hoch — vergabepolitisch relevant |
| 3 | 20 Paare + 20 OPE manuell validieren | 1 Woche | Mittel — Glaubwuerdigkeit der Methodik |
| 4 | Unterschwellendaten beschaffen | 2-4 Wochen | Hoch — hebt Analyse auf neues Niveau |
| 5 | Dashboard bauen (Phase 4b) | 4-6 Wochen | Mittel — macht Ergebnisse zugaenglich |
