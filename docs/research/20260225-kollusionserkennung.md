# Kollusionserkennung in der oeffentlichen Vergabe — Methoden jenseits Single-Bidder

## Executive Summary

Die Erkennung von Bieterabstimmungen in der oeffentlichen Vergabe hat sich in den letzten Jahren von einfachen statistischen Tests zu einem Feld entwickelt, das Machine Learning, Netzwerkanalyse und forensische Statistik kombiniert. Der klassische Bajari-Ye-Test (2003) fuer Cover Bidding und die Imhof-Screens (2017/2019) fuer Bid-Rotation bilden die methodische Grundlage. Moderne ML-Ansaetze (Random Forest, Ensemble-Methoden) erreichen Erkennungsraten von 84–95% bei bekannten Kartellen. Schwellenwert-Forensik mittels Benford's Law und Bunching-Analyse identifiziert Auftrags-Splitting. Netzwerkanalyse ueber bipartite Bieter-Auftraggeber-Graphen mit GraphSAGE erreicht ~90% Genauigkeit. Praktisch sind vor allem BRIAS (Suedkorea), das CMA Screening Tool (UK), Deutsche Bahns Kartellscreening und ERICCA (Italien) im Einsatz. Open-Source-Implementierungen sind jedoch rar — die meisten Tools sind behoerdenintern oder proprietaer.

## 1. Bid-Rotation: Wechselseitige Zuschlaege erkennen

### Grundkonzept

Bei Bid-Rotation vereinbaren Bieter, sich systematisch abzuwechseln: Jedes Kartellmitglied gewinnt reihum, waehrend die anderen Scheingebote abgeben. Ueber Zeit gleichen sich die Zuschlagsanteile innerhalb des Kartells an.

### Erkennungsansaetze

**Klassisch — Imhof (2017, 2019):**
- **Bid-Rotation-Screen**: Prueft, ob eine Gruppe von Unternehmen systematisch gemeinsam bietet und sich beim Gewinnen abwechselt
- Untersucht die "Interaktion" zwischen verdaechtigen Firmen: Bieten sie haeufig zusammen? Sind ihre Zuschlagsanteile ueber Zeit symmetrisch?
- Angewendet auf Schweizer Strassenbau-Kartelle (Kanton Tessin, Graubuenden)
- **Schwaeche**: Funktioniert nur bei stabilen Kartellen, nicht bei wechselnden Koalitionen

**Regression-Discontinuity-Ansatz:**
- Conley & Decarolis nutzen Ausschreibungsschwellen als natuerliches Experiment
- Prueft, ob sich Bieterverhalten an Schwellenwerten sprunghaft aendert
- Geeignet fuer Systeme mit automatischen Verfahrenswechseln bei bestimmten Schwellenwerten

**Indikatoren fuer Bid-Rotation:**

| Indikator | Beschreibung | Datenquelle |
|-----------|-------------|-------------|
| Symmetrische Zuschlagsquoten | Kartellmitglieder gewinnen aehnlich oft | Vergabedaten, Zeitreihe |
| Persistentes gemeinsames Bieten | Gleiche Gruppe bietet wiederholt zusammen | Bieterlisten |
| Geographische Marktaufteilung | Jedes Mitglied "gewinnt" in seiner Region | Vergabedaten + Geolokation |
| Reihum-Muster | Zeitliche Abfolge der Zuschlaege | Zeitreihenanalyse |

## 2. Cover Bidding: Statistische Tests fuer abgestimmte Gebote

### Grundkonzept

Cover Bidding (auch "Complementary Bidding"): Kartellmitglieder geben bewusst ueberhoeehte oder unvollstaendige Gebote ab, um den vorbestimmten Gewinner durchzusetzen. Die Scheingebote wirken auf den ersten Blick kompetitiv.

### Klassische Tests — Bajari & Ye (2003)

Zwei zentrale Tests auf Basis der Gebotsverteilung:

1. **Conditional Independence Test**: In einem kompetitiven Markt sollten Gebote nach Kontrolle fuer beobachtbare Kostenfaktoren unabhaengig sein. Korrelierte Residuen deuten auf Absprache hin.
2. **Exchangeability Test**: Jeder Bieter sollte eine konsistente Kostenfunktion haben. Wenn ein Bieter in bestimmten Ausschreibungen systematisch hoeher bietet, deutet dies auf Cover Bidding hin.

**Kritik (Imhof 2017)**: Die Bajari-Ye-Tests produzieren zu viele falsch-negative Ergebnisse — sie erkennen bekannte Kartelle nicht zuverlaessig. Grund: Die Tests setzen vollstaendige Kartelle voraus und versagen bei Teilkartellen.

### Moderne Screen-basierte Ansaetze

Huber & Imhof (2019) definieren **drei Klassen von Screens** auf Basis der Gebotsverteilung:

| Screen-Klasse | Screens | Was sie messen |
|---------------|---------|----------------|
| **Varianz** | Variationskoeffizient (CV), Kurtosis | Kollusionsgebote haben geringere Varianz als kompetitive |
| **Asymmetrie** | Schiefe, Differenz Gewinner-Zweitplatzierter | Cover Bids erzeugen atypische Rechtsverschiebung |
| **Uniformitaet** | Relative Distanz, Spread | Abgestimmte Gebote sind "zu gleichmaessig" verteilt |

**Erweiterte Screens (Imhof 2019):**
- **Normalisierter Abstand** zwischen Gewinngebot und naechstem Gebot
- **Koeffizient der Abweichung** innerhalb verdaechtiger Subgruppen
- **Cover-Bidding-Screen**: Prueft ob Verlierergebote verdaechtig nah am Gewinngebot liegen
- **Subgruppen-Ansatz**: Berechnet Screens fuer alle moeglichen 3er- und 4er-Untergruppen innerhalb einer Ausschreibung — Summary-Statistiken (Mean, Median, Max, Min) werden als Features genutzt

## 3. Schwellenwert-Forensik: Benford's Law und Bunching

### Benford's Law auf Vergabebetraege

Benford's Law besagt, dass die fuehrenden Ziffern von natuerlich vorkommenden Zahlen nicht gleichverteilt sind — die Ziffer 1 kommt als erste Ziffer in ca. 30% der Faelle vor, die 9 nur in ca. 4.6%.

**Anwendung auf Vergabedaten:**
- **Abweichungen von Benford** bei Auftragsbetraegen deuten auf Manipulation hin
- **Haeufungen bei bestimmten fuehrenden Ziffern** (z.B. ueberdurchschnittlich viele Betraege mit "4" als erster Ziffer) koennen Schwellenwert-Umgehung anzeigen
- **Praxisbeispiel**: Eine Kommunalverwaltung zeigte 16% Haeufigkeit der Ziffer "4" (erwartet: 9.7%) — alle Auftraege zwischen 40.000 und 49.999 EUR gingen an verbundene Unternehmen (Nigrini, Wiley 2012)
- **Tools**: ACL, Arbutus Analyzer, Excel — standardmaessige Benford-Funktionen verfuegbar

### Bunching-Analyse (Schwellenwert-Haefung)

**Tas (2022, Empirical Economics):**
- Systematische Haeufung von Auftragswerten knapp unter regulatorischen Schwellenwerten
- 10–13% der untersuchten Vergabestellen zeigen hohe Bunching-Wahrscheinlichkeit
- Bunching-Behoerden nutzen seltener wettbewerbliche Verfahren
- Lokale Unternehmen gewinnen ueberdurchschnittlich oft bei Bunching-Behoerden

**Relevanz fuer CPV 45 (Bau):**
- EU-Schwellenwert Bau: 5.382.000 EUR — Haeufungen knapp darunter (z.B. 5.200.000–5.380.000 EUR) waeren ein starker Indikator
- Nationale Schwellenwerte variieren nach Bundesland (Direktvergabe-Grenzen)
- **Methodik**: Dichtefunktion der Auftragswerte um Schwellenwerte plotten, McCrary-Density-Test

### Auftragssplitting-Erkennung

Kombiniert Benford/Bunching mit zeitlicher und geographischer Analyse:
- Gleicher Auftraggeber, gleiche CPV, kurzer Zeitraum, Summe knapp ueber Schwellenwert
- Erfordert Entity Resolution (Auftraggeber-Normalisierung) als Voraussetzung

## 4. ML-Modelle: Features, Algorithmen, Erkennungsraten

### Getestete Algorithmen und Performance

| Studie | Algorithmen | Datensatz | Accuracy | Bemerkung |
|--------|-------------|-----------|----------|-----------|
| **Huber & Imhof (2019)** | Lasso, Random Forest, SVM, Super Learner | 584 Ausschreibungen, Schweizer Bauwesen | 84% | Lasso: 14% FN, 18% FP; Ensemble: 17% FN, 15% FP |
| **Imhof (2022)** | Lasso, Bagging, Random Forest, Neural Nets | 4 Schweizer Kartelle | 90% (Koalitionen) | Subgruppen-Ansatz fuer unvollstaendige Kartelle |
| **Rodríguez et al. (2022)** | Extra Trees, Random Forest, AdaBoost | BR, IT, JP, CH, US | 81–95% | Balanced Accuracy >73% (ohne US-Daten) |
| **Springer (2024)** | ML mit limitierter Information | Verschiedene Laender | ~85% | Funktioniert auch ohne vollstaendige Bieterdaten |
| **GraphSAGE (2025)** | Graph Neural Network | Brasilien, 184 Gemeinden, 2010–2023 | ~90% | Bipartiter Bieter-Tender-Graph |
| **Graph Attention Network (2025)** | GAT | Diverse | >85% | Erfasst raeumlich-zeitliche Interaktionen |

### Feature-Kategorien fuer ML-Modelle

**Preis-basierte Features (aus Gebotsverteilung):**
- Variationskoeffizient der Gebote
- Kurtosis der Gebotsverteilung
- Abstand Gewinngebot zum Schaetzwert
- Spread zwischen hoechstem und niedrigstem Gebot
- Relative Distanz zwischen Gewinner und Zweitplatziertem

**Verfahrens-basierte Features (aus Vergabeakt):**
- Anzahl der Bieter
- Verfahrensart (offen, nicht-offen, verhandelt, direkt)
- Angebotsfrist (Tage)
- Wiederholte Gewinner-Auftraggeber-Paare
- Anteil Einzelbieter-Ausschreibungen desselben Auftraggebers

**Netzwerk-basierte Features:**
- Haeufigkeit gemeinsamen Bietens (Co-Bidding-Frequenz)
- Betweenness Centrality im Bieter-Netzwerk
- Community-Zugehoerigkeit
- Grad der Marktkonzentration (HHI)

**Temporal Features:**
- Saisonale Muster im Bieterverhalten
- Aenderungen im Gewinnmuster ueber Zeit
- Eintritt/Austritt von Bietern

### Zweistufiges Verfahren (Harrington & Imhof, Stanford 2022)

1. **Stufe 1 — Screening**: Berechnung der Screens fuer jede Ausschreibung aus der Gebotsverteilung; ML-Modell klassifiziert "auffaellig" vs. "unauffaellig"
2. **Stufe 2 — Investigation**: Flagged Ausschreibungen werden von Ermittlern manuell geprueft; wirtschaftliche Analyse, Dokumentenpruefung, ggf. Durchsuchung

**Zentraler Vorteil**: Screens lassen sich aus oeffentlich verfuegbaren Daten berechnen — keine internen Unternehmensdaten noetig.

## 5. Temporale Netzwerkanalyse

### Bipartite Graphen: Bieter-Auftraggeber ueber Zeit

**Modellierung:**
- **Knoten Typ 1**: Bieter (Unternehmen)
- **Knoten Typ 2**: Ausschreibungen/Auftraggeber
- **Kanten**: Teilnahme an Ausschreibung, gewichtet nach Haeufigkeit/Volumen
- **Temporale Dimension**: Gleitende Zeitfenster (z.B. 12 Monate), Netzwerkevolution beobachten

**Community Detection in bipartiten Netzwerken:**
- **Bi-ComDet**: Findet vollstaendig verbundene Communities in bipartiten Graphen
- **QuanBiMo**: Maximiert gewichtete Modularitaet
- **LPAwb+**: Label Propagation fuer gewichtete bipartite Netzwerke
- **Infomap**: Random-Walk-basiert, integriert mit Projektionsmethoden

**GraphSAGE fuer Vergabe (Springer 2025):**
- Generiert Embeddings fuer Knoten im bipartiten Bieter-Tender-Graph
- Ueberwachtes Lernen: Training auf bestatigten Kollusionsfaellen
- 90% Genauigkeit bei brasilianischen Vergabedaten
- Erkennt Paare von Bietern mit verdaechtig haeufiger gemeinsamer Teilnahme

### Netzwerk-Indikatoren fuer Auffaelligkeiten

| Indikator | Berechnung | Interpretation |
|-----------|-----------|----------------|
| **Co-Bidding-Index** | Haeufigkeit gemeinsamen Bietens / Erwartungswert | Wert >>1 = verdaechtig |
| **Betweenness Centrality** | Anteil kuerzester Pfade durch einen Knoten | Hohe BC = potentieller "Vermittler" |
| **Cluster-Koeffizient** | Vernetzungsgrad der Nachbarn | Hoher CC + kleine Gruppe = Clique |
| **Temporal Stability** | Persistenz von Communities ueber Zeitfenster | Stabile Cliquen = verdaechtig |
| **Market Concentration (HHI)** | Summe der quadrierten Marktanteile | HHI > 2500 = hochkonzentriert |

## 6. Praxisbeispiele: Behoerden mit Screening-Tools

### BRIAS — Suedkorea (KFTC)

- **Start**: 2006, entwickelt von Korea Fair Trade Commission
- **Datenquelle**: Elektronische Vergabedaten des Public Procurement Service
- **Methodik**: Automatische quantitative Analyse, Score-Berechnung auf Basis von Bieteranzahl, Verfahrensart, Gebotsmuster, gescheiterter Gebote, Preisueberschreitungen
- **Abdeckung**: 332 Vergabestellen (Stand 2014), gestartet mit 1 (PPS)
- **Ergebnisse**: >80 Faelle pro Monat flagged, mehrere Kartellverfahren eingeleitet und mit Bussgeldern abgeschlossen
- **Bewertung**: Aeltestes und am breitesten ausgerolltes System weltweit

### CMA Screening for Cartels Tool — Vereinigtes Koenigreich

- **Entwickler**: Competition and Markets Authority + Spend Network
- **Methodik**: Algorithmen erkennen ungewoehnliches Bieterverhalten und Preismuster
- **Verfuegbarkeit**: War auf GitHub verfuegbar (Zugang auf Anfrage via screeningforcartels@cma.gsi.gov.uk)
- **Status**: 2020 zurueckgezogen — Hauptgrund: Fehlen eines zentralisierten Datensatzes in UK
- **Nachfolger**: CMA testet neues AI-Tool (2024/2025), das grosse Mengen Bieterdaten scraped und anomales Verhalten erkennt
- **Kooperation**: "Bid Viewer" in Co-Entwicklung mit mehreren Behoerden, Austausch ueber Screens mit >15 Wettbewerbsbehoerden

### Deutsche Bahn AG — Kartellscreening (Deutschland)

- **Start**: Pilotprojekt, interdisziplinaeres Team (Juristen, Oekonomen, Einkauf)
- **Methodik**: Algorithmen trainiert auf Bietmuster und -abstaende, auch ueber mehrere Verhandlungsrunden; verdaechtige Ergebnisse automatisch an Experten gemeldet
- **Ergebnisse**: Bis Ende 2022 ca. 2.500 globale Beschaffungen gescreent, 158 als auffaellig eingestuft, 1 Fall beim Bundeskartellamt gemeldet
- **Daten-Pipeline**: Automatisierte Datenaufbereitung, nur vorkategorisierte Datentypen benoetigt
- **Bewertung**: Prominentestes Beispiel fuer privatseitiges Kartellscreening in Deutschland

### Bundeskartellamt (Deutschland)

- **Kein eigenes Screening-Tool** im engeren Sinne, aber:
- **Checkliste** fuer Vergabestellen zur Erkennung von Submissionsabsprachen (2015)
- **"Netzwerk Submissionsabsprachen"**: Regelmaessiger Austausch zwischen Wettbewerbsbehoerden und Staatsanwaltschaften
- Prueft: Aehnlichkeit der Gebote, Hinweise auf Kenntnisnahme fremder Gebote, erkennbare Bietmuster

### ERICCA — Italien (AGCM)

- **Smart Administrative Procurement Collusion Research Tool**
- **Methodik**: Unsupervised ML (Clustering), identifiziert Ausschreibungen mit hoher Wahrscheinlichkeit fuer Bieterabstimmung
- Flaggt verdaechtige Firmen-Cluster
- Bietet Zugang zu Basisdaten und deskriptiver Statistik pro Auktion

### Weitere Behoerden

| Land | Behoerde | Ansatz |
|------|----------|--------|
| **Rumaenien** | Consiliul Concurentei | Unsupervised ML (k-Means, Netzwerkanalyse) |
| **Spanien** | CNMC | Unsupervised ML, Cluster-Analyse |
| **Brasilien** | CADE | ML-Screening auf Basis oeffentlicher Vergabedaten |
| **Schweiz** | WEKO/COMCO | Kooperation mit Universitaet Bern (Imhof) |

## 7. Open-Source-Tools und Implementierungen

### Verfuegbare Tools

| Tool | Quelle | Status | Zugang |
|------|--------|--------|--------|
| **CMA Screening for Cartels** | CMA UK / Spend Network | Zurueckgezogen (2020) | War auf GitHub, Zugang auf Anfrage |
| **DIGIWHIST/OpenTender** | EU-Forschungsprojekt | Aktiv | [github.com/okfde/opentender.eu](https://github.com/okfde/opentender.eu) |
| **TEDective** | Zivilgesellschaft | Aktiv | [docs.tedective.org](https://docs.tedective.org) |
| **ExtracTED** | ONS Big Data (UK) | Archiviert | [github.com/ONSBigData/ExtracTED](https://github.com/ONSBigData/ExtracTED) |
| **OP-TED eForms SDK** | EU Publications Office | Aktiv | [github.com/OP-TED/eForms-SDK](https://github.com/OP-TED/eForms-SDK) |

### Forschungscode (Paper-begleitend)

- **Huber & Imhof (2019)**: Screen-Berechnung und Random-Forest-Modell — kein oeffentliches Repository bekannt, aber Methodik vollstaendig im Paper dokumentiert
- **Rodríguez et al. (2022)**: 11 ML-Algorithmen getestet — Datensaetze aus 5 Laendern referenziert
- **GraphSAGE-Ansatz (2025)**: Springer-Publikation, Implementation nicht oeffentlich

### OECD-Ressourcen

- **OECD Guidelines for Fighting Bid Rigging (2025 Update)**: Umfassender Leitfaden mit Tender Design Checklist und Bid-Rigging Detection List
- **OECD DAF/COMP/WP3(2022)5**: "Data screening tools in competition investigations" — Systematischer Ueberblick ueber alle bekannten Screening-Tools weltweit
- **OCP Red Flags Guide (2024)**: "Red flags in public procurement" — praktischer Leitfaden fuer datenbasierte Erkennung

### Luecke: Kein Plug-and-Play-Tool

Es gibt **kein frei verfuegbares, sofort einsetzbares Open-Source-Tool** fuer Kollusionserkennung in Vergabedaten. Die Gruende:
- Behoerden-Tools sind intern oder zurueckgezogen (CMA)
- Forschungscode ist oft nicht veroeffentlicht oder nicht reproduzierbar
- Datenformate und -verfuegbarkeit variieren stark nach Land
- **Konsequenz fuer uns**: Eigene Implementierung der Screens auf Basis publizierter Methodik (Imhof 2019, Harrington & Imhof 2022) ist der gangbare Weg

## Relevanz fuer unser Projekt

- **Phase 3 (Integritaetsindikatoren) kann ueber Single-Bidder hinausgehen**: Bid-Rotation und Repeat-Winner-Analysen sind mit TED-Daten machbar, da Bieter-Informationen (wenn vorhanden) und Zuschlagshistorien verfuegbar sind. Cover-Bidding-Tests erfordern jedoch individuelle Gebotsbetraege, die in TED nicht enthalten sind — diese Methoden sind auf nationale Datenquellen angewiesen.

- **Benford/Bunching-Analyse ist sofort umsetzbar**: Auftragswerte sind in TED vorhanden (wenn auch lueckenhaft). Eine Dichteanalyse um den Bau-Schwellenwert (5.382 Mio EUR) und nationale Schwellenwerte ist ein einfacher, aber aussagekraeftiger Integritaetsindikator fuer Auftragssplitting.

- **Netzwerkanalyse als experimentelles Modul**: Bipartite Bieter-Auftraggeber-Graphen aus TED-Daten aufbauen, Community Detection anwenden, auffaellige Cluster identifizieren. Dies gehoert in die Kategorie "experimentell" (nicht im Kern-Score), da die Entity Resolution bei TED-Daten unsicher ist.

- **ML-Screening erfordert gelabelte Trainingsdaten**: Fuer ueberwachtes Lernen brauchen wir bestaetigte Kartell-Faelle als Ground Truth. Quellen: Bundeskartellamt-Entscheidungen, OECD Cartel Case Studies. Alternative: Unueberwachte Anomalie-Erkennung als Vorstufe.

- **OECD Guidelines 2025 als methodische Absicherung**: Die aktualisierten OECD-Richtlinien legitimieren unseren Ansatz und liefern eine offizielle Referenz fuer die Indikatorenwahl.

## Quellen

### Grundlegende Paper

- Bajari, P. & Ye, L. (2003). "Deciding Between Competition and Collusion." *Review of Economics and Statistics*, 85(4). — [Journals of Chicago](https://www.journals.uchicago.edu/doi/abs/10.1086/261885)
- Imhof, D. (2017). "Screening for Bid-rigging. Does it Work?" — [IDEAS/RePEc](https://ideas.repec.org/p/crb/wpaper/2017-09.html)
- Huber, M. & Imhof, D. (2019). "Machine learning with screens for detecting bid-rigging cartels." *International Journal of Industrial Organization*, 65, 277–301. — [ScienceDirect](https://www.sciencedirect.com/science/article/abs/pii/S0167718719300219) / [PDF](https://awards.concurrences.com/IMG/pdf/12._machine_learning_with_screens_for_detecting_bid-rigging_cartels.pdf)
- Harrington, J. & Imhof, D. (2022). "Cartel Screening and Machine Learning." — [Stanford Law](https://law.stanford.edu/wp-content/uploads/2022/08/harrington-imhof-2022.pdf)
- Imhof, D. (2022). "A Machine Learning Approach for Flagging Incomplete Bid-Rigging Cartels." *Computational Economics*. — [Springer](https://link.springer.com/article/10.1007/s10614-022-10315-w) / [arXiv](https://arxiv.org/abs/2004.05629)

### ML und Netzwerkanalyse

- Rodríguez, M. et al. (2022). "Collusion detection in public procurement auctions with machine learning algorithms." *Automation in Construction*. — [ScienceDirect](https://www.sciencedirect.com/science/article/pii/S0926580521004982)
- Springer (2024). "A machine learning approach to detect collusion in public procurement with limited information." *Journal of Computational Social Science*. — [Springer](https://link.springer.com/article/10.1007/s42001-024-00293-4)
- GraphSAGE-Ansatz (2025). "Public Procurement Collusion Identification Based on GraphSAGE Algorithm." — [SpringerLink](https://link.springer.com/chapter/10.1007/978-3-031-82427-2_3)
- Graph Attention Networks (2025). "Catching Bid-rigging Cartels with Graph Attention Neural Networks." — [arXiv](https://arxiv.org/pdf/2507.12369)
- "Detection of fraud in public procurement using data-driven methods: a systematic mapping study." *EPJ Data Science* (2025). — [Springer](https://link.springer.com/article/10.1140/epjds/s13688-025-00569-3)
- "Bid-rigging in public procurement: cartel strategies and bidding patterns." *Crime, Law and Social Change* (2024). — [Springer](https://link.springer.com/article/10.1007/s10611-024-10142-0)

### Benford's Law und Schwellenwert-Forensik

- Nigrini, M. (2012). *Benford's Law: Applications for Forensic Accounting, Auditing, and Fraud Detection.* Wiley. — [Wiley](https://www.wiley.com/en-us/Benford's+Law:+Applications+for+Forensic+Accounting,+Auditing,+and+Fraud+Detection-p-9781118152850)
- Tas, B. K. O. (2022). "Bunching below thresholds to manipulate public procurement." *Empirical Economics*. — [Springer](https://link.springer.com/article/10.1007/s00181-022-02250-4) / [SSRN](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=3341309)
- "Manipulation of Procurement Contracts: Evidence from the Introduction of Discretionary Thresholds." — [ResearchGate](https://www.researchgate.net/publication/316607481_Manipulation_of_Procurement_Contracts_Evidence_from_the_Introduction_of_Discretionary_Thresholds)
- "Public Procurement in Brazil: Evidence of Frauds Using the Newcomb-Benford Law." — [Academia.edu](https://www.academia.edu/67357190/PUBLIC_PROCUREMENT_IN_BRAZIL_EVIDENCE_OF_FRAUDS_USING_THE_NEWCOMB_BENFORD_LAW)

### DIGIWHIST und Fazekas

- Fazekas, M. & Tóth, I.J. (2016). "From corruption to state capture: A new analytical framework." *Political Research Quarterly*. — [DIGIWHIST Papers](https://digiwhist.eu/resources/research-and-policy-papers/)
- Fazekas, M. & Kocsis, G. (2020). "Uncovering High-Level Corruption: Cross-National Objective Corruption Risk Indicators Using Public Procurement Data." *British Journal of Political Science*, 50(1). — [Cambridge](https://ideas.repec.org/a/cup/bjposi/v50y2020i1p155-164_7.html)
- "A corruption risk indicator for public procurement." *European Journal of Political Economy* (2021). — [ScienceDirect](https://www.sciencedirect.com/science/article/abs/pii/S0176268021001166)
- OECD/Fazekas (2025). "Developing a data-driven corruption risk model." — [GovTransparency](https://www.govtransparency.eu/wp-content/uploads/2025/11/OECD_Developingadata-drivencorruptionriskmodeltostrengthenintegrityinBelgium_2025_.pdf)

### Behoerden-Tools und Leitfaeden

- OECD (2025). "Guidelines for Fighting Bid Rigging in Public Procurement (2025 Update)." — [OECD](https://www.oecd.org/en/publications/2025/09/oecd-guidelines-for-fighting-bid-rigging-in-public-procurement-2025-update_127880ea.html)
- OECD (2022). "Data screening tools in competition investigations." DAF/COMP/WP3(2022)5. — [OECD](https://one.oecd.org/document/DAF/COMP/WP3(2022)5/en/pdf)
- OCP (2024). "Red flags in public procurement." — [Open Contracting Partnership](https://www.open-contracting.org/wp-content/uploads/2024/12/OCP2024-RedFlagProcurement-1.pdf)
- Bundeskartellamt (2015). "Hinweise zur Erkennung von Submissionsabsprachen." — [Bundeskartellamt](https://www.bundeskartellamt.de/SharedDocs/Meldung/EN/Pressemitteilungen/2015/19_08_2015_Broschuere_Submissionsabsprachen.html)
- CMA (2017). "Screening for Cartels Tool." — [GOV.UK](https://www.gov.uk/government/news/cma-launches-digital-tool-to-fight-bid-rigging)
- Deutsche Bahn Kartellscreening. — [ResearchGate](https://researchgate.net/publication/371709353_Die_Entwicklung_eines_Kartellscreening-Tools_bei_der_Deutsche_Bahn_AG) / [Beschaffung Aktuell](https://beschaffung-aktuell.industrie.de/einkauf/wie-algorithmen-den-heuhaufen-durchdringen/)
- KFTC BRIAS. — [OECD Fighting Bid Rigging Report (2016)](https://www.oecd.org/content/dam/oecd/en/publications/reports/2016/09/fighting-bid-rigging-in-public-procurement-report-on-implementing-the-oecd-recommendation_5cf813ae/57b223af-en.pdf)

### Open-Source / Tools

- [OpenTender.eu — GitHub](https://github.com/okfde/opentender.eu)
- [TEDective](https://docs.tedective.org)
- [ExtracTED — GitHub](https://github.com/ONSBigData/ExtracTED)
- [OP-TED eForms SDK — GitHub](https://github.com/OP-TED/eForms-SDK)
- [Seibel, R. "Collusion by Exclusion in Public Procurement."](https://reginaseibel.github.io/publication/collusion/collusion.pdf)
