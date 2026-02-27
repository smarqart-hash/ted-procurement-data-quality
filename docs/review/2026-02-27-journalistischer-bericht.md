# Wenn der Staat baut, versagen die Daten

## Was passiert, wenn man 115.000 oeffentliche Bauauftraege unter die Lupe nimmt — und warum das Ergebnis alle angeht, die oeffentliches Geld kontrollieren wollen

---

Jede Schule, jede Bruecke, jede Klaeranlage, die der Staat baut, muss ab einer bestimmten Groesse europaweit ausgeschrieben werden. Wer den Zuschlag bekommt, fuer wie viel, mit wie vielen Mitbewerbern — all das wird in einer zentralen EU-Datenbank namens TED gespeichert. Rund 500.000 Vergaben pro Jahr, quer durch Europa. Die Idee: Transparenz schuetzt vor Betrug. Wer alles offen meldet, macht es Manipulatoren schwer.

Wir haben 115.000 dieser Meldungen untersucht. Alle aus Deutschland, alle aus dem Baubereich, sechs Jahre lang (2018 bis 2023). Die Frage war einfach: Wie gut funktioniert dieses Transparenzsystem?

Die Antwort ist unangenehm.

---

### Jeder fuenfte Preis ist eine Luege

Ein Bauauftrag, der in TED steht, kostet per Definition mehr als 5,35 Millionen Euro — sonst muesste er dort nicht gemeldet werden. Trotzdem steht bei jedem fuenften Eintrag als Auftragswert: 0,01 Euro. Oder 1,00 Euro. Oder 50 Euro.

Das ist kein Tippfehler. Es ist ein Systemfehler. Die Meldesoftware verlangt eine Zahl im Preisfeld. Wer den echten Wert nicht angeben will oder kann, tippt etwas ein. Die Software akzeptiert es. Niemand prueft.

Was das bedeutet: Wer mit diesen Daten arbeitet — sei es eine Anti-Korruptionsorganisation, ein investigativer Journalist oder ein Rechnungshof —, der rechnet mit Zahlen, die zu einem Fuenftel Unsinn sind. Als wir unsere erste statistische Analyse durchfuehrten, fanden wir Hunderte "verdaechtige" Vergaben mit extremen Preismustern. Bei genauem Hinsehen: 92 Prozent davon waren durch diese Platzhalter-Werte getrieben. Keine Auffaelligkeit, kein Skandal — nur schlechte Daten.

Haetten wir die Ergebnisse ungeprueft veroeffentlicht, haetten wir fast ausschliesslich falschen Alarm geschlagen.

---

### Die Daten haben kein Namensgedaechtnis

Es gibt ein zweites Problem, das weniger auffaellt, aber genauso schaedlich ist: TED hat keine eindeutigen Identifikatoren fuer Organisationen. Dieselbe Behoerde erscheint unter vier verschiedenen Schreibweisen. Dasselbe Bauunternehmen unter drei. In unseren Daten sind 39 Prozent aller Auftraggeber-Eintraege Duplikate. Bei den Auftragnehmern sind es 40 Prozent.

Wer wissen will, ob eine Stadt immer an dieselbe Firma vergibt, kann das mit den Rohdaten nicht zuverlaessig beantworten. Die Paare sind ueber verschiedene Namensvarianten verstreut. Es braucht aufwaendige algorithmische Bereinigung — sogenannte Entity Resolution —, bevor man ueberhaupt anfangen kann, Fragen zu stellen. Im Finanzsektor gibt es fuer genau dieses Problem die LEI, eine weltweit eindeutige Kennziffer fuer jede Organisation. Im oeffentlichen Vergabewesen gibt es das nicht.

Und die beiden Probleme verstaerken sich gegenseitig. Wenn ein Auftragnehmer unter drei Namen auftaucht und bei zwei davon der Auftragswert 0,01 Euro betraegt, dann hat man drei Fehlerquellen in einem einzigen Datenpunkt. Wir haben das geprueft: In unseren 214 auffaelligsten Auftraggeber-Auftragnehmer-Paaren sind doppelt so viele Platzhalter-Werte wie im Gesamtdatensatz — 34 Prozent gegenueber 17 Prozent. Die schlechten Daten haeufen sich genau dort, wo man genau hinschauen muesste.

Andere Laender zeigen, dass beide Probleme loesbar sind. Wir haben Stichproben aus Frankreich, Italien und Spanien gezogen: null Platzhalter. In keinem der drei Laender. Nicht wegen besserer Arbeitsmoral, sondern wegen besserer Software. Die franzoesische Meldeplattform BOAMP, die italienische ANAC, die spanische PLACE — sie lassen das Preisfeld entweder leer oder erzwingen einen plausiblen Wert. Alle vier Laender arbeiten unter derselben EU-Richtlinie. Alle haben dieselbe gesetzliche Ausnahme. Aber dort, wo andere Laender "kein Wert angegeben" melden, meldet Deutschland "0,01 Euro". Das eine ist ehrlich. Das andere ist Gift fuer jede Analyse.

---

### Eine kaputte Zahl vergiftet vier Messungen

Warum sind Platzhalter-Werte nicht einfach nur aergerlich, sondern wirklich schaedlich?

Weil sie sich fortpflanzen. Wer die Integritaet oeffentlicher Vergaben systematisch pruefen will, braucht Kennzahlen: Liegt der Zuschlagspreis im erwartbaren Rahmen? Wurden Auftraege kuenstlich gestueckelt, um unter der Ausschreibungspflicht zu bleiben? Arbeitet ein Auftraggeber systematisch mit dem immer gleichen Auftragnehmer?

Vier von sieben solcher Kennzahlen, die in der Forschung etabliert sind, brauchen den Auftragswert als Eingabe. Ist der Wert falsch, sind die Kennzahlen falsch. Wir haben das an einem konkreten Fall durchgerechnet: Der Effekt von Bietergemeinschaften auf die Wettbewerbsintensitaet — eine vergabepolitisch relevante Frage — aendert sich um 27 bis 42 Prozent, je nachdem ob man die Platzhalter einbezieht oder nicht.

Das Ergebnis bleibt in der Tendenz gleich. Aber die Groesse des Effekts verschiebt sich erheblich. Wer auf Basis dieser Daten politische Empfehlungen ausspricht, arbeitet mit verzerrtem Material. In der akademischen Literatur ist dieses Problem praktisch nicht dokumentiert. Eine 2023 erschienene franzoesische Studie erwaehnt Platzhalter-Werte am Rande — als "serious issues, practically never mentioned". Kein einziges Paper quantifiziert die Kaskadenwirkung: wie ein einziges kaputtes Feld vier von sieben Indikatoren kontaminiert.

---

### Transparenz per Gesetz, Intransparenz per Software

Hier wird es politisch interessant. Denn das Platzhalter-Problem ist kein Versehen. Es ist das Ergebnis eines regulatorischen Widerspruchs, der in der EU-Vergaberichtlinie selbst angelegt ist.

Einerseits verlangt die Richtlinie Transparenz: Jede Vergabe ueber dem Schwellenwert muss gemeldet werden, mit Preis, Verfahren, Zuschlagsempfaenger. Andererseits erlaubt Artikel 50 Absatz 4, den Auftragswert zurueckzuhalten, wenn die Veroeffentlichung "berechtigte geschaeftliche Interessen" schaedigen wuerde. Das deutsche Vergaberecht setzt das in Paragraf 39 Absatz 6 der Vergabeverordnung um.

Die Ausnahme ist nachvollziehbar: Ein Bauunternehmen, das einen Grossauftrag zu einem besonders niedrigen Preis gewinnt, hat ein berechtigtes Interesse daran, dass die Konkurrenz seine Kalkulation nicht kennt. Fuer diesen Fall hat die EU mit eForms sogar einen sauberen Mechanismus vorgesehen: ein "Unpublished"-Flag, das den Wert zurueckhaelt, aber den Grund dokumentiert und ein spaeteres Veroeffentlichungsdatum vorsieht.

Nur nutzt den niemand. Stattdessen tippen Sachbearbeiter 0,01 Euro ein, die Software akzeptiert es, und die Datenkette — von der kommunalen E-Vergabe-Plattform ueber den Datenservice Oeffentlicher Einkauf bis zur TED-Datenbank in Luxemburg — reicht den Wert kommentarlos durch. Kein System in der Kette prueft, ob ein Bauauftrag wirklich einen Cent gekostet hat. Die Ausnahme, die Transparenz schuetzen sollte, unterwandert sie.

---

### Neue Software, altes Problem

2023 hat die EU ein neues Datenformat eingefuehrt: eForms. Modernere Formulare, strukturiertere Daten, mehr Pflichtfelder. Eine eindeutige Organisations-ID (BT-501) ist jetzt vorgesehen. Die Hoffnung: Das Problem loest sich mit der neuen Generation.

Wir haben 14 Monate Daten aus dem Datenservice Oeffentlicher Einkauf analysiert — dem System, das seit Oktober 2023 im neuen Format arbeitet. Das Ergebnis: Die Platzhalter-Rate steigt. Von 1,7 Prozent im November 2023 auf 14,4 Prozent im Dezember 2024. Knapp ein Prozentpunkt mehr pro Monat. Dazu ein neuer Platzhalter-Typ, den es vorher nicht gab: 0,00 Euro — den das alte Format nicht zuliess, eForms aber akzeptiert.

Die Erklaerung ist ernuechternd: Zu Beginn der eForms-Pflicht meldeten vor allem grosse, professionelle Vergabestellen. Je breiter die Nutzung wird, desto mehr kleinere Stellen kommen dazu — mit genau derselben Platzhalter-Praxis.

Neue Software, gleiches Verhalten. Das Problem sitzt tiefer als im Formular.

---

### Es geht nicht nur um Bau

Das Platzhalter-Problem betrifft nicht nur Bauauftraege. Im Gegenteil: Bau ist eine der saubersten Branchen. Eine Auswertung von 42 Beschaffungskategorien im Datenservice Oeffentlicher Einkauf zeigt: Bildungsauftraege haben eine Platzhalter-Rate von 87 Prozent. Gesundheitsdienstleistungen 47 Prozent. IT-Dienstleistungen 37 Prozent. Bauarbeiten liegen mit 11 Prozent auf Rang 38 von 42 — zweitniedrigste Rate.

Wer sich also vorstellt, dass das Problem auf einen Sektor beschraenkt oder mit gezielten Massnahmen dort loesbar waere, liegt falsch. Es ist branchenueber-greifend, und es ist in den Bereichen am schlimmsten, in denen der Staat Dienstleistungen einkauft statt Gebaeude zu bauen.

---

### Was man trotzdem findet, wenn man gruendlich arbeitet

Nach Bereinigung der Daten — Platzhalter gefiltert, Duplikate zusammengefuehrt, 9 Hypothesen statistisch gehaertet — zeigt sich ein unauffaelliges Bild.

Das deutsche Vergabesystem fuer Bauleistungen funktioniert im Wesentlichen. Kein Splitting (weniger als per Zufall erwartet). Keine regionalen Ausreisser (die statistisch halten). Offene Verfahren — 91 Prozent aller Vergaben — ziehen im Schnitt sechs Angebote an. Die Single-Bidder-Rate liegt bei 11,5 Prozent, weit unter dem EU-Durchschnitt von etwa 30 Prozent.

Zwei Befunde verdienen Aufmerksamkeit:

**Bietergemeinschaften und Wettbewerb.** Wenn sich mehrere Firmen zu einer Bietergemeinschaft zusammenschliessen, gibt es im Schnitt weniger Angebote. Auf den ersten Blick ein grosser Effekt: fast zwei Angebote weniger als bei Einzelbietern. Aber nach statistischer Kontrolle — mit drei verschiedenen Matching-Methoden — schrumpft der Unterschied auf weniger als ein Angebot. Der Grund: Bietergemeinschaften bilden sich vor allem bei Grossauftraegen ueber eine Million Euro, wo ohnehin weniger Firmen konkurrieren koennen. Neun von zehn Bietergemeinschaften konzentrieren sich im obersten Viertel der Auftragswerte. Es ist nicht die Bietergemeinschaft, die den Wettbewerb reduziert — es ist die Komplexitaet des Auftrags.

**Vergabekriterien und Scheineffekte.** Ob ein Auftraggeber rein nach Preis oder nach dem "wirtschaftlichsten Angebot" vergibt, sieht auf den ersten Blick aus wie ein Wettbewerbstreiber: Preisvergaben ziehen mehr Bieter an. Nach Kontrolle fuer Auftragsmerkmale: kein Effekt mehr. Die Kriterienwahl haengt davon ab, was ausgeschrieben wird. Komplexere Projekte bekommen qualitative Kriterien und ziehen weniger Bieter an — nicht wegen der Kriterien, sondern wegen der Komplexitaet.

---

### Was das bedeutet — und warum es nicht trivial ist

Deutschland hat kein Integritaetsproblem bei Grossbauauftraegen — jedenfalls keines, das in den verfuegbaren Daten sichtbar waere. Was Deutschland hat, ist ein Transparenzproblem. Und dieses Transparenzproblem ist kein Randdetail, sondern untergräbt die Grundidee der europaeischen Vergaberegulierung.

**Die Regulierung widerspricht sich selbst.** Die EU verlangt Transparenz, erlaubt aber gleichzeitig das Zurueckhalten zentraler Daten. Das waere vertretbar, wenn der Unpublished-Mechanismus funktionierte — wenn also dokumentiert wuerde, warum ein Wert fehlt, und wann er nachgeliefert wird. Stattdessen gibt es eine undokumentierte Auslassung, getarnt als Zahl. Das Ergebnis ist schlimmer als fehlende Daten: Es sind falsche Daten, die in jeder Statistik auftauchen, als waeren sie echt.

**Die Forschung hat das Problem ignoriert.** Der Europaeische Rechnungshof bemängelt in seinem Sonderbericht 28/2023 fehlende Organisationsidentifier als "zentrales Hindernis". Die DIGIWHIST-Studien, auf denen die meisten europaeischen Integritaetsindizes aufbauen, setzen Datenqualitaet voraus, statt sie zu messen. Eine einzige Studie (FOPPA 2023) erwaehnt Platzhalter-Werte — als Randnotiz. Niemand hat bisher quantifiziert, was passiert, wenn man mit diesen Daten tatsaechlich Analysen durchfuehrt. Die Kaskadenwirkung — ein kaputtes Feld kontaminiert vier von sieben Indikatoren — ist in der Literatur nicht beschrieben.

**Die Konsequenz ist politisch.** Wer illegal handelt, tut das unterhalb des Radars: bei Unterschwellenvergaben, bei muendlichen Absprachen, bei Nachtraegen. Decarolis und Kollegen zeigen in einer vielzitierten NBER-Studie, dass Manipulation vor allem bei Preisanpassungen nach Zuschlag stattfindet — in TED-Ausschreibungsdaten per Design unsichtbar. Die Datenbank, die Kontrolle ermoeglichen soll, erfasst systematisch den falschen Zeitpunkt. Sie dokumentiert die Ausschreibung, nicht die Ausfuehrung.

Kein Journalist, kein Rechnungshof, kein Wettbewerber kann mit TED-Rohdaten arbeiten, ohne vorher Wochen in Bereinigung zu investieren. Und selbst dann fehlen zentrale Informationen: Der Schaetzwert ist nur bei 14 Prozent der Auftraege vorhanden. Not- und Dringlichkeitsvergaben sind nicht systematisch gekennzeichnet. Was nach dem Zuschlag passiert, bleibt unsichtbar. Die gesamte Unterschwellenvergabe — in Deutschland gibt es keine bundesweite historische Datenquelle fuer den Zeitraum 2018 bis 2023 — liegt ausserhalb des Radars.

**Die Loesungen sind nicht kompliziert.** Eingabevalidierung (kein Bauauftrag fuer 0,01 Euro akzeptieren). Eindeutige Organisationskennziffern (wie im Finanzsektor laengst ueblich). Pflichtnutzung des Unpublished-Flags statt Platzhalter-Eingabe. Integration der Unterschwellendaten. Frankreich, Italien und Spanien machen vor, dass es geht. Ihre Plattformen lassen keinen Unsinn durch. Deutschland koennte das auch — wenn jemand die Software aendert und die Vergabestellen schult, dass "kein Wert" keine Schande ist, aber "0,01 Euro" ein Problem.

---

### Methodik

Diese Analyse basiert auf 115.494 TED-Eintraegen (Contract Award Notices) fuer den CPV-Sektor 45 (Bauarbeiten), Deutschland, 2018–2023. Zusaetzlich wurden 65.823 Eintraege aus dem Datenservice Oeffentlicher Einkauf (14 Monate, 2023–2024) sowie Stichproben aus drei EU-Vergleichslaendern (je 50 TED-XML-Dokumente fuer Frankreich, Italien, Spanien) herangezogen. Die statistische Haertung umfasste Monte-Carlo-Simulationen, Bonferroni-Korrektur fuer Mehrfachvergleiche, Propensity-Score-Matching, Coarsened Exact Matching und Fisher-Exakt-Tests. Branchenvergleiche decken 42 CPV-Divisionen ab (Chi²-Test, Cramer's V). Alle Analyseschritte, Code und Datenbereinigungsverfahren sind Open Source dokumentiert.
