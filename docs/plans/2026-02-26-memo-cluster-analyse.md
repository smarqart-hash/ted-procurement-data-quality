# Was uns 98.563 Bauvergaben ueber den deutschen Staat verraten

**Memo — Februar 2026**
**Projekt OSINT Vergabe, Stufe 1: Desk Research**

---

Es gibt eine Ueberzeugung, die sich durch saemtliche Compliance-Abteilungen dieser Republik zieht: Oeffentliche Vergaben oberhalb des EU-Schwellenwerts sind sauber, weil transparent. 5,35 Millionen Euro fuer einen Bauauftrag — das laeuft ueber TED, das EU-weite Amtsblatt, mit festen Fristen, offenen Verfahren, dokumentierter Bewertung. Die Daten sind oeffentlich. Die Regeln sind klar.

Wir haben uns diese Ueberzeugung genauer angesehen. Nicht mit investigativer Recherche, nicht mit Insiderwissen — sondern ausschliesslich mit den Daten, die die EU selbst veroeffentlicht. 98.563 deutsche Bauvergaben (CPV 45) aus den Jahren 2018 bis 2023, bewertet mit sieben statistischen Indikatoren. Das Ergebnis ist ein Integritaets-Index, der misst, wie viele Auffaelligkeiten sich in einer einzelnen Vergabe haeufen — kein Urteil, keine Anklage, nur Statistik.

Was wir gefunden haben, ist instruktiver als jeder Compliance-Bericht.

## Das Vorgehen: Sieben Fragen an jeden Auftrag

Unser Scoring-System stellt jeder Vergabe sieben Fragen, die alle aus der akademischen Literatur zu Vergabeintegritaet stammen (Fazekas/Kocsis 2020, Decarolis 2022):

1. **Gab es nur einen Bieter?** Ein offenes Verfahren mit einem einzigen Angebot — das ist wie eine Auktion, bei der nur eine Person die Hand hebt.
2. **War die Frist auffaellig kurz?** Wer die Frist eng setzt, schraenkt den Wettbewerb ein.
3. **Wie transparent war das Verfahren?** Von offen (OPE) bis Direktvergabe (AWP) — eine Skala der Sichtbarkeit.
4. **Gewinnt immer derselbe?** Repeat Winners sind nicht per se verdaechtig, aber in Kombination mit anderen Faktoren ein Signal.
5. **Stimmt der Preis?** Weicht der Auftragswert stark vom CPV-Median ab, ist das erklaerungsbeduerftig.
6. **Wurde gestückelt?** Mehrere kleine Vergaben desselben Buyers in kurzem Zeitraum, die zusammen verdaechtig nah am Schwellenwert liegen.
7. **Gab es Vertragsnachtraege?** Modifikationen nach Zuschlag koennen nachtraegliche Preisanpassungen verschleiern.

Jeder Indikator produziert einen Wert zwischen 0 und 1. Der Index ist der Durchschnitt der verfuegbaren Indikatoren — gleichgewichtet, wie im DIGIWHIST-Framework der EU. Kein Machine Learning, kein Black-Box-Modell. Vollstaendig reproduzierbar.

**Entscheidend ist, was wir _nicht_ tun:** Wir sagen nicht, dass ein hoher Score auf Fehlverhalten hinweist. Der Score misst Indikatorendichte — statistische Auffaelligkeit, nicht Schuld.

## Die drei ueberraschenden Befunde

### 1. Die Anomalie im offenen Verfahren (2.755 Faelle)

Das offene Verfahren (OPE) ist die transparenteste Vergabeform. 90,6% aller deutschen Bauvergaben laufen so. Der durchschnittliche Score liegt bei 0,224 — erwartbar niedrig.

Aber 2.755 offene Verfahren landen im obersten 5-Prozent-Bereich des Scores. Das ist bemerkenswert: Maximale Transparenz, aber trotzdem keine normale Statistik.

Die Treiber-Analyse zeigt, was diese Faelle antreibt: **Preisanomalie** ist 3,9-fach erhoehrt gegenueber dem OPE-Durchschnitt, gefolgt von Single Bidder (1,6x) und Repeat Winner (1,6x). Das Muster: Ein offenes Verfahren wird korrekt durchgefuehrt — aber es kommt nur ein Bieter, und der Preis weicht stark vom ueblichen ab. In der Literatur heisst das "tailored specifications" (Fazekas 2016): Die Ausschreibung ist formal offen, aber faktisch auf einen Bieter zugeschnitten.

**Investigativ ist das der wertvollste Cluster.** Bei nicht-offenen Verfahren (Verhandlung, Direktvergabe) erwartet man hohe Scores — die Verfahrensart selbst treibt den Indikator. Bei offenen Verfahren gibt es keine solche Erklaerung. Jeder einzelne dieser 2.755 Faelle verdient einen zweiten Blick.

### 2. Das Bundesbank-Paradox (oder: warum Kontext alles ist)

Die Deutsche Bundesbank (Beschaffungszentrum) hat einen mittleren Score von 0,495 — mehr als doppelt so hoch wie der Durchschnitt. 75% ihrer Vergaben laufen als Verhandlungsverfahren ohne Bekanntmachung. Ein Supplier (KAEFER Construction) hat 41 Zuschlaege.

Auf den ersten Blick sieht das dramatisch aus. Auf den zweiten ist es lehrreich: Die Bundesbank baut Tresore und Rechenzentren. Auftragnehmer brauchen Sicherheitsueberprüfungen. Das Vergaberecht erlaubt ausdruecklich nicht-offene Verfahren bei sicherheitsrelevanter Infrastruktur. Der hohe Score ist korrekt berechnet — aber kein Befund, sondern eine Eigenschaft des Sektors.

**Das allgemeine Learning:** Sicherheitsbehoerden (BKA, Bundeswehr, Bundesbank) werden systematisch hoeher scoren. Jedes Dashboard, das diese Daten zeigt, braucht Branchenkontext als erklaerende Variable — sonst produziert es Schlagzeilen ueber Behoerden, die sich an das Gesetz halten.

### 3. Die 862-Euro-Luecke (Splitting)

388 Splitting-Cluster haben wir identifiziert — Gruppen von Vergaben desselben Buyers in der gleichen CPV-Kategorie innerhalb von 60 Tagen, deren Summe verdaechtig nah am EU-Schwellenwert liegt.

Der Spitzenreiter: Die ABD Suedbayern (Dienststelle Regensburg) mit zwei Vergaben, die zusammen 5.350.862 Euro ergeben — bei einem Schwellenwert von 5.350.000 Euro. Differenz: 862 Euro. Das ist 0,016 Promille.

Natuerlich kann das Zufall sein. Aber die Top-10-Cluster liegen alle innerhalb von 0,7% des Schwellenwerts. Das ist statistisch ungewoehnlich, denn bei zufaelliger Verteilung sollten die Werte gleichmaessig um den Schwellenwert streuen. Die Konzentration knapp darueber deutet darauf hin, dass der Schwellenwert bei der Auftragsbemessung eine Rolle spielt — was exakt der Mechanismus ist, den die akademische Literatur als "Bunching" beschreibt.

## Was wir noch nicht wissen (und wohin es weitergeht)

**Mit denselben Daten, sofort machbar:**
- Die 432 auffaelligen Buyer-Supplier-Paare als Netzwerk-Graph visualisieren — wer kauft wiederholt bei wem, und gibt es Cluster?
- Die regionalen Unterschiede vertiefen: Bremen hat den hoechsten Mean-Score (0,287), Brandenburg den niedrigsten (0,217). 30% Differenz — liegt das an der Branchenstruktur oder an der Vergabepraxis?
- Die Top-50 OPE-Anomalien einzeln pruefen: Welche haben tatsaechlich unplausible Preise, welche sind Datenartefakte?

**Mit externen Daten (Stufe 2):**
- Handelsregister-Abgleich fuer die Top-Paare: Gibt es personelle Verflechtungen zwischen Buyer und Supplier?
- Ausschreibungstexte via TED API: Sind die Leistungsbeschreibungen verdaechtig aehnlich (Copy-Paste-Specs)?
- EU-Vergleich: Wie scoren deutsche Bauauftraege im Vergleich zu Frankreich, Italien, Polen?

**Einzelfaelle (Stufe 3):**
- IFG-Anfragen fuer die interessantesten Cluster
- Unterschwellige Vergaben als Kontrollgruppe — dort, wo die Transparenz endet, beginnt das eigentliche Risiko

## Learnings fuer andere Sektoren

Die Methodik ist nicht auf Bauvergaben beschraenkt. CPV 45 war unser Pilotfall, weil die Literatur dort das hoechste Risikopotenzial verortet. Aber die sieben Indikatoren funktionieren fuer jede CPV-Kategorie. Drei Erkenntnisse, die sich uebertragen lassen:

**Erstens: Die Datenqualitaet bestimmt die Analysemoeglichkeiten.** Unser staerkster Indikator (Preisanomalie) basiert auf dem Auftragswert — aber 16% der Records haben keinen, und einige haben 0,01 EUR. Wer diese Daten analysiert, muss zuerst ihre Luecken verstehen. Unsere EDA mit 9 Visualisierungen war keine Fingeruebung, sondern Voraussetzung fuer jede Interpretation.

**Zweitens: Entity Resolution ist unverzichtbar.** "KAEFER Construction GmbH" und "Kaefer Construction GmbH" sind offensichtlich dieselbe Firma. Ohne Fuzzy-Matching (wir nutzen rapidfuzz mit Schwellenwert 85) haetten wir 39% der Buyer- und Supplier-Identitaeten nicht zusammengefuehrt. Die Repeat-Winner-Analyse waere wertlos.

**Drittens: Baseline vor Befund.** Wir normalisieren jeden Indikator innerhalb von Halbjahres-Kohorten, damit COVID-bedingte Vergaben (2020-2021) nicht als Anomalien fehlklassifiziert werden. Ohne Temporal-Baseline haetten wir 53% mehr Faelle im Top-Dezil fuer 2020 gemeldet — alles davon erklaerbar durch Pandemiebedingungen, nicht durch Fehlverhalten.

## Die 197-Milliarden-Euro-Perspektive

Unser Datensatz umfasst Vergaben im Gesamtvolumen von 197,2 Milliarden Euro. Das obere Dezil (die 10% auffaelligsten Vergaben) repraesentiert 23,1 Milliarden — 11,7% des Volumens. Leicht ueberproportional, aber nicht dramatisch. Die auffaelligen Vergaben sind nicht systematisch die groessten.

Was diese Analyse zeigt: Man braucht weder Insiderwissen noch geheime Dokumente, um interessante Fragen an die oeffentliche Auftragsvergabe zu stellen. Man braucht Daten, die die EU ohnehin veroeffentlicht, sieben gut kalibrierte statistische Fragen und die Disziplin, zwischen Auffaelligkeit und Befund zu unterscheiden.

Die Daten reden. Man muss ihnen nur die richtigen Fragen stellen — und aufhoeren, Antworten zu hoeren, wo nur Hinweise stehen.

---

*Methodik: Scoring v1.1.0, 7 Indikatoren (Gleichgewichtung 1/7), Entity Resolution via rapidfuzz, Temporal-Baseline (Halbjahres-Kohorten). Datenbasis: TED CSV (CC BY 4.0), 98.563 Records nach Aggregation auf Notice-Ebene. Alle Befunde sind statistische Auffaelligkeiten — keine Tatsachenbehauptungen ueber Fehlverhalten. Code und Doku: github.com/[repo].*
