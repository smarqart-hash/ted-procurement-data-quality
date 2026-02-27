# Lead-Investigation-Plan: Stufe 2 — Systematische Verfolgung

> **Datum:** 2026-02-26
> **Status:** Entwurf
> **Basis:** Scoring v1.2, Cluster-Report, Deepdive-Report
> **Datenbasis:** 115.494 Bauvergaben (CPV 45), Deutschland, 2018-2023, TED
> **Vorgaenger:** `docs/plans/2026-02-26-stufe1-desk-research.md` (Stufe 1, abgeschlossen)

**Terminologie:** Alle Befunde sind statistische Auffaelligkeiten, keine Tatsachenbehauptungen.
Begriffe wie "Integritaets-Indikator" und "Indikatorendichte" — niemals "Korruption" oder "Betrug".

---

## Inhaltsverzeichnis

1. [Executive Summary](#1-executive-summary)
2. [Priorisierungs-Matrix](#2-priorisierungs-matrix)
3. [Lead 1: Splitting-Cluster (388 Faelle)](#3-lead-1-splitting-cluster)
4. [Lead 2: Bremen-Preiseffekt](#4-lead-2-bremen-preiseffekt)
5. [Lead 3: Buyer-Supplier-Wiederholungspaare (432 Paare)](#5-lead-3-buyer-supplier-wiederholungspaare)
6. [Lead 4: Frankfurt am Main](#6-lead-4-frankfurt-am-main)
7. [Lead 5: Non-COVID Temporal-Shifts (446)](#7-lead-5-non-covid-temporal-shifts)
8. [Lead 6: OPE-Paradox (2.755 Faelle)](#8-lead-6-ope-paradox)
9. [Stufe 2a: Desk Research ohne neue Daten](#9-stufe-2a-desk-research)
10. [Stufe 2b: Daten-Enrichment](#10-stufe-2b-daten-enrichment)
11. [Stufe 2c: Aktive Investigation](#11-stufe-2c-aktive-investigation)
12. [Technische Roadmap (Scripts)](#12-technische-roadmap)
13. [Ressourcen-Schaetzung](#13-ressourcen-schaetzung)
14. [Go/No-Go-Kriterien](#14-go-no-go-kriterien)

---

## 1. Executive Summary

Stufe 1 (statistische Analyse) hat 6 Leads identifiziert. Stufe 2 verfolgt diese mit drei
eskalierende Methoden:

| Stufe | Methode | Kosten | Zeitraum |
|-------|---------|--------|----------|
| **2a** | Desk Research (oeffentliche Quellen, existierende Daten) | 0 EUR | 2-3 Wochen |
| **2b** | Daten-Enrichment (neue APIs, Datenquellen) | 0-500 EUR | 3-4 Wochen |
| **2c** | Aktive Investigation (IFG, Experten, Rechnungshof) | 50-500 EUR | 4-8 Wochen |

**Prinzip:** Jede Stufe liefert Go/No-Go fuer die naechste. Kein Lead wird bis Stufe 2c
verfolgt, wenn 2a keinen Substanz-Hinweis liefert.

---

## 2. Priorisierungs-Matrix

| Lead | Substanz | Machbarkeit (Code) | Manueller Aufwand | Prioritaet |
|------|----------|--------------------|--------------------|------------|
| **1: Splitting** | Hoch — 0% Schwellenwert-Naehe bei Top-3 | Hoch — Enrichment via TED | Mittel | **P1** |
| **2: Bremen** | Mittel — Preiseffekt koennte Marktstruktur sein | Hoch — Vollstaendig skriptbar | Gering | **P2** |
| **3: Buyer-Supplier** | Mittel — Handelsregister noetig fuer Substanz | Mittel — API-Abfragen | Hoch | **P3** |
| **4: Frankfurt** | Gering — Score-Unterschied klein (0.384 vs. 0.231 Bund) | Hoch — Dekomposition skriptbar | Gering | **P4** |
| **5: Temporal-Shifts** | Gering — Viele harmlose Erklaerungen | Hoch — Bereits berechnet | Hoch | **P5** |
| **6: OPE-Paradox** | Gering — 92% Datenartefakte in Top-50 (Deepdive) | Mittel — v1.2 Filter angewendet | Gering | **P6** |

**Empfehlung:** Lead 1 + 2 parallel starten, Lead 3 nach Enrichment-Infrastruktur.
Lead 4-6 nur bei freien Kapazitaeten.

---

## 3. Lead 1: Splitting-Cluster (388 Faelle)

### Warum dieser Lead am staerksten ist

- 0.0% Schwellenwert-Naehe = Auftragsvolumen liegt EXAKT am EU-Schwellenwert
- Top-3 Faelle (ABD Suedbayern, GSW, Klinikum Braunschweig) haben 0.0-0.1% Proximity
- Splitting ist der Indikator mit der klarsten regulatorischen Implikation:
  Unterschreitung des EU-Schwellenwerts umgeht Transparenzpflichten

### 3.1 Stufe 2a: Desk Research

#### Schritt 1: TED-Volltexte der Top-30 Cluster abrufen

- **Input:** `notice_ids` aus `find_splitting_clusters()` (Notebook 05)
- **Methode:** TED Search API, Volltexte als HTML/PDF herunterladen
- **URL:** `https://ted.europa.eu/en/notice/-/detail/{NOTICE_ID}`
- **API:** `https://api.ted.europa.eu/v3/notices/{NOTICE_ID}`
- **Expected Output:** Ausschreibungstexte mit CPV-Codes, Losaufteilung, Zeitplanung
- **Pruefung:**
  - Gleicher Leistungsgegenstand in mehreren Bekanntmachungen?
  - Zeitliche Abfolge: Wurden Lose kuenstlich getrennt?
  - CPV-Code: Identisch oder nur benachbart?
- **Umsetzung:** Python-Script (TED API Client)
- **Zeitaufwand:** 2-3 Stunden
- **Go/No-Go:** Falls >= 5 von 30 Clustern inhaltlich zusammenhaengende Leistungen zeigen → weiter

#### Schritt 2: Rechnungshof-Berichte durchsuchen

- **Input:** Buyer-Namen der Top-30 Splitting-Cluster
- **Quellen:**
  - Bayern (ABD Suedbayern): Bayerischer Oberster Rechnungshof → https://www.orh.bayern.de/berichte/jahresberichte/
  - Niedersachsen (GSW): LRH Niedersachsen → https://www.lrh.niedersachsen.de/
  - Braunschweig: LRH Niedersachsen
  - Bundesrechnungshof: https://www.bundesrechnungshof.de/de/veroeffentlichungen
- **Methode:** Volltextsuche in Jahresberichten 2018-2025 nach Buyer-Namen
- **Expected Output:** Bereits bekannte Beanstandungen? Vergabeverstösse?
- **Umsetzung:** Manuell (PDFs herunterladen + Suche) oder Script mit PDF-Parsing
- **Zeitaufwand:** 4-6 Stunden (manuell), 1-2 Stunden (Script) + 1h manuell Review
- **Go/No-Go:** Treffer = starke Bestaetigung, kein Treffer = neutral (nicht entkraeftend)

#### Schritt 3: Presserecherche Top-10 Splitting-Buyer

- **Input:** Top-10 Buyer-Namen
- **Quellen:**
  - Google News: `"[Buyer-Name]" AND (Vergabe OR Auftrag OR Splitting OR Bauauftrag)`
  - FragDenStaat: https://fragdenstaat.de/suche/?q=[Buyer-Name]
  - Vergabeblog: https://vergabeblog.de/?s=[Buyer-Name]
- **Expected Output:** Medienberichte, bestehende IFG-Anfragen, Vergabekammer-Entscheidungen
- **Umsetzung:** Semi-automatisch (Suchabfragen generieren, manuell sichten)
- **Zeitaufwand:** 3-4 Stunden
- **Go/No-Go:** Medientreffer = erhoehte investigative Relevanz

### 3.2 Stufe 2b: Daten-Enrichment

#### Schritt 4: Unterschwellen-Vergaben der Top-10 Buyer

- **Hypothese:** Wenn ein Buyer oberhalb des Schwellenwerts splittet, gibt es moeglicherweise
  weitere Auftraege knapp unterhalb, die in TED nicht erscheinen
- **Datenquellen:**
  - **Datenservice Oeffentlicher Einkauf** (primaer, Open Data):
    - API: https://www.oeffentlichevergabe.de/documentation/swagger-ui/opendata/
    - Formate: eForms-DE, CSV, OCDS
    - Abdeckung: Bund + teilweise Laender + Unterschwelle
  - **Laenderportale** (sekundaer, Scraping noetig):
    - Bayern: https://www.auftraege.bayern.de/
    - NRW: https://www.evergabe.nrw.de/VMPCenter
    - Niedersachsen: https://vergabe.niedersachsen.de/
  - **bund.de Ausschreibungen:** https://www.service.bund.de/IMPORTE/Ausschreibungen/
- **Methode:**
  1. Top-10 Buyer-Namen im Datenservice suchen
  2. Alle Vergaben desselben Buyers in +/- 180 Tagen um die Splitting-Cluster abrufen
  3. Pruefen: Gibt es zusaetzliche Unterschwellen-Vergaben im gleichen CPV?
- **Expected Output:** Erweitertes Cluster-Bild (Ober- + Unterschwelle)
- **Umsetzung:** Python-Script (REST-API-Client fuer Datenservice)
- **Zeitaufwand:** 8-12 Stunden (API-Exploration + Script)
- **Go/No-Go:** Falls Unterschwellen-Auftraege das Cluster-Volumen ueber den Schwellenwert
  heben → starkes Signal

#### Schritt 5: TED Full-Text-Vergleich innerhalb Cluster

- **Input:** Alle notice_ids eines Splitting-Clusters
- **Methode:**
  1. TED API: Ausschreibungstexte (description, lots) als Volltext abrufen
  2. Text-Similarity (TF-IDF oder Sentence Embeddings) zwischen Clustermitgliedern
  3. Hohe Aehnlichkeit = gleicher Leistungsgegenstand → Splitting-Indiz
- **Expected Output:** Similarity-Matrix pro Cluster
- **Umsetzung:** Python-Script (TED API + scikit-learn TF-IDF)
- **Zeitaufwand:** 6-8 Stunden
- **Go/No-Go:** Similarity > 0.7 bei >= 3 Clustern → investigativ relevant

### 3.3 Stufe 2c: Aktive Investigation

#### Schritt 6: IFG-Anfrage fuer Top-3 Faelle

- **Ziel:** Vergabeakte anfordern — Bedarfsermittlung, Markterkundung, Bieterliste
- **Adressat:**
  - ABD Suedbayern → Autobahn GmbH, Niederlassung Suedbayern
    (Bundesunternehmen → IFG Bund anwendbar)
  - GSW Gemeinschaftsstadtwerke → Kommune, jeweiliges Landes-IFG
  - Klinikum Braunschweig → Niedersachsen NUIG/IFG
- **Methode:** FragDenStaat (https://fragdenstaat.de/anfrage-stellen/)
- **Inhalt der Anfrage:**
  - Vergabevermerk (Paragraph 20 VOB/A bzw. Paragraph 8 VgV)
  - Wertschaetzung / Kostenberechnung
  - Dokumentation der Losbildung
  - Bieterliste (anonymisiert, nur Anzahl)
- **Kosten:** 0 EUR (FragDenStaat), ggf. 20-50 EUR Gebuehren bei Landes-IFG
- **Zeitaufwand:** 2h Erstellung + 4-8 Wochen Bearbeitungsfrist
- **Go/No-Go:** Vergabevermerk zeigt bewusste Losaufteilung → Substanz

---

## 4. Lead 2: Bremen-Preiseffekt

### Warum dieser Lead relevant ist

- Mean Score +24% ueber Bundesdurchschnitt
- Treiber: Indikator 5 (Preisanomalie) = 0.637 (2.5x Bundesmittel)
- Deepdive hat gezeigt: Bremen bleibt auch bei OPE-only auf Platz 1
- Nur 3 dominante Auftraggeber: Immobilien Bremen, Fischereihafen, Gesundheit Nord
- 31.6% Platzhalter-Anteil (hoechster in D) — nach v1.2-Filter teilweise bereinigt

### 4.1 Stufe 2a: Desk Research

#### Schritt 1: Preisverteilung Bremen vs. Bund dekomponieren

- **Input:** `integrity_scores_v12.parquet` + `clean.parquet` (Bremen-Subset)
- **Methode:**
  1. Bremen-Records filtern (NUTS3 = DE5)
  2. VALUE_EURO-Verteilung nach CPV-Division (4-Steller) vs. Bund plotten
  3. Pruefen: Weichen Bremens Preise generell ab, oder nur in bestimmten CPVs?
  4. Platzhalter-Rate pro Buyer in Bremen vs. Bund
- **Expected Output:** CPV-spezifische Preisvergleiche, Platzhalter-Analyse
- **Umsetzung:** Python-Script oder Notebook-Erweiterung
- **Zeitaufwand:** 3-4 Stunden
- **Go/No-Go:** Wenn Preiseffekt auf 1-2 CPVs oder Buyers konzentriert → weiter

#### Schritt 2: Rechnungshof Bremen 2018-2025

- **Quellen:**
  - Jahresberichte: https://www.rechnungshof.bremen.de/berichte-presse/
  - Sonderberichte: ebenda, Archiv
- **Suche nach:** "Immobilien Bremen", "Bauauftrag", "Vergabe", "Wirtschaftlichkeit"
- **Bekanntes:** Rechnungshof Bremen 2023 bemangelte bereits Wirtschaftlichkeitsuntersuchungen
  und Bauabrechnungen (aus Webrecherche)
- **Expected Output:** Bestaetigte Beanstandungen bei den 3 Top-Buyern?
- **Umsetzung:** Manuell (PDF-Download + Volltextsuche)
- **Zeitaufwand:** 3-4 Stunden
- **Go/No-Go:** Rechnungshof-Beanstandung bei Immobilien Bremen → starke Bestaetigung

#### Schritt 3: Immobilien Bremen AoeR — Strukturanalyse

- **Methode:**
  - Handelsregister-Eintrag pruefen (https://www.handelsregister.de/)
  - Rechtsform AoeR: Wer ist Aufsichtsrat? Wer entscheidet ueber Vergaben?
  - Organisationsstruktur: Gibt es eine Vergabestelle? Wie viele Mitarbeiter?
- **Quelle:** Jahresbericht Immobilien Bremen (oeffentlich, auf Website)
- **Expected Output:** Organisatorische Erklaerung fuer hohe Auffaelligkeit?
- **Zeitaufwand:** 2 Stunden
- **Go/No-Go:** Zentralisierte Vergabe mit wenig Personal → erhoehtes Fehlerpotential

### 4.2 Stufe 2b: Daten-Enrichment

#### Schritt 4: Bremen Unterschwellen-Vergaben

- **Datenquelle:** Datenservice Oeffentlicher Einkauf
  - Bremen ist Mitentwickler des Datenservice → vermutlich gute Abdeckung
  - API: https://www.oeffentlichevergabe.de/
- **Methode:** Alle Bremer Vergaben (Ober- + Unterschwelle) abrufen, Preisverteilung vergleichen
- **Expected Output:** Ist der Preiseffekt auch unterschwellig sichtbar?
- **Zeitaufwand:** 4-6 Stunden
- **Go/No-Go:** Gleicher Effekt unterschwellig → systemisch; nur oberschwellig → Datenqualitaet

#### Schritt 5: CPV-Benchmark: Bremen vs. vergleichbare Stadtstaaten

- **Vergleichsgruppe:** Hamburg (DE6), Berlin (DE3) — gleiche Rechtsform (Stadtstaat)
- **Methode:** Preis-Zscore pro CPV-Division, nur OPE, Bremen vs. Hamburg vs. Berlin
- **Expected Output:** Ist Bremen ein Ausreisser oder liegt es im Stadtstaat-Korridor?
- **Umsetzung:** Python-Script (existierende Daten, kein Enrichment noetig)
- **Zeitaufwand:** 2-3 Stunden
- **Go/No-Go:** Bremen Ausreisser auch vs. Stadtstaaten → weiter; im Korridor → Lead entkraeftet

### 4.3 Stufe 2c: Aktive Investigation

#### Schritt 6: IFG-Anfrage an Immobilien Bremen

- **Ziel:** Vergabeverfahren-Statistik 2018-2023 anfordern
- **Inhalt:**
  - Anzahl der durchgefuehrten Vergabeverfahren pro Jahr
  - Anzahl offener vs. nicht-offener Verfahren
  - Personalbestand Vergabestelle
  - Durchschnittliche Angebotszahl pro Verfahren
- **Adressat:** Immobilien Bremen AoeR, Theodor-Heuss-Allee 14, 28215 Bremen
- **Rechtsgrundlage:** BremIFG (Bremer Informationsfreiheitsgesetz)
- **Kosten:** 0 EUR (BremIFG gebuehrenfrei)
- **Zeitaufwand:** 1h Erstellung + 4 Wochen Frist
- **Go/No-Go:** Vergleich der Selbstauskunft mit TED-Daten

---

## 5. Lead 3: Buyer-Supplier-Wiederholungspaare (432 Paare)

### Warum dieser Lead relevant ist

- Deutsches Museum + Alpha Grundbesitz: 45 Vergaben — extrem hoch
- SBH Hamburg + Otto Wulff: 17 Vergaben, 121.7M EUR Volumen
- Fraunhofer + Pleitz: 15 Vergaben — bundesweit verteilter Auftraggeber
- Entity Resolution bereits angewendet (v1.1), diese Zahlen sind bereinigt

### 5.1 Stufe 2a: Desk Research

#### Schritt 1: Top-10 Paare im Handelsregister pruefen

- **Input:** Top-10 Buyer-Supplier-Paare aus `find_suspicious_pairs()`
- **Methode:**
  - Supplier im Handelsregister suchen: https://www.handelsregister.de/
  - Gesellschafter, Geschaeftsfuehrer, Sitz, Gruendungsdatum
  - Verbindungen zwischen Buyer-Personal und Supplier-Gesellschaftern?
  - Abgleich: Gleiche Adressen? Gleiche Personen in verschiedenen Unternehmen?
- **Expected Output:** Gesellschafter-Strukturen der Top-10 Supplier
- **Umsetzung:** Manuell (Handelsregister ist kostenlos einsehbar, Abruf kostenpflichtig 4.50 EUR)
- **Zeitaufwand:** 4-6 Stunden (10 Unternehmen, je 30 Min.)
- **Kosten:** 45 EUR (10x Registerauszug a 4.50 EUR) oder 0 EUR (nur Uebersicht)
- **Go/No-Go:** Personelle Verflechtungen → starkes Signal

#### Schritt 2: Rahmenvertraege identifizieren

- **Hypothese:** Viele Wiederholungen koennten durch Rahmenvertraege erklaert werden
- **Methode:**
  1. TED-Volltexte der Paare abrufen
  2. Suche nach "Rahmenvereinbarung", "framework agreement", ID_TYPE=7
  3. Wenn Rahmenvertrag → harmlose Erklaerung
- **Expected Output:** Anteil der Paare mit Rahmenvertrag
- **Umsetzung:** Python-Script (TED API + Textsuche)
- **Zeitaufwand:** 3-4 Stunden
- **Go/No-Go:** >= 50% Rahmenvertraege → Lead abgestuft; < 20% → weiter

#### Schritt 3: Vergabekammer-Entscheidungen

- **Datenquelle:**
  - Vergabekammer-Entscheidungen (oeffentlich): https://www.bundeskartellamt.de/DE/Vergaberecht/
  - Landesvergabekammern (laenderspezifisch)
  - OpenJur: https://openjur.de/ (Suche nach Buyer/Supplier-Kombination)
- **Methode:** Buyer + Supplier Namen in Entscheidungsdatenbanken suchen
- **Expected Output:** Bereits bekannte Vergabeverfahrens-Rügen?
- **Zeitaufwand:** 3-4 Stunden
- **Go/No-Go:** Bestehende Ruegen → erhoehte Relevanz

### 5.2 Stufe 2b: Daten-Enrichment

#### Schritt 4: Handelsregister-API fuer Gesellschafter-Netzwerke

- **Datenquellen (in Prioritaetsreihenfolge):**
  1. **OffeneRegister.de** (kostenlos, CC BY):
     - Basis-Daten, aber nicht vollstaendig
     - URL: https://offeneregister.de/
  2. **handelsregister.ai** (kostenpflichtig, API):
     - Vollstaendig, taeglich aktualisiert
     - URL: https://handelsregister.ai/en/documentation
     - Kosten: Ab 49 EUR/Monat (100 Requests)
  3. **OpenCorporates** (kostenlos fuer Recherche):
     - Aggregiert aus vielen Quellen
     - URL: https://opencorporates.com/
- **Methode:**
  1. Top-30 Supplier-Unternehmen per API abfragen
  2. Gesellschafter und Geschaeftsfuehrer extrahieren
  3. Netzwerk-Graph: Personen als Knoten, Unternehmen als Kanten
  4. Pruefen: Gibt es Personen, die in mehreren Supplier-Unternehmen auftreten?
- **Expected Output:** Gesellschafter-Netzwerk der Top-30 Supplier
- **Umsetzung:** Python-Script (API-Client + networkx)
- **Zeitaufwand:** 8-12 Stunden
- **Kosten:** 0-49 EUR (je nach Datenquelle)
- **Go/No-Go:** Personelle Ueberlappung → starkes Signal

#### Schritt 5: Bundesanzeiger-Jahresabschluesse

- **Datenquelle:** https://www.bundesanzeiger.de/
- **Methode:** Jahresabschluesse der Top-10 Supplier abrufen
  - Umsatzentwicklung pruefen: Korreliert Umsatzwachstum mit Vergabezunahme?
  - Mitarbeiterzahl vs. Auftragsvolumen: plausibel?
- **Expected Output:** Finanzielle Plausibilitaetspruefung
- **Umsetzung:** Manuell (Bundesanzeiger ist kostenlos, aber nicht API-zugaenglich)
- **Zeitaufwand:** 5-8 Stunden (10 Unternehmen)
- **Go/No-Go:** Implausible Umsatz-/Mitarbeiter-Verhaeltnisse → weiter

### 5.3 Stufe 2c: Aktive Investigation

#### Schritt 6: IFG-Anfrage fuer Top-3 Paare

- **Konkrete Anfragen:**
  1. Deutsches Museum + Alpha Grundbesitz (45 Vergaben):
     - An: Deutsches Museum, Muenchen → BayDIG (Bayerisches Digitalgesetz)
     - Inhalt: Vergabevermerke fuer Bauauftraege 2018-2023 an Alpha Grundbesitz
  2. SBH Hamburg + Otto Wulff (121.7M EUR):
     - An: SBH Schulbau Hamburg → HmbTG (Hamburger Transparenzgesetz)
     - Inhalt: Rahmenvertraege, Vergabedokumentation
     - Vorteil: HmbTG ist eines der staerksten Transparenzgesetze in D
  3. Fraunhofer + Pleitz (15 Vergaben):
     - An: Fraunhofer-Gesellschaft → IFG Bund
     - Inhalt: Vergabestrategie fuer wiederkehrende Bauauftraege

---

## 6. Lead 4: Frankfurt am Main (Score 0.384)

### 6.1 Stufe 2a: Desk Research

#### Schritt 1: Indikator-Dekomposition Frankfurt

- **Methode:** Gleiche Analyse wie Bremen (regionale Dekomposition), existiert bereits in
  `scripts/analysis/deepdive.py` → `decompose_regional_scores()`
- **Input:** Frankfurt-Subset (CAE_TOWN = "Frankfurt am Main" oder NUTS = DE712)
- **Expected Output:** Welcher Indikator treibt den Score?
- **Umsetzung:** Python (1 Funktionsaufruf, existierender Code)
- **Zeitaufwand:** 1 Stunde
- **Go/No-Go:** Wenn Treiber = Preisanomalie → moeglicherweise gleicher Effekt wie Bremen

#### Schritt 2: Top-Buyer in Frankfurt identifizieren

- **Methode:** Buyer-Level-Aggregation fuer Frankfurt, sortiert nach Mean Score
- **Expected Output:** Welche Frankfurter Behoerden treiben den Score?
- **Umsetzung:** 1 pandas groupby (existierende Daten)
- **Zeitaufwand:** 30 Minuten

### 6.2 Stufe 2b: Nicht empfohlen

Score-Differenz (0.384 vs. 0.231 Bund) ist moderat. Frankfurt hat als Finanzmetropole
spezifische Baumarkt-Bedingungen (hohe Baukosten, wenige Grossanbieter). Enrichment nur
bei ueberraschendem 2a-Befund.

---

## 7. Lead 5: Non-COVID Temporal-Shifts (446 Buyer)

### 7.1 Stufe 2a: Desk Research

#### Schritt 1: Top-20 Shifts nach externen Ereignissen pruefen

- **Input:** `find_temporal_shifts()` aus `deepdive.py` → Top-20 Non-COVID
- **Methode:**
  1. Buyer-Name + Shift-Zeitraum extrahieren
  2. Google News Suche: `"[Buyer]" AND (Vergabe OR Reorganisation OR Personal)`
  3. Pruefen: Personalwechsel? Reorganisation? Vergabeskandal?
- **Expected Output:** Externe Erklaerungen fuer Score-Spruenge
- **Umsetzung:** Semi-manuell (Suchlinks generieren per Script, manuell sichten)
- **Zeitaufwand:** 4-6 Stunden
- **Go/No-Go:** Wenn >= 5 von 20 mit bekannten Ereignissen korrelieren → Methode validiert

#### Schritt 2: Shift-Richtung analysieren

- **Hypothese:** Abrupte Score-Anstiege sind investigativer als Score-Rueckgaenge
- **Methode:** Top-20 nach positivem Delta (Score steigt) filtern
- **Expected Output:** Buyer mit ploetzlich verschlechterten Indikatoren
- **Umsetzung:** Python (existierender Code)
- **Zeitaufwand:** 30 Minuten

### 7.2 Stufe 2b/2c: Nicht empfohlen fuer isolierte Verfolgung

Temporal-Shifts sind ein **Kontextsignal**, kein eigenstaendiger Lead. Sie werden relevant,
wenn sie bei einem Buyer auftreten, der AUCH in Lead 1, 2 oder 3 erscheint.

---

## 8. Lead 6: OPE-Paradox (2.755 offene Verfahren im Top-5%)

### 8.1 Stufe 2a: Desk Research

#### Schritt 1: v1.2-Re-Analyse

- **Status:** BEREITS ABGESCHLOSSEN
- **Ergebnis:** 46/50 Top-OPE-Anomalien waren Datenartefakte (VALUE_EURO = 0.01)
- **v1.2-Filter:** VALUE_EURO < 100 → Ind 5 = NaN, Ind 6 = 0
- **Verbleibende echte Anomalien:** ~150 Faelle (P95, nach v1.2-Bereinigung)

#### Schritt 2: Verbleibende 150 OPE-Anomalien stichprobenartig pruefen

- **Methode:** Zufallsstichprobe von 20 aus 150, TED-Volltexte pruefen
- **Pruefkriterien:**
  - Liegt eine Lot-Aggregation vor (mehrere Lose, ein Zuschlag)?
  - Handelt es sich um Verlängerungen/Aenderungen bestehender Vertraege?
  - Ist der CPV-Code korrekt zugeordnet?
- **Expected Output:** Klassifikation der Stichprobe (echte Anomalie / Datenqualitaet / plausibel)
- **Umsetzung:** Semi-manuell (Script generiert TED-Links, manuell pruefen)
- **Zeitaufwand:** 3-4 Stunden
- **Go/No-Go:** Wenn > 50% der Stichprobe echte Anomalien → weiter; sonst → Lead schliessen

### 8.2 Stufe 2b/2c: Nur bei positivem 2a

Wenn > 50% echte Anomalien: TED-Volltext-Enrichment + Copy-Paste-Spec-Analyse (Embeddings).
Sonst: Lead wird geschlossen und als "primaer Datenqualitaets-Problem" dokumentiert.

---

## 9. Stufe 2a: Desk Research (Gesamtuebersicht)

### Was ist OHNE neue Daten machbar?

| Nr | Aktion | Lead | Typ | Zeitaufwand | Prioritaet |
|----|--------|------|-----|-------------|------------|
| 2a-1 | TED-Volltexte Top-30 Splitting-Cluster | 1 | Script | 3h | P1 |
| 2a-2 | Rechnungshof-Berichte (Bremen, Bayern, NDS) | 1, 2 | Manuell | 6h | P1 |
| 2a-3 | Presserecherche Top-10 Splitting-Buyer | 1 | Semi-auto | 4h | P1 |
| 2a-4 | Bremen Preisdekomposition (CPV-Level) | 2 | Script | 3h | P2 |
| 2a-5 | Bremen vs. Stadtstaaten-Benchmark | 2 | Script | 2h | P2 |
| 2a-6 | Immobilien Bremen Strukturanalyse | 2 | Manuell | 2h | P2 |
| 2a-7 | Handelsregister Top-10 Supplier (manuell) | 3 | Manuell | 6h | P3 |
| 2a-8 | Rahmenvertrags-Check (TED-Volltexte) | 3 | Script | 4h | P3 |
| 2a-9 | Frankfurt Dekomposition | 4 | Script | 1h | P4 |
| 2a-10 | Top-20 Temporal-Shifts Presserecherche | 5 | Semi-auto | 5h | P5 |
| 2a-11 | OPE-Stichprobe (20 aus 150) | 6 | Semi-auto | 4h | P6 |

**Gesamt Stufe 2a: ~40 Stunden (2-3 Arbeitswochen bei Teilzeit)**

---

## 10. Stufe 2b: Daten-Enrichment (Gesamtuebersicht)

### Neue Datenquellen

| Quelle | URL | Lizenz | Kosten | Nutzen |
|--------|-----|--------|--------|--------|
| **Datenservice Oeffentl. Einkauf** | https://www.oeffentlichevergabe.de/ | Open Data | 0 EUR | Unterschwellen-Vergaben (primaer) |
| **TED Search API** | https://api.ted.europa.eu/ | CC BY 4.0 | 0 EUR | Volltexte, erweiterte Metadaten |
| **OffeneRegister.de** | https://offeneregister.de/ | CC BY | 0 EUR | Basis-Handelsregisterdaten |
| **handelsregister.ai** | https://handelsregister.ai/ | Kommerziell | 49 EUR/Mo | Vollstaendige HR-Daten per API |
| **OpenCorporates** | https://opencorporates.com/ | Frei (Recherche) | 0 EUR | Internationale Unternehmens-Daten |
| **Bundesanzeiger** | https://www.bundesanzeiger.de/ | Frei (manuell) | 0 EUR | Jahresabschluesse |

### Enrichment-Schritte

| Nr | Aktion | Lead | Quelle | Zeitaufwand | Prioritaet |
|----|--------|------|--------|-------------|------------|
| 2b-1 | Unterschwellen-Vergaben Top-10 Splitting-Buyer | 1 | Datenservice | 10h | P1 |
| 2b-2 | TED-Volltext-Vergleich (Text-Similarity) | 1 | TED API | 8h | P1 |
| 2b-3 | Bremen Unterschwellen-Daten | 2 | Datenservice | 5h | P2 |
| 2b-4 | Gesellschafter-Netzwerk Top-30 Supplier | 3 | HR-API | 10h | P2 |
| 2b-5 | Bundesanzeiger Jahresabschluesse | 3 | Bundesanzeiger | 6h | P3 |

**Gesamt Stufe 2b: ~40 Stunden (3-4 Arbeitswochen bei Teilzeit)**

### Technische Voraussetzungen

1. **TED API Client:** Anonymer Zugang, kein API-Key noetig fuer publizierte Notices
2. **Datenservice Oeffentl. Einkauf:** Open-Data-Schnittstelle, kein Account noetig
3. **handelsregister.ai:** Account + API-Key (49 EUR/Monat)
4. **Alle anderen:** Kostenlos, kein Account

---

## 11. Stufe 2c: Aktive Investigation (Gesamtuebersicht)

### IFG-Anfragen

| Nr | Adressat | Lead | Rechtsgrundlage | Kosten | Erfolgsaussicht |
|----|----------|------|-----------------|--------|-----------------|
| 2c-1 | Autobahn GmbH NL Suedbayern | 1 | IFG Bund | 0-50 EUR | Mittel (Bundesunternehmen) |
| 2c-2 | Klinikum Braunschweig | 1 | NdsIFG | 0-30 EUR | Mittel |
| 2c-3 | Immobilien Bremen AoeR | 2 | BremIFG | 0 EUR | Hoch (gebuehrenfrei) |
| 2c-4 | Deutsches Museum Muenchen | 3 | BayDIG | 0 EUR | Mittel-Hoch |
| 2c-5 | SBH Hamburg | 3 | HmbTG | 0 EUR | Hoch (Transparenzportal) |
| 2c-6 | Fraunhofer-Gesellschaft | 3 | IFG Bund | 0-50 EUR | Mittel |

**Empfehlung:** Mit 2c-3 (Bremen) und 2c-5 (Hamburg) beginnen — beste Rechtsgrundlage.

### Experten-Kontakte

| Kategorie | Konkret | Zweck |
|-----------|---------|-------|
| **Vergaberecht** | Prof. Dr. Thorsten Siegel (FU Berlin) | Methodische Validierung |
| **Vergaberecht** | RA Dr. Martin Buecker (Vergaberecht.de) | Rechtliche Einschaetzung |
| **Rechnungshof** | Landesrechnungshof Bremen, Pruefer Bauwesen | Kontext Bremen-Effekt |
| **Journalismus** | CORRECTIV, Recherchedesk | Kooperation bei Einzelfaellen |
| **Open Contracting** | Open Contracting Partnership (OCP) | Methodischer Austausch |
| **Wissenschaft** | Mihaly Fazekas (CEU, DIGIWHIST) | Scoring-Validierung |

### Rechnungshof-Berichte systematisch auswerten

| Bundesland | URL | Relevante Leads |
|------------|-----|-----------------|
| Bremen | https://www.rechnungshof.bremen.de/berichte-presse/ | Lead 2 |
| Bayern | https://www.orh.bayern.de/berichte/jahresberichte/ | Lead 1 (ABD Suedbayern) |
| Niedersachsen | https://www.lrh.niedersachsen.de/ | Lead 1 (Klinikum BS) |
| Hamburg | https://www.rechnungshof.hamburg.de/ | Lead 3 (SBH) |
| Hessen | https://rechnungshof.hessen.de/ | Lead 4 (Frankfurt) |
| Bund | https://www.bundesrechnungshof.de/ | Lead 3 (Fraunhofer), Lead 1 (Autobahn GmbH) |

---

## 12. Technische Roadmap (Scripts)

### Neue Module

| Script | Zweck | Lead | Geschaetzter Umfang |
|--------|-------|------|---------------------|
| `scripts/enrichment/ted_fulltext.py` | TED API Client: Volltexte, Lots, Descriptions | 1, 3, 6 | ~200 Zeilen |
| `scripts/enrichment/datenservice_client.py` | Datenservice Oeffentl. Einkauf API | 1, 2 | ~300 Zeilen |
| `scripts/enrichment/handelsregister.py` | HR-API Client (OffeneRegister oder handelsregister.ai) | 3 | ~200 Zeilen |
| `scripts/enrichment/text_similarity.py` | TF-IDF / Embedding-Similarity fuer Ausschreibungstexte | 1 | ~150 Zeilen |
| `scripts/analysis/lead_investigation.py` | Lead-spezifische Analysefunktionen (Dekomposition etc.) | Alle | ~400 Zeilen |
| `notebooks/07_lead_investigation.ipynb` | Hauptnotebook Stufe 2a | Alle | ~500 Zellen |

### Neue Tests

| Testdatei | Umfang |
|-----------|--------|
| `tests/enrichment/test_ted_fulltext.py` | ~10 Tests |
| `tests/enrichment/test_datenservice_client.py` | ~10 Tests |
| `tests/enrichment/test_text_similarity.py` | ~8 Tests |
| `tests/analysis/test_lead_investigation.py` | ~15 Tests |

### Dependencies (requirements.in Ergaenzungen)

```
# Stufe 2b Enrichment
requests>=2.31  # HTTP-Client (bereits vorhanden)
beautifulsoup4>=4.12  # HTML-Parsing TED-Volltexte
lxml>=5.0  # XML-Parsing TED-API-Responses
```

Keine neuen Heavy Dependencies noetig. scikit-learn (TF-IDF) und networkx sind bereits installiert.

---

## 13. Ressourcen-Schaetzung

### Zeitplan (1-2 Personen, Teilzeit)

```
Woche 1-2:  Stufe 2a Lead 1 + 2 (TED-Volltexte, Rechnungshof, Preisdekomposition)
Woche 3:    Stufe 2a Lead 3 + 4 (Handelsregister manuell, Rahmenvertraege)
Woche 4:    Gate 2a — Go/No-Go pro Lead
Woche 5-6:  Stufe 2b (Datenservice API, TED Enrichment, Text-Similarity)
Woche 7-8:  Stufe 2b (Handelsregister-API, Gesellschafter-Netzwerke)
Woche 9:    Gate 2b — Go/No-Go pro Lead
Woche 10-12: Stufe 2c (IFG-Anfragen abschicken, Experten kontaktieren)
Woche 13-16: Antworten einsammeln, Synthese
```

### Kosten-Schaetzung

| Posten | Kosten |
|--------|--------|
| Handelsregister-Auszuege (10x) | 45 EUR |
| handelsregister.ai API (1 Monat) | 49 EUR |
| IFG-Gebuehren (6 Anfragen) | 0-150 EUR |
| **Gesamt** | **94-244 EUR** |

---

## 14. Go/No-Go-Kriterien

### Gate 2a (nach Woche 4)

| Lead | Go-Kriterium | No-Go-Kriterium |
|------|-------------|-----------------|
| 1 | >= 5/30 Cluster mit inhaltlich zusammenhaengenden Leistungen | Alle Cluster sind verschiedene Gewerke |
| 2 | Rechnungshof-Beanstandung ODER Preis-Effekt auf 1-2 Buyer konzentriert | Preiseffekt gleichmaessig ueber alle CPVs + alle Buyer |
| 3 | >= 3 Paare OHNE Rahmenvertrags-Erklaerung | >= 80% durch Rahmenvertraege erklaert |
| 4 | Treiber NICHT Preisanomalie allein | Gleicher Effekt wie Bremen → kein eigener Lead |
| 5 | Korrelation mit bekannten Ereignissen bei >= 5/20 | Keine erklaerbaren Muster |
| 6 | > 50% der 20er-Stichprobe = echte Anomalien | < 30% echte Anomalien |

### Gate 2b (nach Woche 9)

| Lead | Go-Kriterium | No-Go-Kriterium |
|------|-------------|-----------------|
| 1 | Unterschwellen-Vergaben erhoehen Cluster-Volumen | Keine Unterschwellen-Vergaben im Zeitfenster |
| 2 | Preiseffekt auch unterschwellig sichtbar | Nur oberschwellig → Datenqualitaet |
| 3 | Personelle Verflechtungen in Gesellschafter-Netzwerk | Keine Ueberlappungen, reine Marktstruktur |

### Projekt-Abbruch-Kriterien

- Alle 6 Leads erreichen No-Go bei Gate 2a → Methodik ist valide, aber keine investigativen
  Einzelfaelle identifizierbar. Ergebnis: methodischer Forschungsbeitrag, keine Investigation.
- Rechtliche Bedenken: Falls IFG-Anfragen systematisch abgelehnt werden oder rechtliche
  Risiken erkennbar werden (Persoenlichkeitsrechte, Geschaeftsgeheimnisse).
- Ressourcen-Erschoepfung: Falls Stufe 2b keine der Top-APIs zugaenglich ist.

---

## Anhang A: Lead-uebergreifende Queries

### Overlap-Analyse: Welche Buyer erscheinen in mehreren Leads?

Buyer die in >= 2 Leads auftauchen, haben die hoechste investigative Prioritaet.

```python
# Pseudo-Code (zu implementieren in lead_investigation.py)
def find_cross_lead_buyers(
    splitting_clusters: pd.DataFrame,
    suspicious_pairs: pd.DataFrame,
    regional_scores: pd.DataFrame,
    temporal_shifts: pd.DataFrame,
) -> pd.DataFrame:
    """Findet Buyer die in mehreren Leads erscheinen."""
    # Buyer aus jedem Lead extrahieren
    # Intersection bilden
    # Sortieren nach Anzahl der Leads
```

### Priority-Score

```
Priority = (Anzahl_Leads * 3) + (Max_Score * 2) + (Volumen_EUR / 1e9)
```

---

## Anhang B: Relevante bestehende Funktionen

| Funktion | Modul | Nutzen fuer Stufe 2 |
|----------|-------|---------------------|
| `find_splitting_clusters()` | cluster_investigation.py | Lead 1: Ausgangsdaten |
| `find_suspicious_pairs()` | cluster_investigation.py | Lead 3: Ausgangsdaten |
| `compute_regional_scores()` | cluster_investigation.py | Lead 2, 4: Dekomposition |
| `find_ope_anomalies()` | cluster_investigation.py | Lead 6: Ausgangsdaten |
| `build_buyer_supplier_network()` | deepdive.py | Lead 3: Netzwerk-Basis |
| `decompose_regional_scores()` | deepdive.py | Lead 2, 4: Indikator-Aufschluesselung |
| `validate_ope_top_n()` | deepdive.py | Lead 6: Artefakt-Pruefung |
| `find_temporal_shifts()` | deepdive.py | Lead 5: Ausgangsdaten |
| `compute_buyer_hhi()` | deepdive.py | Lead 3: Konzentrations-Kontext |

---

## Referenzen

- [Cluster-Report](2026-02-26-phase4a-cluster-report.md)
- [Deepdive-Report](2026-02-26-phase4a-deepdive-report.md)
- [Scoring v1.2 Config](../../config/scoring_v1.2.yaml)
- [Stufe 1 Desk Research](2026-02-26-stufe1-desk-research.md)
- [TED API Docs](https://docs.ted.europa.eu/api/latest/index.html)
- [TED Developer Docs](https://docs.ted.europa.eu/home/index.html)
- [Datenservice Oeffentlicher Einkauf](https://www.bescha.bund.de/DE/ElektronischerEinkauf/Datenservice_Oeffentlicher_Einkauf/)
- [Datenservice Open-Data-Schnittstelle](https://www.oeffentlichevergabe.de/)
- [OffeneRegister.de](https://offeneregister.de/)
- [handelsregister.ai API](https://handelsregister.ai/en/documentation)
- [FragDenStaat](https://fragdenstaat.de/)
- [Rechnungshof Bremen](https://www.rechnungshof.bremen.de/berichte-presse/)
- [Bayerischer Oberster Rechnungshof](https://www.orh.bayern.de/berichte/jahresberichte/)
