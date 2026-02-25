# Wer forscht aktiv mit Vergabedaten? Akteure, Methoden, Datensaetze

## Executive Summary

Die Vergabeforschung wird von einem ueberschaubaren, aber gut vernetzten Netzwerk aus akademischen Gruppen, Forschungsinstituten und NGOs getragen. Zentrale Figur ist Mihaly Fazekas (CEU/GTI Budapest), dessen DIGIWHIST-Projekt den Composite Risk Indicator (CRI) entwickelt hat — die methodische Grundlage fuer die meisten europaweiten Integritaetsanalysen. Die Open Contracting Partnership (OCP) stellt mit dem OCDS-Standard und den Kingfisher-Tools die technische Infrastruktur bereit. Am ZEW Mannheim forscht Leonardo Giuffrida als einer der wenigen Oekonomen explizit zu deutschen Vergabedaten. Die Weltbank hat mit ProACT und GRAS operationale Systeme aufgebaut, die ML-basierte Auffaelligkeitsanalysen in 46 Laendern ermoeglichen. Die wichtigsten Methoden reichen von statistischen Red-Flag-Indikatoren ueber Netzwerkanalyse bis zu Gradient Boosting und NLP-Ansaetzen. Saemtliche Akteure nutzen primaer TED-Daten (EU) oder nationale OCDS-Feeds.

## 1. Akademische Forschungsgruppen

### 1.1 Mihaly Fazekas und das GTI-Netzwerk

Fazekas ist Managing Director des Government Transparency Institute (GTI) in Budapest und war wissenschaftlicher Leiter des EU-Horizon-2020-Projekts DIGIWHIST (2015–2018). Er entwickelte den CRI — einen gleichgewichteten Composite-Indikator aus Red Flags wie Single Bidding, fehlende Bekanntmachung, kurze Fristen und eingeschraenkte Verfahren.

**Schluessel-Paper:**
- Fazekas, M. & Kocsis, G. (2020): "Uncovering High-Level Corruption: Cross-National Objective Corruption Risk Indicators Using Public Procurement Data." *British Journal of Political Science*, 50(1), 155–164.
- Fazekas, M. & Toth, I.J. (2016): "From Corruption to State Capture." *Political Research Quarterly*, 69(2).
- Fazekas, M., Toth, B. & Poltoratskaia, A. (2023): "Corruption Risks and State Capture in Bulgarian Public Procurement." World Bank Policy Research Working Paper 10444.
- Fazekas, M. & Ferrali, R. (2023): "Advances in Measuring Corruption." GTI Working Paper.
- Katona, E. & Fazekas, M. (2024): "Hidden Barriers to Open Competition" — NLP/Text-Mining auf ungarische Vergabedaten.

**Methoden:** Regression (OLS, Logit), Red-Flag-Indikatoren, Gleichgewichtung, Z-Score-Normalisierung, Text-Mining
**Datensaetze:** TED (32 Laender), nationale Register (Ungarn, Bulgarien), GPPD (72 Mio. Vertraege, 42 Laender)

### 1.2 Giancarlo Spagnolo und SITE Stockholm

Spagnolo ist Professor an der Universitaet Rom Tor Vergata und am Stockholm Institute of Transition Economics (SITE) der Stockholm School of Economics. Seine Forschung fokussiert auf Verfahrensdesign, Manipulation und Schwellenwert-Effekte.

**Schluessel-Paper:**
- Coviello, D., Guglielmo, A., Lotti, C. & Spagnolo, G. (2022/2024): "Procurement with Manipulation." SSRN.
- Chiappinelli, O., Giuffrida, L.M. & Spagnolo, G. (2023): "Public Procurement as an Innovation Policy." SSRN.
- Decarolis, F., Giuffrida, L.M., Iossa, E., Mollisi, V. & Spagnolo, G. (2020): "Bureaucratic Competence and Procurement Outcomes." NBER Working Paper 24201.

**Methoden:** Oekonomische Theorie, RDD (Regression Discontinuity), empirische Auktionsanalyse
**Datensaetze:** Italienische CONSIP-Daten, schwedische TED-Daten, US Federal Procurement

### 1.3 Decio Coviello (HEC Montreal)

Canada Research Chair in Economics. Spezialisierung auf Kollusion, politische Verbindungen und Tenure-Effekte in Vergabemaerkten.

**Schluessel-Paper:**
- Coviello, D. & Gagliarducci, S. (2017): "Building Political Collusion: Evidence from Procurement Auctions." *Review of Economic Studies*.
- Clark, R., Coviello, D. & De Leverano, A. (2020): "Complementary Bidding and the Collusive Arrangement." SSRN.

**Methoden:** Strukturschaetzung, Bid-Pattern-Analyse, Clustering-Erkennung
**Datensaetze:** Italienische Kommunalvergabe (2000–2005), kanadische Kartelluntersuchungen

### 1.4 Francesco Decarolis (Bocconi/NBER)

Forschung zu Auktionsdesign, Vertragsnachtraegen (Contract Amendments) und Vergabemechanismen.

**Schluessel-Paper:**
- Decarolis, F. (2014): "Awarding Price, Contract Performance and Bids Screening." SSRN.
- Decarolis, F. (2018): "Comparing Public Procurement Auctions." *International Economic Review*.

**Methoden:** Strukturelle Auktionsmodelle, empirische Mechanismus-Vergleiche
**Datensaetze:** Italienische oeffentliche Bauauftraege

### 1.5 Leonardo Giuffrida (ZEW Mannheim)

Einer der wenigen Forscher mit explizitem Deutschland-Bezug. Senior Researcher am ZEW Leibniz-Zentrum fuer Europaeische Wirtschaftsforschung, Abteilung Unternehmensbesteuerung und oeffentliche Finanzen.

**Schluessel-Paper:**
- Cappelletti, M. & Giuffrida, L.M. (2024): "Targeted Bidders in Government Tenders." SSRN.
- Cappelletti, M. & Giuffrida, L.M. (2024): "Procuring Survival." *Journal of Industrial Economics*.

**Methoden:** Oekonometrie, kausale Inferenz, Matching-Verfahren
**Datensaetze:** TED-Daten, italienische/europaeische Vergabedaten, US Federal Procurement (FPDS)

### 1.6 Roberto Caranta (Universitaet Turin)

Juristisch orientiert, Fokus auf EU-Vergaberecht und nachhaltige Beschaffung. Leitet die European Procurement Law Group (EPLG) und einen Master-Studiengang zu Public Procurement Management.

**Schluessel-Paper:**
- Caranta, R. & Sanchez-Graells, A. (2023): *European Public Procurement: Commentary on Directive 2014/24/EU.* Edward Elgar.
- Caranta, R. & Janssen, W. (2023): *Mandatory Sustainability Requirements in EU Public Procurement Law.* Bloomsbury.

**Methoden:** Rechtsvergleichung, Regulierungsanalyse
**Datensaetze:** EU-Richtlinien-Texte, Rechtsprechung

## 2. Forschungsinstitute

| Institut | Land | Schwerpunkt | Schluessel-Outputs |
|----------|------|-------------|-------------------|
| **GTI Budapest** (Government Transparency Institute) | Ungarn | CRI-Indikatoren, 170-Laender-Datensaetze, ProACT-Zusammenarbeit mit Weltbank | GPPD, DIGIWHIST-Daten, CRI-Methodologie |
| **ZEW Mannheim** (Leibniz-Zentrum) | Deutschland | Vergabe und Innovation, Bieterverhalten, Buerokratische Kompetenz | ZEW Discussion Papers, Giuffrida et al. |
| **SITE Stockholm** (Stockholm School of Economics) | Schweden | Schwellenwert-Manipulation, Innovationsbeschaffung, Verfahrensdesign | SITE Working Papers, Spagnolo/Paltseva |
| **Cambridge Judge Business School** | UK | Quantifizierung von Integritaetsrisiken, Corporate Wrongdoing | Fazekas' fruehere Affiliation, Big-Data-Ansaetze |
| **EU JRC Ispra** | Italien | EU-weite Dateninstrumente, Policy-Support, Forschungs-Infrastruktur | JRC Data Catalogue, ueber 60 wissenschaftliche Tools |
| **OECD Public Governance** | Frankreich | Public Integrity Indicators (PIIs), Performance-Frameworks, Policy-Beratung | Government at a Glance, Procurement Performance Papers |
| **World Bank Governance GP** | USA/global | ProACT-Plattform (46 Laender, 21 Mio. Vertraege), GRAS (ML-basiert) | Policy Research Working Papers, GovTech Reports |
| **ifo Institut Muenchen** | Deutschland | Innovationsfoerderung durch oeffentliche Beschaffung, Marktanalysen | ifo-Studien zu strategischer Beschaffung |

## 3. NGOs und Think Tanks

### 3.1 Open Contracting Partnership (OCP)

Die OCP betreibt den Open Contracting Data Standard (OCDS) — den einzigen internationalen Standard fuer Vergabedaten, endorsed von G7 und G20. Sie stellt die Kingfisher-Tool-Familie bereit (Collect, Process, Summarize, Colab) und unterhielt ein Data Registry mit ueber 100 Publishern weltweit. Forschungsstuetzung in 12 Laendern.

### 3.2 Transparency International (TI)

TI betreibt mehrere Monitoring-Tools:
- **Integrity Watch Red Flags** (EU-weit): 20 Risikoindikatoren, aufgeteilt in Pre- und Post-Evaluation-Phase
- **Red Flags (Ungarn)**: Zusammenarbeit mit K-Monitor und Petabyte
- **DoZorro (Ukraine)**: 40 automatisierte Risikoindikatoren + ML-gestuetztes Early Warning System, betrieben von TI Ukraine

### 3.3 OCCRP (Organized Crime and Corruption Reporting Project)

OSINT-basierte Investigativ-Plattform mit Zugang zu ueber 170 oeffentlichen Quellen und 100 Mio. Leads. Aleph-Datenbank verknuepft Unternehmens-, Grundbuch- und Vergabedaten. Fokus auf investigativen Journalismus.

## 4. Datensaetze im Ueberblick

| Datensatz | Betreiber | Abdeckung | Lizenz | Format |
|-----------|-----------|-----------|--------|--------|
| **TED (Tenders Electronic Daily)** | EU-Kommission (DG GROW) | EU28+, >17 Mio. Vertraege | CC BY 4.0 | CSV, XML, API |
| **GPPD (Global Public Procurement Dataset)** | GTI Budapest | 42 Laender, 72 Mio. Vertraege | Offen | CSV |
| **Opentender.eu** | DIGIWHIST/OKF-DE | 33 EU-Laender | CC BY-NC-SA 4.0 | JSON Lines (OCDS) |
| **OCDS Data Registry** | OCP | 100+ Publisher weltweit | Variiert | JSON (OCDS) |
| **ProACT** | Weltbank + GTI | 46 Laender, 21 Mio. Vertraege | Forschungszugang | Harmonisiert |
| **CRI-Datensatz (QoG)** | Uni Goeteborg / GTI | EU28, 2011–2021 | Offen | CSV |
| **DoZorro/ProZorro** | TI Ukraine / Staat | Ukraine komplett | Offen (OCDS) | API, JSON |
| **KONEPS** | Suedkorea | Suedkorea komplett | Offen | API |
| **oeffentlichevergabe.de** | Bund/Laender (DE) | Deutschland (unvollstaendig) | Offen | XML |

## 5. Methoden-Landschaft

| Methode | Anwendungsbereich | Schluessel-Akteure |
|---------|------------------|-------------------|
| **Red-Flag-Indikatoren** (Single Bidder, kurze Fristen, Verfahrenswechsel) | Integritaets-Screening auf Vertragsebene | Fazekas/GTI, TI, DIGIWHIST |
| **Regression (OLS, Logit, IV)** | Kausalanalyse politischer Verbindungen, Tenure-Effekte | Coviello, Spagnolo, Decarolis |
| **Gradient Boosting / Random Forest** | Klassifikation von Auffaelligkeiten, Praediktion | Weltbank GRAS, Systematic Reviews |
| **Netzwerkanalyse (bipartite Graphen)** | Marktkonzentration, Cluster-Erkennung, Betweenness | Wachs et al. (2019), Reisch et al. (2023) |
| **NLP / Text-Mining** | Ausschreibungstexte, Copy-Paste-Erkennung, Embedding-Similarity | Katona & Fazekas (2024), OCP/AI-Netzwerk |
| **Anomaly Detection (Isolation Forest, One-Class SVM)** | Unueberwachte Auffaelligkeits-Erkennung | Akademische Einzelstudien, Enterprise ML |
| **Structural Auction Models** | Auktionsdesign, Verfahrensvergleich | Decarolis, Spagnolo |
| **RDD (Regression Discontinuity)** | Schwellenwert-Manipulation | Spagnolo/Paltseva, Coviello |

## 6. Zitationsnetzwerk: Kerntexte

```
Fazekas & Kocsis (2020) ←── Grundlagenwerk, definiert CRI
    ↑ zitiert von
    ├── Weltbank Policy Papers (2023)
    ├── OECD Data-Driven Corruption Model (2025)
    ├── EU Single Market Scoreboard
    ├── TI Integrity Watch Red Flags
    └── ~200 Folgestudien (Google Scholar)

Decarolis et al. (2020) ←── Bureaucratic Competence
    ↑ zitiert von
    ├── Giuffrida-Cluster (ZEW)
    └── Spagnolo-Cluster (SITE)

Coviello & Gagliarducci (2017) ←── Political Collusion
    ↑ zitiert von
    ├── Fazekas-Cluster
    └── Netzwerkanalyse-Literatur

Wachs et al. (2019) ←── Network Science Perspective
    ↑ zitiert von
    └── Bipartite Graph Literatur
```

## Relevanz fuer unser Projekt

- **CRI-Methodik direkt uebertragbar**: Unsere 8 Kern-Indikatoren ueberlappen stark mit dem DIGIWHIST-CRI (Single Bidder, fehlende Bekanntmachung, kurze Fristen, Verfahrenswechsel). Gleichgewichtung ist Standard.
- **ZEW Mannheim als Bruecke**: Giuffrida ist der relevanteste Anknuepfungspunkt fuer Deutschland-spezifische Vergabeforschung. Seine Methoden (Matching, kausale Inferenz) koennen unsere Scoring-Validierung informieren.
- **Kingfisher als Referenz-Pipeline**: Die OCP-Tools (Collect, Process, Summarize) sind produktionsreif und Open Source — unser ETL-Design kann sich daran orientieren.
- **Weltbank ProACT zeigt Skalierung**: 46 Laender, 21 Mio. Vertraege, ML-basiert — aber mit GTI-Methodik als Basis. Bestaetigt unseren Ansatz.
- **Netzwerkanalyse ist experimentell korrekt**: Die Literatur bestaetigt, dass bipartite Graphen erst nach empirischer Kalibrierung einsetzbar sind — unsere Entscheidung, dies als "experimentell" zu klassifizieren, ist methodisch begruendet.

## Quellen

- Fazekas & Kocsis (2020): https://www.cambridge.org/core/journals/british-journal-of-political-science/article/abs/uncovering-highlevel-corruption-crossnational-objective-corruption-risk-indicators-using-public-procurement-data/8A1742693965AA92BE4D2BA53EADFDF0
- GTI Budapest: https://www.govtransparency.eu/
- GTI Research Projects: http://www.govtransparency.eu/index.php/research-projects/
- GTI Public Procurement Data Processing (2025): https://www.govtransparency.eu/government-transparency-institute-2025-public-procurement-data-processing-version-1-0/
- DIGIWHIST Research Papers: https://digiwhist.eu/resources/research-and-policy-papers/
- Open Contracting Partnership: https://www.open-contracting.org/
- OCP Research: https://www.open-contracting.org/impact/research/
- OCP Data Registry: https://data.open-contracting.org/
- Kingfisher Collect (GitHub): https://github.com/open-contracting/kingfisher-collect
- Kingfisher Process (GitHub): https://github.com/open-contracting/kingfisher-process
- Kingfisher Summarize (GitHub): https://github.com/open-contracting/kingfisher-summarize
- Opentender.eu (GitHub): https://github.com/okfde/opentender.eu
- DIGIWHIST Master (GitHub): https://github.com/digiwhist/master
- Spagnolo (Google Scholar): https://scholar.google.com/citations?user=wbzzOCEAAAAJ
- Coviello (Google Scholar): https://scholar.google.com/citations?user=uc5s5nMAAAAJ
- Giuffrida (ZEW): https://www.zew.de/en/team/lgi/
- Giuffrida (persoenlich): https://www.leonardogiuffrida.com/
- OECD Public Integrity: https://www.oecd.org/en/topics/sub-issues/public-integrity.html
- OECD Procurement Integrity: https://www.oecd.org/en/topics/sub-issues/integrity-in-public-procurement.html
- OECD Data-Driven Corruption Risk Model Belgium (2025): https://www.govtransparency.eu/wp-content/uploads/2025/11/OECD_Developingadata-drivencorruptionriskmodeltostrengthenintegrityinBelgium_2025_.pdf
- World Bank Anticorruption Data & Analytics: https://www.worldbank.org/en/programs/anticorruption-for-development/data-and-innovation
- World Bank ProACT Blog: https://blogs.worldbank.org/en/governance/power-of-global-data-and-analytics-in-strengthening-the-accounta
- World Bank ML for Governance: https://blogs.worldbank.org/en/governance/how-world-bank-using-ai-and-machine-learning-better-governance
- TI Public Procurement: https://www.transparency.org/en/our-priorities/public-procurement
- TI Integrity Watch Red Flags: https://transparency.eu/integrity-watch-red-flags/
- TI Red Flags Tool: http://redflags.integritywatch.eu/
- DoZorro (TI Ukraine): https://ti-ukraine.org/en/project/dozorro-5-years/
- OCCRP: https://www.occrp.org/en
- OCCRP Aleph: https://aleph.occrp.org/
- CRI-Datensatz (QoG): https://datafinder.qog.gu.se/dataset/cri
- EU Single Market Scoreboard Procurement: https://single-market-scoreboard.ec.europa.eu/business-framework-conditions/public-procurement_en
- Netzwerkanalyse Procurement (Wachs et al.): https://link.springer.com/article/10.1007/s41060-019-00204-1
- Systematic Review Fraud Detection (2024/2025): https://link.springer.com/article/10.1140/epjds/s13688-025-00569-3
- ifo Institut: https://vergabeblog.de/2025-04-09/ifo-institut-oeffentliche-beschaffung-kann-staerkeren-beitrag-zur-innovationsfoerderung-leisten/
- Caranta (ResearchGate): https://www.researchgate.net/profile/Roberto-Caranta
