# Datenqualitaets-Paper: Aktualisierter Status

> Stand: 2026-02-27, nach Lot-Robustheitscheck, Literatur-Review und Adversarial Review

---

## Die These

TED (Tenders Electronic Daily) ist Europas wichtigste Vergabedatenbank — aber die Datenqualitaet ist so schlecht, dass statistische Analysen ohne aufwaendige Bereinigung falsche Ergebnisse liefern.

Wir koennen das empirisch zeigen: 92% unserer initialen "Anomalien" waren Datenartefakte.

## Was wir haben (stark)

### 1. Platzhalter-Befund — GEHAERTET

- 16,5% der Auftragswerte sind Platzhalter (VALUE_EURO < 100 bei Auftraegen > 5,35 Mio)
- **99,4% davon sind exakt 0,01 oder 1,00 EUR** — zwei Spikes, keine Verteilung
- Lot-Aggregations-Hypothese **widerlegt**: 87,9% Single-Lot, 0 Faelle von Kleinst-Lot-in-Gross-Notice
- Zwei Platzhalter-Muster deuten auf zwei verschiedene Formularsysteme hin

### 2. Entity-Resolution-Befund — SOLIDE

- 39% Buyer-Duplikate, 40% Supplier-Duplikate
- Literatur bestaetigt: FOPPA findet aehnliche Raten fuer Frankreich (nur 16% Buyer-IDs, 3% Supplier-IDs)
- ECA Special Report 28/2023 nennt fehlende Organisationsidentifier als zentrales Hindernis
- eForms (ab 2023) fuehrt BT-501 (Pflicht-ID) ein — loest es fuer Zukunft, nicht fuer 2018-2023

### 3. Kaskadenwirkung — DAS EIGENTLICHE FINDING

Nicht "es gibt Platzhalter" ist die Neuigkeit (bekannt), sondern:
- Ein einziges kaputtes Feld (VALUE_EURO) kontaminiert 4 von 7 Scoring-Indikatoren
- Platzhalter dominieren alle Top-Listen (regionale Rankings, Buyer-Rankings, OPE-Anomalien)
- 92% der initialen statistischen "Findings" waren artefaktgetrieben
- Ohne Bereinigung haetten wir 2 falsche Befunde publiziert (OPE-Paradox, Frankfurt)
- **Kein einziges akademisches Paper, das wir gefunden haben, quantifiziert diese Kaskadenwirkung**

## Wo wir naiv waren (korrigiert)

### Lot-vs-Notice (korrigiert: widerlegt)

Wir hatten nicht geprueft, ob niedrige VALUE_EURO Lot-Werte sein koennten statt Platzhalter. Die Literatur (FOPPA 2023) nennt das als bekanntes Problem. Unser Check zeigt: **Trifft nicht zu.** 99,4% sind 0,01/1,00 EUR, keine natuerliche Lot-Verteilung. Problem erkannt, geprueft, geloest.

### Export-Artefakt vs. Eingabefehler (offen)

Wir nehmen an, dass Vergabestellen 0,01 eintippen. Es koennte auch sein, dass TED beim CSV-Export NULL-Werte durch 0,01 ersetzt. Der Unterschied ist fundamental:
- **Eingabe-Platzhalter** = Vergabestellen melden falsch = Meldepraxis-Problem
- **Export-Artefakt** = TED-System ersetzt NULL = Infrastruktur-Bug

**Loesung:** 20 Stichproben-Records ueber TED-API statt CSV abrufen. Wenn API `null` liefert wo CSV 0,01 hat → Export-Artefakt. Wenn API auch 0,01 hat → Eingabe. **Muss vor Publikation geklaert werden.**

### Kein Laendervergleich (offen — KRITISCH)

Unsere 16,5% haengen in der Luft. Ohne Benchmark wissen wir nicht:
- Ist das ein deutsches Problem? (Schlecht meldende Vergabestellen)
- Ist das ein TED-Problem? (Alle Laender betroffen)
- Ist Deutschland sogar besser als der Schnitt?

**Loesung:** TED-Bulk-Download fuer 3-4 Vergleichslaender (FR, IT, ES, PL), gleicher CPV-45-Filter, gleiche Platzhalter-Metrik. 2-3 Tage Arbeit. **Muss ins Paper.**

### Entity Resolution nicht validiert (offen)

39% "Duplikate" bei Threshold 85 — aber wie viele davon sind False Positives? "Bauunternehmen Mueller Hamburg" und "Bauunternehmen Mueller Frankfurt" koennten verschiedene Firmen sein.

**Loesung:** Manuelle Stichprobe (100 Merges, Precision schaetzen) + Sensitivitaetsanalyse (Threshold 80/85/90/95). 1-2 Tage Arbeit.

## Was die Literatur sagt (Einordnung)

| Unser Finding | Literatur-Status | Unsere Neuigkeit |
|---|---|---|
| Platzhalter-Werte | Bekannt aber nie mit 16,5% quantifiziert (FOPPA 2023: "serious issues... practically never mentioned") | Quantifizierung + Lot-Check + Kaskaden-Analyse |
| Namens-Duplikate | Bekannt, ECA 28/2023 nennt fehlende IDs als Hindernis | Bestaetigung mit DE-spezifischer Quantifizierung |
| 14% Schaetzwert-Coverage | Bekannt, ECA meldet ~30% fehlend allgemein | DE-Bau besonders niedrig |
| Splitting-Blindspot | Bekannt, Decarolis et al. (NBER 2021) nutzen nationale Daten | Bestaetigung + Monte-Carlo |
| Kaskadenwirkung auf Scoring | **NICHT in Literatur gefunden** | Potentiell genuiner Beitrag |

## Die 5 Gegenargumente die ein Reviewer bringen wird

| # | Gegenargument | Staerke | Unsere Antwort | Status |
|---|---|---|---|---|
| 1 | **Kein Laendervergleich — 16,5% nicht einordbar** | 5/5 | TED-Bulk fuer FR/IT/ES/PL laden | OFFEN — muss vor Einreichung |
| 2 | **"92% Artefakte" ist Tautologie** — Z-Score findet Ausreisser, trivial | 4/5 | Umformulieren: Kaskadenwirkung ist der Befund, nicht die Erkennung | LOESBAR |
| 3 | **Entity Resolution False Positives** — 39% koennte zu hoch sein | 4/5 | Manuelle Stichprobe + Threshold-Sensitivitaet | OFFEN — 1-2 Tage |
| 4 | **Dreifach-Selektion** — nur Bau, nur DE, nur 2018-23 | 3/5 | Scope im Titel einschraenken + 1 Vergleichssektor | TEIL-LOESBAR |
| 5 | **eForms macht Paper veraltet** | 3/5 | Historisches Framing + 2024-Stichprobe | LOESBAR |

## Empfehlung: Was MUSS noch passieren

### Vor Einreichung (Pflicht)

1. **Laendervergleich** (2-3 Tage): TED CSV fuer FR, IT, ES mit CPV 45 → Platzhalter-Rate berechnen
2. **API-Stichprobe** (1 Tag): 20 Platzhalter-Records ueber TED-API abrufen → Export-Artefakt oder Eingabe?
3. **Entity-Resolution-Validierung** (1-2 Tage): 100 manuelle Stichproben, Threshold-Sensitivitaet

### Wuerde Paper staerken (Nice-to-Have)

4. **eForms-2024-Vergleich** (1 Tag): 2024-Daten ziehen, Platzhalter-Rate vergleichen
5. **Zweiter Sektor** (1 Tag): CPV 72 (IT) als Vergleich — gleiche Metrik, anderer Markt
6. **OpenRegister-Stichprobe** (1 Tag): 20 Firmen gegen Handelsregister validieren

### Paper-Framing (Umformulierung)

- Titel: "Datenqualitaet deutscher Bauvergaben in TED" (nicht "TED-Datenqualitaet" generell)
- Kern-Finding: **Kaskadenwirkung** — ein kaputtes Feld kontaminiert ein ganzes Scoring-System
- Nebenbefund: Platzhalter-Quantifizierung, Entity-Resolution-Notwendigkeit
- Framing: "Lessons learned" fuer kuenftige Datenstandards (eForms als Loesung wuerdigen)

## Gesamtbewertung

**Die Datenqualitaets-Publikation ist nach dem Lot-Check und Literatur-Review STAERKER geworden**, weil:

1. Die Lot-Aggregations-Hypothese widerlegt ist (proaktiver Robustheitscheck)
2. Die Literatur den Befund als "practically never mentioned" einordnet (Luecke existiert)
3. Die Kaskadenwirkung ein genuiner Beitrag sein koennte (nicht in Literatur gefunden)

**Aber:** Ohne Laendervergleich und API-Stichprobe ist das Paper nicht einreichbar. Das sind die zwei Dinge, die ein Reviewer sofort verlangen wuerde — und die leicht loesbar sind.
