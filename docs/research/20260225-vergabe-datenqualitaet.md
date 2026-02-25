# Datenqualitaet europaeischer Vergabedaten — Realitaetscheck

## Executive Summary

Die Datenqualitaet von TED (Tenders Electronic Daily) ist fuer analytische Zwecke erheblich eingeschraenkt. Kernfelder wie geschaetzter Auftragswert (estimated_value) fehlen in ca. 30–40% der Bekanntmachungen, die Bieteranzahl in ca. 31% der Lose. Die Abdeckung variiert stark nach Land und Zeitraum — deutsche Bekanntmachungen sind ueberdurchschnittlich vollstaendig, suedeuropaeische Laender weisen groessere Luecken auf. Die eForms-Umstellung (seit Oktober 2023) verbessert die Datenstruktur theoretisch erheblich (ca. 300 Business Terms vs. ~170 im alten Format), die praktische Umsetzung in den Mitgliedstaaten ist jedoch minimalistisch und uneinheitlich. Etwa 80–90% des deutschen Vergabevolumens liegt unter den EU-Schwellenwerten und ist in TED nicht enthalten — diese Daten sind ueber fragmentierte nationale Plattformen verteilt. Fuer unser Projekt bedeutet dies: jede Analyse muss mit systematischen Datenluecken rechnen und eine Coverage-Metrik pro Indikator fuehren.

## 1. Feldabdeckung in TED: Was fehlt systematisch?

### Kritische Felder und ihre Abdeckung

| Feld | Business Term | Abdeckungsrate (geschaetzt) | Bemerkung |
|------|---------------|----------------------------|-----------|
| Geschaetzter Wert | BT-27 | ~60–70% | Stark laenderabhaengig; DE besser als IT/PT |
| Bieteranzahl (Anzahl eingegangener Angebote) | BT-709 | ~69% | 31% fehlend laut ECA-Methodik (2023) |
| Zuschlagskriterien | BT-539, BT-540 | ~50–60% | Oft nur "Preis" oder "MEAT" ohne Gewichtung |
| Vertragslaufzeit | BT-536 | ~61% | 39% fehlend (FOPPA-Studie, franz. Daten) |
| Bewerbungsfrist | BT-131 | ~75% | 25% fehlend |
| Auftragnehmer-Identifikator | - | ~13% (Winner-ID) | 32.5% fuer Buyer-IDs (FOPPA-Analyse) |
| Subunternehmer | BT-730 | <10% | Kaum befuellt |

### Variation nach Land

- **Deutschland, Luxemburg**: ~20% des Volumens als freiwillige Unterschwellenpublikationen in TED — relativ gute Datenqualitaet
- **Italien, Portugal**: Nahe 0% freiwillige Unterschwellenpublikationen
- **Nordeuropaeische Laender** (DK, NL, FI): Tendenziell hoehere Feldabdeckung
- **Suedosteuropa** (RO, BG, HR): Niedrigere Feldabdeckung, mehr Encoding-Probleme

### Variation nach Zeitraum

- **2006–2009**: Deutlich geringere Vollstaendigkeit und Zuverlaessigkeit
- **2010–2017**: Verbesserte Struktur durch Richtlinien-Reform 2014/24/EU
- **2018–2022**: Stabiles TED-XML-Format, beste Vergleichbarkeit
- **Ab Oktober 2023**: eForms-Umstellung fuehrt zu Uebergangsbruechen

### Bekannte Datenqualitaetsprobleme in TED

1. **Duplikate**: Stornierte Bekanntmachungen wurden teilweise doppelt exportiert (einmal als storniert, einmal als aktiv)
2. **Namens-Inkonsistenz**: Auftraggebernamen sind nicht normalisiert — ein Auftraggeber kann unter verschiedenen Schreibweisen erscheinen (Entity Resolution erforderlich)
3. **Adress-Verwirrung**: TED vermischt postalische, geographische und geopostalische Adressen in inkonsistenter Weise
4. **CPV-Code-Probleme**: Keine standardisierte Zuordnung zu nationalen Branchencodes (APE, WZ-Codes); CPV-Codes auf verschiedenen Granularitaetsebenen vergeben
5. **NUTS-Code-Wechsel**: Bei Aenderungen einer Bekanntmachung muss der jeweils aktuelle NUTS-Codelist des SDK verwendet werden — historische Inkonsistenzen bei Gebietsreformen
6. **Encoding**: Sonderzeichen in Freitextfeldern, insbesondere bei nicht-lateinischen Alphabeten
7. **Lot-Duplikation**: Bei Auftraegen ohne Lose (= 1 Los) werden Daten sowohl auf Verfahrens- als auch auf Los-Ebene dupliziert
8. **Wertqualitaet**: Auftragswerte sind oft unplausibel — die EU-Kommission ersetzt fehlende Vertragswerte durch Durchschnittswerte (zwischen 4.500 und 100.000.000 EUR), was Analysen verzerrt

## 2. Unterschwellenvergaben: Die verborgenen 80%

### Das Problem

Etwa **80–90% aller oeffentlichen Auftraege in Deutschland** liegen unter den EU-Schwellenwerten und erscheinen nicht in TED. Die UVgO (Unterschwellenvergabeordnung, 2017) regelt diese national, aber ohne zentrale Datenhaltung.

### Aktuelle EU-Schwellenwerte (ab Januar 2024)

| Auftragsart | Schwellenwert |
|-------------|---------------|
| Bauleistungen | 5.382.000 EUR |
| Liefer-/Dienstleistungen (oberste Bundesbehoerden) | 143.000 EUR |
| Liefer-/Dienstleistungen (sonstige) | 221.000 EUR |
| Sektorenbereich | 443.000 EUR |

### Deutsche Vergabeplattformen (fragmentiert)

| Plattform | Ebene | Zugang |
|-----------|-------|--------|
| **evergabe-online.de** | Bund | Kostenlos, Registrierung noetig |
| **service.bund.de** | Bund, Laender, Kommunen | Zentrale Suche, kein Bulk-Download |
| **DTVP** (dtvp.de) | Uebergreifend | Freie Suche |
| **Deutsche eVergabe** | Kommunen | Plattformverbund |
| **oeffentlichevergabe.de** | Uebergreifend | Aggregator-Portal |
| **Laender-Plattformen** | Landesebene | 16 verschiedene Systeme |

### Implikationen fuer unser Projekt

- **TED-Daten bilden nur die Spitze des Eisbergs** ab — Grossauftraege ueber Schwellenwerten
- **Unterschwellenvergaben sind fuer CPV 45 (Bau) besonders relevant**, da viele kommunale Bauauftraege unter den Schwellenwerten liegen
- **Keine einheitliche API** fuer nationale Vergabedaten — Scraping waere noetig und rechtlich problematisch
- **Konsequenz**: Unser Projekt fokussiert sinnvollerweise auf TED-Daten (Oberschwelle), muss aber transparent kommunizieren, dass dies eine Teilmenge ist

## 3. eForms-Umstellung (seit Oktober 2023)

### Was hat sich geaendert?

Die Verordnung (EU) 2019/1780 fuehrte eForms als neuen Standard ein, verpflichtend seit **25. Oktober 2023**. Die wesentlichen Aenderungen:

| Aspekt | Altes Format (TED-XML) | Neues Format (eForms) |
|--------|------------------------|-----------------------|
| Business Terms | ~170 | ~300 (in 46 Formular-Subtypen) |
| Struktur | Flach, formularzentriert | Hierarchisch, objektorientiert |
| Codelisten | Statisch | Dynamisch, versioniert (SDK) |
| Identifikatoren | Unstrukturiert | Standardisiert (OCID-kompatibel) |
| Nationale Erweiterungen | Ad-hoc | Formal vorgesehen (OP-Felder) |

### Neue/verbesserte Felder in eForms

- **BT-27**: Geschaetzter Wert (klarer definiert auf Verfahrens- vs. Los-Ebene)
- **BT-171**: Rang der Angebote (Tender Rank) — NEU
- **BT-709**: Anzahl eingegangener Angebote (praeziser)
- **BT-730**: Subunternehmer-Informationen (erweitert)
- **Vertragsnachtraege**: Erstmals strukturiert erfassbar
- **E-Procurement-Methoden**: Neue Business Terms fuer elektronische Auktionen, DPS

### Uebergangsprobleme

1. **Minimalistiche Umsetzung**: Viele Mitgliedstaaten implementieren nur die Pflichtfelder — die optionalen Felder (die analytisch am wertvollsten waeren) bleiben leer
2. **Datenbruch 2023/2024**: Der Uebergang erzeugt Vergleichbarkeitsprobleme zwischen alten und neuen Bekanntmachungen
3. **SDK-Versionen**: Mehrere eForms-SDK-Versionen im Umlauf (1.7, 1.8, 1.10, 1.11+), Codelisten aendern sich zwischen Versionen
4. **Konverter-Qualitaet**: Der OP-TED/ted-xml-data-converter (XSLT) fuer Altdaten hat bekannte Einschraenkungen
5. **Kritische Bewertung**: Forschung warnt, dass "eForms as currently designed and implemented [...] will be limited and not enough to enable a data-driven policy" (Sanchez-Graells, Springer 2025)

### Public Procurement Data Space (PPDS)

Die EU plant mit dem PPDS ein uebergreifendes Analyse-Oekosystem auf eForms-Basis. Die praktische Umsetzung ist jedoch langsam und die Datenqualitaet bleibt der Engpass — nicht die Technologie.

## 4. Formatvergleich: OCDS vs. TED-XML vs. eForms

| Kriterium | OCDS | TED-XML (alt) | eForms |
|-----------|------|---------------|--------|
| **Scope** | Vollstaendiger Beschaffungszyklus (5 Phasen) | Ausschreibung + Vergabe | Ausschreibung + Vergabe (erweitert) |
| **Phasen abgedeckt** | Planung, Ausschreibung, Vergabe, Vertrag, Umsetzung | Ausschreibung, Vergabe, PIN | Ausschreibung, Vergabe, PIN, Nachtraege |
| **Verknuepfung** | Contracting Process ID (OCID) | Bekanntmachungsnummer | Verfahrens-ID + Bekanntmachungsnummer |
| **Datenmodell** | Prozesszentriert, zusammengefuehrt | Bekanntmachungszentriert, fragmentiert | Bekanntmachungszentriert, strukturierter |
| **Offenheit** | Vollstaendig offen, JSON-basiert | XML, frei zugaenglich | XML, frei zugaenglich, SDK auf GitHub |
| **Analysierbarkeit** | Hoch (flache JSON-Struktur, alle Phasen) | Mittel (XML-Parsing noetig, Phasen getrennt) | Mittel-Hoch (strukturierter, aber komplex) |
| **Globale Verbreitung** | >50 Laender, 90+ Publisher | EU + EWR + CH | EU + EWR + CH |
| **Mapping** | OCDS-Profil fuer eForms existiert | Mapping auf OCDS verfuegbar | OCDS-for-eForms Profil (v1.0-rc.1) |

### Bewertung fuer unser Projekt

- **OCDS waere ideal** fuer Cross-Phase-Analysen, ist aber fuer EU-Daten nur als Sekundaerformat verfuegbar
- **eForms ist die Zukunft** und sollte primaer unterstuetzt werden
- **TED-XML (alt) ist fuer historische Daten 2018–2023 unvermeidlich**
- **TEDective** (docs.tedective.org) bietet einen eForms-Prozessor als Referenz
- **OCDS-Mapping**: Das Profil OCDS-for-eForms (Open Contracting) dokumentiert die Feldzuordnung

## 5. Datenqualitaets-Frameworks

### OCDS Data Quality Framework

Die Open Contracting Partnership definiert ein iteratives Framework:

1. **Publizierbarkeit**: Registriertes OCID-Praefix, OCDS Data Review Tool valide
2. **Semantische Konformitaet**: Daten beantworten "Wer kaufte was von wem, fuer wie viel, wann und wie?"
3. **Completionist-Indikator**: Anteil aller offenlegbaren Verfahren, die tatsaechlich publiziert sind
4. **Thorough-Indikator**: Abdeckung unter-publizierter Felder (Planung, Umsetzung, Bieter, Werte, Standorte)
5. **Continuous Improvement**: Schrittweise Erweiterung der abgedeckten Felder und Verfahren

### DIGIWHIST / GovTransparency

- **Datenvalidierungsprozess**: Systematische Pruefung auf Vollstaendigkeit, Konsistenz, Plausibilitaet
- **14 signifikante Red-Flag-Praediktoren** identifiziert, darunter Einzelbieter, nachtraegliche Vertragsaenderungen, Ausschreibungsgebuehren
- **OpenTender.eu**: Plattform mit Integritaets-Filter auf Basis von 17.5 Mio. EU-Ausschreibungen

### EU/DG GROW Monitoring

- **Single Market Scoreboard**: Jaehrliches Monitoring der Vergabepraxis nach Mitgliedstaat
- **TED Statistics** (ted.europa.eu): Aggregierte Statistiken zu Bekanntmachungsvolumen
- **ECA Special Report 28/2023**: Europaeischer Rechnungshof mit methodischer Analyse der TED-Datenqualitaet

### TEDDQAIS (TED Data Quality Auditing and Improvement Solution)

- EU-Projekt zur automatischen Datenqualitaetspruefung
- Nutzt Datenimputation fuer fehlende/fehlerhafte Werte
- Bewertet Qualitaet auf 7 Dimensionen: Verfuegbarkeit, Zugaenglichkeit, Lesbarkeit, technische Qualitaet, Datenstruktur, Inhalt, Nutzbarkeit

## 6. Bekannte Datenprobleme — Praxisleitfaden

### Encoding-Probleme

- UTF-8-Inkonsistenzen in Freitextfeldern (Firmennames, Auftragsgegenstand)
- Sonderzeichen-Probleme bei Umlauten in deutschen Bekanntmachungen
- **Loesung**: Encoding-Normalisierung als erster ETL-Schritt, NFC-Normalisierung

### Duplikate

- Stornierte Bekanntmachungen doppelt im Export (bekannter TED-Bug)
- Korrektur-Bekanntmachungen erzeugen Schein-Duplikate
- **Loesung**: Deduplizierung ueber Bekanntmachungsnummer + Status-Flag

### CPV-Code-Inkonsistenzen

- Unterschiedliche Granularitaetsebenen (CPV 45 vs. 45.1 vs. 45.11 vs. 45.11.1)
- Falsch zugeordnete CPV-Codes (z.B. Planungsleistungen unter Bau-CPV)
- **Loesung**: Mapping auf CPV-Divisionsebene (2-Steller), Ausreisser-Pruefung

### Fehlende Geolokation

- NUTS-Codes auf unterschiedlichen Ebenen (NUTS-1 bis NUTS-3)
- NUTS-Nomenklaturen aendern sich (2010, 2013, 2016, 2021)
- Laendercodes statt NUTS-Codes fuer Nicht-EWR-Laender
- **Loesung**: NUTS-Harmonisierung auf NUTS-3, Concordance-Tabellen

### Entity Resolution

- Auftraggeber/Auftragnehmer nicht normalisiert
- Keine einheitlichen Unternehmensidentifikatoren (kein LEI, kein EU-BID)
- Winner-IDs nur in ~13% der Faelle vorhanden
- **Loesung**: Fuzzy-Matching + manuelle Validierung, spaeter: Embedding-basierte Aufloesung

## Relevanz fuer unser Projekt

- **Coverage-Metrik ist PFLICHT**: Jeder Integritaetsindikator braucht eine Angabe, in wie vielen Records die noetige Datengrundlage vorhanden ist. Scores mit <50% Coverage sind als "nicht belastbar" zu kennzeichnen.
- **Historische Daten (2018–2023) nutzen TED-XML**: eForms erst ab Q4/2023 — der Grossteil unseres Analysezeitraums liegt im alten Format. Entity Resolution und CPV-Harmonisierung sind kritische Vorverarbeitungsschritte.
- **Unterschwellenvergaben sind ausserhalb unseres Scope**: TED deckt nur Oberschwelle ab. Dies muss im Dashboard und jeder Publikation transparent kommuniziert werden.
- **eForms als Zukunfts-Investment**: Die ETL-Pipeline sollte beide Formate unterstuetzen (TED-XML fuer Altdaten, eForms fuer neue Daten). Das OCDS-for-eForms-Mapping kann als Referenz dienen.
- **Datenvalidierung vor Import**: validate_tender() muss die bekannten Probleme (Duplikate, unplausible Werte, Encoding) systematisch pruefen. >5% invalide Records = Abbruch und manuelle Analyse.

## Quellen

### Primaerquellen und Dokumentation

- [TED CSV Open Data — data.europa.eu](https://data.europa.eu/data/datasets/ted-csv?locale=en)
- [TED CSV Codebook — DG GROW](https://data.europa.eu/euodp/repository/ec/dg-grow/mapps/TED(csv)_data_information.pdf)
- [TED Developer Docs — eForms Field Metadata](https://docs.ted.europa.eu/eforms/latest/fields/index.html)
- [TED Developer Docs — Business Terms](https://docs.ted.europa.eu/eforms/latest/reference/business-terms/index.html)
- [eForms SDK — GitHub (OP-TED)](https://github.com/OP-TED/eForms-SDK)
- [TED XML Data Converter — GitHub](https://github.com/OP-TED/ted-xml-data-converter)
- [TED Open Data Service](https://data.ted.europa.eu/)
- [TED Statistiken](https://ted.europa.eu/en/simap/statistics-on-ted-notices)

### Forschung und Analyse

- [FOPPA: French Public Procurement Database — Nature Scientific Data (2023)](https://www.nature.com/articles/s41597-023-02213-z)
- [ECA Special Report 28/2023 — Methodological Note](https://www.govtransparency.eu/wp-content/uploads/2023/11/ECA_Methodology_notes_final.pdf)
- [TEDDQAIS — EU Publications Office](https://op.europa.eu/documents/d/public-procurement-data-superpowers/day2_r1_1030_1145_vernardos_kumar)
- [Data Quality Barriers for Transparency in Public Procurement — MDPI Information (2022)](https://www.mdpi.com/2078-2489/13/2/99)
- [Correcting the lost decade of electronic public procurement in the EU — ERA Forum / Springer (2025)](https://link.springer.com/article/10.1007/s12027-025-00851-x)

### OCDS und Standards

- [OCDS Data Quality Guide](https://standard.open-contracting.org/latest/en/guidance/publish/quality/)
- [OCDS for eForms — Mapping v1.0-rc.1](https://standard.open-contracting.org/profiles/eforms/latest/en/mapping/)
- [OCDS for European Union Profile](https://standard.open-contracting.org/profiles/eu/)
- [Looking at public procurement data in Europe in high-definition — OCP (2023)](https://www.open-contracting.org/2023/04/25/looking-at-public-procurement-data-in-europe-in-high-definition/)

### eForms und PPDS

- [eForms — EC Single Market](https://single-market-economy.ec.europa.eu/single-market/public-procurement/digital-procurement/eforms_en)
- [Public Procurement Data Space (PPDS) — EIPA Blog](https://www.eipa.eu/blog/the-future-of-public-procurement-deploying-the-new-public-procurement-data-space-ppds/)
- [Digital procurement, PPDS and multi-speed datafication — How to Crack a Nut (2023)](https://www.howtocrackanut.com/blog/2023/3/28/digital-procurement-ppds-and-multi-speed-datafication)
- [Looking Into the PPDS and eForms — CBS Research Portal](https://research.cbs.dk/en/publications/looking-into-the-public-procurement-data-space-and-eforms)
- [TEDective eForms Processing](https://docs.tedective.org/developers/etl/eforms-processor)

### Nationale Vergabeplattformen (Deutschland)

- [service.bund.de — Ausschreibungssuche](https://www.service.bund.de/Content/DE/Ausschreibungen/Suche/Formular.html)
- [evergabe-online.de — e-Vergabe des Bundes](https://www.evergabe-online.de/search.html)
- [DTVP — Deutsches Vergabeportal](https://dtvp.de/)
- [Deutsche eVergabe](https://www.deutsche-evergabe.de/)
- [oeffentlichevergabe.de](https://oeffentlichevergabe.de/ui/de)
- [Schwellenwerte Vergaberecht 2025 — Baden-Wuerttemberg](https://wm.baden-wuerttemberg.de/fileadmin/redaktion/m-wm/intern/Dateien_Downloads/Schwellenwerte_Wertgrenzen_Vergaberecht_Stand_Januar_2025.pdf)

### DIGIWHIST

- [DIGIWHIST Implementers Guide](https://digiwhist.eu/wp-content/uploads/2017/04/digiwhist_implementers_guide.pdf)
- [DIGIWHIST Research Papers](https://digiwhist.eu/resources/research-and-policy-papers/)
- [OpenTender.eu — GitHub](https://github.com/okfde/opentender.eu)
- [Single Market Scoreboard — Public Procurement](https://single-market-scoreboard.ec.europa.eu/business-framework-conditions/public-procurement_en)
