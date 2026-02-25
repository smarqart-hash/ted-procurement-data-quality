# Adversarial Review: Vorgehensplan v2 — Konsolidierung

> **Datum:** 25.02.2026
> **3 Reviewer:** Methodik (Vergabeforschung), Legal/Ethik (Medienrecht), Technik (Data Engineering)
> **Befund:** 41 Findings total, davon 10 CRITICAL, 15 HIGH

---

## CRITICAL Findings (10) — MUSS vor Implementierung geloest werden

### M-01: Falscher Primaertest (McCrary)
McCrary (2008) testet RDD-Manipulation, NICHT Schwellenwert-Bunching. Der korrekte Test ist der **Kleven/Waseem (2013) Bunching-Estimator**, der eine Counterfactual-Verteilung aus den Randbereichen berechnet.
→ **Massnahme:** Primaertest ersetzen. McCrary kann als Ergaenzung bleiben.

### M-02: Selektions-Bias — TED hat KEINE Daten unter dem Schwellenwert
TED enthaelt nur Oberschwellenvergaben. Bunching UNTER dem Schwellenwert ist per Definition nicht messbar. Die linke Seite der Verteilung fehlt komplett.
→ **Massnahme:** Fragestellung anpassen: "Gibt es eine ungewoehnliche Haeufung knapp UEBER dem Schwellenwert?" oder "Gibt es einen Dip oberhalb?" Limitation prominent dokumentieren. OpenTender-Daten (die auch Unterschwellenvergaben enthalten koennten) als Ergaenzung pruefen.

### M-03: Drei verschiedene Schwellenwerte 2018-2023
2018-2019: 5.548.000 EUR, 2020-2021: 5.350.000 EUR, 2022-2023: 5.382.000 EUR. Pool-Analyse mit einem Schwellenwert ist methodisch falsch.
→ **Massnahme:** Perioden-spezifische Analyse ODER Normalisierung (ratio = award_value / threshold_in_period). threshold_history in config/scoring_v1.yaml.

### M-04: Brutto/Netto-Inkonsistenz
19% MwSt. bei Bauleistungen = ~1 Mio EUR Differenz. TED-Felder sind inkonsistent (manche inkl., manche exkl. MwSt.).
→ **Massnahme:** Robustheitspruefung mit ±20% Bandbreite. Als Limitation dokumentieren.

### L-01: Systemanalyse-Framing schuetzt nicht vor Einzelfall-Klagen
Daten enthalten Vergabestellen-Namen und Auftragnehmer. Jede Publikation kann auf Einzelfaelle heruntergebrochen werden.
→ **Massnahme:** Zwei Schichten: (1) Aggregierte Befunde oeffentlich, (2) Einzeldaten nur gestuft zugaenglich. SSRN nur anonymisiert.

### L-02: "19 Mrd. vs. 5 Mrd." — keine valide Tatsachenbehauptung
Aepfel-Birnen-Vergleich: Ramboll (2008, DE Compliance) vs. RAND (2016, EU Korruption). Verschiedene Scopes, Konzepte, Methoden.
→ **Massnahme:** Aus Kern-These entfernen. Nur als Kontext-Rahmen mit expliziten Einschraenkungen ("Schaetzung aus 2008, nicht aktualisiert, nicht direkt vergleichbar").

### L-03: Journalismus-Kontrollverlust
CORRECTIV/SZ sind nicht an Terminologie-Regeln gebunden. Datenweitergabe ohne Vertrag = Haftungsrisiko.
→ **Massnahme:** Medien-Pitch erst nach Validierung. Daten-Nutzungsvertrag als Voraussetzung. Kein Rohdaten-Zugang.

### T-01: TED API v3 — Pre-eForms (2018-2022) inhomogen
Pre-eForms-Notices haben andere Feldstruktur. num_bids fehlt fast vollstaendig.
→ **Massnahme:** Zwei ETL-Pfade (Legacy XML + eForms). Schema-Version als Feld. Download-Zeit realistisch: 3 Tage statt 1 Tag.

### T-02: num_bids nicht in Search API
Bieteranzahl nur im XML-Volltext. 60k XML-Fetches = ~10 Stunden.
→ **Massnahme:** Zwei-Stufen-Download. Oder: TED CSV auf data.europa.eu als Alternative pruefen (hat num_tenders_sme).

### T-03: Datenvolumen 60-80k unrealistisch
CPV 45 DE 2018-2023 ueber Schwellenwert: eher 8.000-15.000 Records. 95% der deutschen Bauvergaben liegen unter EU-Schwellenwert.
→ **Massnahme:** Vorab-Zaehlung via API. Go/No-Go anpassen: "mindestens 300 Records im Analysefenster ±30% um Schwellenwert".

---

## HIGH Findings (15) — In Plan einarbeiten

| # | Finding | Massnahme |
|---|---------|-----------|
| M-05 | Ramboll/RAND Zahlen unvergleichbar | Nur als Kontext-Rahmen mit Einschraenkungen |
| M-06 | Benford-Voraussetzungen nicht erfuellt | Streichen oder stark einschraenken |
| M-07 | Bandbreiten-Sensitivitaet undokumentiert | 3 Bandbreiten testen (±5%, ±10%, ±20%) |
| M-08 | estimated_value statt award_value fuer Bunching | estimated_value als Primaerfeld |
| M-09 | Alternativen zu Manipulation nicht operationalisiert | 3 testbare Hilfshypothesen formulieren |
| L-04 | SSRN ohne Peer Review bei Namensnennung | Nur anonymisiert/aggregiert publizieren |
| L-05 | "Rationale Umgehung" = Anklage durch Implikation | Nur auf Systemebene verwenden |
| L-07 | Rankings = Geschaeftsschaedigungspotenzial | Kein oeffentliches Vergabestellen-Ranking |
| L-08 | EU AI Act ab Aug. 2026 | Screening durch Anwalt vor Go-Live |
| L-11 | Pseudonymisierung keine blocking dependency | Als Voraussetzung fuer alle oeffentlichen Outputs |
| L-14 | Persoenliche Haftung ohne Organisationsform | Entscheidung vor SSRN-Einreichung |
| T-04 | Pagination: 15k-Limit, ITERATION-Modus noetig | ted_client.py mit ITERATION implementieren |
| T-05 | award_value oft 0 in TED | Fallback-Hierarchie definieren |
| T-06 | eForms-Datenbruch Nov. 2022 | Schema-Version als Feld, Periode-Dummies |
| T-09 | Python 3.14 — kein offizieller pandas/sklearn-Support | 3.12-venv CRITICAL |

---

## MEDIUM Findings (12) — Beachten

| # | Finding | Massnahme |
|---|---------|-----------|
| M-10 | award_value vs. estimated_value nicht begruendet | Begruendung dokumentieren |
| M-11 | Tas (2022) Tuerkei ≠ Deutschland | Externe Validitaet einschraenken |
| M-12 | Go/No-Go auf Analysefenster statt Gesamtzahl | n≥300 im ±30%-Fenster |
| M-13 | Multiple Testing | Pre-Analysis-Plan, Bonferroni |
| M-14 | Bundesland-Verteilung pruefen | n≥50 pro Bundesland |
| L-06 | CC BY 4.0 Attribution unspezifiziert | Standard-Attribution-Snippet |
| L-09 | DSGVO-Interessenabwaegung fehlt | docs/legal/ Dokument vor Datenverarbeitung |
| L-12 | Kein Right-of-Reply fuer Vergabestellen | Widerspruch symmetrisch gestalten |
| L-13 | Medien-Pitch vor Validierung | Erst nach Top-50-Case-Review |
| T-07 | Download-Dauer unterschaetzt (10h XML) | Zwei-Stufen-Download, Checkpoints |
| T-08 | Losaufteilung — Bunching auf Verfahrens- statt Lot-Ebene | Aggregations-Logik dokumentieren |
| T-10 | great-expectations noch in requirements.in | Entfernen, pydantic + rapidfuzz ergaenzen |

---

## Sofort-Massnahmen (vor Phase 0 Start)

1. **Kern-These ueberarbeiten:** "19 Mrd. vs. 5 Mrd." raus aus Executive Summary → nur Kontext
2. **Bunching-Test korrigieren:** Kleven/Waseem statt McCrary
3. **Selektions-Bias dokumentieren:** TED = nur Oberschwellenvergaben
4. **Schwellenwerte periodenspezifisch:** 3 Perioden in Config
5. **estimated_value als Primaerfeld:** Nicht award_value
6. **Datenvolumen korrigieren:** 8-15k statt 60-80k
7. **TED CSV pruefen:** data.europa.eu als Alternative
8. **requirements.in bereinigen:** GE raus, pydantic/rapidfuzz rein, Supabase/OpenAI auslagern
9. **Benford einschraenken:** Nur explorativ, nicht als Indikator
10. **SSRN-Timeline realistisch:** Fruehestens Woche 3-4, nicht Woche 1
