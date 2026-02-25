# Forschungsauftrag: Forschungslandschaft Vergabesysteme (v2)

> Erstellt: 2026-02-25 | Status: In Bearbeitung

Du fuehrst eine Recherche fuer ein OSINT-Vergabedaten-Projekt durch. Wir analysieren europaeische Vergabedaten (Fokus Deutschland, Bausektor) auf statistische Auffaelligkeiten.

## Was bereits recherchiert ist (NICHT nochmal machen)

In docs/research/20260225-eu-vergabe-apis/ liegen 8 Dateien zu:
- TED API, oeffentlichevergabe.de, OpenTender.eu (Datenquellen)
- Wettbewerber-Tools (12 kommerzielle Anbieter)
- DIGIWHIST Integrity Indicators (9+3 Indikatoren)
- MVP-Aufwand fuer einen Alert-Service

## Forschungsfragen

### Frage 1: Wie gut funktionieren Vergabesysteme?
- Effizienz oeffentlicher Beschaffung (Kosten, Dauer, Qualitaet)
- Erreichen Vergabesysteme ihre Ziele? (Wettbewerb, Transparenz, Wirtschaftlichkeit)
- Bekannte systemische Probleme (Buerokratie, Zugangsbarrieren fuer KMU, Digitalisierungsrueckstand)
- Laendervergleiche: Wer macht es gut (Estland, Suedkorea), wer schlecht?
- Reform-Debatten: Was wird aktuell diskutiert? (eForms, Vereinfachung, Nachhaltigkeit)

### Frage 2: Wer forscht aktiv mit Vergabedaten?
- Akademische Gruppen die Data Science / ML auf historische Vergabedaten anwenden
- Forschungsinstitute (GTI Budapest, Cambridge, OECD, World Bank, EU JRC)
- NGOs und Think Tanks (TI, OCP, OCCRP)
- Welche Datensaetze nutzen sie? (TED, OCDS, nationale Register)
- Welche Methoden? (Regression, ML, Network Analysis, NLP, Anomaly Detection)
- Welche Paper sind die wichtigsten? (Zitationsnetzwerk, Schluesselautoren)

### Frage 3: Was machen die konkret?
- Welche konkreten Analysen laufen? (Integritaetsindikatoren, Effizienz-Benchmarking, Marktanalyse)
- Gibt es reproduzierbare Pipelines / Open-Source-Code?
- Welche Ergebnisse haben sie? (Precision/Recall, aufgedeckte Faelle, Policy-Impact)
- Welche Luecken gibt es? (fehlende Daten, methodische Schwaechen, blinde Flecken)
- Wer arbeitet an Deutschland-spezifischen Analysen?

### Frage 4: Wie sieht die Datenrealitaet aus? (NEU)
- Feldabdeckung in TED: Welche Felder fehlen systematisch (estimated_value, Bieteranzahl)? Variation nach Land/Jahr?
- Unterschwellenvergaben: Wo sind diese Daten? Deutschland hat ~80% des Volumens unter EU-Schwellenwerten
- eForms-Umstellung (seit Oktober 2023): Vorher/Nachher-Vergleiche der Datenqualitaet?
- OCDS vs. TED-XML vs. eForms: Welches Format liefert die beste analytische Grundlage?
- Datenqualitaets-Frameworks: Systematische Assessments fuer TED-Daten?

### Frage 5: Kollusionserkennung — was geht ueber Single-Bidder hinaus? (NEU)
- Bid-Rotation-Muster: Wechselseitige Gewinner bei denselben Auftraggebern
- Cover Bidding: Statistische Muster bei unterlegenen Geboten (zu hoch, zu aehnlich)
- Schwellenwert-Forensik: Benford-Law-artige Haeufungen knapp unter EU-Schwellenwerten
- ML-Ansaetze: Welche Features, welche Modelle, welche Erkennungsraten?
- Temporale Netzwerkanalyse: Bieter-Auftraggeber-Beziehungen ueber Zeit

### Frage 6: Regulatorischer Rahmen und Compliance-Risiken fuer OSINT-Scoring (NEU)
- EU AI Act: Faellt Integritaets-Score unter High-Risk KI (Anhang III, Punkt 5b)?
- DSGVO-Praxis: Praezedenzfaelle fuer Scoring oeffentlicher Vergabedaten?
- EuGH SCHUFA-Urteil (C-634/21): Implikationen fuer automatisierte Score-Systeme?
- Informationsfreiheitsgesetze: Welche Daten zusaetzlich beschaffbar via IFG/UIG?
- Widerspruchsverfahren: Wie handhaben OpenTender, Red Flags, Dozorro Beschwerden?

### Frage 7: Deutschland-spezifische Vergabelandschaft (NEU)
- 16 Landesvergabegesetze: Besonderheiten und Datenquellen pro Bundesland?
- Vergabekammern: Oeffentliche Entscheidungsdatenbanken zu Vergaberechtverstoessen?
- Bundesrechnungshof + Landesrechnungshoefe: Vergabe-Pruefberichte?
- Transparenzregister: Technischer Zugang, API, Datenqualitaet (Beneficial Ownership)
- Deutsche Forschungsgruppen: Wer arbeitet an deutschen Vergabedaten? (Uni Passau, Hertie School, HWWI?)
- Kommunale Vergabe: Datenquellen fuer Unterschwellenvergaben auf kommunaler Ebene?

### Frage 8: Wirkungsforschung (NEU, niedrige Prioritaet)
- Policy Impact: Hat DIGIWHIST/Red Flags/Dozorro Vergabepraxis veraendert?
- Abschreckungseffekte: Evidenz, dass Transparenz-Tools Wettbewerb erhoehen?
- Unbeabsichtigte Folgen: Risk-Aversion, Reputationsschaeden durch False Positives?
- Journalistische Nutzung: Investigativ-Recherchen basierend auf Vergabedaten?

## Output-Format

| Frage | Datei | Prioritaet |
|---|---|---|
| 1 | `docs/research/20260225-vergabesystem-effizienz.md` | HOCH |
| 2 | `docs/research/20260225-vergabeforschung-akteure.md` | HOCH |
| 3 | `docs/research/20260225-vergabeforschung-analysen.md` | HOCH |
| 4 | `docs/research/20260225-vergabe-datenqualitaet.md` | HOCH |
| 5 | `docs/research/20260225-kollusionserkennung.md` | HOCH |
| 6 | `docs/research/20260225-vergabe-regulatorik.md` | MITTEL |
| 7 | `docs/research/20260225-vergabe-deutschland.md` | HOCH |
| 8 | `docs/research/20260225-vergabe-wirkungsforschung.md` | NIEDRIG |

Jede Datei: Executive Summary oben, dann Details, Quellen am Ende mit URLs.

## Qualitaetskriterien

- Primaerquellen bevorzugen (Paper, offizielle Reports), nicht Blogposts
- Aktualitaet: 2020-2026 bevorzugen, Klassiker (Fazekas 2017) erwaehnt
- Konkret: Namen, Institutionen, Paper-Titel, Datensatz-URLs
- Ehrlich: Wenn etwas unklar ist, sag es
- Terminologie: "Integritaets-Indikator", "Auffaelligkeit" — NICHT "Korruption", "Betrug"
