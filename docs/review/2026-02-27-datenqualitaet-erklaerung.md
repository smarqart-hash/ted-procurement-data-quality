# Die mangelnde Datenqualitaet der EU-Vergabetransparenz

> Ein verstaendlicher Ueberblick, warum Europas wichtigste Vergabedatenbank weniger transparent ist als sie sein sollte — und was das fuer Aufsicht, Journalismus und Wettbewerb bedeutet.

---

## Worum geht es?

Wenn der Staat etwas baut — eine Schule, eine Bruecke, eine Klaeralage — muss er den Auftrag ausschreiben. Ab einem bestimmten Wert (bei Bauleistungen: ca. 5,35 Mio EUR) muss die Ausschreibung europaweit in der Datenbank **TED** (Tenders Electronic Daily) veroeffentlicht werden. TED ist das zentrale Transparenzinstrument der EU fuer oeffentliche Vergaben.

Die Idee dahinter: Jeder kann nachschauen, wer was an wen vergeben hat, fuer wie viel, in welchem Verfahren, mit wie vielen Bietern. Journalisten koennen Unregelmaessigkeiten aufdecken. Wettbewerber koennen pruefen, ob sie fair behandelt wurden. Rechnungshoefe koennen Muster erkennen.

**Das funktioniert in der Theorie. In der Praxis haben wir 115.000 deutsche Bauvergaben aus TED analysiert — und festgestellt, dass die Daten erhebliche Qualitaetsprobleme haben.**

---

## Problem 1: Jeder fuenfte Auftragswert ist Unsinn

### Was wir gefunden haben

19,7% aller Datensaetze haben einen Auftragswert (VALUE_EURO) unter 100 EUR. Darunter sind tausende Eintraege mit exakt 0,01 EUR.

Zur Einordnung: Diese Auftraege sind per Definition ueber 5,35 Millionen EUR wert — sonst muessten sie nicht in TED stehen. Ein Wert von 0,01 EUR ist offensichtlich ein Platzhalter. Jemand musste ein Pflichtfeld ausfuellen und hat irgendwas eingetippt.

### Warum das ein Problem ist

Als wir unsere ersten statistischen Analysen durchfuehrten, fanden wir spannende "Anomalien" — Vergaben mit extrem auffaelligen Preismustern. Wir schauten genauer hin: **92% dieser Top-Anomalien waren durch Platzhalter-Werte getrieben.** Der Algorithmus hielt 0,01 EUR fuer "auffaellig" — mathematisch korrekt, inhaltlich Unsinn.

Haetten wir die Ergebnisse ungeprüft publiziert, haetten wir 92% falsche Befunde kommuniziert.

### Konkrete Beispiele

| ID | Auftraggeber | Auftragswert | Realitaet |
|----|-------------|--------------|-----------|
| Beispiel A | Strassenbauverwaltung | 0,01 EUR | Platzhalter — echter Wert unbekannt |
| Beispiel B | Hochbauamt | 1,00 EUR | Platzhalter — echter Wert unbekannt |
| Beispiel C | Universitaet | 50,00 EUR | Platzhalter — Bauauftrag kann nicht 50 EUR kosten |

Das Problem betrifft nicht nur extreme Werte. Auch Eintraege wie 10.000 EUR oder 100.000 EUR sind bei EU-Oberschwellenvergaben im Baubereich implausibel — aber wir koennen nicht sicher sagen, ab welcher Schwelle ein Wert "echt" ist, weil es auch Lot-Werte (einzelne Lose innerhalb eines Grossauftrags) geben koennte.

### Was das bedeutet

**Jede Analyse, die auf Auftragswerte zurueckgreift, ist potentiell kontaminiert.** Preisvergleiche zwischen Regionen, Zeitreihen der Auftragsentwicklung, Verhaeltnisse von Schaetzwert zu Zuschlagswert — alles wackelt, wenn ein Fuenftel der Werte Platzhalter sind. Das betrifft nicht nur unsere Forschung, sondern jede Organisation, die TED-Daten nutzt: Transparency International, die EU-Kommission, nationale Rechnungshoefe, investigative Journalisten.

---

## Problem 2: Gleiche Firma, zwanzig verschiedene Namen

### Was wir gefunden haben

Wir haben Entity Resolution durchgefuehrt — den Versuch, verschiedene Schreibweisen desselben Akteurs zusammenzufuehren. Das Ergebnis:

- **Auftraggeber (Buyers):** 8.046 verschiedene Namen → 4.902 tatsaechliche Organisationen. **39% sind Duplikate.**
- **Auftragnehmer (Suppliers):** 38.541 verschiedene Namen → 23.198 tatsaechliche Firmen. **40% sind Duplikate.**

### Konkrete Beispiele

**Ein und dieselbe Bundesbehoerde erscheint als:**
- "Deutsche Bundesbank, Beschaffungszentrum"
- "Deutsche Bundesbank Beschaffungszentrum"
- "Dt. Bundesbank, Beschaffungszentrum"
- "Deutsche Bundesbank"

**Ein und dasselbe Bauunternehmen erscheint als:**
- "KAEFER Construction GmbH"
- "Kaefer Construction GmbH"
- "KÄFER Construction GmbH"
- "Kaefer Construction GmbH, Zweigniederlassung Bremen"

Jede Variante sieht fuer die Datenbank wie eine andere Organisation aus.

### Warum das ein Problem ist

**Wer verfolgen will, ob ein bestimmter Auftraggeber immer an denselben Auftragnehmer vergibt, kann das mit TED-Rohdaten nicht zuverlaessig tun.**

Ein Beispiel: Die Deutsche Bundesbank hat in unseren Daten Dutzende Vergaben an verschiedene Baufirmen. Aber weil die Bundesbank unter 4 verschiedenen Namen auftaucht und Kaefer Construction unter 3 verschiedenen Namen, sieht es in den Rohdaten nach weniger Wiederholungen aus als es tatsaechlich sind.

Umgekehrt: Wenn man OHNE Entity Resolution nach "auffaelligen Buyer-Supplier-Paaren" sucht, findet man zu wenige, weil die Paare ueber verschiedene Namensvarianten verstreut sind.

Wir haben einen Zwei-Stufen-Algorithmus implementiert (Normalisierung + Fuzzy-Matching mit 85% Aehnlichkeitsschwelle), der 39-40% der Duplikate zusammenfuehrt. Aber:
- Das ist UNSERE Loesung, nicht die von TED
- Jeder, der TED-Daten nutzt, muss das Problem selbst loesen
- Es gibt keinen offiziellen Identifier (wie eine Handelsregisternummer), der eine eindeutige Zuordnung garantieren wuerde

### Was noetig waere

Ein **persistenter Identifier** fuer jede Organisation — vergleichbar mit der LEI (Legal Entity Identifier) im Finanzsektor oder der DUNS-Nummer. Die EU hat das mit der "EU Business Register Interconnection" (BRIS) angestossen, aber TED nutzt es nicht systematisch.

---

## Problem 3: Felder, die niemand ausfuellt

### Was wir gefunden haben

TED hat Dutzende Felder pro Vergabe. Viele davon sind optional. Die Coverage schwankt enorm:

| Feld | Beschreibung | Coverage | Nutzen fuer Analyse |
|------|-------------|----------|---------------------|
| CPV-Code | Was wird beschafft? | 100% | Hoch — Branchenvergleiche |
| Verfahrensart | Offen, beschraenkt etc. | 100% | Hoch — Wettbewerbsintensitaet |
| Auftragswert | Zuschlagssumme | 83,8% | Hoch — aber 19,7% Platzhalter |
| Anzahl Angebote | Wettbewerbsintensitaet | 83,2% | Hoch — Kern-Metrik |
| Schaetzwert | Geplante Kosten | 14,0% | Sehr hoch — Preis-Anomalien |
| Auftragnehmer | Wer hat gewonnen? | 85,7% | Hoch — Netzwerk-Analysen |
| Vergabekriterium | Preis, Qualitaet etc. | ~90% | Mittel — Verfahrensdesign |
| Not-/Dringlichkeit | Ausnahmesituation | <5% | Hoch — aber nicht verfuegbar |

### Das Kernproblem: Der Schaetzwert

Der **Schaetzwert** (AWARD_EST_VALUE_EURO) waere die wichtigste Kontrollgroesse fuer Preisanalysen. Wenn ein Auftrag auf 5 Mio EUR geschaetzt wurde und fuer 3 Mio vergeben wird — ist das ein gutes Geschaeft oder ein verdaechtig niedriges Angebot? Diese Frage laesst sich nur beantworten, wenn BEIDE Werte vorliegen.

In unseren Daten: **Nur 14% der Records haben einen Schaetzwert.** Bei 86% koennen wir keine Preis-Anomalien berechnen. Unser Indikator #5 (Preisanomalien) ist dadurch auf einen Bruchteil der Daten beschraenkt und statistisch schwaecher als alle anderen Indikatoren.

### Not- und Dringlichkeitsvergaben

Wir wollten testen, ob Vergaben, die als "dringlich" oder "Notfall" gekennzeichnet sind, hoehere Integritaetsrisiken zeigen. Die Hypothese: Unter Zeitdruck werden Verfahrensregeln gelockert, was Manipulation erleichtert.

Ergebnis: **Die entsprechenden Felder (B_GPA, Notfallflags) sind in weniger als 5% der Datensaetze ausgefuellt.** Die Hypothese ist mit TED-Daten schlicht nicht testbar.

### Was das bedeutet

Vergabestellen fuellen Pflichtfelder aus (CPV, Verfahrensart, Auftragnehmer) — aber optionale Felder, die fuer Transparenz und Aufsicht besonders wertvoll waeren, bleiben oft leer. Das ist nachvollziehbar: Niemand fuellt gerne Formulare aus. Aber es untergraebt den Zweck der Datenbank.

---

## Problem 4: Was TED gar nicht sieht

### Der Schwellenwert als blinder Fleck

TED erfasst nur Vergaben OBERHALB des EU-Schwellenwerts (Bau: ~5,35 Mio EUR). Alles darunter ist unsichtbar.

Das klingt nach einer sinnvollen Beschraenkung — grosse Auftraege verdienen mehr Transparenz. Aber es erzeugt einen **systematischen blinden Fleck** fuer bestimmte Manipulationsformen:

**Auftragssplitting:** Die klassische Umgehungsstrategie. Ein Auftraggeber teilt einen 8-Mio-Projekt in zwei 4-Mio-Auftraege, die beide unter dem Schwellenwert bleiben und NICHT in TED erscheinen. Genau die Manipulation, die TED verhindern soll, ist in TED unsichtbar.

Wir haben nach Splitting-Mustern gesucht (Cluster gleicher Auftraggeber mit aehnlichen CPV-Codes in kurzen Zeitfenstern, deren Summen nahe am Schwellenwert liegen). Was wir gefunden haben: **Weniger Cluster als bei Zufall zu erwarten waeren.** Das bedeutet NICHT, dass Splitting nicht stattfindet — es bedeutet, dass TED das falsche Instrument ist, um es zu messen. Wer erfolgreich splittet, ist per Definition nicht in TED.

### Unterschwellenvergaben: Der groessere Markt

EU-Oberschwellenvergaben im Baubereich sind nur die Spitze des Eisbergs. Die Mehrheit der oeffentlichen Bauauftraege liegt UNTER dem Schwellenwert. Seit 2023 gibt es in Deutschland den "Datenservice Oeffentlicher Einkauf", der auch Unterschwellenvergaben erfasst. Diese Daten waeren ein Quantensprung fuer die Analyse — aber sie sind noch nicht systematisch mit TED verknuepft.

---

## Problem 5: Keine Verlaufsdaten, kein Feedback

### Was waehrend der Vergabe passiert, bleibt unsichtbar

TED erfasst zwei Zeitpunkte: die Ausschreibung (Bekanntmachung) und den Zuschlag (Contract Award Notice). Was dazwischen passiert — Bieterfragen, Angebotsaenderungen, Ausschlussgruende, Verhandlungsrunden — ist nicht dokumentiert.

Und was NACH dem Zuschlag passiert, noch weniger:
- Wurde der Auftrag im Budget ausgefuehrt oder gab es Nachttraege?
- Wurde die Leistung mangelhaft erbracht?
- Gab es Rechtsstreitigkeiten?

Vertragsnachtraege (Modifications) werden teilweise als eigene TED-Meldungen erfasst (8% unserer Daten), aber ohne Kontextinformation: Wir sehen, DASS ein Nachtrag erfolgte, aber nicht WARUM und in welcher Hoehe relativ zum Ursprungsauftrag.

---

## Was das alles zusammen bedeutet

### Fuer die Aufsicht

Rechnungshoefe und Anti-Korruptionsbehoerden, die TED-Daten fuer systematisches Screening nutzen wollen, arbeiten mit einem Datensatz, in dem:
- Jeder fuenfte Preis falsch ist
- 40% der Firmennamen Duplikate sind
- 86% der Schaetzwerte fehlen
- Die interessantesten Manipulationen (Splitting, Unterschwelle) per Design unsichtbar sind

Das ist, als wuerde man einen Rauchmelder bauen, der nur in jedem fuenften Zimmer funktioniert und bei Schwelbrand prinzipbedingt nicht anschlaegt.

### Fuer den Journalismus

Investigativ-Journalisten, die "die Daten sprechen lassen" wollen, muessen erst wochenlange Bereinigungsarbeit leisten — Entity Resolution, Platzhalter-Filter, Coverage-Pruefung — bevor sie ueberhaupt anfangen koennen, Fragen zu stellen. Ohne technische Expertise sind TED-Daten fuer Journalisten faktisch unbrauchbar.

### Fuer den Wettbewerb

Unternehmen, die pruefen wollen, ob ein oeffentlicher Auftraggeber systematisch den gleichen Anbieter bevorzugt, scheitern an den Namensvarianten. "Hat die Stadt X in den letzten 5 Jahren immer an Firma Y vergeben?" — diese einfache Frage laesst sich mit TED-Rohdaten nicht zuverlaessig beantworten.

### Fuer die Forschung

Akademische Studien, die TED-Daten nutzen (DIGIWHIST, Fazekas/Toth, Charron et al.), berichten ihre Bereinigungsschritte unterschiedlich. Es gibt keinen Standard. Ergebnisse sind schwer vergleichbar. Und jede Studie, die den Platzhalter-Effekt nicht adressiert, riskiert, Datenartefakte als Befunde zu berichten — genau wie wir es fast getan haetten.

---

## Was besser werden muesste

| Problem | Loesung | Aufwand | Wirkung |
|---------|---------|---------|---------|
| Platzhalter-Werte | **Pflichtfeld-Validierung** bei Dateneinreichung: VALUE_EURO muss > 100.000 EUR sein bei Bauauftraegen | Niedrig (Software) | Hoch — eliminiert 20% Datenmüll |
| Namens-Duplikate | **Persistenter Organisationsidentifier** (LEI oder EU-weite ID) als Pflichtfeld | Mittel (Infrastruktur) | Sehr hoch — ermoeglicht automatische Netzwerk-Analysen |
| Fehlende Schaetzwerte | **Schaetzwert als Pflichtfeld** statt optional | Niedrig (Formular) | Hoch — ermoeglicht Preisanomalien-Erkennung |
| Schwellenwert-Luecke | **Unterschwellendaten integrieren** (DE: Datenservice Oeffentl. Einkauf mit TED verknuepfen) | Hoch (politisch) | Sehr hoch — schliesst den groessten blinden Fleck |
| Fehlende Verlaufsdaten | **Nachtraege mit Kontextinfo** (Grund, Hoehe, Zeitpunkt) | Mittel (Formular) | Mittel — ermoeglicht Lebenszyklus-Analyse |

---

## Was wir konkret gemacht haben, um damit umzugehen

1. **VALUE-Filter (Scoring v1.2):** Auftragswerte unter 100 EUR werden als Platzhalter markiert und aus preisbezogenen Indikatoren ausgeschlossen
2. **Entity Resolution:** Zwei-Stufen-Algorithmus (String-Normalisierung + Fuzzy-Matching, Schwelle 85%) reduziert Duplikate um 39-40%
3. **Coverage-Metrik:** Jeder Score wird mit einer Coverage-Angabe versehen (wie viele der 7 Indikatoren berechenbar waren). Scores mit < 50% Coverage gelten als "nicht belastbar"
4. **Adversarial Review:** Jedes Finding wird systematisch gegen Base-Rate-Artefakte, Confounding und Datenqualitaetsprobleme geprueft, BEVOR es kommuniziert wird
5. **Datenquellen-Tracking:** Jeder Record hat ein `data_source`-Feld, um Lizenzinfektion (CC BY-NC-SA) und Qualitaetsunterschiede nachzuverfolgen

Diese Massnahmen haben funktioniert: Von 7 initialen Findings waren 2 reine Datenartefakte (OPE-Paradox, Frankfurt). Ohne Bereinigung und Review haetten wir falsche Befunde publiziert.

---

## Fazit

> **Das groesste Problem des deutschen Vergabesystems ist nicht Manipulation — es ist, dass das Transparenzinstrument, das Manipulation sichtbar machen soll, selbst nicht transparent genug ist.**

TED sammelt Daten. Aber es sammelt sie so, dass sie ohne erheblichen Bereinigungsaufwand nicht nutzbar sind. Das ist kein boser Wille — es ist das Ergebnis davon, dass TED als Pflicht-Meldesystem konzipiert wurde, nicht als Analyse-Infrastruktur.

Die gute Nachricht: Die Probleme sind loesbar. Pflichtfeld-Validierung, persistente IDs und die Integration von Unterschwellendaten wuerden die Analysefaehigkeit der Daten drastisch verbessern. Die eForms-Reform (seit 2023) geht in die richtige Richtung — aber die historischen Daten bleiben, wie sie sind.

Bis dahin muss jeder, der TED-Daten analysiert, die Bereinigung selbst vornehmen. Unsere Open-Source-Pipeline zeigt, wie das geht. Aber es sollte nicht noetig sein.
