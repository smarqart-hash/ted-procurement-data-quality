# Synthese: Forschungslandschaft Vergabesysteme

> Erstellt: 2026-02-25 | 8 Recherche-Dateien, ~2.200 Zeilen, 120+ Quellen

---

## Executive Summary

Die Recherche ueber 8 Themenfelder ergibt ein klares Bild: **Deutschland ist ein blinder Fleck** in der datengetriebenen Vergabeforschung — keine systematische Integritaetsanalyse deutscher Vergabedaten existiert. Gleichzeitig ist die Methodik etabliert (DIGIWHIST CRI als Standard, Gleichgewichtung validiert, ML-Benchmarks bei F1 ~0.76), die Datenqualitaet handhabbar (deutsche TED-Records ueberdurchschnittlich vollstaendig), und die regulatorischen Risiken beherrschbar (EU AI Act wahrscheinlich kein High-Risk, Score als Werturteil frambar). Das Projekt kann eine genuine Forschungsluecke schliessen — die erste systematische Integritaetsanalyse deutscher Bauauftraege (CPV 45, 2018–2023).

---

## Top 25 Erkenntnisse

### A. Strategische Positionierung

**1. Deutschland ist ein blinder Fleck.**
Keine systematische datengetriebene Integritaetsanalyse deutscher Vergabedaten existiert. Einziger nennenswerter Forscher mit DE-Fokus: Leonardo Giuffrida (ZEW Mannheim). ifo und DIW haben keine dedizierten Vergabeforschungsgruppen.
→ [Akteure](20260225-vergabeforschung-akteure.md#1-akademische-forschungsgruppen) | [Analysen](20260225-vergabeforschung-analysen.md#43-deutschland-spezifische-luecken) | [Deutschland](20260225-vergabe-deutschland.md#6-deutsche-forschungsgruppen)

**2. 80–90% des deutschen Vergabevolumens ist unsichtbar.**
Unterschwellenvergaben fehlen in TED komplett. 16 fragmentierte Laender-Plattformen, kein einheitliches API. Destatis-Vergabestatistik (ab 25.000 EUR, seit Okt 2020) als partielle Ergaenzung ueber GENESIS-Online.
→ [Datenqualitaet](20260225-vergabe-datenqualitaet.md#2-unterschwellenvergaben-die-verborgenen-80) | [Deutschland](20260225-vergabe-deutschland.md#7-kommunale-vergabedaten-und-unterschwellenvergaben)

**3. Der Wettbewerb in der EU sinkt dramatisch.**
Bieterzahl pro Verfahren: 5,7 → 3,2 (2011–2021). Single-Bidder-Rate ~23%. EuRH-Sonderbericht 28/2023 dokumentiert ein Jahrzehnt ruecklaeufigen Wettbewerbs. Bestaetigt unseren Kern-Indikator.
→ [Effizienz](20260225-vergabesystem-effizienz.md#21-wettbewerb-ruecklaeufig)

**4. Oeffentliche Beschaffung ist ein riesiger Markt.**
14% EU-BIP (~2 Bio. EUR/Jahr), Deutschland ~15%. Wird zunehmend als strategisches Instrument positioniert (Green Procurement, Innovation, Resilienz). "Objective Overload" bei Vergabestellen.
→ [Effizienz](20260225-vergabesystem-effizienz.md#1-groesse-und-bedeutung-oeffentlicher-beschaffung)

---

### B. Methodik — Bestaetigung unseres Ansatzes

**5. Gleichgewichtung ist der akademische Standard.**
Fazekas, World Bank und OECD nutzen alle Gleichgewichtung — es gibt keine belastbare theoretische Basis fuer Differentialgewichtung. Unsere Entscheidung ist methodisch gesichert.
→ [Analysen](20260225-vergabeforschung-analysen.md#11-digiwhist-composite-risk-indicator-cri) | [Akteure](20260225-vergabeforschung-akteure.md#11-mihaly-fazekas-und-das-gti-netzwerk)

**6. Unsere 8 Indikatoren sind eine Obermenge des CRI.**
DIGIWHIST CRI hat 5 Kern-Flags (Single Bidding, keine Bekanntmachung, kurze Fristen, eingeschraenktes Verfahren, kurze Entscheidungszeit). Wir haben alle 5 plus Preisanomalien, Auftragssplitting und Vertragsnachtraege.
→ [Analysen](20260225-vergabeforschung-analysen.md#11-digiwhist-composite-risk-indicator-cri)

**7. ML-Benchmarks setzen realistische Erwartungen.**
Systematic Review (93 Studien): F1 ~0.76, Accuracy ~85%, Gradient Boosting dominiert. Recall stabil bei ~0.81, Precision verbessert sich mit Optimierung (0.46 → 0.72). Ground-Truth bleibt das fundamentale Problem.
→ [Analysen](20260225-vergabeforschung-analysen.md#31-systematische-review-20242025)

**8. Netzwerkanalyse als "experimentell" ist korrekt klassifiziert.**
Bipartite Graph-Analysen brauchen empirische Kalibrierung und groessere Datenmengen. GraphSAGE erreicht ~90% bei brasilianischen Daten, aber Entity Resolution bei TED-Daten ist unsicher (Winner-IDs nur in ~13%).
→ [Analysen](20260225-vergabeforschung-analysen.md#33-netzwerkanalyse-ergebnisse) | [Kollusionserkennung](20260225-kollusionserkennung.md#5-temporale-netzwerkanalyse)

---

### C. Datenqualitaet — Harte Fakten

**9. TED-Feldabdeckung ist systematisch lueckenhaft.**
estimated_value fehlt in 30–40%, Bieteranzahl in 31%, Vertragslaufzeit in 39%, Auftragnehmer-ID in 87%. Subunternehmer-Informationen in <10%. Deutsche Bekanntmachungen sind ueberdurchschnittlich vollstaendig.
→ [Datenqualitaet](20260225-vergabe-datenqualitaet.md#1-feldabdeckung-in-ted-was-fehlt-systematisch)

**10. eForms verbessert die Struktur theoretisch, praktisch ist die Umsetzung minimalistisch.**
~300 vs. ~170 Business Terms, aber viele Mitgliedstaaten implementieren nur Pflichtfelder. Forschung warnt: "limited and not enough" (Sanchez-Graells 2025). Datenbruch 2023/2024 durch SDK-Versionswechsel.
→ [Datenqualitaet](20260225-vergabe-datenqualitaet.md#3-eforms-umstellung-seit-oktober-2023)

**11. Das Transparenz-Paradoxon.**
Bestregierte Laender (Skandinavien) haben oft die niedrigste Vergabetransparenz (weniger Datenpunkte, hoehere Fehlerraten). Fehlende Datenfelder sind KEIN zuverlaessiger Integritaetsindikator — bestaetigt unsere Adversarial-Review-Entscheidung.
→ [Effizienz](20260225-vergabesystem-effizienz.md#22-transparenz-fortschritte-aber-luecken)

**12. Bekannte TED-Datenprobleme erfordern robuste ETL.**
Duplikate (stornierte Bekanntmachungen), nicht-normalisierte Entitaetsnamen, CPV-Code-Inkonsistenzen, NUTS-Code-Wechsel bei Gebietsreformen, implausible Werte (EU-Kommission ersetzt fehlende Werte durch Durchschnitte 4.500–100.000.000 EUR).
→ [Datenqualitaet](20260225-vergabe-datenqualitaet.md#6-bekannte-datenprobleme-praxisleitfaden)

---

### D. Kollusionserkennung — Erweiterungspotenzial

**13. Bid-Rotation-Screening (Imhof 2017/2019) ist methodisch reif.**
Prueft symmetrische Zuschlagsquoten und persistentes gemeinsames Bieten. Angewendet auf Schweizer Strassenbau-Kartelle (Kanton Tessin, Graubuenden). Schwaeche: funktioniert nur bei stabilen Kartellen.
→ [Kollusionserkennung](20260225-kollusionserkennung.md#1-bid-rotation-wechselseitige-zuschlaege-erkennen)

**14. ML-Kollusionserkennung erreicht 84–95% Genauigkeit.**
Huber & Imhof (2019): 84% (Lasso: 14% FN, 18% FP). Neuere Studien (Rodriguez 2022): 81–95%. GraphSAGE auf bipartiten Netzwerken: ~90%. Zweistufiges Verfahren (Harrington & Imhof, Stanford 2022): Screening → Investigation.
→ [Kollusionserkennung](20260225-kollusionserkennung.md#4-ml-modelle-features-algorithmen-erkennungsraten)

**15. Schwellenwert-Bunching ist ein starker, einfach umsetzbarer Indikator.**
10–13% der Vergabestellen zeigen auffaelliges Bunching knapp unter Schwellenwerten (Tas 2022). Bunching-Behoerden nutzen seltener wettbewerbliche Verfahren. McCrary-Density-Test als Standardmethode. Sofort in Phase 1 EDA umsetzbar.
→ [Kollusionserkennung](20260225-kollusionserkennung.md#3-schwellenwert-forensik-benfords-law-und-bunching)

**16. Deutsche Bahn hat eigenes Kartellscreening — kein Open-Source-Tool existiert.**
2.500 Beschaffungen gescreent, 158 auffaellig, 1 Fall ans Bundeskartellamt. BRIAS (Suedkorea) screent seit 2006 mit >80 Faellen/Monat. CMA Tool (UK) zurueckgezogen. Eigene Implementierung auf Basis Imhof-Screens ist der gangbare Weg.
→ [Kollusionserkennung](20260225-kollusionserkennung.md#6-praxisbeispiele-behoerden-mit-screening-tools)

---

### E. Regulatorik — Machbarkeit

**17. EU AI Act: Wahrscheinlich KEIN High-Risk.**
Anhang III Punkt 5b erfasst Kredit-Scoring natuerlicher Personen. Unser System bewertet Vergabeverfahren, nicht Personen. Art. 6(3)-Ausnahme greift, sofern kein Profiling. Nicht-Einstufung muss dokumentiert werden (Art. 6(4)). Freiwillige Einhaltung zentraler Standards empfohlen.
→ [Regulatorik](20260225-vergabe-regulatorik.md#1-eu-ai-act-verordnung-20241689)

**18. EuGH SCHUFA-Urteil (C-634/21) hat direkte Implikationen.**
Score-Berechnung allein kann "automatisierte Einzelentscheidung" sein, wenn Dritte sich massgeblich darauf stuetzen. Erklaerbarkeitspflicht, Score-Dekomposition und Auskunftsmechanismus sind zwingend.
→ [Regulatorik](20260225-vergabe-regulatorik.md#3-eugh-schufa-urteil-c-63421-7-dezember-2023)

**19. Score als Werturteil framen — drei Saeulen der Haftungsvermeidung.**
(1) Terminologie: "Auffaelligkeit", nie "Korruption". (2) Disclaimer auf jeder Ausgabe. (3) Methodik vollstaendig offenlegen. BGB §824 (Kreditgefaehrdung) und UWG §4 (Mitbewerberherabsetzung) sind die Haftungsrisiken. Keine Rankings, kein "Blacklist"-Charakter.
→ [Regulatorik](20260225-vergabe-regulatorik.md#6-uwgbgb-scoring-als-werturteil-vs-tatsachenbehauptung)

---

### F. Deutschland — Infrastruktur und Datenquellen

**20. Vergabekammer-Entscheidungen als Ground Truth.**
ibr-online.de: 136.000+ Volltexte. dejure.org: 267 Entscheidungen zu §159 GWB. Dokumentierte Vergaberechtverstoesse koennen das Ground-Truth-Problem teilweise loesen und zur Scoring-Validierung dienen.
→ [Deutschland](20260225-vergabe-deutschland.md#3-vergabekammern-und-entscheidungsdatenbanken)

**21. 16 Landesvergabegesetze erfordern laenderspezifische Kalibrierung.**
Bayern als einziges Bundesland ohne eigenes Gesetz. Schwerpunkte variieren: Tariftreue (NRW, Berlin), Nachhaltigkeit (Hamburg, Bremen), KMU-Foerderung (Sachsen, Thueringen). Wertgrenzen fuer Unterschwellenvergaben unterschiedlich.
→ [Deutschland](20260225-vergabe-deutschland.md#2-landesvergabegesetze)

**22. Transparenzregister: API moeglich, aber mit Huerden.**
Seit 2021 Vollregister. 163.000+ Unstimmigkeitsmeldungen 2024. Akkreditierungspflicht fuer technische Einsichtnahme. Beneficial-Ownership-Verknuepfung technisch moeglich, Zugang fuer Forschungsprojekte eingeschraenkt. Alternative: handelsregister.ai (kostenpflichtig).
→ [Deutschland](20260225-vergabe-deutschland.md#5-transparenzregister)

---

### G. Wirkungsforschung — Theory of Change

**23. Transparenz wirkt nur MIT Enforcement.**
Dozorro (Ukraine): 33.000 Faelle identifiziert, 14% Korrekturrate, 100+ Strafverfahren. Red Flags Ungarn: methodisch einflussreich, politisch wirkungslos. "Sunlight as disinfectant" ist zu simpel — es braucht unabhaengige Analyse UND Durchsetzungsmechanismen.
→ [Wirkungsforschung](20260225-vergabe-wirkungsforschung.md#7-theory-of-change-wie-soll-transparenz-wirken)

**24. False Positives sind das groesste Reputationsrisiko.**
Kein Scoring-System ist fehlerfrei. Selbst unbegruendete Eintraege koennen Geschaeftsbeziehungen beschaedigen. Widerspruchsverfahren von Anfang an designen — Dozorro-Modell: strukturiertes Feedback, dokumentierte Korrekturroutine, max. 30 Tage Reaktionszeit.
→ [Wirkungsforschung](20260225-vergabe-wirkungsforschung.md#5-unbeabsichtigte-folgen) | [Regulatorik](20260225-vergabe-regulatorik.md#5-widerspruchsverfahren-bestehender-projekte)

**25. Gaming ist unvermeidlich — Indikatoren muessen mitwachsen.**
Akteure lernen, welche Indikatoren gemessen werden, und passen ihr Verhalten formal an. Scoring-Konfiguration muss versioniert und regelmaessig rekalibriert werden. OCCRP-Modell: 611 Verhaftungen, ROI 50.000% — aber journalistischer Use Case, nicht automatisiertes Scoring.
→ [Wirkungsforschung](20260225-vergabe-wirkungsforschung.md#53-gaming-und-umgehung) | [Wirkungsforschung](20260225-vergabe-wirkungsforschung.md#6-journalistische-nutzung-von-vergabedaten)

---

## Schluesselakteure — Anknuepfungspunkte

| Person | Institution | Relevanz | Kontakt-Vektor |
|---|---|---|---|
| **Mihaly Fazekas** | CEU / GTI Budapest | CRI-Methodik, Gleichgewichtung, zentraler Autor | govtransparency.eu |
| **Leonardo Giuffrida** | ZEW Mannheim | Einziger DE-Vergabe-Oekonom, potentieller Reviewer | zew.de/en/team/lgi |
| **Giancarlo Spagnolo** | SITE Stockholm / Tor Vergata | Verfahrensdesign, Schwellenwerteffekte | Google Scholar |
| **Daniel Imhof** | Uni Fribourg | Kollusionsscreening, Bid-Rotation, ML-Screens | Uni Fribourg |
| **Johann Graf Lambsdorff** | Uni Passau | CPI-Erfinder, Indikator-Validierung | uni-passau.de |
| **Alina Mungiu-Pippidi** | Hertie School | DIGIWHIST-Koordinatorin, EU-Governance | hertie-school.org |

→ [Akteure](20260225-vergabeforschung-akteure.md#1-akademische-forschungsgruppen) | [Deutschland](20260225-vergabe-deutschland.md#6-deutsche-forschungsgruppen)

---

## Strategische Implikationen

### Sofort nutzbar (Phase 1–2)

| Erkenntnis | Aktion | Quelle |
|---|---|---|
| CRI-Methodik direkt uebertragbar | Gleichgewichtung + Z-Score beibehalten | [Analysen](20260225-vergabeforschung-analysen.md) |
| Kingfisher als Architektur-Vorbild | Scrapy → PostgreSQL → Notebooks | [Analysen](20260225-vergabeforschung-analysen.md#21-ocp-kingfisher-familie) |
| TED-Feldabdeckung bekannt | Coverage-Metrik pro Indikator implementieren | [Datenqualitaet](20260225-vergabe-datenqualitaet.md) |
| Schwellenwert-Bunching als Quick Win | Dichteanalyse um 5,382 Mio EUR in Phase 1 EDA | [Kollusionserkennung](20260225-kollusionserkennung.md#3-schwellenwert-forensik-benfords-law-und-bunching) |
| Vergabekammer-Entscheidungen als Ground Truth | ibr-online.de systematisch auswerten | [Deutschland](20260225-vergabe-deutschland.md#3-vergabekammern-und-entscheidungsdatenbanken) |
| Destatis Vergabestatistik | GENESIS-Online als Unterschwellen-Kontext | [Deutschland](20260225-vergabe-deutschland.md#73-vergabestatistik-destatis) |
| Nicht-Einstufung EU AI Act dokumentieren | Art. 6(4) Pflicht, freiwillige Standards | [Regulatorik](20260225-vergabe-regulatorik.md#15-empfehlung-fuer-unser-projekt) |

### Spaeter einbaubar (Phase 3+)

| Erkenntnis | Aktion | Quelle |
|---|---|---|
| Kollusionserkennung (Imhof-Screens) | Bid-Rotation + Cover-Bidding als experimentelle Indikatoren | [Kollusionserkennung](20260225-kollusionserkennung.md) |
| Netzwerkanalyse (GraphSAGE, bipartit) | Bieter-Auftraggeber-Netzwerke ueber Zeit | [Kollusionserkennung](20260225-kollusionserkennung.md#5-temporale-netzwerkanalyse) |
| Transparenzregister (Beneficial Ownership) | API-Zugang beantragen, Entity Resolution erweitern | [Deutschland](20260225-vergabe-deutschland.md#5-transparenzregister) |
| IFG-Anfragen via FragDenStaat | Unterschwellenvergaben einzelner Kommunen beschaffen | [Regulatorik](20260225-vergabe-regulatorik.md#4-informationsfreiheitsgesetze-ifg-uig-vig) |
| Widerspruchsverfahren (Dozorro-Modell) | Strukturiertes Feedback, Korrekturroutine, Fristen | [Regulatorik](20260225-vergabe-regulatorik.md#5-widerspruchsverfahren-bestehender-projekte) |

### Anders machen als geplant

1. **Datenqualitaets-Report als eigenes Deliverable** — nicht nur Coverage-Metrik, sondern systematischer TED-Feldabdeckungs-Bericht fuer CPV 45 DE 2018–2023
   → [Datenqualitaet](20260225-vergabe-datenqualitaet.md#relevanz-fuer-unser-projekt)

2. **Laenderspezifische Indikator-Kalibrierung** — 16 Landesvergabegesetze bedeuten: Verfahrenswechsel und Fristen sind nicht bundesweit einheitlich interpretierbar
   → [Deutschland](20260225-vergabe-deutschland.md#24-relevanz-fuer-unser-projekt)

3. **Widerspruchsverfahren von Anfang an designen** — nicht erst in Phase 4, sondern architektonisch von Phase 1 an vorsehen
   → [Wirkungsforschung](20260225-vergabe-wirkungsforschung.md#relevanz-fuer-unser-projekt) | [Regulatorik](20260225-vergabe-regulatorik.md#55-best-practices-fuer-widerspruchsverfahren)

4. **Schwellenwert-Verteilungsanalyse in Phase 1 EDA** — Benford-artige Haeufungen als Quick Win, bevor das Scoring steht
   → [Kollusionserkennung](20260225-kollusionserkennung.md#3-schwellenwert-forensik-benfords-law-und-bunching)

---

## Forschungsluecken die wir fuellen koennen

| Luecke | Relevanz | Phase |
|---|---|---|
| **Erste systematische Integritaetsanalyse deutscher Vergabedaten (CPV 45)** | Genuiner Forschungsbeitrag — kein vergleichbares Projekt existiert | 3 |
| **TED-Datenqualitaetsanalyse fuer Deutschland** | Empirische Feldabdeckung fuer CPV 45, nuetzlich fuer Community | 1 |
| **Schwellenwert-Forensik im deutschen Bausektor** | Bunching-Analyse unter 5,382 Mio EUR, einfach umsetzbar | 1 |
| **Verknuepfung TED + Transparenzregister** | Beneficial Ownership in der Vergabeanalyse — international gefordert | 4+ |

---

## Referenz-Dateien (Gesamt-Inventar)

| # | Datei | Frage | Zeilen | Quellen |
|---|---|---|---|---|
| 1 | [vergabesystem-effizienz.md](20260225-vergabesystem-effizienz.md) | Wie gut funktionieren Vergabesysteme? | 201 | OECD, EuRH, EU-Kommission |
| 2 | [vergabeforschung-akteure.md](20260225-vergabeforschung-akteure.md) | Wer forscht aktiv? | 206 | GTI, ZEW, OCP, World Bank |
| 3 | [vergabeforschung-analysen.md](20260225-vergabeforschung-analysen.md) | Was machen die konkret? | 294 | DIGIWHIST, Kingfisher, ML Reviews |
| 4 | [vergabe-datenqualitaet.md](20260225-vergabe-datenqualitaet.md) | Datenrealitaet | 257 | TED Docs, FOPPA, ECA, OCDS |
| 5 | [kollusionserkennung.md](20260225-kollusionserkennung.md) | Kollusionserkennung | 320 | Imhof, Bajari-Ye, OECD, DB AG |
| 6 | [vergabe-regulatorik.md](20260225-vergabe-regulatorik.md) | Regulatorischer Rahmen | 308 | AI Act, DSGVO, EuGH, FragDenStaat |
| 7 | [vergabe-deutschland.md](20260225-vergabe-deutschland.md) | Deutschland-spezifisch | 395 | GWB, Destatis, ibr-online, Cosinex |
| 8 | [vergabe-wirkungsforschung.md](20260225-vergabe-wirkungsforschung.md) | Wirkungsforschung | 242 | Dozorro, OCCRP, OCP, Fazekas |

### Bereits vorhandene Recherche (aus Phase 0)

| Datei | Thema |
|---|---|
| [findings_ted_api.md](20260225-eu-vergabe-apis/findings_ted_api.md) | TED API v3 — Endpunkte, Felder, curl-Beispiele |
| [findings_deutsche_vergabe.md](20260225-eu-vergabe-apis/findings_deutsche_vergabe.md) | oeffentlichevergabe.de — eForms, OCDS, CSV |
| [findings_alternative_apis.md](20260225-eu-vergabe-apis/findings_alternative_apis.md) | OpenTender.eu, OCDS Registry, Kingfisher |
| [wettbewerb_vergabe_tools.md](20260225-eu-vergabe-apis/wettbewerb_vergabe_tools.md) | 12 kommerzielle Wettbewerber-Tools |
| [mvp_vergabe_monitor.md](20260225-eu-vergabe-apis/mvp_vergabe_monitor.md) | MVP-Aufwand fuer Alert-Service |
| [osint_vergabedaten_analyse.md](20260225-eu-vergabe-apis/osint_vergabedaten_analyse.md) | OSINT-Strategie und Indikatoren |
| [research_plan.md](20260225-eu-vergabe-apis/research_plan.md) | Recherche-Plan Phase 0 |
| [research_report.md](20260225-eu-vergabe-apis/research_report.md) | Recherche-Synthese Phase 0 |

### Review-Dokumente

| Datei | Thema |
|---|---|
| [01-legal-compliance.md](../review/01-legal-compliance.md) | Rechtliche Risiken (UWG, DSGVO, CC BY-NC-SA) |
| [02-methodik-wissenschaft.md](../review/02-methodik-wissenschaft.md) | Methodische Risiken (25 Findings) |
| [03-ethik-reputation.md](../review/03-ethik-reputation.md) | Ethik und Reputationsrisiken |
| [04-technik-architektur.md](../review/04-technik-architektur.md) | Technische Architektur-Review |

### Plan-Dokumente

| Datei | Thema |
|---|---|
| [2026-02-25-adversarial-review.md](../plans/2026-02-25-adversarial-review.md) | Adversarial Review Synthese |
| [2026-02-25-phase1-design.md](../plans/2026-02-25-phase1-design.md) | Phase 1 Design-Dokument |
| [2026-02-25-osint-vergabe-handover.md](../plans/2026-02-25-osint-vergabe-handover.md) | Projekt-Handover |
