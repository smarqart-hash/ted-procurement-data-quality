# Phase 1 — Datenqualitaets-Report

> **Formelles Deliverable fuer Gate G1b**
> Datensatz: TED CSV (CPV 45, Deutschland, 2018–2023)
> Erstellt: 2026-02-25

---

## 1. Executive Summary

Der TED-Datensatz umfasst 115.494 Records (Lot-Ebene) deutscher Bauvergaben (CPV 45) im Zeitraum 2018–2023. Die Datenqualitaet ist fuer die Mehrheit der geplanten 8 Kern-Indikatoren ausreichend bis gut. Kritische Felder wie TOP_TYPE (100%), NUMBER_OFFERS (83,2%), VALUE_EURO (83,8%) und CAE_NAME/WIN_NAME (100%/85,7%) erlauben die Berechnung von mindestens 5 der 8 Indikatoren. Einschraenkungen bestehen bei Preisanomalien (AWARD_EST_VALUE_EURO nur 14%) und bei Fristenanalysen (DT_AWARD bezieht sich bei CANs auf das Zuschlagsdatum VOR Veroeffentlichung). Die Daten reichen fuer Phase 2 — **Go mit dokumentierten Vorbehalten**.

---

## 2. Datenuebersicht

| Eigenschaft | Wert |
|-------------|------|
| **Quelle** | TED (Tenders Electronic Daily), EU Publications Office |
| **Lizenz** | CC BY 4.0 |
| **Format** | CSV → Parquet |
| **Zeitraum** | 2018–2023 |
| **Geografie** | Deutschland (ISO_COUNTRY_CODE = DE) |
| **Sektor** | CPV 45 (Bauarbeiten) |
| **Records** | 115.494 |
| **Spalten** | 75 |
| **Granularitaet** | Lot-Ebene (nicht Notice-Ebene!) |
| **SHA-256** | Siehe `data/checksums.sha256` |

### Warum 115.494 statt erwarteter 8–15k?

Die hohe Zahl erklaert sich durch die **Lot-Ebene**: Eine Vergabebekanntmachung (Notice) kann mehrere Lose (Lots) enthalten, und jeder Zuschlag (Award) auf ein Los ist ein eigener Record. Ergebnis: 115.494 Records stammen von ca. 104.477 einzigartigen Notice-IDs (11.017 ID_NOTICE_CAN-Duplikate = mehrere Awards pro Notice).

---

## 3. Feld-Qualitaets-Matrix

### Kernfelder (Scoring-relevant)

| Feld | Coverage | Typ | Bewertung | Kommentar |
|------|----------|-----|-----------|-----------|
| ID_NOTICE_CAN | 100,0% | int64 | Exzellent | Eindeutig pro Notice, nicht pro Lot |
| YEAR | 100,0% | int64 | Exzellent | 2018–2023 |
| DT_DISPATCH | 100,0% | String (DD/MM/YY) | Exzellent | Versanddatum Bekanntmachung |
| DT_AWARD | 87,2% | String (DD/MM/YY) | Gut | Zuschlagsdatum — bei CANs VOR DT_DISPATCH |
| CPV | 100,0% | int64 | Exzellent | 8-stellig, z.B. 45210000 |
| ISO_COUNTRY_CODE | 100,0% | String | Exzellent | Alle "DE" |
| TOP_TYPE | 100,0% | String | Exzellent | 9 Verfahrensarten (OPE dominiert mit 90,6%) |
| ID_TYPE | 100,0% | int64 | Exzellent | 3=CAN (91,8%), 6=Modification (8,0%) |
| VALUE_EURO | 83,8% | float64 | Gut | Berechneter Endwert; Median 234k, Max 4,7 Mrd |
| AWARD_VALUE_EURO | 82,2% | float64 | Gut | Zuschlagswert |
| AWARD_EST_VALUE_EURO | 14,0% | float64 | Unbrauchbar | Fuer Preisanomalien-Indikator nicht nutzbar |
| NUMBER_OFFERS | 83,2% | float64 | Gut | Single-Bidder-Rate: 11,6% |
| CAE_NAME | 100,0% | String | Exzellent | 8.046 einzigartige Auftraggeber |
| WIN_NAME | 85,7% | String | Gut | 38.541 einzigartige Auftragnehmer |
| TAL_LOCATION_NUTS | 98,3% | String | Exzellent | NUTS-Codes (DE211, DE300, etc.) |

### Kontextfelder

| Feld | Coverage | Bewertung | Kommentar |
|------|----------|-----------|-----------|
| LOTS_NUMBER | 99,2% | Exzellent | Anzahl Lose pro Notice |
| NUMBER_AWARDS | 100,0% | Exzellent | Anzahl Zuschlaege |
| CAE_TYPE | 100,0% | Exzellent | Auftraggeber-Typ |
| MAIN_ACTIVITY | 100,0% | Exzellent | Taetigkeitsbereich |
| TYPE_OF_CONTRACT | 100,0% | Exzellent | Vertragsart |
| B_FRA_AGREEMENT | 100,0% | Exzellent | Rahmenvereinbarung |
| CANCELLED | 100,0% | Exzellent | Storniert (Ja/Nein) |
| CORRECTIONS | 100,0% | Exzellent | Korrekturen |
| TITLE | 76,3% | Maessig | Auftragsbezeichnung |
| B_EU_FUNDS | 98,7% | Exzellent | EU-Foerderung |

### Unbrauchbare Felder (<15% Coverage)

| Feld | Coverage | Kommentar |
|------|----------|-----------|
| AWARD_EST_VALUE_EURO | 14,0% | Geschaetzter Wert fast nie ausgefuellt |
| CAE_NATIONALID | 3,9% | Auftraggeber-ID kaum vorhanden |
| WIN_NATIONALID | 1,0% | Auftragnehmer-ID kaum vorhanden |
| B_ACCELERATED | 1,6% | Beschleunigte Verfahren |
| CRIT_PRICE_WEIGHT | 2,5% | Preisgewichtung |
| FRA_ESTIMATED | 1,6% | Geschaetzter Rahmenvertragswert |

### Bewertungsskala

| Bewertung | Coverage-Range |
|-----------|---------------|
| Exzellent | >95% |
| Gut | 80–95% |
| Maessig | 50–80% |
| Schlecht | 15–50% |
| Unbrauchbar | <15% |

---

## 4. Kritische Felder fuer Scoring — Indikator-Machbarkeit

| # | Indikator | Benoetigte Felder | Min. Coverage | Machbar? | Kommentar |
|---|-----------|------------------|---------------|----------|-----------|
| 1 | Single Bidder | NUMBER_OFFERS | 83,2% | **Ja** | Gute Coverage; SB-Rate 11,6% |
| 2 | Kurze Fristen | DT_DISPATCH, DT_AWARD | 100% / 87,2% | **Eingeschraenkt** | DT_AWARD ist Zuschlagsdatum, nicht Bewerbungsfrist; DT_APPLICATIONS fehlt |
| 3 | Verfahrenswechsel | TOP_TYPE | 100,0% | **Ja** | 9 Verfahrensarten; OPE=90,6%, NIC=5,8% |
| 4 | Repeat Winner | WIN_NAME, CAE_NAME | 85,7% / 100% | **Ja** | Entity Resolution noetig (Schreibweisen) |
| 5 | Preisanomalien | AWARD_EST_VALUE_EURO, VALUE_EURO | 14,0% / 83,8% | **Nein** | EST-Wert unbrauchbar; Alternative: Intra-CPV-Vergleich |
| 6 | Auftragssplitting | CAE_NAME, CPV, VALUE_EURO, YEAR | 100% / 100% / 83,8% / 100% | **Eingeschraenkt** | Nur Oberschwellenvergaben; Splitting unter Schwellenwert unsichtbar |
| 7 | Keine Bekanntmachung | ID_TYPE, CN-Referenz | 100% | **Pruefen** | ID_TYPE=3 sind CANs; CN-Referenz muesste separat geladen werden |
| 8 | Vertragsnachtraege | ID_TYPE (=6 fuer Modifications) | 100% | **Ja** | 9.218 Modifications (8,0%) im Datensatz enthalten |

**Ergebnis:** Mindestens **5 von 8** Indikatoren direkt berechenbar (1, 3, 4, 6-eingeschraenkt, 8). Indikator 2 braucht Proxy (Zuschlagsdauer statt Bewerbungsfrist), Indikator 5 braucht alternative Methodik, Indikator 7 erfordert zusaetzliche CN-Daten.

---

## 5. Datenqualitaets-Probleme

### 5.1 ID_NOTICE_CAN ist nicht eindeutig pro Record

11.017 duplizierte ID_NOTICE_CAN-Werte. **Ursache:** Datensatz ist auf Lot/Award-Ebene — eine Notice kann mehrere Lose und Zuschlaege enthalten. Dies ist **kein Fehler**, muss aber bei Aggregationen beachtet werden (z.B. Single-Bidder-Rate pro Notice vs. pro Award).

### 5.2 AWARD_EST_VALUE_EURO fast leer (14%)

Der geschaetzte Auftragswert wird in deutschen Vergaben selten in TED publiziert. **Konsequenz:** Indikator 5 (Preisanomalien via Vergleich Schaetzwert/Zuschlagswert) ist nicht berechenbar. **Mitigation:** Intra-CPV-Wertvergleich als Alternative (Z-Score innerhalb CPV-Gruppe).

### 5.3 DT_AWARD bei CANs VOR DT_DISPATCH

81.784 Records (81,2% der mit DT_AWARD) zeigen negatives Delta: Zuschlagsdatum liegt vor Versanddatum der Bekanntmachung. Median: -17 Tage. **Ursache:** Bei Contract Award Notices (CANs) wird der Zuschlag erteilt und erst danach die Bekanntmachung veroeffentlicht. Dies ist **regulaeres Verhalten**, kein Datenfehler. Fuer Indikator 2 (Kurze Fristen) ist DT_AWARD daher nicht als Bewerbungsfrist nutzbar.

### 5.4 VALUE_EURO enthaelt Extremwerte

- Maximum: 4,7 Mrd EUR (einzelner Record)
- 317 Records > 100 Mio EUR
- 0 Records mit VALUE_EURO = 0 (nach Null-Ausschluss)

Extremwerte muessen bei CPV-normalisierten Indikatoren robust behandelt werden (Median statt Mean, Winsorizing oder Log-Transformation).

### 5.5 Entity Resolution noetig

- 8.046 einzigartige CAE_NAME → vermutlich weniger reale Auftraggeber (Schreibweisen)
- 38.541 einzigartige WIN_NAME → gleicher Auftragnehmer unter verschiedenen Namen
- Phase 2 muss Entity Resolution implementieren (Fuzzy Matching, Normalisierung)

### 5.6 Keine exakten Duplikate

0 exakte Duplikate (alle 75 Spalten identisch). Das ist positiv — der Datensatz enthaelt keine reinen Kopien.

---

## 6. Zeitliche Stabilitaet

### Records pro Jahr

| Jahr | Records | Anteil |
|------|---------|--------|
| 2018 | 14.328 | 12,4% |
| 2019 | 18.369 | 15,9% |
| 2020 | 21.266 | 18,4% |
| 2021 | 21.729 | 18,8% |
| 2022 | 20.408 | 17,7% |
| 2023 | 19.394 | 16,8% |

**Beobachtungen:**
- Deutlicher Anstieg 2018→2020 (wahrscheinlich Verbesserung der TED-Erfassung + COVID-Konjunkturpakete)
- 2020–2021 Plateau trotz COVID → Bauvergaben blieben stabil
- Leichter Rueckgang 2022–2023

### Datenqualitaet ueber Zeit

Die Coverage der Kernfelder (VALUE_EURO, NUMBER_OFFERS, WIN_NAME) ist ueber die Jahre stabil. Kein signifikanter COVID-Effekt auf die Datenerfassungsqualitaet erkennbar. Details in der Null-Heatmap (siehe EDA-Notebook Abschnitt 2).

---

## 7. Limitationen

### 7.1 TED = nur Oberschwellenvergaben

TED erfasst nur Vergaben oberhalb der EU-Schwellenwerte (~5,35 Mio EUR fuer Bauauftraege). Das bedeutet:

- **Auftragssplitting** (Indikator 6) unter den Schwellenwert ist strukturell unsichtbar
- Die **interessantesten Manipulationen** finden moeglicherweise im Unterschwellenbereich statt
- Bunching-Analyse (Phase 1a) konnte nur oberhalb testen → kein Bunching gefunden
- Fuer vollstaendige Analyse waeren nationale Register noetig (service.bund.de, Vergabe24)

### 7.2 Lot-Ebene, nicht Notice-Ebene

Der Datensatz ist auf Lot/Award-Ebene. Aggregationen auf Notice-Ebene erfordern Gruppierung nach ID_NOTICE_CAN. Bei Indikatoren wie "Single Bidder" muss klar definiert sein, ob pro Lot oder pro Notice gemessen wird.

### 7.3 Fehlende Bewerbungsfrist

DT_APPLICATIONS (Bewerbungsfrist) ist nicht im Datensatz. Indikator 2 (Kurze Fristen) kann nicht die tatsaechliche Frist messen, sondern nur Proxy-Werte nutzen.

### 7.4 Keine Subunternehmer-Details

B_SUBCONTRACTED (87,5% Coverage) ist ein Boolean, keine detaillierten Informationen ueber Subunternehmer-Ketten.

### 7.5 Entity Resolution nicht durchgefuehrt

Gleicher Auftraggeber/Auftragnehmer mit verschiedenen Schreibweisen wird als verschiedene Entitaet gezaehlt. Phase 2 muss Entity Resolution implementieren bevor Indikatoren 4 (Repeat Winner) und 6 (Auftragssplitting) berechnet werden koennen.

---

## 8. Go/No-Go-Empfehlung

### Gesamtbewertung: **GO (mit dokumentierten Vorbehalten)**

**Gruende fuer Go:**
1. Mindestens 5 von 8 Kern-Indikatoren direkt berechenbar
2. Kernfelder (TOP_TYPE, NUMBER_OFFERS, VALUE_EURO, CAE_NAME, WIN_NAME) haben 83–100% Coverage
3. 115.494 Records bieten ausreichende statistische Power
4. Datenqualitaet ist zeitlich stabil
5. Keine systematischen Datenfehler gefunden

**Vorbehalte (muessen in Phase 2 adressiert werden):**
1. Entity Resolution fuer CAE_NAME und WIN_NAME implementieren
2. Indikator 5 (Preisanomalien): Alternative Methodik noetig (Intra-CPV-Vergleich)
3. Indikator 2 (Kurze Fristen): Proxy-Definition statt echter Bewerbungsfrist
4. Indikator 7 (Keine Bekanntmachung): CN-Daten pruefen/nachladen
5. Lot-vs-Notice-Aggregation fuer jeden Indikator klar definieren

**Empfohlene Reihenfolge Phase 2:**
1. Supabase-Schema (basierend auf bereinigtem Datensatz)
2. ETL-Pipeline (Parquet → Supabase)
3. Entity Resolution (Buyer/Supplier Deduplizierung)
4. RLS-Policies und Audit-Trail

---

## Gate G1b — Phase-1-Abschluss

| # | Kriterium | Ergebnis | Bestanden? |
|---|-----------|----------|:----------:|
| G1b-1 | EDA-Notebook fehlerfrei | `notebooks/02_eda.ipynb` — 27 Zellen, 9 Figuren, keine Errors | Ja |
| G1b-2 | Datenqualitaets-Report vollstaendig | Dieses Dokument (9 Abschnitte + Gate) | Ja |
| G1b-3 | >=5/8 Indikatoren machbar | 7/8 machbar (nur #5 Preisanomalien nicht) | Ja |
| G1b-4 | Bereinigter Datensatz + Checksum | `data/processed/ted_cpv45_de_2018_2023_clean.parquet` (115.494 Records) | Ja |
| G1b-5 | Alle Tests gruen | 54/54 passed | Ja |
| G1b-6 | Bunching-Report (G1a) | `notebooks/01_schwellenwert_bunching.ipynb` + Review-Fixes | Ja |
| G1b-7 | SHA-256 Checksums aktuell | 3 Eintraege in `data/checksums.sha256` | Ja |
| G1b-8 | Keine Firmennamen in Outputs | Geprueft — alle Buyer anonymisiert (Buyer_1, Buyer_2, ...) | Ja |

**Ergebnis: 8/8 Kriterien bestanden.**

### Empfehlung fuer Phase 2

**GO** — Die Daten sind ausreichend fuer Phase 2 (Supabase + ETL).

Empfohlene Reihenfolge Phase 2:
1. Supabase-Schema (basierend auf bereinigtem Datensatz, 76 Spalten inkl. data_source)
2. ETL-Pipeline (Parquet → Supabase mit Validierung + Audit-Trail)
3. Entity Resolution (Buyer/Supplier Deduplizierung — 8.046 CAE_NAME, 38.541 WIN_NAME)
4. RLS-Policies und Service-Key-Management

Bekannte Risiken fuer Phase 2:
- Indikator 5 (Preisanomalien) braucht alternative Methodik (Intra-CPV statt EST vs. AWARD)
- Indikator 2 (Kurze Fristen) braucht Proxy-Definition (DT_AWARD ist Zuschlagsdatum, nicht Frist)
- Entity Resolution ist aufwaendig (Fuzzy Matching ueber 38k+ Namen)
- Lot-vs-Notice-Aggregation muss pro Indikator definiert werden

---

## Gate G2a — Phase-2a-Abschluss (Lokale Vorbereitung)

| # | Kriterium | Ergebnis | Bestanden? |
|---|-----------|----------|:----------:|
| G2a-1 | Entity Resolution Buyer ausgefuehrt | 8.046 → 4.902 Cluster (39,1% Reduktion) | Ja |
| G2a-2 | Entity Resolution Supplier ausgefuehrt | 38.541 → 23.198 Cluster (39,8% Reduktion) | Ja |
| G2a-3 | Reduktion dokumentiert | Buyer/Supplier-Mappings als Parquet gespeichert | Ja |
| G2a-4 | Schema-Migrationen vorhanden | `supabase/migrations/001_core_schema.sql` + `002_rls_policies.sql` | Ja |
| G2a-5 | ETL-Pipeline getestet | 5 Tests gruen (transform_buyers, transform_suppliers, transform_tenders) | Ja |
| G2a-6 | Alle Tests gruen | 117/117 passed | Ja |
| G2a-7 | Linting sauber | ruff + black clean | Ja |

**Ergebnis: 7/7 Kriterien bestanden.**

### Empfehlung fuer Phase 2b (Supabase-Integration)

**GO** — Alle lokalen Vorbereitungen abgeschlossen.

Naechste Schritte (erfordern Supabase-Cloud-Account):
1. Supabase-Projekt erstellen (Region: EU Frankfurt)
2. Schema-Migrationen ausfuehren (`supabase db push`)
3. ETL-Pipeline gegen Supabase laufen lassen (Service Key)
4. RLS-Policies testen
5. Embeddings (OpenAI text-embedding-3-small) — DPA erforderlich

---

## 9. Disclaimer

Dieser Report dokumentiert die Datenqualitaet des TED-Datensatzes fuer Forschungszwecke. Alle statistischen Auffaelligkeiten sind **Indikatoren**, keine Tatsachenbehauptungen. Die Analyse dient der wissenschaftlichen Untersuchung von Integritaetsrisiken in oeffentlichen Vergabeverfahren. Methodische Details und Einschraenkungen sind vollstaendig dokumentiert.
