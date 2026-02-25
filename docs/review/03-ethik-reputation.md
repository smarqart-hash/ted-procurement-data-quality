# Ethik-Review: Reputationsrisiken und Verantwortung im OSINT-Vergabe-Scoring

> **Review-Datum**: 2026-02-25
> **Reviewer**: Ethik-Review (automatisiert, recherche-basiert)
> **Scope**: Red-Flag-Scoring (Composite Score 0-1), Dashboard mit Buyer/Supplier-Namen, ~4000-6000 High-Risk-Cases
> **Erwartete False-Positive-Rate**: 70-90%

---

## Executive Summary

Dieses Review identifiziert **9 ethische Findings** im OSINT-Vergabe-Scoring-Projekt. Zwei davon sind **CRITICAL**: die hohe False-Positive-Rate und das daraus resultierende Rufschaedigungsrisiko. Das Projekt bewegt sich in einem Spannungsfeld zwischen oeffentlichem Interesse an Transparenz und dem Schutz unschuldig Betroffener. Die Kernempfehlung lautet: **Score-Kommunikation radikal ueberarbeiten, Zugangsmodell ueberdenken, Disclaimer-System implementieren**.

Vergleichbare Projekte (OpenTender/DIGIWHIST, Transparency International) loesen dieses Problem durch:
- Neutrale Begriffswahl ("Integritaets-Indikatoren" statt "Korruptionsrisiko")
- Methodische Transparenz und akademische Validierung
- Explizite Limitierungen in jeder Ausgabe

**Severity-Verteilung**: 2x CRITICAL, 4x HIGH, 1x MEDIUM, 1x LOW, 1x INFO

---

## Methodik dieses Reviews

- Recherche vergleichbarer Projekte: OpenTender/DIGIWHIST, Transparency International, OCCRP
- Analyse rechtlicher Rahmenbedingungen: DSGVO, EuGH SCHUFA-Urteil (C-634/21), EU AI Act, BGB
- Literaturreview: False-Positive-Raten in Risk-Scoring-Systemen
- Quellen: Akademische Paper, EU-Projektdokumentation, Rechtsprechung

---

## Findings

### ETH-01: Hohe False-Positive-Rate als systemisches Ethik-Problem

- **Severity**: CRITICAL
- **Risiko**: Bei 70-90% False-Positive-Rate und 4000-6000 High-Risk-Cases werden **2.800-5.400 Unternehmen/Behoerden faelschlich als "High Risk" getaggt**. Diese Organisationen haben nichts Illegales getan, werden aber oeffentlich mit einem Korruptionsverdacht assoziiert. Das ist kein Randproblem -- es betrifft die ueberwaeltigende Mehrheit der Flagged Entities. Ein System, das in 7-9 von 10 Faellen falsch liegt, ist kein Fruehwarnsystem, sondern ein Stigmatisierungswerkzeug, wenn die Kommunikation nicht stimmt.

  DIGIWHIST-Forschung zeigt: Manche intuitiv logische Red Flags (z.B. "Dringlichkeitsverfahren") korrelieren empirisch *negativ* mit Korruption. Das bedeutet, dass ohne empirische Validierung sogar die Richtung der Indikatoren falsch sein kann.

- **Mitigation**:
  1. **Begriffswechsel**: "High Risk" ersetzen durch "Erhoehte Indikatorendichte" oder "Auffaellige Muster" -- analog zu OpenTenders "Integrity Indicators"
  2. **Konfidenzkommunikation**: Neben dem Score immer die erwartete Precision angeben ("Von 100 Faellen mit diesem Score sind erfahrungsgemaess 10-30 tatsaechlich irregul  aer")
  3. **Kalibrierung**: Score empirisch validieren -- mindestens die Top-50-Cases manuell reviewen und die Ergebnisse zurueckfuehren, um den Schwellenwert nachzujustieren
  4. **Schwellenwert ueberdenken**: Top 5% ist willkuerlich. Besser: Empirisch bestimmter Cutoff basierend auf der tatsaechlichen Trennung von bestaetigt-irregullaer und false-positive Cases

- **Referenz**: DIGIWHIST Corruption Risk Index (CRI) nutzt gewichteten Durchschnitt empirisch validierter Indikatoren; Italian Red Flags Study (EPJ Data Science, 2022) zeigt kontraintuitive Korrelationen

---

### ETH-02: Rufschaedigung unschuldiger Unternehmen

- **Severity**: CRITICAL
- **Risiko**: Firma X mit Score 0.85 erscheint auf einem oeffentlichen Dashboard neben der Kategorie "High Risk". Selbst wenn ein Disclaimer existiert, interpretieren Geschaeftspartner, Banken, Medien und die Oeffentlichkeit den Score als Korruptionsverdacht. Konkrete Risiken:

  - **Geschaeftsverlust**: Auftraggeber meiden Firma aufgrund des Scores
  - **Kreditschaedigung**: Banken verschaerfen Konditionen (§824 BGB Kreditgefaehrdung)
  - **Medienwirkung**: Journalisten uebernehmen den Score unkritisch als "Beweis"
  - **Klagerisiko**: Unterlassungs- und Schadensersatzansprueche nach §823, §824, §1004 BGB analog
  - **DSGVO-Ansprueche**: Wenn natuerliche Personen (Geschaeftsfuehrer, Inhaber) identifizierbar sind, greifen Art. 17 (Loeschung) und Art. 22 (automatisierte Entscheidung)

  Das EuGH SCHUFA-Urteil vom 7. Dezember 2023 (C-634/21) hat klargestellt: **Scoring ist eine automatisierte Einzelfallentscheidung nach Art. 22 DSGVO**, wenn der Score massgeblich fuer Dritte ist. Wenn Auftraggeber oder Banken den Red-Flag-Score als Grundlage fuer Entscheidungen nutzen, faellt das System moeglicherweise unter Art. 22.

- **Mitigation**:
  1. **Keine Namensnennung auf Dashboard-Startseite**: Aggregate (Sektor, Region, Zeitraum) oeffentlich, Einzelfaelle nur nach Registrierung + Nutzungsbedingungen
  2. **Widerspruchsverfahren implementieren**: Betroffene muessen eine dokumentierte Moeglichkeit haben, ihren Score zu kontextieren -- z.B. "Wir sind Monopolanbieter in diesem Sektor, daher erhaelt jeder Auftrag nur ein Angebot"
  3. **Rechtsberatung einholen**: Vor Go-Live muessen die Haftungsrisiken von einem Medienrechtler und einem Datenschutzanwalt geprueft werden
  4. **Score-Sprache entschaerfen**: Keine Farbcodierung Rot/Gruen (impliziert Schuld/Unschuld), stattdessen neutrale Skala

- **Referenz**: EuGH C-634/21 (SCHUFA), §824 BGB (Kreditgefaehrdung), Art. 22 DSGVO (automatisierte Entscheidung)

---

### ETH-03: Disclaimer-Pflichten -- Mindestanforderungen

- **Severity**: HIGH
- **Risiko**: Ein einfacher Disclaimer "Score ist keine Beschuldigung" reicht **nicht** aus, um rechtliche und ethische Risiken zu mitigieren. Gruende:
  - Disclaimer werden von Nutzern ueberscrollt
  - Medien zitieren den Score ohne Disclaimer
  - Screenshots des Dashboards zirkulieren ohne Kontext
  - "Keine Beschuldigung" ist eine Negation -- psychologisch bleiben positive Frames besser haengen als Verneinungen

- **Mitigation**: Jeder Output (Dashboard-Seite, API-Response, Export, Screenshot) muss folgende Elemente enthalten:

  **Pflicht-Disclaimer (vorgeschlagener Text):**
  ```
  METHODISCHER HINWEIS

  Der angezeigte Indikator-Score ist ein statistisches Mass fuer die
  Haeufigkeit bestimmter Auffaelligkeiten in oeffentlichen Vergabedaten.
  Er stellt KEINE Anschuldigung, keinen Beweis und keinen Verdacht
  einer Straftat dar.

  Erfahrungsgemaess sind nur 10-30% der als "auffaellig" markierten
  Faelle tatsaechlich auf Unregelmaessigkeiten zurueckzufuehren.
  Die Mehrheit hat regulaere Ursachen (z.B. Monopolmaerkte,
  Spezialauftraege, Datenluecken in der Quelldatenbank).

  Fuer rechtliche Bewertungen ist dieser Score nicht geeignet.
  Methodik: [Link zur vollstaendigen Dokumentation]
  ```

  **Zusaetzlich**:
  - Disclaimer in API-Response als eigenes Feld (`disclaimer`, `methodology_url`)
  - Export-Dateien (CSV, PDF): Disclaimer als erste Zeile / Deckblatt
  - Wasserzeichen auf Dashboard-Screenshots: "Indikator -- kein Beweis"
  - Methodik-Link auf JEDER Seite, nicht nur auf About/FAQ

- **Referenz**: Transparency International Disclaimer ("should not be relied on for legal purposes"), OpenTender Methodik-Dokumentation

---

### ETH-04: Zugangsmodell -- Oeffentlich vs. Forschung

- **Severity**: HIGH
- **Risiko**: Das Zugangsmodell bestimmt das gesamte Risikoprofil des Projekts:

  | Aspekt | Oeffentlich | Forschung/Journalismus |
  |--------|-------------|----------------------|
  | Reichweite | Unbegrenzt | Kontrolliert |
  | Missbrauchspotenzial | Hoch (Konkurrenten, Trolle) | Niedrig (ethische Standards) |
  | Medienverstaerkung | Unkontrolliert | Redaktioneller Filter |
  | Rechtliches Risiko | Maximal | Reduziert |
  | Impact | Breiter, aber oberflaechlicher | Tiefer, aber gezielter |
  | Disclaimer-Durchsetzung | Unmoeglich | Ueber Nutzungsbedingungen |

  OpenTender/DIGIWHIST ist vollstaendig oeffentlich -- nutzt aber konsequent neutrale Sprache und akademische Rahmung. OCCRP Aleph hingegen gibt Zugang zu Rohdaten nur auf Antrag und Case-by-Case.

- **Mitigation**: **Gestuftes Zugangsmodell** (empfohlen):

  | Stufe | Zugang | Inhalt |
  |-------|--------|--------|
  | **Stufe 1: Oeffentlich** | Ohne Registrierung | Aggregate: Sektoren, Regionen, Trends. Keine Einzelfaelle |
  | **Stufe 2: Registriert** | Mit Account + Nutzungsbedingungen | Einzelfaelle mit Score, aber anonymisiert (Buyer-ID statt Name) |
  | **Stufe 3: Verifiziert** | Journalisten, Forscher, Behoerden | Volle Details inkl. Namen. Nutzungsbedingungen: keine Publikation ohne Kontext |
  | **Stufe 4: API** | Vertragliche Bindung | Bulk-Zugriff mit Audit-Trail wer welche Daten abgerufen hat |

- **Referenz**: OCCRP Aleph (case-by-case Zugang), OpenTender (vollstaendig oeffentlich, neutrale Sprache), Govtransparency.eu (akademische Rahmung)

---

### ETH-05: Nutzergruppen und Plattform-Verantwortung

- **Severity**: HIGH
- **Risiko**: Unterschiedliche Nutzergruppen haben unterschiedliche Motivationen:

  | Nutzergruppe | Motivation | Risiko bei Missbrauch |
  |--------------|-----------|----------------------|
  | **Investigativjournalisten** | Aufdeckung von Missstaenden | Gering -- eigene ethische Standards (Pressekodex) |
  | **Behoerden/Rechnungshoefe** | Audit-Trigger, Pruefplanung | Gering -- institutionelle Kontrollen |
  | **Konkurrenten** | Wettbewerbsvorteil, Diskreditierung | HOCH -- Score als Waffe gegen Mitbewerber |
  | **Anwaelte** | Recherche fuer Klagen | MITTEL -- Score als "Beweis" in Verfahren |
  | **Aktivisten** | Oeffentlichkeitsarbeit | MITTEL -- Vereinfachung und Zuspitzung |
  | **Betroffene Firmen** | Eigenes Monitoring | Gering |

  Der Plattform-Betreiber kann die Downstream-Nutzung nicht kontrollieren, traegt aber Verantwortung fuer **vorhersehbaren Missbrauch**. Wenn bekannt ist, dass Konkurrenten den Score zur Diskreditierung nutzen, und nichts dagegen unternommen wird, entsteht eine Mitverantwortung.

- **Mitigation**:
  1. **Nutzungsbedingungen**: Verbot der Nutzung zur Diskreditierung, Wettbewerbsverzerrung oder als Beweis in Rechtsverfahren
  2. **Abuse-Reporting**: Meldesystem fuer missbr  aeuchliche Nutzung
  3. **Zugangsprotokollierung**: Wer ruft welche Daten wie oft ab? Muster erkennen (z.B. Konkurrent ruft nur Wettbewerber ab)
  4. **Responsible Disclosure Policy**: Bei Entdeckung tatsaechlicher Irregularitaeten -- wie wird mit Behoerden kommuniziert?

- **Referenz**: OCCRP (hoechste journalistische Standards, Editorial Review), Pressekodex Ziffer 13 (Unschuldsvermutung)

---

### ETH-06: Sektor-Bias transparent kommunizieren

- **Severity**: HIGH
- **Risiko**: Wenn Bauauftraege systematisch hoehere Scores erhalten, werden Bauunternehmen ueberproportional als "High Risk" getaggt -- unabhaengig von ihrem tatsaechlichen Verhalten. Das ist kein Feature, sondern ein **systematischer Bias**, der eine ganze Branche diskriminiert.

  Gruende fuer hoehere Bau-Scores koennen sein:
  - Haeufigere Verhandlungsverfahren (regulaer im Bausektor)
  - Groessere Auftragswerte (hoehere Absolute loesen Schwellenwerte aus)
  - Weniger Bieter pro Ausschreibung (Marktstruktur, nicht Korruption)
  - Haeufigere Nachtraege (technisch begruendet, nicht korrupt)

  Wenn dieser Bias nicht offengelegt wird, ist das Dashboard de facto eine Branchenranking-Maschine, die den Bausektor systematisch benachteiligt.

- **Mitigation**:
  1. **Sektor-Normalisierung**: Scores innerhalb des jeweiligen Sektors normalisieren, nicht ueber alle Sektoren hinweg
  2. **Bias-Offenlegung**: Auf jeder Dashboard-Seite: "Hinweis: Bauauftraege erzielen aufgrund sektorspezifischer Merkmale (z.B. Marktstruktur, Verfahrenstypen) systematisch hoehere Scores. Dies spiegelt Sektorcharakteristika, nicht zwingend hoeheres Korruptionsrisiko wider."
  3. **Sektor-spezifische Schwellenwerte**: "High Risk" nicht als absolute Perzentile (Top 5% gesamt), sondern als Top 5% innerhalb des jeweiligen Sektors
  4. **DIGIWHIST-Ansatz uebernehmen**: DIGIWHIST validiert Indikatoren sektorspezifisch -- diesen Ansatz replizieren

- **Referenz**: DIGIWHIST sektorspezifische Validierung, EPJ Data Science Italian Red Flags Study (kontraintuitive Korrelationen je Sektor)

---

### ETH-07: Recht auf Loeschung und Korrektur

- **Severity**: MEDIUM
- **Risiko**: Betroffene Unternehmen oder deren Vertreter koennten folgende Ansprueche geltend machen:

  **Fuer natuerliche Personen (Geschaeftsfuehrer, Inhaber):**
  - Art. 17 DSGVO (Recht auf Loeschung): Greift, wenn personenbezogene Daten verarbeitet werden. Der Score selbst ist ein neues Datenerzeugnis -- staerkerer Loeschungsanspruch als bei den zugrunde liegenden oeffentlichen Vergabedaten
  - Art. 16 DSGVO (Recht auf Berichtigung): Wenn der Score auf fehlerhaften Eingabedaten basiert
  - Art. 22 DSGVO (automatisierte Entscheidung): Nach EuGH C-634/21 ist Scoring eine automatisierte Entscheidung, wenn sie massgeblich fuer Dritte ist

  **Fuer juristische Personen (Unternehmen):**
  - Kein direkter DSGVO-Anspruch (DSGVO schuetzt nur natuerliche Personen)
  - Aber: §824 BGB (Kreditgefaehrdung), §823 Abs. 1 BGB (Eingriff in den eingerichteten und ausgeuebenGewerbebetrieb), §1004 BGB analog (Unterlassung)

  **Oeffentliches Interesse als Gegenargument:**
  - Art. 17 Abs. 3 lit. a DSGVO: Loeschung kann verweigert werden, wenn die Verarbeitung zur Ausuebung des Rechts auf freie Meinungsaeusserung und Information erforderlich ist
  - Aber: Dieses Argument ist bei einem abgeleiteten Score schwa  echer als bei den Rohdaten selbst

- **Mitigation**:
  1. **Korrekturverfahren implementieren**: Formular auf Dashboard, Bearbeitungsfrist 4 Wochen, dokumentierte Entscheidung
  2. **Datenschutz-Folgenabschaetzung (DSFA)**: Vor Go-Live nach Art. 35 DSGVO durchfuehren -- bei Scoring mit oeffentlicher Wirkung zwingend erforderlich
  3. **Aufbewahrungsfristen definieren**: Wie lange bleiben Scores sichtbar? Verjaehrung der zugrunde liegenden Vergabedaten beachten
  4. **Anonymisierungsoption**: Auf begruendeten Antrag hin Pseudonymisierung einzelner Eintraege ermoeglichen

- **Referenz**: EuGH C-634/21 (SCHUFA), Art. 17 DSGVO, Art. 35 DSGVO (DSFA), §824 BGB

---

### ETH-08: Benchmark -- Vergleichbare Projekte

- **Severity**: LOW (informational)
- **Risiko**: Ohne Benchmark besteht die Gefahr, dass das Projekt ethische Standards unterschreitet, die in der Community bereits etabliert sind.
- **Mitigation**: Folgende Standards als Mindestanforderungen uebernehmen:

  | Projekt | Ethik-Ansatz | Staerke | Uebernehmbar |
  |---------|-------------|---------|-------------|
  | **OpenTender/DIGIWHIST** | "Integrity Indicators" statt "Corruption Risk". Akademische Validierung. Methodenpaper oeffentlich. Explizite Limitierungen dokumentiert. Einzelne Indikatoren sichtbar (nicht nur Composite Score). | Neutrale Sprache, Transparenz | JA: Begriffswahl, Methoden-Transparenz, Indikator-Dekomposition |
  | **Transparency International** | Expliziter Disclaimer: "should not be relied on for legal purposes". Risk Assessments immer mit Kontext. Fokus auf systemische Patterns statt Einzelfaelle. | Rechtlicher Schutz, systemischer Fokus | JA: Disclaimer-Text, systemische Perspektive |
  | **OCCRP Aleph** | Case-by-case Zugang. Hoechste journalistische Standards. Editorial Review vor Publikation. Daten als Ausgangspunkt, nie als Beweis. | Zugangskontrolle, redaktionelle Verantwortung | TEILWEISE: Gestufter Zugang, aber oeffentliches Dashboard hat anderen Charakter |
  | **EU AI Act** | Ab 08/2026 voll anwendbar: Scoring-Systeme koennten als High-Risk-AI klassifiziert werden (Annex III, Kreditwuerdigkeit). Transparenzpflichten nach Art. 13, 50. | Regulatorische Compliance | PRUEFEN: Faellt das Scoring unter den AI Act? |
  | **Fazekas/Toth (Cambridge)** | CRI-Methodik: Gewichteter Durchschnitt empirisch validierter Indikatoren. Regressionsanalyse zur Identifikation valider Red Flags. | Empirische Validierung | JA: Validierungsansatz fuer Indikatoren |

- **Referenz**: [OpenTender/DIGIWHIST](https://opentender.eu/), [Transparency International Knowledge Hub](https://knowledgehub.transparency.org/guide/topic-guide-on-public-procurement/4900), [OCCRP](https://www.occrp.org/en), [EU AI Act](https://artificialintelligenceact.eu/high-level-summary/), [Fazekas CRI Methodik](https://www.cambridge.org/core/journals/british-journal-of-political-science/article/abs/uncovering-highlevel-corruption-crossnational-objective-corruption-risk-indicators-using-public-procurement-data/8A1742693965AA92BE4D2BA53EADFDF0)

---

### ETH-09: Audit-Nachvollziehbarkeit und Score-Dokumentation

- **Severity**: HIGH
- **Risiko**: Ein Score ohne nachvollziehbare Herleitung ist weder verteidigbar noch korrigierbar. Wenn ein Unternehmen seinen Score anfechtet, muss die Plattform erklaeren koennen: "Ihr Score ist 0.85 weil: Indikator A (0.9), Indikator B (0.7), Indikator C (0.95) -- gewichtet mit Methode X, basierend auf Datenstand Y." Ohne diese Transparenz:
  - Kein Widerspruchsverfahren moeglich
  - Kein externer Audit moeglich
  - Kein Vertrauen in die Methodik
  - Kein rechtlicher Schutz bei Klagen ("Black Box"-Argument)

- **Mitigation**:
  1. **Score-Dekomposition**: Jeder Composite Score muss in seine Einzel-Indikatoren aufgeschluesselt werden -- oeffentlich, nicht nur intern
  2. **Methodik-Dokumentation**: Vollstaendige, versionierte Methodik als PDF + Online. Muss enthalten:
     - Welche Indikatoren fliessen ein (mit Definition)
     - Gewichtung der Indikatoren (mit Begruendung)
     - Datenquellen (TED, nationale Register, andere)
     - Datenstand (Stand der letzten Aktualisierung)
     - Bekannte Limitierungen und Bias
     - Validierungsergebnisse (Precision, Recall wenn verfuegbar)
  3. **Versionierung**: Bei Aenderung der Methodik muessen alte Scores als "berechnet mit Methodik v1.2" gekennzeichnet werden -- kein stilles Umrechnen
  4. **Daten-Lineage**: Jeder Score muss auf die Quelldaten zurueckfuehrbar sein (TED-Notice-ID, nationales Register, etc.)
  5. **Reproduzierbarkeit**: Dritte muessen den Score mit denselben Inputs und der dokumentierten Methodik reproduzieren koennen

- **Referenz**: DIGIWHIST Methodik-Paper (oeffentlich), OpenTender Indikator-Dokumentation, NIST AI 600-1 (Transparenz-Anforderungen)

---

## Empfohlener Standard-Disclaimer

Folgender Text sollte **auf jeder Seite, in jeder API-Response und in jedem Export** erscheinen:

```
=================================================================
METHODISCHER HINWEIS -- Integritaets-Indikatoren

Die angezeigten Werte sind statistische Indikatoren, berechnet aus
oeffentlichen Vergabedaten. Sie messen die Haeufigkeit und Kombination
bestimmter Auffaelligkeiten relativ zu vergleichbaren Vergaben.

WICHTIG:
- Ein hoher Indikator-Wert ist KEIN Beweis fuer Korruption oder
  andere Unregelmaessigkeiten
- Die Mehrheit der als "auffaellig" markierten Faelle hat regulaere
  Ursachen (z.B. Monopolmaerkte, Spezialauftraege, Datenlue  cken)
- Erfahrungsgemaess sind nur 10-30% der auffaelligen Faelle auf
  tatsaechliche Unregelmaessigkeiten zurueckzufuehren
- Dieser Score ist NICHT geeignet als Grundlage fuer rechtliche,
  geschaeftliche oder personelle Entscheidungen

Methodik: [URL]
Widerspruch/Korrektur: [URL]
Datenstand: [Datum]
=================================================================
```

---

## Entscheidungsmatrix: Zugangsmodell

```
                         OEFFENTLICH          FORSCHUNG/JOURNALISMUS
                         ──────────           ──────────────────────
Rechtliches Risiko       ████████████  HOCH   ████░░░░░░░░  MITTEL
Rufschaedigung Dritter   ████████████  HOCH   ████░░░░░░░░  MITTEL
Impact/Reichweite        ████████████  HOCH   ████████░░░░  MITTEL-HOCH
Missbrauchspotenzial     ████████████  HOCH   ████░░░░░░░░  NIEDRIG
Demokratische Kontrolle  ████████████  HOCH   ████████░░░░  MITTEL
Umsetzungsaufwand        ████░░░░░░░░  NIEDRIG████████░░░░  MITTEL

EMPFEHLUNG: Gestuftes Modell (ETH-04)
- Aggregate oeffentlich
- Einzelfaelle erst nach Registrierung + Nutzungsbedingungen
- Volle Details fuer verifizierte Nutzer
```

---

## Priorisierte Action Items

| Prioritaet | Action | Finding | Aufwand |
|------------|--------|---------|---------|
| **P0 (vor Go-Live)** | Rechtsberatung einholen (Medienrecht + Datenschutz) | ETH-02 | Mittel |
| **P0 (vor Go-Live)** | DSFA nach Art. 35 DSGVO durchfuehren | ETH-07 | Mittel |
| **P0 (vor Go-Live)** | Begriffswechsel: "Integritaets-Indikatoren" statt "Risk Score" | ETH-01 | Niedrig |
| **P0 (vor Go-Live)** | Pflicht-Disclaimer implementieren (jede Seite, API, Export) | ETH-03 | Niedrig |
| **P1 (Go-Live)** | Gestuftes Zugangsmodell implementieren | ETH-04 | Hoch |
| **P1 (Go-Live)** | Score-Dekomposition oeffentlich machen | ETH-09 | Mittel |
| **P1 (Go-Live)** | Sektor-Bias dokumentieren und kommunizieren | ETH-06 | Niedrig |
| **P2 (nach Go-Live)** | Widerspruchs-/Korrekturverfahren implementieren | ETH-07 | Mittel |
| **P2 (nach Go-Live)** | Nutzungsbedingungen mit Missbrauchsverbot erstellen | ETH-05 | Mittel |
| **P2 (nach Go-Live)** | Sektor-Normalisierung der Scores | ETH-06 | Hoch |
| **P3 (laufend)** | Empirische Validierung: Top-50-Review-Ergebnisse zurueckfuehren | ETH-01 | Laufend |
| **P3 (laufend)** | EU AI Act Compliance pruefen (relevant ab 08/2026) | ETH-08 | Mittel |

---

## Quellen und Referenzen

### Projekte und Plattformen
- [OpenTender.eu](https://opentender.eu/) -- DIGIWHIST-Plattform fuer Vergabedaten 33 europaeischer Laender
- [iMonitor Govtransparency](https://imonitor.govtransparency.eu/) -- Erweitertes OpenTender-Framework
- [OCCRP Aleph](https://www.occrp.org/en) -- Investigative Datenplattform (Zugang auf Antrag)
- [Transparency International Knowledge Hub](https://knowledgehub.transparency.org/guide/topic-guide-on-public-procurement/4900)

### Akademische Literatur
- Fazekas, M. & Toth, B.: "Uncovering High-Level Corruption: Cross-National Objective Corruption Risk Indicators Using Public Procurement Data" -- British Journal of Political Science, 2020
- "Corruption red flags in public procurement: new evidence from Italian calls for tenders" -- EPJ Data Science, 2022
- DIGIWHIST D2.2: "Corruption Risk Indicators in Public Procurement" -- [Methodik-Paper](https://imonitor.govtransparency.eu/wp-content/uploads/2024/03/D2.2-Risk-assessment-methodology.pdf)
- RICG: "Guide to identify corruption risks in public procurement using data science" (2023)

### Rechtliche Grundlagen
- EuGH C-634/21 vom 7. Dezember 2023 (SCHUFA-Scoring = automatisierte Entscheidung)
- DSGVO Art. 17 (Recht auf Loeschung), Art. 22 (automatisierte Entscheidung), Art. 35 (DSFA)
- [EU AI Act](https://artificialintelligenceact.eu/high-level-summary/) -- Hochrisiko-KI-Systeme, Transparenzpflichten
- §823, §824, §1004 BGB (Rufschaedigung, Kreditgefaehrdung, Unterlassung)

### Ethik-Frameworks
- NIST AI 600-1: Trustworthy and Responsible AI
- [Brookings: Algorithmic Bias Detection and Mitigation](https://www.brookings.edu/articles/algorithmic-bias-detection-and-mitigation-best-practices-and-policies-to-reduce-consumer-harms/)
- ISO Responsible AI Ethics Framework
