# Methodik-Review: Wissenschaftliche Fundierung der Red-Flag-Indikatoren

**Datum**: 2026-02-25
**Reviewer**: Claude (Methodik-Review)
**Scope**: 9 Red-Flag-Indikatoren, Gewichtung, Composite Score, Schwellenwerte

---

## 1. Wissenschaftliche Basis der einzelnen Indikatoren

### [MR-01] Single Bidder — stark belegt
- **Severity**: LOW (kein Handlungsbedarf bei der Indikator-Auswahl)
- **Problem**: Keines. Dies ist der am besten validierte Indikator in der gesamten Literatur.
- **Evidenz**: Fazekas & Kocsis (2020, *British Journal of Political Science*) validieren Single Bidding als Kern-Proxy fuer Korruptionsrisiko anhand von 2,8 Mio. Vertraegen in 28 EU-Laendern. Der CRI (Corruption Risk Index) von DIGIWHIST nutzt Single Bidding als primaere Outcome-Variable. Abdou et al. (IMF WP/2022/094) bestaetigen, dass jede zusaetzliche Red Flag zu 1-5% Preiserhoehung fuehrt — Single Bidding ist der staerkste Praediktor. Decarolis & Giorgiantonio (2022, *EPJ Data Science*) verwenden Single Bidding als abhaengige Variable in ML-Modellen.
- **Empfehlung**: Beibehalten. Einzige Anpassung: CPV-spezifische Normalisierung (siehe MR-09).

### [MR-02] Kurze Fristen — gut belegt
- **Severity**: LOW
- **Problem**: Keines grundsaetzlich, aber die Operationalisierung "Abweichung vom CPV-Median" ist eine sinnvolle Eigenentwicklung, die ueber den Standard hinausgeht.
- **Evidenz**: Fazekas & Kocsis (2020) listen "very brief advertisement period" als eine der Kern-Red-Flags im CRI. Decarolis & Giorgiantonio (2022) identifizieren die Einhaltung der Mindestfristen als einen der effektivsten Praediktoren in italienischen Strassenbau-Vertraegen. Katona & Fazekas (2024) nutzen "submission period length" als traditionellen Risikoindikator in ihrem Text-Mining-Modell fuer ungarische Ausschreibungen. Die EU-Vergaberichtlinien 2014/24/EU definieren gesetzliche Mindestfristen, deren Unterschreitung per se ein Regelbruch ist.
- **Empfehlung**: Beibehalten. Zusaetzlich zur CPV-Median-Abweichung auch den Abstand zu den gesetzlichen Mindestfristen pruefen (haerteres Signal).

### [MR-03] Verfahrenswechsel — gut belegt
- **Severity**: MEDIUM
- **Problem**: Die Operationalisierung `procedure_type != 'open'` ist zu pauschal. Nicht jedes nicht-offene Verfahren ist korrupt — es gibt legitime Gruende fuer Verhandlungsverfahren (z.B. Dringlichkeit, technische Spezifitaet).
- **Evidenz**: Fazekas & Kocsis (2020) listen "restricted procedure" als CRI-Komponente und unterscheiden explizit zwischen verschiedenen nicht-offenen Verfahrensarten und deren Risikoprofil. Die DIGIWHIST-Methodik differenziert zwischen "non-open procedure type" (mittleres Risiko) und "no call for tender published" (hohes Risiko). EU-Recht erlaubt nicht-offene Verfahren unter bestimmten Bedingungen (Art. 26-32 RL 2014/24/EU).
- **Empfehlung**: Differenziertes Scoring statt binaerer Flag: Offenes Verfahren = 0.0, Nicht-offenes Verfahren mit Bekanntmachung = 0.3, Verhandlungsverfahren ohne Bekanntmachung = 0.7, Direktvergabe = 1.0. Die aktuelle binaere Codierung ueberschaetzt das Risiko bei legitimen Verfahrensarten erheblich.

### [MR-04] Repeat Winner — maessig belegt
- **Severity**: MEDIUM
- **Problem**: Buyer-Supplier-Paar-Haeufigkeit ist ein anerkanntes Signal, aber ohne Normalisierung fuer Marktstruktur hochgradig verzerrend. In spezialisierten Maerkten (z.B. Brueckenbau, IT-Sicherheit) gibt es natuerliche Monopole.
- **Evidenz**: Fazekas & Kocsis (2020) nutzen "high dependence rate of contracting authorities on the same supplier" als Indikator. Die World Bank (Chen 2025) dokumentiert "predetermined winners" und "zombie bidders" als Korruptionsmuster. Wettbewerbsbehoerden (z.B. OECD) identifizieren repetitive Vergaben als Kollusionssignal. Jedoch: Regressionsmodelle zeigen, dass der Effekt stark markt- und sektorabhaengig ist.
- **Empfehlung**: Normalisierung nach Marktgroesse (Anzahl potentieller Bieter im CPV-Segment) ist zwingend erforderlich. Ohne Normalisierung produziert der Indikator systematisch False Positives in Nischenmaerkten.

### [MR-05] Preisanomalien — gut belegt
- **Severity**: MEDIUM
- **Problem**: Das Ratio `award_value / estimated_value` ist ein valider Ansatz, aber die Qualitaet des Indikators haengt vollstaendig von der Qualitaet der Schaetzwerte ab. In vielen Laendern sind estimated_values systematisch fehlerhaft oder strategisch gesetzt.
- **Evidenz**: Abdou et al. (IMF WP/2022/094) analysieren Price Differentials systematisch und finden signifikante Korrelation mit Korruptionsrisiko-Indikatoren. Die Einschraenkung: "price differentials can come from structural reasons, such as a limited number of potential suppliers." Die OCP Red Flags Guide (2024) listet Preisabweichungen als einen von 73 Indikatoren, empfiehlt aber immer Kontextualisierung. Decarolis & Giorgiantonio (2022) nutzen Preisanomalien als Feature in ML-Modellen, aber nie isoliert.
- **Empfehlung**: Zusaetzlich zum einfachen Ratio: (1) Z-Score innerhalb des CPV-Codes berechnen, (2) Award Values mit benachbarten Vertraegen vergleichen, (3) Ratio nur verwenden wenn estimated_value vorhanden und plausibel (nicht 0, nicht negativ, nicht exakt gleich award_value).

### [MR-06] Auftragssplitting — gut belegt
- **Severity**: MEDIUM
- **Problem**: Die Operationalisierung (gleicher Buyer + CPV, Summe > Schwellenwert) ist ein anerkannter Ansatz, aber die Clustering-Logik (Zeitfenster, CPV-Granularitaet) ist nicht trivial und kann zu False Positives fuehren.
- **Evidenz**: IACRC identifiziert Contract Splitting als eines der haeufigsten Betrugsschemen. Die OCP Red Flags Guide (2024) definiert "Multiple Awards Just Under Procurement Thresholds" als etablierten Indikator und gibt konkrete Berechnungsformeln. MRSC (2024) dokumentiert Bid-Splitting-Erkennung in der Praxis. Entscheidend ist der Abstand zum Schwellenwert: 1-2% unter dem Schwellenwert ist verdaechtiger als 20% darunter.
- **Empfehlung**: (1) Zeitfenster definieren (z.B. 12 Monate rollierend), (2) CPV-Granularitaet festlegen (3-Steller vs. 4-Steller), (3) Naehe zum Schwellenwert als Gewichtungsfaktor einbauen, nicht nur binaer ob Summe > Schwellenwert. (4) EU-Schwellenwerte nach Vergabeart (Bau/Liefer/Dienstleistung) differenzieren.

### [MR-07] Copy-Paste-Specs — experimentell
- **Severity**: HIGH
- **Problem**: Embedding-Similarity > 0.95 als Indikator fuer korrupte Spezifikationen ist wissenschaftlich nicht validiert. Es gibt keine peer-reviewed Studie, die Embedding-basierte Similarity als Korruptionsproxy in Vergabeunterlagen validiert hat.
- **Evidenz**: Katona & Fazekas (2024) nutzen Text Mining fuer Vergabetexte, aber mit klassischen NLP-Features (Lexical Diversity, Law References, Uniqueness Score) und NICHT mit Embedding-Similarity. Ihre Methode analysiert, ob Texte ungewoehnlich restriktive Bedingungen enthalten — nicht ob sie sich aehnlich sind. Die allgemeine NLP-Literatur kennt Embedding-Similarity fuer Plagiatserkennung, aber die Uebertragung auf Vergabetexte ist ungeprueft. Problem: Vergabeunterlagen fuer aehnliche Leistungen (z.B. Strassenmarkierung) sind ERWARTBAR aehnlich, weil sie auf denselben gesetzlichen Vorgaben und Normen basieren. Hohe Similarity ist in vielen Faellen voellig normal.
- **Empfehlung**: (1) Schwellenwert 0.95 ist willkuerlich und nicht evidenzbasiert — muss empirisch kalibriert werden. (2) CPV-spezifische Baseline-Similarity berechnen (was ist "normal" fuer diesen Leistungstyp?). (3) Besser: Katona & Fazekas' Ansatz uebernehmen und Textmerkmale wie Lexical Diversity, Spezifitaet der Anforderungen und ungewoehnliche Restriktionen messen. (4) Den Indikator als "experimentell" kennzeichnen und NICHT in den Composite Score aufnehmen, bis er validiert ist.

### [MR-08] Netzwerk-Cluster — experimentell
- **Severity**: HIGH
- **Problem**: Betweenness Centrality als alleinige Netzwerk-Metrik ist eine starke Vereinfachung. Die Literatur nutzt multiple Netzwerk-Metriken und interpretiert sie kontextabhaengig.
- **Evidenz**: Wachs et al. (2019, *International Journal of Data Science and Analytics*) nutzen Netzwerkanalyse fuer Korruptionsrisiko in Vergabemaerkten, verwenden aber multiple Metriken (Degree, Closeness, Betweenness, Community Detection). Fazekas & Toth (2023, World Bank Working Paper) analysieren Buyer-Supplier-Netzwerke in Bulgarien mit Netzwerk-Entropy, nicht nur Betweenness. Die Springer-Studie zu griechischen Vergabemaerkten nutzt Network Entropy und Conditional Network Entropy. Problem: Hohe Betweenness Centrality kann auch ein Zeichen fuer einen effizienten Generalunternehmer sein, nicht fuer Korruption.
- **Empfehlung**: (1) Mehrere Netzwerk-Metriken kombinieren (Degree, Betweenness, Community Detection). (2) Bipartite Netzwerk-Modellierung (Buyer-Supplier) statt unipartitem Graph. (3) Temporale Analyse (Netzwerk-Evolution ueber Zeit). (4) Wie bei MR-07: Als experimentell kennzeichnen und separat vom Kernscore ausweisen.

### [MR-09] Fehlende Felder — kontrovers
- **Severity**: HIGH
- **Problem**: Die Interpretation "Nullwerte = Korruptionssignal" ist methodisch problematisch. Fehlende Daten koennen auf schlechte Datenpflege, technische Probleme, unterschiedliche nationale Datenstandards oder tatsaechliche Intransparenz hindeuten.
- **Evidenz**: Die OECD-Methodik (2025) behandelt fehlende Daten als "Data Gap" und wertet sie negativ — aber auf Laenderebene, nicht auf Vertragsebene. Fazekas & Kocsis (2020) nutzen "no call for tender published" als Red Flag, was aber ein spezifisches fehlendes Feld ist (Bekanntmachung), nicht ein generischer Null-Zaehler. Die OCP Red Flags Guide (2024) empfiehlt, Datenqualitaet als separate Dimension zu messen, nicht als Korruptionsindikator. Problem: Ein OECD Working Paper (2025) dokumentiert, dass in Belgien "substantial data quality issues" zur Folge hatten, dass KI-basierte Analyse nicht moeglich war — die fehlenden Daten waren Ergebnis schlechter IT, nicht von Korruption.
- **Empfehlung**: (1) Generischen Null-Zaehler NICHT als Korruptionsindikator verwenden. (2) Stattdessen: Spezifische fehlende Felder pruefen, die aktiv verschleiert werden koennten (z.B. keine Bekanntmachung, kein geschaetzter Wert, kein Vergabezeitpunkt). (3) Datenqualitaet als separate Transparenz-Dimension fuehren, nicht in den Korruptionsscore mischen. (4) Regionale/nationale Datenstandards als Konfundierungsvariable beruecksichtigen.

---

## 2. Validitaet und bekannte Schwaechen

### [MR-10] Single Bidder bei Nischen-CPV
- **Severity**: CRITICAL
- **Problem**: Single Bidding ist in bestimmten CPV-Segmenten der Normalfall (z.B. Spezialmaschinen, Militaertechnik, seltene medizinische Geraete). Ohne CPV-spezifische Normalisierung produziert der Indikator massenhaft False Positives.
- **Evidenz**: Fazekas & Kocsis (2020) betonen explizit: Single Bidding ist nur "in competitive markets" ein valider Indikator. Das IMF Working Paper (2022) warnt: "price differentials can come from structural reasons, such as a limited number of potential suppliers." DIGIWHIST kontrolliert fuer Marktkonzentration bei der Interpretation des CRI.
- **Empfehlung**: PFLICHT: CPV-spezifische Baseline berechnen. Wenn in einem CPV-4-Steller die Single-Bidding-Rate > 80% betraegt, ist Single Bidding dort kein Risikosignal. Z-Score-basierte Bewertung relativ zum CPV-Median implementieren.

### [MR-11] Estimated Value als Referenzgroesse
- **Severity**: HIGH
- **Problem**: Der Preisanomalien-Indikator (#5) setzt voraus, dass `estimated_value` zuverlaessig ist. In der Praxis ist dieses Feld in vielen EU-Laendern systematisch problematisch: absichtlich hoch angesetzt (um Spielraum zu schaffen), absichtlich niedrig angesetzt (um Schwellenwerte zu umgehen), oder schlicht fehlend.
- **Evidenz**: Die OCP Red Flags Guide (2024) dokumentiert, dass estimated_value in vielen Laendern nur in 30-60% der Vertraege vorhanden ist. Abdou et al. (IMF 2022) verwenden den Indikator, weisen aber auf diese Limitation hin. DIGIWHIST nutzt den Indikator NICHT als Teil des CRI, vermutlich wegen Datenqualitaetsproblemen.
- **Empfehlung**: (1) Fehlende estimated_values nicht imputieren. (2) Den Indikator nur verwenden, wenn estimated_value vorhanden UND plausibel ist. (3) Plausibilitaetscheck: `0 < estimated_value < 10 * award_value`. (4) Alternative: Preisvergleich mit aehnlichen Vertraegen (gleicher CPV, aehnliche Region, aehnlicher Zeitraum) als robustere Methode.

### [MR-12] Temporale Instabilitaet der Indikatoren
- **Severity**: MEDIUM
- **Problem**: Red-Flag-Raten sind nicht stationaer. Waehrend COVID-19 stiegen Single-Bidding-Raten und kurze Fristen in vielen Laendern dramatisch an — aus legitimen Gruenden (Dringlichkeitsvergaben). Ein statisches Scoring-Modell wuerde gesamte Pandemie-Perioden als "High Risk" flaggen.
- **Evidenz**: Fazekas et al. (2025) analysieren explizit den "Impact of Emergencies on Corruption Risks" anhand italienischer Naturkatastrophen und zeigen, dass Notsituationen zu systematischer Erhoehung der CRI-Werte fuehren — teilweise durch erhoehte Korruption, teilweise durch legitime Notfallverfahren. Social Indicators Research (2024) publiziert eine Studie zu "Measuring Corruption Risk over Emergency Periods".
- **Empfehlung**: (1) Zeitfenster-spezifische Baselines verwenden (rollierender Median statt historischer Durchschnitt). (2) Bekannte Sonderzeitraeume (COVID, Naturkatastrophen, Finanzkrisen) als Kontextvariable modellieren. (3) Dem Nutzer die Moeglichkeit geben, Zeitraeume auszuschliessen.

---

## 3. Bias und systematische Verzerrungen

### [MR-13] Regionale Datenqualitaets-Bias
- **Severity**: CRITICAL
- **Problem**: Laender/Regionen mit schlechterer Dateninfrastruktur (z.B. suedosteuropaeische EU-Staaten) haben systematisch mehr fehlende Felder und unvollstaendigere Bekanntmachungen. Das Scoring-System wuerde diese Regionen systematisch als "korrupter" bewerten — aber moeglicherweise nur wegen schlechterer IT.
- **Evidenz**: Die OECD-Studie zu Belgien (2025) zeigt, dass selbst in einem westeuropaeischen Land "substantial data quality issues" die Analyse behindern. DIGIWHIST-Daten zeigen erhebliche Unterschiede in der Datenvollstaendigkeit zwischen EU-Laendern (z.B. Estland > 95% Vollstaendigkeit, Griechenland < 60%). Fehlende-Felder-Indikator (#9) verstaerkt diesen Bias direkt.
- **Empfehlung**: (1) Fehlende-Felder-Indikator (#9) aus dem Korruptionsscore entfernen. (2) Laenderspezifische oder regionale Normalisierung fuer alle Indikatoren einfuehren. (3) Transparenz-Score als separate Dimension fuehren. (4) Bei laenderuebergreifenden Vergleichen: nur Vertraege mit vergleichbarer Datenvollstaendigkeit einbeziehen.

### [MR-14] Sektoraler Bias
- **Severity**: HIGH
- **Problem**: Bestimmte Sektoren haben strukturell hoehere Red-Flag-Raten: Verteidigung (haeufig nicht-offene Verfahren), Gesundheit (haeufig Dringlichkeitsvergaben), IT (haeufig Einzelbieter wegen Spezialisierung). Das Scoring benachteiligt diese Sektoren systematisch.
- **Evidenz**: Fazekas & Toth (2023) zeigen sektorspezifische CRI-Verteilungen mit erheblicher Varianz. Veljanov & Fazekas (2023) analysieren speziell den Pharma-Sektor und finden systematisch andere Muster als im Bausektor. Die OCP Red Flags Guide (2024) empfiehlt ausdruecklich sektorspezifische Schwellenwerte.
- **Empfehlung**: (1) CPV-Division (2-Steller) als Normalisierungsebene verwenden. (2) Sektorspezifische Z-Scores statt absoluter Schwellenwerte. (3) Mindestens eine Sensitivitaetsanalyse durchfuehren, die zeigt, wie sich der Sektor auf das Scoring auswirkt.

### [MR-15] Vergabe-Volumen-Bias
- **Severity**: MEDIUM
- **Problem**: Grosse Auftraggeber (Bundesministerien, Landesbehoerden) haben mehr Vertraege und damit mehr Datenpunkte. Repeat-Winner-Erkennung (#4) und Netzwerk-Analyse (#8) liefern fuer grosse Akteure statistisch robustere Ergebnisse als fuer kleine Gemeinden.
- **Evidenz**: DIGIWHIST aggregiert CRI auf Organisationsebene, weist aber darauf hin, dass Aggregate fuer Entitaeten mit wenigen Vertraegen (< 30) statistisch instabil sind. Wachs et al. (2019) zeigen, dass Netzwerk-Metriken fuer Knoten mit niedrigem Degree wenig aussagekraeftig sind.
- **Empfehlung**: (1) Mindest-Fallzahl fuer Aggregationen definieren (z.B. >= 20 Vertraege fuer Repeat-Winner, >= 50 fuer Netzwerk-Analyse). (2) Konfidenzintervalle fuer die Scores berechnen und anzeigen. (3) Keine Rankings erstellen fuer Entitaeten mit unzureichender Datenbasis.

---

## 4. Gewichtung

### [MR-16] Willkuerliche Gewichtung ohne Evidenz
- **Severity**: CRITICAL
- **Problem**: Die vorgeschlagene Gewichtung (Single Bidder 0.25, Short Deadline 0.15, Procedure Risk 0.15, etc.) ist nicht evidenzbasiert. Es gibt keine Studie, die genau diese Gewichtung validiert.
- **Evidenz**: Fazekas & Kocsis (2020) verwenden bewusst **Gleichgewichtung** aller Red Flags im CRI und begruenden dies: "By averaging the validated individual risk indicators, they calculate a composite score." Die DIGIWHIST-Methodik nutzt ebenfalls Gleichgewichtung und validiert den resultierenden Index gegen externe Korruptionsmasse. Decarolis & Giorgiantonio (2022) verwenden ML (LASSO, Ridge, Random Forest), die Gewichte datengetrieben lernen — die resultierenden Feature Importances weichen erheblich von der vorgeschlagenen Gewichtung ab. Abdou et al. (IMF 2022) summmieren Red Flags ohne Gewichtung und finden trotzdem signifikante Preiseffekte.
- **Empfehlung**: **DRINGEND**: Entweder (a) Gleichgewichtung wie Fazekas & Kocsis (einfach, reproduzierbar, validiert) ODER (b) datengetriebene Gewichtung via ML-Modell mit Validierung gegen bekannte Korruptionsfaelle. Die aktuelle Gewichtung suggeriert Praezision, die nicht vorhanden ist. Wenn eine manuelle Gewichtung beibehalten wird, MUSS sie transparent als "Experten-basiert, nicht empirisch validiert" deklariert werden.

### [MR-17] Uebergewichtung von Single Bidder
- **Severity**: MEDIUM
- **Problem**: Single Bidder hat 0.25 Gewicht — mehr als doppelt so viel wie Splitting (0.10) oder Netzwerk (0.05). Obwohl Single Bidding der am besten validierte Indikator ist, fuehrt eine solche Dominanz dazu, dass der Composite Score de facto ein Single-Bidding-Score mit Rauschen ist.
- **Evidenz**: Fazekas & Kocsis' CRI gibt jedem Indikator gleiches Gewicht. Bei ungleicher Gewichtung mit >20% fuer einen einzelnen Indikator zeigen Sensitivitaetsanalysen, dass der Composite Score im Wesentlichen diesen einen Indikator widerspiegelt (mathematisch: Korrelation > 0.7 mit dem dominanten Indikator).
- **Empfehlung**: (1) Sensitivitaetsanalyse durchfuehren: Wie stark korreliert der Composite Score mit dem Single-Bidder-Score allein? (2) Wenn Korrelation > 0.7: Gewichtung reduzieren oder in "Kern-Score" (validierte Indikatoren, gleichgewichtet) und "Experimental-Score" (Copy-Paste, Netzwerk) aufteilen.

---

## 5. Composite Score

### [MR-18] Gewichteter Durchschnitt vs. ML
- **Severity**: HIGH
- **Problem**: Ein gewichteter Durchschnitt ist methodisch einfach und transparent, aber er nimmt lineare Additivitaet an: Jede Red Flag traegt unabhaengig bei. In der Realitaet gibt es Interaktionseffekte (z.B. Single Bidder + Nicht-offenes Verfahren + Kurze Frist = viel verdaechtiger als die Summe der Einzelteile).
- **Evidenz**: Decarolis & Giorgiantonio (2022) zeigen mit LASSO, Ridge und Random Forest, dass ML-Modelle Red Flags mit Interaktionseffekten besser kombinieren als lineare Summen. Die mexikanische Studie (2022, arXiv:2211.01478) nutzt einen Ensemble-Random-Forest ("Hyper-Forest") und findet bessere Klassifikationsleistung als einfache Scores. VigIA (Cambridge Core, 2024) kombiniert ML-Modelle mit Risk Indices und priorisiert Audits effektiver. JEDOCH: Fazekas & Kocsis' einfacher CRI korreliert trotzdem stark mit externen Korruptionsmassen — die Verbesserung durch ML ist inkrementell, nicht transformativ.
- **Empfehlung**: **Phase 1**: Gewichteten Durchschnitt (oder besser: Gleichgewichtung) als Baseline implementieren. Transparent, reproduzierbar, vergleichbar mit DIGIWHIST. **Phase 2**: ML-Modell als Upgrade, wenn (a) gelabelte Daten verfuegbar sind (z.B. bekannte Korruptionsfaelle) ODER (b) ausreichend Vertraege (> 10.000) fuer unueberwachtes Lernen vorliegen. NICHT ML statt gewichtetem Durchschnitt, sondern ML als Ergaenzung mit Vergleich.

### [MR-19] Fehlende Werte im Composite Score
- **Severity**: HIGH
- **Problem**: Was passiert, wenn fuer einen Vertrag 3 von 9 Indikatoren nicht berechenbar sind (weil Daten fehlen)? Ein gewichteter Durchschnitt ueber die verbleibenden 6 ist nicht vergleichbar mit einem Durchschnitt ueber 9.
- **Evidenz**: DIGIWHIST CRI: "CRI is calculated as a simple average of AVAILABLE individual red flags" — d.h. nur verfuegbare Indikatoren werden gemittelt. Dies hat den Nachteil, dass Vertraege mit weniger Datenpunkten unsichere Scores haben. Die OCP Red Flags Guide empfiehlt, die Anzahl berechneter Indikatoren als Qualitaetsmass mitzufuehren.
- **Empfehlung**: (1) Score nur ueber verfuegbare Indikatoren berechnen (wie DIGIWHIST). (2) "Coverage"-Metrik mitfuehren: Wie viele der 9 Indikatoren konnten berechnet werden? (3) Scores mit Coverage < 50% (weniger als 5 Indikatoren) als "nicht belastbar" kennzeichnen. (4) Rankings nur innerhalb gleicher Coverage-Gruppen erstellen.

---

## 6. Schwellenwerte

### [MR-20] "Top 5% = High Risk" ist nicht evidenzbasiert
- **Severity**: CRITICAL
- **Problem**: Die Schwellenwert-Setzung "Top 5% = High Risk" ist eine willkuerliche Festlegung. Es gibt keine Studie, die zeigt, dass genau 5% der Vergaben korrupt sind. Die tatsaechliche Korruptionsrate variiert stark nach Land, Sektor und Zeitraum.
- **Evidenz**: Fazekas & Kocsis (2020) setzen KEINE absoluten Schwellenwerte fuer "High Risk". Der CRI ist ein kontinuierlicher Score (0-1), der fuer Vergleiche und Regressionen genutzt wird, nicht fuer binaere Klassifikation. Decarolis & Giorgiantonio (2022) verwenden ML-basierte Klassifikation mit ROC-Kurve und optimieren den Schwellenwert nach Precision/Recall-Trade-off — nicht nach Perzentilen. Die IMF-Methodik (2022) nutzt ebenfalls keine festen Perzentil-Schwellenwerte. Die Annahme "5% sind High Risk" impliziert, dass die Korruptionsrate in der untersuchten Population bekannt ist — das ist sie nicht. In manchen Laendern/Sektoren koennten 20% der Vertraege problematisch sein, in anderen 1%.
- **Empfehlung**: (1) KEINEN festen Perzentil-Schwellenwert verwenden. (2) Stattdessen: Kontinuierlichen Score anzeigen und dem Nutzer die Schwellenwert-Setzung ueberlassen. (3) Wenn Kategorisierung gewuenscht: Relative Kategorien innerhalb vergleichbarer Gruppen (gleicher CPV, gleiches Land) bilden. (4) Alternativ: Anomalie-basierter Ansatz (Z-Score > 2 = auffaellig) statt Perzentil-Ansatz. (5) Transparent kommunizieren: "Hoehere Scores = hoeheres Risiko, aber kein Score beweist Korruption."

---

## 7. Reproduzierbarkeit

### [MR-21] Grundsaetzlich reproduzierbar, aber Luecken in der Operationalisierung
- **Severity**: MEDIUM
- **Problem**: Die 9 Indikatoren sind grundsaetzlich klar definiert und nachvollziehbar. Aber einige Operationalisierungen haben Freiheitsgrade, die die Reproduzierbarkeit einschraenken.
- **Evidenz**: Positiv: Die meisten Indikatoren (Single Bidder, Kurze Fristen, Verfahrenswechsel, Preisanomalien) sind exakt berechenbar und reproduzierbar. Problematisch: (a) Copy-Paste-Specs (#7): Welches Embedding-Modell? Welche Vorverarbeitung? Ergebnisse sind modellabhaengig. (b) Netzwerk-Cluster (#8): Welche Netzwerk-Konstruktion? Welche Kanten-Definition? Ergebnisse sind parametersensitiv. (c) Auftragssplitting (#6): Welches Zeitfenster? Welche CPV-Granularitaet? Verschiedene Parameter fuehren zu verschiedenen Ergebnissen.
- **Empfehlung**: (1) Fuer jeden Indikator eine formale Spezifikation schreiben (Formel, Parameter, Defaults). (2) Referenz-Implementierung veroeffentlichen (Open Source). (3) Test-Dataset mit erwarteten Ergebnissen bereitstellen. (4) Fuer #7 und #8: Embedding-Modell-Version und Netzwerk-Parameter fixieren und dokumentieren.

---

## 8. Fehlende Indikatoren

### [MR-22] Keine Bekanntmachungspflicht-Pruefung
- **Severity**: HIGH
- **Problem**: "No call for tender published" ist eine der staerksten Red Flags in der DIGIWHIST-Methodik und fehlt im vorgeschlagenen Set.
- **Evidenz**: Fazekas & Kocsis (2020) listen "no call for tender published" als separate Red Flag mit hohem Signalwert. DIGIWHIST erhebt diesen Indikator fuer alle EU-Laender. Die OCP Red Flags Guide (2024) enthaelt diesen Indikator als einen der 73 Kernindikatoren.
- **Empfehlung**: Als Indikator #10 aufnehmen. Einfach zu berechnen (Pflichtfeld vorhanden ja/nein), hoher Signalwert, peer-reviewed belegt.

### [MR-23] Keine Vertragsaenderungs-/Nachtragsanalyse
- **Severity**: HIGH
- **Problem**: Contract Amendments (Nachtraege, Kostenueberlaeufe, Zeitverzoegerungen) sind ein etablierter Korruptionsindikator, der im vorgeschlagenen Set fehlt.
- **Evidenz**: Decarolis & Giorgiantonio (2022) dokumentieren durchschnittlich 50% Zeitueberlaeufe bei italienischen Bauvertraegen, die mit Korruptionsrisiko korrelieren. Die OCP Red Flags Guide (2024) enthaelt Contract Amendments als eigene Red-Flag-Kategorie. Die UNODC Anti-Corruption Module 4 listet Vertragsaenderungen als Korruptionsrisikofaktor.
- **Empfehlung**: Vertragsaenderungen (Amendment Rate, Kosten- und Zeitabweichungen) als Indikator aufnehmen, sofern die Datenquelle dies hergibt. Gehoert zur Implementierungsphase des Vergabezyklus, die aktuell unterrepraesentiert ist.

### [MR-24] Keine Beneficial-Ownership-Pruefung
- **Severity**: MEDIUM
- **Problem**: Die Pruefung der wirtschaftlich Berechtigten (Beneficial Ownership) und deren Verbindungen zu Entscheidungstraegern fehlt. Tax-Haven-Registration ist ein validierter Indikator.
- **Evidenz**: Fazekas & Kocsis (2020) nutzen "tax haven registration of the winning supplier" als validierten Indikator. Die Open Ownership Initiative (2024) dokumentiert, wie Beneficial-Ownership-Daten Korruption in der Vergabe aufdecken koennen. DIGIWHIST erhebt den Tax-Haven-Indikator.
- **Empfehlung**: Pruefen, ob Firmendaten (Handelsregister, Beneficial Ownership Register) zugaenglich sind. Wenn ja: Tax-Haven-Flag und Ownership-Network-Analyse als Indikatoren aufnehmen. Wenn nein: als "kuenftige Erweiterung" dokumentieren.

### [MR-25] Keine Bewertungskriterien-Analyse
- **Severity**: MEDIUM
- **Problem**: Die Intransparenz oder Manipulierbarkeit der Zuschlagskriterien (z.B. "hard-to-quantify evaluation criteria") fehlt als Indikator.
- **Evidenz**: Fazekas & Kocsis (2020) listen "hard-to-quantify evaluation criteria" als Red Flag im CRI. Chen (World Bank 2025) dokumentiert "Rigging the Scores: Corruption through Scoring Rule" als etabliertes Korruptionsmuster. Katona & Fazekas (2024) finden, dass textuelle Merkmale der Bewertungskriterien signifikante Praediktoren fuer Single Bidding sind.
- **Empfehlung**: Wenn Bewertungskriterien als strukturierte Daten oder Text verfuegbar sind: Anteil qualitativer vs. quantitativer Kriterien als Indikator aufnehmen. Dies waere ein natuerlicher Kandidat fuer die NLP-Analyse (statt oder ergaenzend zu Copy-Paste-Specs).

---

## Zusammenfassung

| # | Indikator | Evidenzgrad | Status |
|---|-----------|-------------|--------|
| 1 | Single Bidder | Stark (Fazekas 2020, IMF 2022, DIGIWHIST) | OK, CPV-Normalisierung noetig |
| 2 | Kurze Fristen | Stark (Fazekas 2020, Decarolis 2022) | OK |
| 3 | Verfahrenswechsel | Stark (Fazekas 2020, EU-Recht) | Differenzierung noetig |
| 4 | Repeat Winner | Maessig (World Bank, Wettbewerbsbehoerden) | Marktnormalisierung noetig |
| 5 | Preisanomalien | Stark (IMF 2022) | Datenqualitaet pruefen |
| 6 | Auftragssplitting | Maessig (IACRC, OCP 2024) | Parameterisierung noetig |
| 7 | Copy-Paste-Specs | Schwach (keine Validierung) | Experimentell, nicht in Score |
| 8 | Netzwerk-Cluster | Schwach (Vereinfachung) | Experimentell, nicht in Score |
| 9 | Fehlende Felder | Kontrovers (OECD vs. Praxis) | Herauslösen, separate Dimension |

### Kritischste Handlungsempfehlungen (Priorisiert)

1. **[CRITICAL] Gewichtung ueberarbeiten**: Gleichgewichtung wie Fazekas/DIGIWHIST verwenden ODER datengetrieben kalibrieren. Aktuelle Gewichtung ist nicht evidenzbasiert. (MR-16)
2. **[CRITICAL] CPV-Normalisierung implementieren**: Ohne CPV-spezifische Baselines produziert Single Bidder massenhaft False Positives in Nischenmaerkten. (MR-10)
3. **[CRITICAL] Festen 5%-Schwellenwert streichen**: Kontinuierlichen Score anzeigen, relative Kategorien innerhalb vergleichbarer Gruppen bilden. (MR-20)
4. **[HIGH] Copy-Paste-Specs und Netzwerk-Cluster als experimentell kennzeichnen**: Nicht in den Kern-Composite-Score aufnehmen, bis validiert. (MR-07, MR-08)
5. **[HIGH] Fehlende-Felder-Indikator aus dem Korruptionsscore entfernen**: Als separate Transparenz-Dimension fuehren. (MR-09, MR-13)
6. **[HIGH] Fehlende Indikatoren ergaenzen**: "No Call for Tender" (MR-22) und "Contract Amendments" (MR-23) aufnehmen.
7. **[MEDIUM] Verfahrenswechsel differenzieren**: Abgestufte Bewertung statt binaerer Codierung. (MR-03)
8. **[MEDIUM] Temporal-Effekte beruecksichtigen**: Rollierende Baselines statt historischer Durchschnitte. (MR-12)

---

## Quellenverzeichnis

- Fazekas, M. & Kocsis, G. (2020). [Uncovering High-Level Corruption: Cross-National Objective Corruption Risk Indicators Using Public Procurement Data](https://www.cambridge.org/core/services/aop-cambridge-core/content/view/8A1742693965AA92BE4D2BA53EADFDF0/S0007123417000461a.pdf). *British Journal of Political Science*, 50(1), 155-164.
- Decarolis, F. & Giorgiantonio, C. (2022). [Corruption red flags in public procurement: new evidence from Italian calls for tenders](https://epjdatascience.springeropen.com/articles/10.1140/epjds/s13688-022-00325-x). *EPJ Data Science*, 11(1).
- Abdou, A. et al. (2022). [Assessing Vulnerabilities to Corruption in Public Procurement and Their Price Impact](https://www.imf.org/en/Publications/WP/Issues/2022/05/20/Assessing-Vulnerabilities-to-Corruption-in-Public-Procurement-and-Their-Price-Impact-518197). IMF Working Paper WP/2022/094.
- Katona, E. & Fazekas, M. (2024). [Hidden barriers to open competition: Using text mining to uncover corrupt restrictions to competition in public procurement](https://www.govtransparency.eu/wp-content/uploads/2024/05/Katona-Fazekas_HU_text-miningPP-corruption240417_GTIpublish240430final.pdf). GTI-WP/2024:01.
- Wachs, J. et al. (2019). [Corruption risk in contracting markets: a network science perspective](https://link.springer.com/article/10.1007/s41060-019-00204-1). *International Journal of Data Science and Analytics*.
- Fazekas, M. & Toth, B. (2023). [Corruption Risks and State Capture in Bulgarian Public Procurement](https://www.govtransparency.eu/wp-content/uploads/2023/05/Fazekas-Toth-Poltoratskaia_Corruption-Risks-and-State-Capture-in-Bulgarian-Public-Procurement_WB_working-paper.pdf). World Bank Policy Research Working Paper 10444.
- Fazekas, M. et al. (2025). [The Impact of Emergencies on Corruption Risks](https://www.govtransparency.eu/wp-content/uploads/2025/01/Fazekas-et-al_Impact-of-Emergencies-on-Corruption-Risks_Italian-Natural-Disasters_2025.pdf). Government Transparency Institute Working Paper.
- Open Contracting Partnership (2024). [Red Flags in Public Procurement: A guide to using data to detect and mitigate risks](https://www.open-contracting.org/wp-content/uploads/2024/12/OCP2024-RedFlagProcurement-1.pdf).
- DIGIWHIST Consortium. [Corruption Risk Indicators in Public Procurement — Risk Assessment Methodology](https://imonitor.govtransparency.eu/wp-content/uploads/2024/03/D2.2-Risk-assessment-methodology.pdf).
- OECD (2025). [Developing a Data-Driven Corruption Risk Model](https://www.govtransparency.eu/wp-content/uploads/2025/11/OECD_Developingadata-drivencorruptionriskmodeltostrengthenintegrityinBelgium_2025_.pdf). OECD Technical Paper.
- RICG (2023). [Guide to identify corruption risks in public procurement using data science](https://ricg.org/wp-content/uploads/2023/01/Guide-to-identify-corruptions-risks-in-public-procurement-using-data-science.pdf).
- Chen, Q. (2025). [Rigging the Scores: Corruption through Scoring Rule](https://thedocs.worldbank.org/en/doc/3b9a91005a9e2194c06bfdcd3904d043-0350012025/original/Qianmiao-Chen-Procurement-Corruption.pdf). World Bank.
