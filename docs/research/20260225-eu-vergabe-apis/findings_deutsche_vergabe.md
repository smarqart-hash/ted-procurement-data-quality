# Deutsche Vergabe-APIs & Open-Data-Portale

> Recherche-Datum: 25.02.2026
> Autor: Claude (agent-curated)
> Zweck: Übersicht öffentlicher APIs und Datenquellen für Vergabedaten in Deutschland

---

## 1. Datenservice Öffentlicher Einkauf (Beschaffungsamt des BMI)

**Status: Wichtigste zentrale Quelle — öffentliche OpenData-API vorhanden**

### Überblick

Der „Datenservice Öffentlicher Einkauf" (DÖE) ist die zentrale Bündelungsplattform für Bekanntmachungsdaten öffentlicher Vergaben in Deutschland. Entwickelt vom BMI, dem Beschaffungsamt des BMI (BeschA) und der Freien Hansestadt Bremen.

- **Portal**: [oeffentlichevergabe.de](https://oeffentlichevergabe.de)
- **Zugang**: Ohne Registrierung, frei zugänglich
- **Swagger-Doku**: [oeffentlichevergabe.de/documentation/swagger-ui/opendata/](https://oeffentlichevergabe.de/documentation/swagger-ui/opendata/index.html)
- **Kontakt**: xvergabe@bescha.bund.de

### Bestandteile des DÖE

| Komponente | Funktion |
|---|---|
| Bekanntmachungsservice | Veröffentlichung aller Pflichtbekanntmachungen |
| Vermittlungsservice | Routing zwischen Plattformen |
| Self-Service-Portal | Manuelle Eingabe |
| Redaktionssystem | Pflege der Bekanntmachungen |
| eSender-Hub | Konvertierung eForms-DE → eForms-EU → TED |

### OpenData-Schnittstelle

Die API stellt Bekanntmachungen in drei Formaten bereit:

| Format | Beschreibung | Use Case |
|---|---|---|
| **eForms** | EU-Standard (eForms-DE basierend auf eForms-EU gem. VO (EU) 2019/1780) | Strukturierte XML-Daten, vollständig |
| **OCDS** | Open Contracting Data Standard | Internationale Vergleichbarkeit, JSON |
| **CSV** | Comma-Separated Values | Schnelle Analysen, Tabellenkalkulation |

**Technische Details**:
- REST-API mit Swagger/OpenAPI-Dokumentation
- Keine Authentifizierung erforderlich (Open Data)
- Endpunkt für Export: `/api/opendata` (Details in Swagger-UI)
- Daten von Bund, Ländern und Kommunen gebündelt

### Datenfluss

```
Vergabestelle → Vergabeplattform (z.B. DTVP, evergabe.de)
    → XVergabe Proxy / Schnittstelle
    → Datenservice Öffentlicher Einkauf (oeffentlichevergabe.de)
    → eSender-Hub → TED (EU-weite Veröffentlichung)
    → OpenData-API (frei abrufbar)
```

---

## 2. service.bund.de

**Status: Aggregator — keine eigene öffentliche API bekannt**

### Überblick

service.bund.de ist die zentrale Bekanntmachungsplattform der öffentlichen Verwaltung Deutschlands (Bund, Länder, Städte, Kommunen) für Ausschreibungen und Stellenangebote.

- **Portal**: [service.bund.de](https://www.service.bund.de/Content/DE/Ausschreibungen/Suche/Formular.html)
- **Betreiber**: Bundesverwaltungsamt
- **Datenquellen**: Automatisierte Importe von ~70 kooperierenden Vergabeplattformen

### API-Zugang

- **Keine dokumentierte öffentliche REST-API** für externen Abruf
- Daten werden per XVergabe-Proxy des BeschA eingespeist
- Suchformular auf der Website (kein programmatischer Zugang dokumentiert)
- Für maschinellen Zugang besser den Datenservice Öffentlicher Einkauf (s.o.) nutzen

---

## 3. DTVP (Deutsches Vergabeportal)

**Status: Führende E-Vergabe-Plattform — keine öffentliche API für Dritte**

### Überblick

Das DTVP ist eine privatwirtschaftlich betriebene E-Vergabe-Plattform (Betreiber: cosinex GmbH / DTVP GmbH) mit täglich >30.000 deutschlandweiten Bekanntmachungen.

- **Portal**: [dtvp.de](https://dtvp.de/)
- **Nutzer**: Vergabestellen (kostenpflichtig) + Bieter (kostenfrei)

### Schnittstellen

| Schnittstelle | Richtung | Beschreibung |
|---|---|---|
| EU-Amt für Veröffentlichungen | Ausgehend | EU-weite Vergabeverfahren → TED |
| service.bund.de | Ausgehend | Automatische Weiterleitung |
| Datenservice Öffentlicher Einkauf | Ausgehend | Bekanntmachungsdaten |
| TIS-Schnittstelle | Ausgehend | Anzeige auf eigener Homepage (für Vergabestellen) |
| Submissionsanzeiger | Ausgehend | Print-Veröffentlichung |

### API für Dritte

- **Keine dokumentierte öffentliche REST-API** für externe Datenabrufe
- Schnittstellen primär für angebundene Vergabestellen und Publikationspartner
- Bieter-Zugang nur über Web-UI oder proprietäre Bieter-Tools
- **Workaround**: Daten über den Datenservice Öffentlicher Einkauf abrufen

---

## 4. Länder-Vergabeplattformen

### Übersicht nach Bundesland

| Bundesland | Plattform | URL | Open Data / API |
|---|---|---|---|
| **NRW** | Vergabemarktplatz NRW | vergabe.nrw.de | **Ja — JSON-API + Open Data** |
| Baden-Württemberg | Vergabe24 (Staatsanzeiger) | vergabe24.de | Nein (proprietär) |
| Bayern | Vergabeplattform Bayern | vergabe.bayern.de | Nicht dokumentiert |
| Berlin | Vergabeplattform Berlin | vergabeplattform.berlin.de | Nicht dokumentiert |
| Brandenburg | Ausschreibungen BB | ausschreibungen-brandenburg.de | Nicht dokumentiert |
| Bremen | Vergabe Bremen | vergabe.bremen.de | Nicht dokumentiert |
| Hamburg | eVergabe Hamburg | fbhh-evergabe.web.hamburg.de | Nicht dokumentiert |
| Hessen | HAD | had.de | Nicht dokumentiert |
| Mecklenburg-Vorpommern | eVergabe MV | vergabe.mv-regierung.de | Nicht dokumentiert |
| Niedersachsen | Vergabe Niedersachsen | vergabe.niedersachsen.de | Nicht dokumentiert |
| Rheinland-Pfalz | Vergabe RLP | vergabe.rlp.de | Nicht dokumentiert |
| Saarland | Ausschreibungen Saarland | saarland.de | Nicht dokumentiert |
| Sachsen | eVergabe Sachsen | evergabe.sachsen.de | Nicht dokumentiert |
| Sachsen-Anhalt | eVergabe SA | evergabe.sachsen-anhalt.de | Nicht dokumentiert |
| Schleswig-Holstein | eVergabe SH | e-vergabe-sh.de | Nicht dokumentiert |
| Thüringen | eVergabe Thüringen | verwaltung.thueringen.de/evergabe | Nicht dokumentiert |

### Vergabe.NRW — Einziges Länderportal mit dokumentierter Open-Data-API

- **Open-Data-Portal**: [open.nrw/dataset/ausschreibungen](https://open.nrw/dataset/ausschreibungen-vergabeverfahren-bn)
- **API-Dokumentation**: PDF-Download „dokumentationvergabeschnittstelle-2021.pdf"
- **Datenformat**: JSON-API (TIS-Schnittstelle)
- **Verfügbar seit**: 13.09.2018
- **Datenumfang**: Bekanntmachungen, öffentliche Auftraggeber, Auftragsgegenstand
- **GovData-Eintrag**: [govdata.de/daten/ausschreibungen-vergabemarktplatz-nrw](https://www.govdata.de/daten/-/details/ausschreibungen-vergabemarktplatz-nrw)

### Vergabe24

- **Betreiber**: Staatsanzeiger GmbH
- **Abdeckung**: Baden-Württemberg (primär), Hessen, Rheinland-Pfalz, Saarland
- **API**: Keine öffentliche API dokumentiert — proprietäre Plattform
- **Kooperationspartner**: service.bund.de

---

## 5. XVergabe-Standard

**Status: Nationaler Interoperabilitätsstandard für E-Vergabe**

### Überblick

XVergabe ist ein XÖV-Standard (XML in der öffentlichen Verwaltung), der vom Beschaffungsamt des BMI federgeführt wird. Ziel: einheitlicher Bieterzugang über verschiedene Vergabeplattformen hinweg.

- **Website**: [xvergabe.org](https://www.xvergabe.org/spaces/xv/pages/11797567/Projekt)
- **Fokus**: Datenaustauschformate und -prozesse (nicht Software-Standardisierung)

### Drei Schnittstellen-Spezifikationen

| Interface | Funktion | Beschreibung |
|---|---|---|
| **Client-Interface** | Bieter ↔ Plattform | Austausch von Vergabeunterlagen und Angeboten zwischen Vergabeplattformen und Bietern |
| **Notice-Interface** | Plattform ↔ Plattform | Datenformate und Prozesse für die Übermittlung von Bekanntmachungen zwischen Plattformen |
| **Form-Interface** | Vergabestelle → Plattform | Datenformate für den Aufbau von Vergabeunterlagen |

### Technische Basis

- XML-basiert (XÖV-Familie)
- Integration existierender Normen: EU-Bekanntmachungsschema, GAEB-Format
- Qualifizierte digitale Signaturen für Interoperabilität
- Basis für die Anbindung an den Datenservice Öffentlicher Einkauf

### Relevanz

Der XVergabe-Standard ist der Grund, warum service.bund.de Daten von ~70 verschiedenen Plattformen aggregieren kann. Er definiert das "Wie" der Datenübermittlung zwischen den heterogenen Systemen.

---

## 6. GovData.de — Open Data

**Status: Metadaten-Katalog — Vergabedaten teilweise vorhanden**

### Überblick

GovData.de ist das zentrale Datenportal für offene Verwaltungsdaten in Deutschland (Bund, Länder, Kommunen).

- **Portal**: [govdata.de](https://www.govdata.de/)
- **API**: Ja — CKAN-basierte Metadaten-API

### Vergabedaten auf GovData

| Datensatz | Quelle | Format |
|---|---|---|
| Ausschreibungen Vergabemarktplatz NRW | Vergabe.NRW | JSON-API |
| Ausschreibungen/Vergabeverfahren (Suche) | Verschiedene | Gemischt |
| Kommunale Ausschreibungsdaten (z.B. Stadt Münster) | Kommunale Open-Data-Portale | JSON/CSV |

### Einschränkungen

- **Kein vollständiger Datensatz** aller deutschen Vergaben
- GovData ist ein Metadaten-Katalog, der auf die Originaldatenquellen verweist
- Vergabedaten sind nicht flächendeckend als Open Data verfügbar
- **Bessere Quelle für vollständige Daten**: Datenservice Öffentlicher Einkauf

---

## 7. Typische Datenfelder deutscher Vergabeportale

### Kern-Datenfelder (eForms-DE / Bekanntmachung)

| Kategorie | Felder |
|---|---|
| **Identifikation** | Bekanntmachungs-ID, Vergabenummer, Aktenzeichen, Verfahrens-ID |
| **Auftraggeber** | Name, Anschrift, NUTS-Code, Kontaktperson, E-Mail, Auftraggeber-Typ (öffentlich/Sektorenauftraggeber) |
| **Auftragsgegenstand** | Titel, Beschreibung, CPV-Code (Common Procurement Vocabulary), Auftragsart (Liefer-/Dienst-/Bauauftrag), geschätzter Auftragswert |
| **Verfahren** | Verfahrensart (offen, nicht-offen, Verhandlung, wettbewerblicher Dialog), Rechtsgrundlage (VgV, UVgO, VOB/A, SektVO), Lose (Anzahl, Beschreibung) |
| **Fristen** | Angebotsfrist, Teilnahmefrist, Bindefrist, Ausführungsfrist/-zeitraum |
| **Eignungskriterien** | Wirtschaftliche Leistungsfähigkeit, technische Leistungsfähigkeit, Befähigung zur Berufsausübung |
| **Zuschlagskriterien** | Preis/Kosten, Qualität, Gewichtung der Kriterien |
| **Vergabeunterlagen** | URL zum Download, Kosten, Anforderungsweg |
| **Veröffentlichung** | Veröffentlichungsdatum, Bekanntmachungstyp (Auftragsbekanntmachung, Vorinformation, Vergabebekanntmachung, Berichtigung) |
| **EU-Bezug** | TED-Referenznummer, EU-Schwellenwert-Überschreitung (ja/nein) |
| **Ergebnis** (bei Vergabebekanntmachung) | Zuschlagsempfänger, Zuschlagspreis, Anzahl Angebote |

### CPV-Codes (Common Procurement Vocabulary)

Hierarchisches EU-Klassifikationssystem für Auftragsgegenstand:
- 8-stelliger Code + Prüfziffer (z.B. `72000000-5` = IT-Dienste)
- Einheitlich in allen EU-Mitgliedstaaten
- Pflichtfeld in allen EU-Oberschwellen-Vergaben

### NUTS-Codes (Nomenclature of Territorial Units for Statistics)

Regionale Zuordnung des Erfüllungsorts:
- Hierarchisch: DE (Deutschland) → DE2 (Bayern) → DE21 (Oberbayern) → DE212 (München)
- Pflichtfeld für geografische Eingrenzung

### eForms-DE vs. eForms-EU

| Aspekt | eForms-EU | eForms-DE |
|---|---|---|
| Herausgeber | EU Publications Office | KoSIT (Koordinierungsstelle für IT-Standards) |
| Basis | VO (EU) 2019/1780 | eForms-EU + nationale Erweiterungen |
| Pflicht seit | 25.10.2023 (EU-weit) | 25.10.2023 (Deutschland) |
| Besonderheit | Minimum-Standard | Zusätzliche nationale Felder |

---

## 8. Empfohlene Zugangsstrategien

### Für vollständige Vergabedaten (Bund + Länder + Kommunen)

```
Primär:  oeffentlichevergabe.de OpenData-API (eForms / OCDS / CSV)
Sekundär: Vergabe.NRW JSON-API (nur NRW, aber gut dokumentiert)
Ergänzend: GovData.de Metadaten-Katalog (für kommunale Einzeldatensätze)
```

### Für EU-weite Vergabedaten

```
TED (ted.europa.eu) — alle EU-Oberschwellen-Vergaben
Format: eForms-EU, API vorhanden
```

### Empfohlenes Vorgehen für einen Vergabe-Aggregator

1. **oeffentlichevergabe.de API** als Hauptquelle anbinden (eForms + OCDS)
2. **TED API** für EU-weite Daten und Abgleich
3. **Vergabe.NRW API** als Referenz-Implementierung für Länder-Daten
4. Weitere Länderportale monitoren — Trend geht zu Open Data (DÖE-Pflichtanbindung)

---

## 9. Quellen

- [Beschaffungsamt — Datenservice Öffentlicher Einkauf](https://www.bescha.bund.de/DE/ElektronischerEinkauf/Datenservice_Oeffentlicher_Einkauf/Datenservice-Oeffentlicher-Einkauf_node.html)
- [Beschaffungsamt — OpenData-Schnittstelle](https://www.bescha.bund.de/DE/ElektronischerEinkauf/Bekanntmachungsservice_Bund/BKMS/OpenData-Schnittstelle_im_Bekanntmachungsservice/OpenData-Schnittstelle_im_Bekanntmachungsservice_node.html)
- [oeffentlichevergabe.de — Swagger API-Dokumentation](https://oeffentlichevergabe.de/documentation/swagger-ui/opendata/index.html)
- [service.bund.de — Ausschreibungssuche](https://www.service.bund.de/Content/DE/Ausschreibungen/Suche/Formular.html)
- [DTVP — Deutsches Vergabeportal](https://dtvp.de/)
- [XVergabe-Projekt](https://www.xvergabe.org/spaces/xv/pages/11797567/Projekt)
- [Vergabe.NRW — Offene Daten](https://www.vergabe.nrw.de/wirtschaft/offene-daten)
- [GovData — Ausschreibungen Vergabemarktplatz NRW](https://www.govdata.de/daten/-/details/ausschreibungen-vergabemarktplatz-nrw)
- [Open.NRW — Ausschreibungen](https://open.nrw/dataset/ausschreibungen-vergabeverfahren-bn)
- [cosinex Blog — Datenservice Öffentlicher Einkauf](https://blog.cosinex.de/2023/02/03/datenservice-oeffentlicher-einkauf-buendelt-vergabeverfahren-von-bund-laendern-und-kommunen/)
- [cosinex Blog — Vergabe goes Open Data](https://blog.cosinex.de/2018/05/08/vergabe-goes-open-data/)
- [Niedersachsen — Übersicht Vergabeplattformen (PDF)](https://www.mw.niedersachsen.de/download/223791/Uebersicht_Vergabeplattformen.pdf)
- [Bidfix — Vergabeportal Glossar](https://bidfix.ai/glossar/vergabeportal)
- [DTAD — API-Schnittstellen bei Ausschreibungen](https://www.dtad.com/de/blog/ausschreibungen/api-schnittstellen-im-ausschreibungsprozess)
- [Open Government Deutschland — Datenbasierte Mehrwertdienste im öffentlichen Einkauf](https://www.open-government-deutschland.de/opengov-de/ogp/aktionsplaene-und-berichte/4-nap/datenbasierte-mehrwertdienste-im-oeffentlichen-einkauf-2225454)
