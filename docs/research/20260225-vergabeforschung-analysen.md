# Was machen die konkret? Analysen, Pipelines, Ergebnisse, Luecken

## Executive Summary

Die aktive Vergabeforschung laesst sich in drei Saeulen gliedern: (1) Integritaetsindikatoren und Scoring, dominiert vom DIGIWHIST-CRI und dessen Derivaten; (2) Open-Source-Pipelines, insbesondere die OCP-Kingfisher-Familie und der DIGIWHIST-Java-Stack; (3) ML-basierte Auffaelligkeitserkennung, bei der Gradient Boosting und Netzwerkanalyse die besten Ergebnisse liefern (F1 ~0.76, Accuracy ~85%). Deutschland ist ein blinder Fleck: Es gibt keine systematische datengetriebene Integritaetsanalyse deutscher Vergabedaten. Die groessten methodischen Luecken sind fehlende Ground-Truth-Daten fuer Validierung, unvollstaendige Datenfelder (besonders bei Fristen und Wertangaben), und die mangelnde Reproduzierbarkeit vieler akademischer Ansaetze. Unser Projekt kann diese Luecke fuer den deutschen Bausektor (CPV 45) schliessen.

## 1. Integritaetsindikatoren und Scoring-Systeme

### 1.1 DIGIWHIST Composite Risk Indicator (CRI)

Der CRI ist der de-facto-Standard fuer Integritaets-Scoring in der europaeischen Vergabeforschung. Entwickelt von Fazekas & Kocsis (2020), operationalisiert auf 2.8 Mio. Vertraegen in 28 EU-Laendern (2009–2014), spaeter erweitert auf 4 Mio. Vertraege in 32 Laendern (2011–2021).

**Methodik:**
- Outcome-Variable: Single Bidding (einziger Bieter in wettbewerbsrelevanten Verfahren)
- Input-Red-Flags (gleichgewichtet):
  1. Keine Bekanntmachung veroeffentlicht
  2. Eingeschraenktes Verfahren (nicht-offen)
  3. Sehr kurze Bewerbungsfrist
  4. Schwer quantifizierbare Bewertungskriterien
  5. Ungewoehnlich kurze Entscheidungszeit
- Variablen-Selektion: Nur Flags mit statistisch signifikantem Koeffizienten in Regression auf Single Bidding
- Aggregation: Gleichgewichtung (wie von Fazekas begruendet: keine belastbare theoretische Basis fuer Differentialgewichtung)
- Normalisierung: Z-Score innerhalb Verfahrenstyp und Sektor

**Validierung:**
- Korrelation mit etablierten Laender-Indizes (CPI, WGI)
- Mikro-Level-Tests: Politische Verbindungen, Wahlzyklen
- Coverage-Metrik: Score nur belastbar bei >= 3 berechenbaren Indikatoren

### 1.2 EU Single Market Scoreboard — Procurement

Die EU-Kommission (DG GROW) bewertet alle Mitgliedstaaten anhand von 12 Indikatoren mit Ampelsystem. Die drei hoechstgewichteten (3x):

| Indikator | Gewicht | Bewertungsbasis |
|-----------|---------|-----------------|
| Single Bidder | 3x | Anteil Einbieter-Verfahren |
| No Calls for Bids | 3x | Anteil ohne Bekanntmachung |
| Publication Rate | 3x | Anteil veroeffentlichter Verfahren |

**Datenquelle:** TED CSV (DG GROW) und DIGIWHIST TED CSV (opentender.eu).

**Kritik (akademisch):**
- Schwellenwerte nicht empirisch begruendet
- Keine Erfassung von Integritaetsrisiken, administrativer Belastung, Professionalisierung
- Nur Teilbild der Vergabe-Performance

### 1.3 Transparency International Integrity Watch Red Flags

20 Risikoindikatoren, aufgeteilt in zwei Phasen:

**Pre-Evaluation (vor Zuschlag):**
- Laenge der Bewerbungsfrist
- Anzahl eingegangener Angebote
- Verfahrensart

**Post-Evaluation (nach Zuschlag):**
- Zeitspanne zwischen Bewertung und Vertragsschluss
- Ausschluss des guenstigsten Anbieters
- Differenz zwischen Schaetzwert und Zuschlagspreis
- Differenz zwischen Zuschlagspreis und Vertragspreis

**Abdeckung:** TED-Daten 2020–2022. Laenderversionen fuer Italien, Portugal u.a.

**Wichtig:** "Flagged procedures do not necessarily entail instances of mismanagement" — gleiche Terminologie-Philosophie wie unser Projekt.

### 1.4 DoZorro (Ukraine)

Das fortgeschrittenste nationale Monitoring-System weltweit:
- 40 automatisierte Risikoindikatoren
- ML-gestuetztes Early Warning System ab Planungsphase
- Feedback-Loop: Aktivisten melden Auffaelligkeiten, KI aktualisiert Gewichtung
- **Public BI**: Oeffentliches Analyse-Dashboard (Planung, Vergabe, Vertrag)
- **Professional BI**: Lizenzversion fuer Strafverfolgungs- und Antikorruptionsbehoerden
- Datenbasis: Komplettes ProZorro-System (Ukraine, OCDS-Format)

### 1.5 World Bank GRAS und ProACT

**GRAS (Governance Risk Assessment System):**
- ML-basierte Auffaelligkeitserkennung fuer Regierungsvertraege
- Pilotierung in Brasilien
- Ergebnisse: 850+ Lieferanten mit Kollusions-Indikatoren, 450 potenzielle Strohmaenner, 500 Faelle von Eigenvertraegen durch Beamte

**ProACT (Procurement Anticorruption and Transparency):**
- Zusammenarbeit World Bank + GTI Budapest
- 46 Laender, 21 Mio. Vertraege, 5 Mio. Lieferanten, 1 Mio. Einkaufsstellen
- Harmonisierte Daten aus nationalen eGP-Systemen
- 7 individuelle Integritaets-Risikoindikatoren (basierend auf GPPD)

### 1.6 OECD Data-Driven Corruption Risk Model

Neuestes Projekt (2025): Datengetriebenes Modell fuer Belgien, entwickelt in Zusammenarbeit mit GTI Budapest. Verknuepfung von Vergabedaten mit Unternehmensregistern, Vermoegenserklaerungen und politischen Spendenlisten.

## 2. Open-Source-Pipelines und Tools

### 2.1 OCP Kingfisher-Familie

| Tool | Funktion | Technologie | GitHub |
|------|----------|-------------|--------|
| **Kingfisher Collect** | Download von OCDS-Daten | Python/Scrapy | [open-contracting/kingfisher-collect](https://github.com/open-contracting/kingfisher-collect) |
| **Kingfisher Process** | Speicherung + Vorverarbeitung in SQL | Python/PostgreSQL | [open-contracting/kingfisher-process](https://github.com/open-contracting/kingfisher-process) |
| **Kingfisher Summarize** | SQL-Aggregationstabellen | Python/SQL | [open-contracting/kingfisher-summarize](https://github.com/open-contracting/kingfisher-summarize) |
| **Kingfisher Colab** | Utility-Funktionen fuer Notebooks | Python | [open-contracting/kingfisher-colab](https://github.com/open-contracting/kingfisher-colab) |
| **notebooks-ocds** | Analyse-Notebooks | Jupyter | [open-contracting/notebooks-ocds](https://github.com/open-contracting/notebooks-ocds) |

**Architektur:** Scrapy-Spider → JSON Lines → PostgreSQL → SQL Views → Jupyter Notebooks.
Produktionsreif, aktiv gewartet, gut dokumentiert.

### 2.2 DIGIWHIST/Opentender Stack

| Komponente | Funktion | Technologie | GitHub |
|------------|----------|-------------|--------|
| **digiwhist/master** | ETL: Fetch, Convert, Clean, Reconcile | Java | [digiwhist/master](https://github.com/digiwhist/master) |
| **okfde/opentender.eu** | Frontend-Portale fuer 33 Laender | Angular/Node.js | [okfde/opentender.eu](https://github.com/okfde/opentender.eu) |

**Output:** OCDS-formatierte JSON Lines, Bulk-Download unter opentender.eu/download.
**Status:** Forschungsprojekt abgeschlossen (2018), Portal weiterhin online, aber begrenzt gewartet.

### 2.3 OpenProcurement / ProZorro (Ukraine)

| Komponente | Funktion | Technologie |
|------------|----------|-------------|
| **BPM Engine** | Geschaeftsprozess-Steuerung | Python |
| **API** | Datenbereitstellung (OCDS) | REST/JSON |
| **Auction Module** | E-Auktions-Durchfuehrung | Python/JS |

Betreibt ProZorro, ProZorro.sale, Rialto und MTender. Vollstaendig Open Source.

### 2.4 OCCRP Aleph

Investigativ-Datenbank mit 170+ oeffentlichen Quellen. Verknuepft Unternehmens-, Grundbuch- und Vergabedaten. Nicht primaer fuer systematische Analyse, sondern fuer journalistische Recherche.

## 3. ML-Ergebnisse: Was funktioniert, was nicht?

### 3.1 Systematische Review (2024/2025)

Eine Systematic Mapping Study (Mai 2024, 93 Studien aus 6000+ Papers) zeigt:

| Aspekt | Ergebnis |
|--------|----------|
| **Haeufigste Methoden** | Gradient Boosting, Random Forest, Logistic Regression, SNA |
| **Beste Accuracy** | ~85% (Gradient Boosting Machines auf historischen Daten) |
| **Beste F1-Scores** | ~0.76 (nach Hyperparameter-Optimierung, Online Sales) |
| **Precision** | 0.46 → 0.72 (nach Optimierung) |
| **Recall** | 0.81 (relativ stabil) |
| **Grundrichtung** | Modelle bewegen sich Richtung Early Warning Systems |
| **Haeufigste Fraud-Typen** | Kollusion, Absprachen, Interessenkonflikte |

### 3.2 Weltbank GRAS (Brasilien-Pilot)

| Metrik | Ergebnis |
|--------|----------|
| Lieferanten mit Kollusions-Indikatoren | 850+ |
| Potenzielle Strohmaenner | 450+ |
| Eigenvertraege durch Beamte | 500+ |
| Methode | Decision Trees (Random Forest, GBM) |

### 3.3 Netzwerkanalyse-Ergebnisse

- Bipartite Graphen (Auftraggeber-Lieferant) in 25 EU-Laendern analysiert (>4 Mio. Vertraege)
- Netzwerk-Entropie und bedingte Entropie als Marktstruktur-Indikatoren
- Community Detection in bipartiten Graphen fuer Cluster-Erkennung
- GraphSAGE-Algorithmen fuer Kollusions-Identifikation (neuester Ansatz, 2025)

### 3.4 NLP/Text-Mining

- Katona & Fazekas (2024): Text-Mining auf ungarische Ausschreibungstexte zur Identifikation versteckter Wettbewerbsbarrieren
- OCP AI-Netzwerk: Lateinamerika-Forscher nutzen AI-Techniken auf OCDS-Daten
- Embedding-Similarity fuer Copy-Paste-Erkennung: Konzeptionell beschrieben, aber wenige reproduzierbare Studien

## 4. Methodische Luecken und blinde Flecken

### 4.1 Ground-Truth-Problem

Das fundamentale Problem der Vergabeforschung: Es gibt keine zuverlaessige "Label"-Quelle. Bekannte Faelle (Kartellverfahren, Strafurteile) sind stark selektiert und nicht repraesentativ. Die meisten ML-Modelle trainieren daher auf Proxy-Labels (Single Bidding als Outcome) oder arbeiten unueberwacht (Anomaly Detection).

### 4.2 Datenqualitaet und -vollstaendigkeit

| Problem | Betroffene Felder | Auswirkung |
|---------|-------------------|------------|
| **Fehlende Wertangaben** | estimated_value, award_value | Preisanomalien nicht berechenbar |
| **Inkonsistente Fristen** | submission_deadline, publication_date | Frist-Indikator unzuverlaessig |
| **Fehlende Bieteranzahl** | number_of_tenders | Single-Bidder-Rate unberechenbar |
| **Unstrukturierte Texte** | Ausschreibungsgegenstand, Kriterien | NLP erforderlich |
| **Entity-Resolution** | Firmen- und Behoerdennamen | Matching-Problem bei Namensvarianten |

### 4.3 Deutschland-spezifische Luecken

**Deutschland ist ein blinder Fleck in der datengetriebenen Vergabeforschung:**

- Kein zentrales, maschinenlesbares Vergaberegister (oeffentlichevergabe.de deckt nur Oberschwellenbereich ab)
- Unterschwellenbereich laenderspezifisch fragmentiert
- Wenige akademische Arbeiten mit deutschen Vergabedaten (Ausnahme: Giuffrida am ZEW nutzt TED-Daten fuer Deutschland)
- ifo Institut forscht zu Innovationsbeschaffung, aber nicht zu Integritaetsindikatoren
- Keine deutsche Entsprechung zu DoZorro oder Integrity Watch
- TED-Daten fuer Deutschland vorhanden, aber selten systematisch auf Auffaelligkeiten analysiert

### 4.4 Validierungsprobleme

- Korrelation CRI ↔ CPI ist notwendige, aber nicht hinreichende Validierung
- Mikro-Validierung (Wahlzyklen, politische Verbindungen) in wenigen Laendern durchgefuehrt
- Cross-Validation von ML-Modellen oft auf demselben Datensatz — External Validation fehlt
- Temporal Validation (Training auf Zeitraum A, Test auf Zeitraum B) selten

### 4.5 Reproduzierbarkeit

- DIGIWHIST/GTI-Datensaetze sind oeffentlich → reproduzierbar
- Kingfisher-Tools sind Open Source → reproduzierbar
- Viele akademische ML-Paper ohne Code-Release → nicht reproduzierbar
- Weltbank GRAS/ProACT: Methodik beschrieben, aber Daten teilweise restriktiv

## 5. Konkrete laufende Analysen (Stand 2025/2026)

| Analyse | Betreiber | Status | Reproduzierbar? |
|---------|-----------|--------|-----------------|
| CRI-Update 32 Laender | GTI Budapest | Laufend (neue Version 2025) | Ja (Daten + Methodik oeffentlich) |
| OECD Corruption Risk Model Belgien | OECD + GTI | 2025 veroeffentlicht | Teilweise (Methodik oeffentlich, Daten laenderspezifisch) |
| Integrity Watch Red Flags EU | TI EU | Aktiv (2020–2022 Daten) | Ja (Tool online) |
| DoZorro ML-Update | TI Ukraine | Laufend (trotz Krieg aktiv) | Nein (proprietaeres ML-Modell) |
| ProACT 46-Laender-Dashboard | Weltbank + GTI | Aktiv | Nein (Forschungszugang) |
| ZEW Procurement Research | Giuffrida et al. | Laufend | Teilweise (Working Papers) |
| ECA Special Report (Europaeischer Rechnungshof) | EU ECA + GTI | 2023 veroeffentlicht | Ja (Methodik-Note oeffentlich) |
| Systematic Mapping Study Fraud Detection | Akademisch (EPJ Data Science) | 2025 veroeffentlicht | Ja (Meta-Review) |

## 6. Was kann man nachbauen?

### 6.1 Sofort reproduzierbar

1. **CRI-Berechnung auf TED-Daten**: Methodik in Fazekas & Kocsis (2020) beschrieben, Daten ueber opentender.eu oder TED API verfuegbar. Gleichgewichtete Red Flags, Z-Score-Normalisierung.

2. **Kingfisher-Pipeline aufsetzen**: OCP-Tools installieren, Scrapy-Spider fuer TED konfigurieren, Daten in PostgreSQL laden, Summarize-Views erstellen.

3. **Single Market Scoreboard replizieren**: TED CSV herunterladen, 12 Indikatoren berechnen, Ampelsystem nachstellen.

4. **Bipartite Netzwerkanalyse**: Auftraggeber-Lieferant-Graph aus TED-Daten extrahieren, NetworkX oder igraph, Betweenness/Community Detection.

### 6.2 Mit Aufwand reproduzierbar

5. **Gradient Boosting Classifier**: Features aus CRI-Indikatoren + Kontextvariablen, XGBoost/LightGBM, Cross-Validation — aber Ground-Truth-Problem bleibt.

6. **NLP auf Ausschreibungstexte**: TED-Texte extrahieren, Embeddings berechnen (text-embedding-3-small), Cosine Similarity fuer Copy-Paste-Erkennung — empirische Kalibrierung noetig.

### 6.3 Nicht reproduzierbar

7. **DoZorro ML-Modell**: Proprietaer, Feedback-Loop mit Aktivisten nicht transferierbar.
8. **Weltbank GRAS**: Daten restriktiv, Modell nicht veroeffentlicht.

## Relevanz fuer unser Projekt

- **CRI als validierte Baseline**: Unsere 8 Kern-Indikatoren bilden eine Obermenge des CRI. Wir koennen die Fazekas-Methodik 1:1 als Referenz-Implementierung nutzen und um Vertragsnachtraege und Auftragssplitting erweitern.
- **Deutschland-Luecke ist unsere Nische**: Keine existierende Analyse fokussiert systematisch auf deutsche Bauauftraege. Unser CPV-45-Fokus auf TED-Daten (2018–2023) ist ein genuiner Forschungsbeitrag.
- **Kingfisher als Architektur-Vorbild**: Scrapy → PostgreSQL → SQL Views → Notebooks entspricht unserem geplanten Stack (TED API → Supabase → Scoring → Dashboard). Die OCP-Notebooks liefern wiederverwendbare Analyse-Patterns.
- **ML-Ergebnisse setzen Erwartungen**: F1 ~0.76, Accuracy ~85% sind realistische Benchmarks. Ground-Truth bleibt unser groesstes methodisches Risiko — die Coverage-Metrik und der Disclaimer sind deshalb essentiell.
- **Netzwerkanalyse als Phase-5-Feature**: Die Literatur bestaetigt, dass bipartite Graph-Analysen empirische Kalibrierung und groessere Datenmengen benoetigen. Unsere Entscheidung, dies als "experimentell" zu klassifizieren, ist durch den Forschungsstand gedeckt.

## Quellen

- Fazekas & Kocsis (2020) — CRI Methodik: https://www.cambridge.org/core/journals/british-journal-of-political-science/article/abs/uncovering-highlevel-corruption-crossnational-objective-corruption-risk-indicators-using-public-procurement-data/8A1742693965AA92BE4D2BA53EADFDF0
- CRI-Datensatz (QoG Goeteborg): https://datafinder.qog.gu.se/dataset/cri
- DIGIWHIST Daten & Papers: https://digiwhist.eu/resources/research-and-policy-papers/
- GTI 2025 Data Processing: https://www.govtransparency.eu/government-transparency-institute-2025-public-procurement-data-processing-version-1-0/
- GTI Improving Procurement Outcomes Review (2025): https://www.govtransparency.eu/improving-public-procurement-outcomes-a-review-of-tools-and-the-state-of-the-evidence-base/
- EU Single Market Scoreboard — Procurement: https://single-market-scoreboard.ec.europa.eu/business-framework-conditions/public-procurement_en
- Single Market Scoreboard Methodology Critique: https://www.howtocrackanut.com/blog/2019/4/16/data-and-procurement-policy-some-thoughts-on-the-single-market-scoreboard
- ECA Methodology Note (2023): https://www.govtransparency.eu/wp-content/uploads/2023/11/ECA_Methodology_notes_final.pdf
- TI Integrity Watch Red Flags: https://transparency.eu/integrity-watch-red-flags/
- TI Red Flags Tool: http://redflags.integritywatch.eu/
- TI Red Flags Methodology (Ungarn): https://www.redflags.eu/files/redflags-summary-en.pdf
- DoZorro 5 Years: https://ti-ukraine.org/en/project/dozorro-5-years/
- DoZorro BI Insights (OCP): https://www.open-contracting.org/2024/12/04/how-to-make-better-public-procurement-decisions-with-business-intelligence-insights-from-ukraine/
- World Bank Data Analytics Blog: https://blogs.worldbank.org/en/governance/data-analytics-against-corruption--advancing-accountability-in-p
- World Bank GRAS Blog: https://blogs.worldbank.org/en/governance/how-world-bank-using-data-better-detect-fraud-and-corruption
- World Bank ProACT Blog: https://blogs.worldbank.org/en/governance/power-of-global-data-and-analytics-in-strengthening-the-accounta
- World Bank Government Analytics (ML Chapter): https://thedocs.worldbank.org/en/doc/4f1c2860cabbf9779190ecef849aa4e5-0050042023/original/GAH-CHAPTER-16.pdf
- OECD Data-Driven Corruption Risk Model (Belgien, 2025): https://www.govtransparency.eu/wp-content/uploads/2025/11/OECD_Developingadata-drivencorruptionriskmodeltostrengthenintegrityinBelgium_2025_.pdf
- OECD Procurement Risk Management: https://www.oecd.org/content/dam/oecd/en/publications/reports/2023/06/managing-risks-in-the-public-procurement-of-goods-services-and-infrastructure_b0d29f96/45667d2f-en.pdf
- OECD Public Integrity Indicators: https://oecd-public-integrity-indicators.org/
- Kingfisher Collect (GitHub): https://github.com/open-contracting/kingfisher-collect
- Kingfisher Process (GitHub): https://github.com/open-contracting/kingfisher-process
- Kingfisher Summarize (GitHub): https://github.com/open-contracting/kingfisher-summarize
- Kingfisher Colab (GitHub): https://github.com/open-contracting/kingfisher-colab
- OCP Notebooks OCDS (GitHub): https://github.com/open-contracting/notebooks-ocds
- DIGIWHIST Master ETL (GitHub): https://github.com/digiwhist/master
- Opentender.eu Portal (GitHub): https://github.com/okfde/opentender.eu
- OpenProcurement / ProZorro: https://openprocurement.io/en
- OCCRP Aleph: https://aleph.occrp.org/
- Systematic Mapping Study Fraud Detection (2025): https://link.springer.com/article/10.1140/epjds/s13688-025-00569-3
- Fraud Detection Systematic Review (2022): https://link.springer.com/article/10.1007/s41109-022-00523-6
- Netzwerkanalyse Procurement (Wachs et al. 2019): https://link.springer.com/article/10.1007/s41060-019-00204-1
- Network Analysis Greek Procurement (2023): https://link.springer.com/article/10.1007/s40812-023-00291-z
- GraphSAGE Collusion Detection (2025): https://link.springer.com/chapter/10.1007/978-3-031-82427-2_3
- OCP Red Flags Guide: https://www.open-contracting.org/wp-content/uploads/2016/11/OCP2016-Red-flags-for-integrityshared-1.pdf
- RICG Guide Data Science Procurement (2023): https://ricg.org/wp-content/uploads/2023/01/Guide-to-identify-corruptions-risks-in-public-procurement-using-data-science.pdf
- Giuffrida (ZEW Profil): https://www.zew.de/en/team/lgi/
- ifo Beschaffung & Innovation: https://vergabeblog.de/2025-04-09/ifo-institut-oeffentliche-beschaffung-kann-staerkeren-beitrag-zur-innovationsfoerderung-leisten/
