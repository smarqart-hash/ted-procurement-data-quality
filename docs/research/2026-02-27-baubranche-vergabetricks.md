# Vergabe-Tricks im Baugewerbe — Domain-Recherche

> Recherche-Datum: 2026-02-27
> Zweck: Strategische Ableitung von Test-Hypothesen (H1–H9) aus realen Faellen

## 1. Dokumentierte Mechanismen

### 1.1 Submissionsabsprachen (Ringbieten / Bid Rigging)

**Mechanismus:** Unternehmen sprechen ab, wer welche Ausschreibung "gewinnt".
Varianten (OECD 2025):
- **Cover Bidding:** Scheinangebote zu hohen Preisen, damit der vereinbarte Bieter gewinnt
- **Bid Suppression:** Absprache, dass Wettbewerber NICHT bieten
- **Bid Rotation:** Turnusmaessiger Wechsel des "Gewinners"
- **Market Allocation:** Regionale/thematische Aufteilung des Marktes

**Reale Faelle:**
- BKartA 2025: Strassenreparatur-Kartell (7 Firmen, 10,5 Mio EUR Bussgeld, 2016-2019)
- BKartA 2014: Bergbauspezialarbeiten (5 Firmen, 17,4 Mio EUR)
- Ungarn: Autobahnbau-Kartell (27,7 Mio EUR Bussgeld)

**Datensignatur in TED:**
- Konstante Bieter-Konstellationen ueber Zeit (→ **Ind 4 Repeat Winner**)
- Ungewoehnlich gleichmaessige Preisverteilung bei Angeboten
- NUMBER_OFFERS auffaellig konstant (→ **Ind 1 Single Bidder**)

**Abgedeckt?** Teilweise (Ind 1 + Ind 4). Fehlend: Preis-Muster zwischen Bietern (nicht in TED)

### 1.2 Low-Balling + Nachtraege

**Mechanismus:** Bieter gewinnt mit unrealistisch niedrigem Erstgebot,
holt Differenz ueber Vertragsnachtraege (Change Orders) wieder herein.
Decarolis (2014/2022): Besonders haeufig bei Bauprojekten.

**Reale Faelle:**
- BER Berlin: Imtech-Skandal — 65 Mio EUR ueber Nachtraege abgerechnet
- Generell in OECD-Studien als "Low-Ball + Amendment" Pattern dokumentiert

**Datensignatur in TED:**
- VALUE_EURO << AWARD_EST_VALUE_EURO (→ **Ind 5 Price Anomaly**)
- Hohe Modifications-Rate (ID_TYPE=6) nach CAN (→ **Ind 8 Amendments**)
- **Interaktionsterm: Ind 5 x Ind 8** → staerkstes Signal bei Kombination

**Abgedeckt?** Einzeln ja (Ind 5, Ind 8). **NEU:** Interaktionsterm (→ Task 8)

### 1.3 Scheinselbstaendige Bieter / Strohfirmen

**Mechanismus:** Mehrere formal unabhaengige Firmen gehoerendemselben
wirtschaftlichen Eigentuemer. Simulieren Wettbewerb.

**Datensignatur in TED:**
- Verschiedene WIN_NAME, aber gleiche Adresse/PLZ
- Bietergemeinschaften (B_AWARDED_TO_A_GROUP=Y) mit wechselnden Partnern
- NUMBER_OFFERS > 1, aber de facto kein echter Wettbewerb

**Abgedeckt?** Indirekt (Entity Resolution). **NEU:** H4 Bietergemeinschaften (→ Task 5)

### 1.4 Auftragssplitting unter Schwellenwert

**Mechanismus:** Grossauftrag wird in Teillose unter EU-Schwellenwert gestueckt,
um Ausschreibungspflicht zu umgehen.

**ANALYSE-BLOCKER:** TED enthaelt NUR Vergaben OBERHALB des EU-Schwellenwerts.
Echtes Splitting drueckt Auftraege UNTER den Schwellenwert → in TED unsichtbar.
Splitting-Nachweis mit TED allein grundsaetzlich nicht moeglich.

**Datensignatur in TED (indirekt):**
- Haefung von Auftraegen knapp UEBER dem Schwellenwert (Bunching, bereits getestet)
- NUMBER_AWARDS > LOTS_NUMBER (mehr Zuschlaege als Lose) → **NEU: H3** (→ Task 3)

**Abgedeckt?** Ind 6, aber mit bekanntem BLOCKER. H3 verbessert Differenzierung.

### 1.5 Leistungsbeschreibungs-Manipulation

**Mechanismus:** Leistungsbeschreibung wird so eng formuliert, dass nur ein
bestimmter Bieter die Anforderungen erfuellt (Tailored Specs).

**Reale Faelle:**
- BER: Generalplaner PG BBI erhielt auch Bauueberwachung trotz Gerichtsurteil dagegen
- EU-OLAF: Haeufig bei EU-kofinanzierten Infrastrukturprojekten

**Datensignatur in TED:**
- Single Bidder bei offenem Verfahren (OPE) → **NEU: Ind 1 x Ind 3 Interaktion** (→ Task 9)
- Vergabekriterium nur Preis (CRIT_CODE=L) bei komplexem Bauauftrag → **NEU: H2** (→ Task 4)
- Copy-Paste-Specs (Text-Similarity) → experimentell, nicht im Kern-Score

**Abgedeckt?** Teilweise. Neue Interaktionsterme verbessern Erkennung.

### 1.6 Bestechung / Korrupte Vergabestellen

**Mechanismus:** Entscheidungstraeger erhaelt direkte Gegenleistung.

**Reale Faelle:**
- BER: Abteilungsleiter erhielt 150.000 EUR Schmiergeld von Imtech
- BER: MAWV-Chef manipulierte 8-Mio-EUR-Wasservertrag fuer Bargeldzahlungen

**Datensignatur in TED:**
- Repeat Winner + Direktvergabe + hohe Nachtraege bei EINEM Buyer (Cluster)
- Nicht direkt messbar — erfordert Quellenzugang jenseits TED

**Abgedeckt?** Indirekt ueber Indikator-Kombination. Kein eigener Indikator.

### 1.7 Rahmenvereinbarungs-Missbrauch

**Mechanismus:** Rahmenvereinbarungen erlauben wiederholte Vergabe OHNE erneute
Ausschreibung. Wird zum systematischen Umgehen des Wettbewerbs missbraucht.

**Datensignatur in TED:**
- B_FRA_AGREEMENT=Y + hoher Repeat-Winner-Score → legal (→ **NEU: H6**, Task 1)
- Aber: Rahmenvereinbarung MIT Einzelvergabe an immer gleichen Zuschlagsnehmer
  OHNE Mini-Wettbewerb = potenziell auffaellig

**Abgedeckt?** Bisher NICHT kontrolliert. **H6 ist hoechste Prioritaet** (→ Task 1)

## 2. Datensignaturen in TED — Zusammenfassung

| Mechanismus | TED-Signal | Unsere Indikatoren | Luecke |
|---|---|---|---|
| Ringbieten | Konstante Bieter, stabile Preise | Ind 1, Ind 4 | Preis-Patterns zwischen Bietern |
| Low-Ball + Nachtrag | Niedriger Erstpreis + Modifications | Ind 5, Ind 8 | **Interaktionsterm fehlt** |
| Strohfirmen | Gleiche Adresse, Bietergemeinschaften | Entity Resolution | **H4 fehlt** |
| Splitting | Haefung ueber Schwelle, Excess Awards | Ind 6 | TED-Blocker (nur Oberschwelle) |
| Tailored Specs | Single Bidder bei OPE | Ind 1, Ind 3 | **Interaktionsterm fehlt** |
| Bestechung | Cluster bei einem Buyer | Alle indirekt | Nicht direkt messbar |
| Rahmenvereinbarung | FRA=Y + Repeat Winner | Ind 4 | **H6 Confounder fehlt** |

## 3. Luecken in unserem Modell

1. **Preis-Muster zwischen Bietern** — TED enthaelt keine Einzel-Gebote, nur NUMBER_OFFERS und Gewinner-Preis
2. **Bieter-Netzwerke** — Gemeinsame Adressen, Geschaeftsfuehrer, Verflechtungen nicht in TED
3. **Subunternehmer-Ketten** — B_SUBCONTRACTED ja/nein, aber keine Details zu Sub-Unternehmern
4. **Echtes Splitting** — Unterschwellenvergaben nicht in TED (bekannter BLOCKER)
5. **Zeitliche Koordination** — Wann genau wurde ausgeschrieben? Relative Timing nicht modelliert

## 4. Strategische Ableitungen fuer H1–H9

| Hypothese | Staerkung durch Domain-Recherche |
|---|---|
| **H1 (Zentraleinkauf)** | Bestaetigt: Zentraleinkaeufer bedienen viele Stellen → ueberschaetzt Ind 4/6 |
| **H2 (CRIT_CODE)** | Verstaerkt: Nur-Preis-Vergabe bei komplexen Bauleistungen = Red Flag (Tailored Specs + Low-Ball) |
| **H3 (Losvergabe)** | Bestaetigt: Excess Awards (NUMBER_AWARDS > LOTS_NUMBER) als echtes Signal |
| **H4 (Bietergemeinschaften)** | Neu motiviert: Strohfirmen-Pattern → B_AWARDED_TO_A_GROUP relevant |
| **H5 (EU-Fonds)** | Bestaetigt: EU-OLAF-Berichte zeigen erhoehte Pruefintensitaet → niedrigere Scores erwartet |
| **H6 (Rahmenvereinbarung)** | **Hoechste Prioritaet:** Erklaert Repeat-Winner-Scores LEGAL → muss als Confounder kontrolliert werden |
| **H7 (E-Auktion)** | Bestaetigt: Elektronische Auktionen erhoehen Transparenz |
| **H8 (Subunternehmer)** | Moderate Relevanz: Subunternehmer-Ketten schwer in TED zu pruefen |
| **H9 (Geographie)** | Bestaetigt: Lokale Vergabe im Bausektor = Normalfall (transportkostenintensiv) |
| **Ind 5 x Ind 8** | **Staerkste Motivation:** Low-Ball + Nachtrag = klassischer Mechanismus (Decarolis, BER) |
| **Ind 1 x Ind 3** | **Stark:** Single Bidder bei OPE = Tailored Specs Hypothese |

## Quellen

- [BKartA: Submissionsabsprachen-Broschuere](https://www.bundeskartellamt.de/SharedDocs/Publikation/DE/Broschueren/Submissionsabsprachen.pdf)
- [BKartA: Strassenreparatur-Kartell 2025](https://www.bundeskartellamt.de/SharedDocs/Meldung/DE/Pressemitteilungen/2025/05_13_2025_Stra%C3%9Fenbau.html)
- [OECD: Guidelines for Fighting Bid Rigging 2025](https://www.oecd.org/en/topics/sub-issues/competition-enforcement/fighting-bid-rigging-in-public-procurement.html)
- [EU-OLAF Report 2022: Infrastructure](https://ec.europa.eu/olaf-report/2022/investigative-activities/protecting-eu-funds/infrastructure_en.html)
- [Integrity Watch Red Flags (TI)](https://transparency.eu/integrity-watch-red-flags/)
- [Fazekas/Toth 2020: Uncovering High-Level Corruption](https://ideas.repec.org/a/cup/bjposi/v50y2020i1p155-164_7.html)
- [Decarolis: Corruption in Public Procurement](https://cepr.org/voxeu/columns/corruption-public-procurement)
- [Italian Red Flags Study (Ferro et al. 2022)](https://epjdatascience.springeropen.com/articles/10.1140/epjds/s13688-022-00325-x)
- [BER Korruptionsvorwuerfe (Tagesspiegel)](https://www.tagesspiegel.de/berlin/ermittlungennachauftragsvergabe-aerger-mit-dem-wasser-korruptionsvorwuerfe-auf-der-baustelle/7717480.html)
- [StGB 298 — dejure.org](https://dejure.org/gesetze/StGB/298.html)
