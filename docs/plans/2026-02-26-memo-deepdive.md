# Der Preis-Indikator luegt. Und Bremen hat ein Muster.

**Memo — Februar 2026**
**Projekt OSINT Vergabe, Stufe 1: Deepdive**

---

Im ersten Memo haben wir drei Auffaelligkeiten beschrieben: offene Verfahren mit abnormalen Preisen, das Bundesbank-Paradox, die 862-Euro-Luecke. Das war die Vogelperspektive. Jetzt sind wir naeher rangegangen — fuenf Vertiefungen, alle mit denselben Daten, keiner externen Quelle. Was dabei herausgekommen ist, aendert die Bewertung in einem zentralen Punkt.

## 1. 92% der Top-Anomalien sind Muell

Das ist der wichtigste Befund dieses Deepdive, und er ist unangenehm.

Wir haben die 50 hoechstbewerteten OPE-Anomalien einzeln geprueft — die Faelle, die unser Scoring-System als investigativ wertvollste Cluster identifiziert hatte. Ergebnis: **46 von 50 sind Datenartefakte.** Kein einziger dieser Spitzenwerte ist ein echter Befund.

Der Mechanismus ist banal: TED erfasst in vielen Bekanntmachungen den Auftragswert als 0,01 EUR. Das ist ein Platzhalter, kein Preis. Aber unser Preisanomalie-Indikator (Ind 5) sieht eine Abweichung vom CPV-Median um den Faktor 500.000 — und bewertet das als extreme Auffaelligkeit. Alle 46 Artefakte haben VALUE_EURO = 0,01. Alle werden durch denselben Mechanismus nach oben gespuelt.

Unter den 50 Top-Anomalien sind genau drei plausible Faelle:

| ID | Score | Auftragswert | Treiber |
|---|---|---|---|
| 2023406373 | 0,500 | 1,75 Mio EUR | Einzelbieter |
| 2021344778 | 0,497 | 385.560 EUR | Repeat Winner |
| 2021237465 | 0,495 | 226.087 EUR | Repeat Winner |

Drei von fuenfzig. Das ist eine Trefferquote von 6%.

**Was das bedeutet:** Der Preisanomalie-Indikator ist in seiner jetzigen Form nicht fuer die Spitze des Rankings geeignet. Er funktioniert im Mittelfeld — dort, wo Preisabweichungen tatsaechlich auf ueberhoeghte Auftragswerte hindeuten. Aber er versagt an den Extremen, weil er Platzhalter-Werte nicht von echten Preisen unterscheiden kann. Jede Darstellung der Top-Anomalien ohne Filter auf VALUE_EURO >= 100 EUR ist irrefuehrend.

**Lead:** Filter implementieren. VALUE_EURO < 100 als Platzhalter flaggen. Ind 5 nur berechnen, wenn ein plausibler Preis vorliegt. Dann die Top-50 nochmal laufen lassen.

## 2. Bremen baut teuer, nicht intransparent

Im ersten Memo hatten wir die Frage aufgeworfen: Bremen hat den hoechsten Mean-Score aller Bundeslaender (0,287). Brandenburg den niedrigsten (0,217). 30% Differenz. Strukturell oder verhaltensbedingt?

Jetzt haben wir die Antwort. Sie besteht aus zwei Teilen.

**Teil 1: Es liegt nicht am Verfahren.** Bremen vergab 95% seiner Bauauftraege als offene Verfahren (OPE) — mehr als der Bundesdurchschnitt. Im kontrollierten Vergleich, bei dem wir nur OPE-Verfahren vergleichen, bleibt Bremen auf Platz 1: Mean-Score 0,279 (gesamt: 0,287). Die Differenz von 0,008 Punkten — das sind die 5% nicht-offener Verfahren. Der Rest ist kein Verfahrensart-Effekt.

**Teil 2: Es liegt am Preis.** Die Indikator-Dekomposition zeigt: Bremens Preisanomalie-Score betraegt 0,637 — mehr als doppelt so hoch wie der Bundesdurchschnitt (~0,25). Kein anderer Indikator weicht so stark ab. Die anderen sechs Indikatoren liegen im normalen Bereich.

| Indikator | Bremen | Bundesdurchschnitt | Faktor |
|---|---|---|---|
| **Preisanomalie (Ind 5)** | **0,637** | **~0,250** | **2,5x** |
| Single Bidder (Ind 1) | 0,490 | 0,480 | 1,0x |
| Repeat Winner (Ind 4) | 0,480 | 0,470 | 1,0x |
| Kurze Fristen (Ind 2) | 0,443 | 0,450 | 1,0x |

Bremen hat also kein Transparenzproblem und kein Wettbewerbsproblem. Bremen hat ein Preisproblem. Die Auftragswerte weichen staerker vom CPV-Median ab als in jedem anderen Bundesland.

Moegliche Erklaerungen — und keine davon ist harmlos:
- Der Bremer Baumarkt ist klein. Wenige Anbieter, hoehere Preise. Das waere Marktstruktur, kein Vergabeversagen.
- Immobilien Bremen (der dominante Auftraggeber, zweimal in den Top-5 durch Schreibweisen-Varianten) hat systematisch hoehere Auftragswerte als vergleichbare Landesbetriebe. Das waere eine Frage wert.
- Oder die Platzhalter-Problematik von Befund 1 schlaegt auch hier zu: Wenn Bremer Bekanntmachungen ueberproportional oft VALUE_EURO = 0,01 melden, waere der gesamte Preis-Effekt ein Datenproblem.

**Lead:** Drei Pruefschritte. Erstens: Wie viele Bremer Records haben VALUE_EURO < 100? Wenn ueberproportional viele, ist der Befund ein Artefakt. Zweitens: Immobilien Bremen isoliert analysieren — was treibt deren Preisanomalie? Drittens: Bremer Auftragswerte mit vergleichbaren Landesbaubetrieben (BLB NRW, SIB Sachsen) benchmarken.

## 3. Muenchens stille Netzwerke

Wir haben die 626 auffaelligen Buyer-Supplier-Paare als Netzwerk visualisiert. Die Erwartung war: Die Bundesbank dominiert (wie im Cluster-Report). Die Realitaet ist interessanter.

**Der groesste Hub ist nicht die Bundesbank. Es ist das Baureferat der Landeshauptstadt Muenchen** — mit 28 verschiedenen Supplier-Beziehungen in den Top-100-Paaren. Dahinter: Leipzig (15 Supplier), erst dann die Bundesbank (14).

Das Netzwerk hat eine Modularitaet von 0,820 — ungewoehnlich hoch. Das bedeutet: Die Buyer-Supplier-Beziehungen sind in klar getrennten Clustern organisiert. Es gibt kaum Querverbindungen. Jeder Buyer hat sein eigenes Supplier-Netzwerk, und diese Netzwerke ueberlappen sich fast nicht.

Investigativ ist das ein gemischtes Signal. Einerseits: Keine uebergreifenden Kartell-Muster sichtbar. Andererseits: Hohe Modularitaet kann auch bedeuten, dass regionale Maerkte abgeschottet sind — dass es lokale Oligopole gibt, die so stabil sind, dass sie keine Verbindung zueinander brauchen.

Ein Supplier sticht heraus: **Siemens AG** taucht bei drei verschiedenen Buyern auf — das ist fuer einen Konzern dieser Groesse wenig. Aber "Siemens AG" und "Siemens AG Smart Infrastruktur" sind in unserer Entity Resolution noch nicht zusammengefuehrt. Die tatsaechliche Praesenz ist wahrscheinlich hoeher. Ein Fall, bei dem die Fuzzy-Matching-Schwelle (85%) zu konservativ sein koennte.

**Lead:** Muenchen Baureferat vertiefen — 28 Supplier-Beziehungen sind ungewoehnlich viele fuer einen einzigen Auftraggeber. Welche Supplier tauchen wiederholt auf, und mit welchen Scores? Siemens-Entity-Resolution pruefen: Wie viele Varianten gibt es, was aendert sich bei Zusammenfuehrung?

## 4. Wer ploetzlich anders einkauft

1.908 Buyer zeigen Score-Spruenge zwischen aufeinanderfolgenden Halbjahren. Fast die Haelfte (872) faellt in COVID-Perioden — erwartbar, da Pandemiebedingungen die Vergabepraxis veraendert haben.

Die 446 Non-COVID-Shifts mit einem Delta > 0,1 sind die interessante Gruppe. Zwei Beispiele:

**Stadt Frankfurt, Gruenflaechenamt:** Score-Sprung von 0,083 auf 0,436 zwischen 2022-H2 und 2023-H1. Delta: +0,353. Keine COVID-Erklaerung. Ein Amt, das von unauffaellig auf deutlich auffaellig springt — das kann Personalwechsel sein, neue Rahmenvertraege, oder eine veraenderte Vergabepraxis.

**Amt Parchimer Umland:** Score-Rueckgang von 0,413 auf 0,000 zwischen 2023-H1 und 2023-H2. Delta: -0,413. Vollstaendige Normalisierung innerhalb eines halben Jahres. Entweder ein Datenproblem (zu wenige Vergaben im zweiten Halbjahr) oder ein tatsaechlicher Praxiswechsel.

**Was Score-Shifts _nicht_ sind:** Ein Beweis fuer irgendetwas. Sie sind ein Aufmerksamkeitssignal. Ein Buyer, dessen Vergabepraxis sich abrupt aendert, verdient einen zweiten Blick — nicht, weil etwas falsch sein muss, sondern weil Stabilitaet in der Vergabepraxis der Normalfall ist und Brueche erklaerungsbeduerftig sind.

**Lead:** Top-20 Non-COVID-Shifts mit Delta > 0,2 als priorisierte Liste fuer Stufe 2. Fuer jeden: Anzahl Vergaben pro Halbjahr pruefen (sind es genug fuer einen belastbaren Mean?), dann Vergabeakten via IFG anfragen, wenn der Shift auf ausreichender Datenbasis steht.

## 5. 30 Auftraggeber mit nur einem Lieferanten

Der Herfindahl-Hirschman-Index (HHI) misst, wie konzentriert das Supplier-Portfolio eines Buyers ist. 1,0 bedeutet: Das gesamte Volumen geht an einen einzigen Supplier. 0,2 waere gleichmaessige Verteilung auf fuenf.

Von 1.878 Buyern mit mindestens 10 Vergaben haben 30 einen HHI von exakt 1,0 — vollstaendige Konzentration auf einen Supplier. Das klingt alarmierend. Ist es das?

Der Fall GESOBAU AG zeigt, warum Vorsicht geboten ist: 157 Vergaben, 98 verschiedene Supplier — aber das gesamte Volumen entfaellt auf Ludwig Freytag GmbH. Die restlichen 97 Supplier teilen sich 0% des Volumens. Das Muster ist typisch fuer Generalunternehmer-Modelle: Ein Hauptauftragnehmer bekommt den Zuschlag, die Gewerke gehen an Subunternehmer, die in den TED-Daten als separate Vergaben erscheinen, aber kein signifikantes Volumen tragen.

Der Median-HHI liegt bei 0,130 — das ist ein grundsaetzlich wettbewerblicher Markt. Die interessanten Faelle liegen nicht bei HHI = 1,0 (dort sind zu viele Erklaerungen moeglich), sondern bei HHI = 0,5 bis 0,8: Buyer, die formal Wettbewerb zulassen, bei denen aber ein Supplier immer gewinnt. 119 Buyer fallen in diese Kategorie.

**Lead:** Die 119 Buyer mit HHI 0,5-0,8 mit dem Integrity Score kreuzen. Wo hoher HHI UND hoher Score zusammentreffen, hat der Buyer sowohl konzentrierte Vergabe als auch statistische Auffaelligkeiten. Das waere eine genuein neue Informationsebene — und die Grundlage fuer eine priorisierte Recherche-Liste.

## Was das fuer die Methodik bedeutet

Dieser Deepdive hat zwei zentrale Konsequenzen.

**Erstens: Der Preisanomalie-Indikator braucht einen Datenqualitaets-Filter.** Ohne ihn dominieren Platzhalter-Werte die Rankings. Das betrifft nicht nur die Top-50, sondern jede Analyse, die Ind 5 als Treiber identifiziert — einschliesslich des Bremen-Befunds. Bevor wir den Preis-Effekt in Bremen als echten Befund behandeln, muessen wir die Platzhalter-Hypothese ausschliessen.

**Zweitens: Die interessantesten Leads entstehen an Kreuzungen.** Kein einzelner Indikator, kein einzelnes Ranking erzaehlt die Geschichte. Aber Score-Shift + HHI > 0,5 + hoher Integrity Score — das ist ein Buyer, bei dem sich gleichzeitig die Praxis aendert, die Supplier-Konzentration hoch ist und mehrere Indikatoren ausschlagen. Davon gibt es nicht viele. Und genau deshalb sind sie interessant.

---

## Konkrete naechste Schritte

1. **VALUE_EURO-Filter implementieren** — Platzhalter (< 100 EUR) aus Ind 5 ausschliessen, Scoring v1.2
2. **Bremen-Platzhalter pruefen** — Anteil VALUE_EURO < 100 in Bremen vs. Bund
3. **Muenchen Baureferat vertiefen** — 28 Supplier-Beziehungen aufschluesseln
4. **Kreuzranking erstellen** — HHI > 0,5 AND Integrity Score > P90 AND Non-COVID-Shift > 0,1
5. **Siemens Entity Resolution** — Varianten zusammenfuehren, Auswirkung auf Netzwerk messen

---

*Methodik: Deepdive-Modul v1.0, 9 Funktionen (Netzwerk, Dekomposition, Validierung, Temporal-Shifts, HHI). Entity Resolution via Mapping-Dateien (rapidfuzz, threshold=85). Alle Visualisierungen reproduzierbar via scripts/analysis/deepdive.py. Datenbasis: TED CSV (CC BY 4.0), 98.563 Records. Alle Befunde sind statistische Auffaelligkeiten — keine Tatsachenbehauptungen.*
