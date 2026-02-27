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

Haetten wir die Ergebnisse ungeprüft veroeffentlicht, haetten wir fast ausschliesslich falschen Alarm geschlagen.

---

### In Frankreich gibt es das Problem nicht

Die naheliegende Frage: Ist das ueberall so? Wir haben Stichproben aus Frankreich, Italien und Spanien gezogen. Ergebnis: null Platzhalter. In keinem der drei Laender.

Der Grund ist nicht bessere Arbeitsmoral. Es ist bessere Software. Die franzoesische Meldeplattform BOAMP, die italienische ANAC, die spanische PLACE — sie alle lassen das Preisfeld entweder leer oder erzwingen einen plausiblen Wert. Nur die deutschen Plattformen akzeptieren 0,01 Euro fuer einen Millionenauftrag.

Alle vier Laender arbeiten unter derselben EU-Richtlinie. Alle haben dieselbe gesetzliche Ausnahme, die es erlaubt, den Auftragswert aus Geschaeftsinteressen zurueckzuhalten (Art. 50 Abs. 4 der EU-Vergaberichtlinie). Aber dort, wo andere Laender "kein Wert angegeben" melden, meldet Deutschland "0,01 Euro". Das eine ist ehrlich. Das andere ist ein Gift fuer jede statistische Analyse.

---

### Neue Software, altes Problem

2023 hat die EU ein neues Datenformat eingefuehrt: eForms. Modernere Formulare, strukturiertere Daten, mehr Pflichtfelder. Die Hoffnung: Das Problem loest sich von selbst.

Wir haben 14 Monate Daten aus dem deutschen Datenservice Oeffentlicher Einkauf (DOeE) analysiert — dem System, das seit Oktober 2023 im neuen Format arbeitet. Das Ergebnis: Die Platzhalter-Rate steigt. Von 1,7 Prozent im November 2023 auf 14,4 Prozent im Dezember 2024. Knapp ein Prozentpunkt mehr pro Monat.

Neue Software, gleiches Verhalten. Das Problem sitzt tiefer als im Formular.

---

### Eine kaputte Zahl vergiftet vier Messungen

Warum sind Platzhalter-Werte nicht einfach nur aergerlich, sondern wirklich schaedlich?

Weil sie sich fortpflanzen. Wer die Integritaet oeffentlicher Vergaben systematisch pruefen will, braucht Kennzahlen: Liegt der Zuschlagspreis im erwartbaren Rahmen? Wurden Auftraege kuenstlich gestueckelt, um unter der Ausschreibungspflicht zu bleiben? Arbeitet ein Auftraggeber systematisch mit dem immer gleichen Auftragnehmer?

Vier von sieben solcher Kennzahlen, die in der Forschung etabliert sind, brauchen den Auftragswert als Eingabe. Ist der Wert falsch, sind die Kennzahlen falsch. Wir haben das an einem konkreten Fall durchgerechnet: Der Effekt von Bietergemeinschaften auf die Wettbewerbsintensitaet — eine vergabepolitisch relevante Frage — aendert sich um 27 bis 42 Prozent, je nachdem ob man die Platzhalter einbezieht oder nicht.

Das Ergebnis bleibt in der Tendenz gleich. Aber die Groesse des Effekts verschiebt sich erheblich. Wer auf Basis dieser Daten politische Empfehlungen ausspricht, arbeitet mit verzerrtem Material.

---

### Gleiche Firma, zwanzig Namen

Es gibt noch ein zweites Problem, das weniger auffaellt, aber genauso schaedlich ist: TED hat keine eindeutigen Identifikatoren fuer Organisationen.

Dieselbe Behoerde erscheint unter vier verschiedenen Schreibweisen. Dasselbe Bauunternehmen unter drei. In unseren Daten sind 39 Prozent aller Auftraggeber-Eintraege Duplikate. Bei den Auftragnehmern sind es 40 Prozent.

Was das praktisch bedeutet: Wer wissen will, ob eine Stadt immer an dieselbe Firma vergibt, kann das mit den Rohdaten nicht zuverlaessig beantworten. Die Paare sind ueber verschiedene Namensvarianten verstreut. Es braucht aufwaendige Bereinigung — sogenannte Entity Resolution —, bevor man ueberhaupt anfangen kann, Fragen zu stellen.

Im Finanzsektor gibt es fuer genau dieses Problem die LEI — eine weltweit eindeutige Kennziffer fuer jede Organisation. Im oeffentlichen Vergabewesen gibt es das nicht.

---

### Was man trotzdem findet, wenn man gruendlich arbeitet

Nach Bereinigung der Daten — Platzhalter gefiltert, Duplikate zusammengefuehrt, 9 Hypothesen statistisch gehaertet — zeigt sich ein unauffaelliges Bild.

Das deutsche Vergabesystem fuer Bauleistungen funktioniert im Wesentlichen. Kein Splitting (weniger als per Zufall erwartet). Keine regionalen Ausreisser (die statistisch halten). Offene Verfahren — 91 Prozent aller Vergaben — ziehen im Schnitt sechs Angebote an. Die Single-Bidder-Rate liegt bei 11,5 Prozent, weit unter dem EU-Durchschnitt von etwa 30 Prozent.

Zwei Befunde verdienen Aufmerksamkeit:

**Bietergemeinschaften und Wettbewerb.** Wenn sich mehrere Firmen zu einer Bietergemeinschaft zusammenschliessen, gibt es im Schnitt weniger Angebote. Auf den ersten Blick ein grosser Effekt: fast zwei Angebote weniger als bei Einzelbietern. Aber nach statistischer Kontrolle — mit drei verschiedenen Matching-Methoden — schrumpft der Unterschied auf weniger als ein Angebot. Der Grund: Bietergemeinschaften bilden sich vor allem bei Grossauftraegen ueber eine Million Euro, wo ohnehin weniger Firmen konkurrieren koennen. Neun von zehn Bietergemeinschaften konzentrieren sich im obersten Viertel der Auftragswerte. Es ist nicht die Bietergemeinschaft, die den Wettbewerb reduziert — es ist die Komplexitaet des Auftrags.

**Vergabekriterien und Scheineffekte.** Ob ein Auftraggeber rein nach Preis oder nach dem "wirtschaftlichsten Angebot" vergibt, sieht auf den ersten Blick aus wie ein Wettbewerbstreiber: Preisvergaben ziehen mehr Bieter an. Nach Kontrolle fuer Auftragsmerkmale: kein Effekt mehr. Die Kriterienwahl haengt davon ab, was ausgeschrieben wird. Komplexere Projekte bekommen qualitative Kriterien und ziehen weniger Bieter an — nicht wegen der Kriterien, sondern wegen der Komplexitaet.

---

### Was das fuer die Vergabepolitik bedeutet

Deutschland hat kein Integritaetsproblem bei Grossbauauftraegen — jedenfalls keines, das in den verfuegbaren Daten sichtbar waere. Wer illegal handelt, tut das unterhalb des Radars: bei Unterschwellenvergaben, bei muendlichen Absprachen, bei Nachtraegen, die in TED nur als Fussnote erscheinen.

Was Deutschland hat, ist ein Transparenzproblem. Das Instrument, das Kontrolle ermoeglichen soll, liefert Daten, die ohne erheblichen Aufwand nicht nutzbar sind. Kein Journalist, kein Rechnungshof, kein Wettbewerber kann mit TED-Rohdaten arbeiten, ohne vorher Wochen in Bereinigung zu investieren. Und selbst dann fehlen zentrale Informationen: Der Schaetzwert ist nur bei 14 Prozent der Auftraege vorhanden. Not- und Dringlichkeitsvergaben sind nicht systematisch gekennzeichnet. Was nach dem Zuschlag passiert, bleibt unsichtbar.

Die Loesungen sind nicht kompliziert: Eingabevalidierung (kein Bauauftrag fuer 0,01 Euro akzeptieren), eindeutige Organisationskennziffern (wie im Finanzsektor laengst ueblich), und die Integration der seit 2023 verfuegbaren Unterschwellendaten.

Frankreich, Italien und Spanien machen vor, dass es geht. Ihre Plattformen lassen keinen Unsinn durch. Deutschland koennte das auch — wenn jemand die Software aendert.

---

### Methodik

Diese Analyse basiert auf 115.494 TED-Eintraegen (Contract Award Notices) fuer den CPV-Sektor 45 (Bauarbeiten), Deutschland, 2018–2023. Zusaetzlich wurden 156.619 Eintraege aus dem Datenservice Oeffentlicher Einkauf (14 Monate, 2023–2024) als Upstream-Validierung herangezogen. Die statistische Haertung umfasste Monte-Carlo-Simulationen, Bonferroni-Korrektur fuer Mehrfachvergleiche, Propensity-Score-Matching und Coarsened Exact Matching. Alle Analyseschritte, Code und Datenbereinigungsverfahren sind Open Source dokumentiert.
