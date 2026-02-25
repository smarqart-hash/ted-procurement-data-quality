# Regulatorischer Rahmen und Compliance-Risiken fuer OSINT-Scoring von Vergabedaten

## Executive Summary

Ein Integritaets-Score fuer oeffentliche Vergabedaten bewegt sich in einem komplexen regulatorischen Spannungsfeld zwischen EU AI Act, DSGVO, deutschem BDSG und zivilrechtlichen Anspruchsgrundlagen. Der EU AI Act (Verordnung 2024/1689) klassifiziert Kredit-Scoring natuerlicher Personen als High-Risk (Anhang III, Punkt 5b), erfasst aber nicht zwingend ein System, das oeffentliche Vergabedaten aggregiert und institutionelle Auffaelligkeiten bewertet — sofern kein Profiling natuerlicher Personen stattfindet. Das EuGH-SCHUFA-Urteil (C-634/21) erweitert den Anwendungsbereich von Art. 22 DSGVO erheblich: Bereits die Berechnung eines Scores kann als "automatisierte Einzelentscheidung" gelten, wenn Dritte sich massgeblich darauf stuetzen. Die Abgrenzung zwischen Werturteil und Tatsachenbehauptung (BGB §824, UWG §4) ist fuer die Haftung zentral — Score-Systeme muessen transparent als methodenbasierte Einschaetzungen gekennzeichnet werden. Informationsfreiheitsgesetze bieten zusaetzliche Datenzugaenge, insbesondere fuer Unterschwellenvergaben. Referenzprojekte wie DIGIWHIST, Dozorro und die Open Contracting Partnership bieten bewaehrte Muster fuer Disclaimer und Widerspruchsmechanismen.

---

## 1. EU AI Act (Verordnung 2024/1689)

### 1.1 Einordnung als High-Risk-System

Der EU AI Act trat am 1. August 2024 in Kraft, mit gestaffelten Compliance-Fristen bis 2. August 2026. Anhang III listet acht Domänen fuer High-Risk-KI-Systeme auf (Art. 6 Abs. 2).

**Relevante Kategorien aus Anhang III:**

- **Punkt 5a:** KI-Systeme, die von Behoerden eingesetzt werden, um die Anspruchsberechtigung natuerlicher Personen fuer oeffentliche Sozialleistungen und Dienstleistungen zu bewerten — einschliesslich Gesundheitsdienste — sowie um solche Leistungen zu gewaehren, zu kuerzen, zu widerrufen oder zurueckzufordern.
- **Punkt 5b:** KI-Systeme zur Bewertung der Kreditwuerdigkeit natuerlicher Personen oder zur Erstellung ihres Kredit-Scores — Ausnahme: Systeme zur Erkennung von Finanzbetrug.
- **Punkt 5c:** KI-Systeme zur Risikobewertung und Preisgestaltung fuer natuerliche Personen bei Lebens- und Krankenversicherungen.
- **Punkt 5d:** KI-Systeme zur Bewertung und Klassifizierung von Notrufen oder zur Priorisierung von Einsatzkraeften.

### 1.2 Anwendbarkeit auf unser Projekt

**Kernfrage:** Faellt ein Integritaets-Score fuer Vergabeverfahren unter Anhang III?

**Argumente dagegen (nicht High-Risk):**
- Unser System bewertet *Vergabeverfahren* (institutionelle Prozesse), nicht natuerliche Personen direkt
- Es trifft keine Entscheidungen ueber Zugang zu oeffentlichen Dienstleistungen
- Es erstellt keinen Kredit-Score natuerlicher Personen
- Es dient der journalistischen/wissenschaftlichen Analyse, nicht der behördlichen Entscheidungsfindung

**Argumente dafuer (moeglicherweise High-Risk):**
- Wenn Score-Ergebnisse de facto einzelne Unternehmer (natuerliche Personen als Inhaber) identifizieren, koennten sie unter Punkt 5b fallen
- Wenn Behoerden die Scores als Grundlage fuer Vergabeentscheidungen nutzen, waere Punkt 5a einschlaegig

### 1.3 Ausnahme nach Art. 6 Abs. 3

Ein in Anhang III gelistetes KI-System gilt **nicht** als hochriskant, wenn es:
- (a) nur eine enge prozedurale Aufgabe ausfuehrt, eine abgeschlossene menschliche Taetigkeit verbessert, Muster erkennt ohne menschliche Bewertung zu ersetzen, ODER eine vorbereitende Aufgabe ausfuehrt
- (b) kein Profiling natuerlicher Personen vornimmt
- (c) kein erhebliches Risiko fuer Gesundheit, Sicherheit oder Grundrechte darstellt

**Wichtig:** Alle drei Bedingungen muessen kumulativ erfuellt sein. Systeme, die Profiling natuerlicher Personen betreiben, sind **immer** High-Risk.

### 1.4 Pflichten bei High-Risk-Einstufung

Falls doch High-Risk:
- Risikomanagement-System (Art. 9)
- Datenqualitaet und Data Governance (Art. 10)
- Technische Dokumentation (Art. 11)
- Aufzeichnungspflichten / Logging (Art. 12)
- Transparenz und Informationspflichten (Art. 13)
- Menschliche Aufsicht (Art. 14)
- Genauigkeit, Robustheit und Cybersicherheit (Art. 15)
- Konformitaetsbewertung vor Markteinfuehrung (Art. 43)
- Registrierung in EU-Datenbank (Art. 49)

### 1.5 Empfehlung fuer unser Projekt

Auch wenn eine High-Risk-Einstufung argumentativ vermeidbar erscheint, sollten wir:
1. Die Nicht-Einstufung **schriftlich dokumentieren** (Art. 6 Abs. 4 Pflicht)
2. Freiwillig zentrale High-Risk-Anforderungen erfuellen (Transparenz, Erklaerbarkeit, menschliche Aufsicht)
3. Profiling natuerlicher Personen konsequent vermeiden (keine personenbezogenen Scores)
4. Den Anbieter muss dokumentieren, dass das System *nicht* hochriskant ist, **bevor** es in Verkehr gebracht wird

---

## 2. DSGVO und Scoring oeffentlicher Daten

### 2.1 Rechtsgrundlage: Art. 6 Abs. 1 lit. f DSGVO (Berechtigtes Interesse)

Drei kumulative Voraussetzungen:
1. **Berechtigtes Interesse** des Verantwortlichen oder Dritten (Transparenz im oeffentlichen Beschaffungswesen, journalistische/wissenschaftliche Analyse)
2. **Erforderlichkeit** der Verarbeitung (Vergabedaten sind nur in aggregierter Form aussagekraeftig)
3. **Interessenabwaegung**: Interessen des Verantwortlichen ueberwiegen nicht die Grundrechte der Betroffenen

**Abwaegungskriterien:**
- Oeffentlich verfuegbare Daten (TED, CC BY 4.0) haben geringeren Schutzanspruch
- Aber: Aggregation und Scoring erhoehen den Eingriff erheblich gegenueber Einzeldatenzugriff
- Wirtschaftliche Reputation von Unternehmen/Unternehmern wird potenziell beeintraechtigt
- Dokumentationspflicht: Gesamte Abwaegung muss schriftlich festgehalten werden

### 2.2 Art. 22 DSGVO: Automatisierte Einzelentscheidung

Art. 22 Abs. 1 verbietet Entscheidungen, die "ausschliesslich auf einer automatisierten Verarbeitung — einschliesslich Profiling — beruhen" und die betroffene Person "erheblich beeintraechtigen".

**Relevanz fuer unser Projekt:**
- Wenn unser Score dazu fuehrt, dass ein Unternehmen bei Vergabeverfahren ausgeschlossen wird → Art. 22 greift
- Wenn Score nur als Analysewerkzeug dient → Art. 22 greift nicht direkt
- Entscheidend: Wird der Score von Dritten als *alleinige* Entscheidungsgrundlage genutzt?

### 2.3 BDSG §31: Scoring-Regelungen

§31 BDSG regelt die Verwendung von Wahrscheinlichkeitswerten fuer kuenftiges Verhalten bei Vertragsentscheidungen:
- Daten muessen **nachweisbar erheblich** fuer die Wahrscheinlichkeitsberechnung sein
- **Wissenschaftlich anerkanntes mathematisch-statistisches Verfahren** erforderlich
- Adressdaten allein duerfen nicht ausschlaggebend sein
- Bei Nutzung von Adressdaten: **Vorab-Information** der betroffenen Person (dokumentiert)

**Anwendbarkeit:** §31 BDSG zielt primaer auf Bonitaets-Scoring. Ob ein Vergabe-Integritaets-Score darunter faellt, ist unklar — die Norm erfasst "Wahrscheinlichkeitswerte eines bestimmten kuenftigen Verhaltens" im Kontext von Vertragsbeziehungen. **Konservative Empfehlung:** Anforderungen analog erfuellen.

---

## 3. EuGH-SCHUFA-Urteil (C-634/21, 7. Dezember 2023)

### 3.1 Kernaussagen

Der EuGH entschied, dass das SCHUFA-Scoring bereits eine "ausschliesslich automatisierte Entscheidung" im Sinne von Art. 22 DSGVO darstellt, wenn der Dritte (z.B. Bank) sich **massgeblich** auf den Score stuetzt.

**Zentrale Aussagen:**
- Der Score allein ist bereits eine "automatisierte Entscheidung", nicht erst die darauf gestuetzte Kreditentscheidung
- Betroffene muessen die Gruende fuer die Entscheidung **nachvollziehen** koennen, bevor sie ihre Position darlegen oder anfechten
- Die Pflicht zur Transparenz umfasst die Logik der Score-Berechnung

### 3.2 Implikationen fuer Integritaets-Scores

- **"Massgebliches Stuetzen"**: Offene Frage — ab wann ist ein Integritaets-Score "massgeblich" fuer Vergabeentscheidungen?
- **Erklaerbarkeitspflicht:** Score-Berechnung muss fuer Betroffene verstaendlich sein
- **Auskunftsrecht:** Unternehmen haben Anspruch auf Auskunft darueber, welche Daten in ihren Score einflossen und wie er berechnet wurde
- **Dokumentationspflicht:** Unternehmen, die Scores nutzen, muessen dokumentieren, dass ihre Entscheidungen nicht "massgeblich" auf dem Score beruhen

### 3.3 Konsequenzen fuer unser Design

1. **Vollstaendige Transparenz** der Berechnungsmethodik (offen publiziert)
2. **Dekomposition** des Scores: Jeder Einzel-Indikator muss separat einsehbar sein
3. **Auskunftsmechanismus** fuer bewertete Entitaeten implementieren
4. **Disclaimer** dass der Score keine Grundlage fuer automatisierte Entscheidungen sein darf

---

## 4. Informationsfreiheitsgesetze (IFG, UIG, VIG)

### 4.1 IFG Bund (Informationsfreiheitsgesetz)

- **Anspruchsgrundlage:** Jede Person hat voraussetzungslosen Anspruch auf Zugang zu amtlichen Informationen von Bundesbehoerden
- **Keine Begruendungspflicht:** Kein rechtliches, wirtschaftliches oder sonstiges Interesse noetig
- **Ausnahmen:** Betriebs- und Geschaeftsgeheimnisse (§6 IFG), personenbezogene Daten (§5 IFG)
- **Vergabe-Relevanz:** Vergabeunterlagen, Zuschlagsentscheidungen, Bewertungsmatrizen theoretisch anfragbar

### 4.2 Laender-IFGs und Transparenzgesetze

- **Alle 16 Bundeslaender** haben Informationsfreiheitsgesetze oder Transparenzgesetze
- **Hamburg:** Transparenzgesetz (Pflicht zur proaktiven Veroeffentlichung)
- **Rheinland-Pfalz, Thueringen, Schleswig-Holstein:** Transparenzgesetze mit proaktiver Veroeffentlichungspflicht
- **Bayern:** Bayerisches Auskunftsgesetz (schwaecher als IFG)
- **Sachsen:** Saechsisches Transparenzgesetz (seit 2023)

### 4.3 Umweltinformationsgesetz (UIG)

- Erweiterte Auskunftsrechte fuer umweltbezogene Vergabedaten
- Bauvorhaben mit Umweltrelevanz (CPV 45) potenziell erfasst
- Gebuehrenfreier Zugang bei Umweltinformationen

### 4.4 FragDenStaat als Datenquelle

- Ueber 300.000 IFG-Anfragen seit 2011 ueber FragDenStaat gesendet
- **491 Anfragen** mit Tag "Vergabe" in der Datenbank
- Beispiele: Vergabeunterlagen fuer IT-Beschaffung, Impfzentren, Microsoft-365-Lizenzen
- Ergebnisse gemischt: Teils erfolgreiche Herausgabe, teils Verweigerung wegen Betriebs-/Geschaeftsgeheimnissen
- **Potenzial:** Systematische IFG-Anfragen fuer Unterschwellenvergaben als Datenbasis

### 4.5 Zusaetzlich beschaffbare Vergabedaten via IFG

- Vergabeberichte und Zuschlagsentscheidungen
- Bewertungsmatrizen und Wertungsberichte
- Bieterkorrespondenz (mit Schwaerzungen)
- Vergabestatistiken einzelner Behoerden
- Nachtragsvereinbarungen bei Bauauftraegen

---

## 5. Widerspruchsverfahren bestehender Projekte

### 5.1 DIGIWHIST / OpenTender

- **Ansatz:** Composite Risk Indicator (CRI) basierend auf Red Flags
- **Rechtliche Absicherung:** Alle Daten sind oeffentlich verfuegbar (TED, nationale Portale)
- **Disclaimer:** Indikatoren sind "Auffaelligkeitshinweise", keine Schuldfeststellungen
- **Widerspruch:** Kein formales Widerspruchsverfahren dokumentiert — akademisches Forschungsprojekt (EU Horizon 2020)
- **Lizenz:** Daten unter CC BY 4.0, OpenTender-Analysen unter CC BY-NC-SA 4.0
- **Erfahrung:** Keine bekannten Klagen von bewerteten Unternehmen oeffentlich dokumentiert

### 5.2 Dozorro (Ukraine)

- **Modell:** Zivilgesellschaftliches Monitoring-System zu Prozorro (E-Vergabe-Plattform)
- **Beschwerdemechanismus:** Strukturiertes Feedback-System — Beteiligte koennen Auffaelligkeiten melden, Betroffene koennen antworten
- **Reichweite:** 24 regionale Monitoring-Organisationen, monatlich >1.500 Vergaben geprueft
- **Wirkung:** In 3 Jahren Auffaelligkeiten bei >30.000 Ausschreibungen (Wert: ~4 Mrd. USD) identifiziert, 14% der Faelle behoben
- **Betreiber:** Transparency International Ukraine
- **Relevanz fuer uns:** Vorbild fuer Feedback-Loop mit bewerteten Entitaeten

### 5.3 Open Contracting Partnership — Red Flags

- **Methodik:** Risiko-Indikatoren entlang des gesamten Vergabeprozesses, gemappt auf OCDS (Open Contracting Data Standard)
- **Rechtlicher Disclaimer:** Indikatoren zeigen nicht zwingend die Existenz von Unregelmaessigkeiten an, aber korrelieren mit auffaelligen Praktiken
- **Cardinal:** Open-Source-Bibliothek (seit Juni 2024) zur Berechnung von Red Flags
- **Lizenz:** CC BY-NC-SA 4.0 (nicht-kommerziell)
- **Forschungsbasis:** Fazekas & Toth (2016): Single-Bidding als Proxy fuer eingeschraenkte Wettbewerblichkeit, 9-9,6% hoehere Preise bei Einzelbieter-Vertraegen

### 5.4 Transparency International — Integrity Watch Red Flags

- Interaktives Tool fuer EU-Vergabedaten
- Red Flags basierend auf EU-Standardformularen
- Oeffentlich zugaenglich, kein formales Widerspruchsverfahren

### 5.5 Best Practices fuer Widerspruchsverfahren

Aus den Erfahrungen der Referenzprojekte leiten sich ab:
1. **Disclaimer auf jeder Ausgabe:** "Statistische Auffaelligkeit, keine Tatsachenbehauptung"
2. **Kontaktmoeglichkeit:** Bewertete koennen Kontext liefern oder Fehler melden
3. **Korrekturroutine:** Dokumentierter Prozess fuer Datenberichtigungen
4. **Veroeffentlichung der Methodik:** Vollstaendige Transparenz ueber Indikatoren und Gewichtung
5. **Reaktionszeit:** Maximal 30 Tage fuer die Bearbeitung von Widerspruechen

---

## 6. UWG/BGB: Scoring als Werturteil vs. Tatsachenbehauptung

### 6.1 BGB §824 — Kreditgefaehrdung

- Erfasst die Behauptung oder Verbreitung **unwahrer Tatsachen**, die geeignet sind, den Kredit eines anderen zu gefaehrden
- **Entscheidende Abgrenzung:** Tatsachenbehauptung (objektiv ueberpruefbar) vs. Werturteil (subjektive Einschaetzung)
- §824 Abs. 1 BGB bietet **keinen Schutz** gegen herabsetzende Meinungsaeusserungen und Werturteile
- Aber: Auch Werturteile koennen ueber §823 Abs. 1 BGB (Recht am eingerichteten und ausgeueüten Gewerbebetrieb) angreifbar sein

### 6.2 UWG §4 — Mitbewerberherabsetzung

- Relevant, falls unser Projekt kommerziell wird und Wettbewerber bewertet
- Herabsetzung durch unwahre Tatsachenbehauptungen ueber Mitbewerber ist verboten
- Bei nicht-kommerzieller Nutzung (Forschung, Journalismus) weniger relevant

### 6.3 Rechtliche Einordnung unseres Scores

**Score als Werturteil (angestrebt):**
- Methodenbasierte Einschaetzung, offen als solche gekennzeichnet
- Berechnungsmethode vollstaendig publiziert
- Disclaimer: "Dieser Score ist eine statistische Einschaetzung auf Basis oeffentlicher Daten und stellt keine Tatsachenbehauptung dar"
- Keine Bezeichnungen wie "korrupt", "betruegerisch", "verdaechtig"

**Risiko einer Umdeutung zur Tatsachenbehauptung:**
- Wenn Score mit konkreten Zuschreibungen versehen wird ("Unternehmen X ist korrupt")
- Wenn fehlerhafte Daten in den Score einfliessen und nicht korrigiert werden
- Wenn Score als objektive Messung statt als methodenbasierte Einschaetzung praesentiert wird

### 6.4 Schutzmaßnahmen

1. **Terminologie:** Ausschliesslich "statistische Auffaelligkeit", "Integritaets-Indikator", "Indikatorendichte"
2. **Methodik-Offenlegung:** Vollstaendige Dokumentation, peer-reviewt wenn moeglich
3. **Fehlerkorrektur:** Dokumentierter Berichtigungsprozess
4. **Disclaimer:** Pflicht auf jeder Seite, jedem Export, jeder API-Antwort
5. **Keine Rankings:** Keine "Korruptionsrangliste", kein "Blacklist"-Charakter

---

## Relevanz fuer unser Projekt

- **EU AI Act:** Wir sollten die Nicht-Einstufung als High-Risk dokumentieren, aber freiwillig Transparenz- und Erklaerbarkeitsstandards einhalten. Profiling natuerlicher Personen konsequent vermeiden.
- **DSGVO/EuGH-SCHUFA:** Score-Dekomposition, Auskunftsrecht und Methodentransparenz sind nicht optional, sondern rechtlich geboten. Art. 6(1)(f) als Rechtsgrundlage gut vertretbar, aber Interessenabwaegung muss dokumentiert sein.
- **IFG-Strategie:** Systematische FragDenStaat-Anfragen koennen Unterschwellenvergaben erschliessen und als ergaenzende Datenquelle dienen — strategisch einsetzen.
- **Widerspruchsverfahren:** Von Dozorro lernen — strukturiertes Feedback-System mit dokumentierter Korrekturroutine und Reaktionsfristen implementieren.
- **Haftungsminimierung:** Score konsequent als Werturteil framen — Terminologie, Disclaimer und Methodik-Offenlegung sind die drei Sauelen der Haftungsvermeidung.

---

## Quellen

### EU AI Act
- [Annex III: High-Risk AI Systems (AI Act Service Desk)](https://ai-act-service-desk.ec.europa.eu/en/ai-act/annex-3)
- [Annex III Volltext (artificialintelligenceact.eu)](https://artificialintelligenceact.eu/annex/3/)
- [Article 6: Classification Rules (artificialintelligenceact.eu)](https://artificialintelligenceact.eu/article/6/)
- [Regulation (EU) 2024/1689 Volltext (EUR-Lex)](https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=OJ:L_202401689)
- [High-Risk AI Guide (DPO Consulting)](https://www.dpo-consulting.com/blog/high-risk-ai-systems)
- [AI Act Article 6 Guide (eyreACT)](https://www.eyreact.com/ai-act-article-6-the-ultimate-guide-to-high-risk-ai-classification-rules/)

### DSGVO / BDSG
- [Art. 6 DSGVO — Rechtmaessigkeit der Verarbeitung](https://dsgvo-gesetz.de/art-6-dsgvo/)
- [§31 BDSG — Scoring und Bonitaetsauskuenfte](https://dsgvo-gesetz.de/bdsg/31-bdsg/)
- [Berechtigtes Interesse Praxisleitfaden (Helbing)](https://www.thomashelbing.com/de/blog/rechtsgrundlage-berechtigten-interesses-art-6-abs-1-lit-f-dsgvo-praxisleitfaden)
- [EDSA-Leitlinien zum berechtigten Interesse (activeMind)](https://www.activemind.de/magazin/edsa-berechtigtes-interesse/)

### EuGH-SCHUFA-Urteil
- [EuGH C-634/21 (dejure.org)](https://dejure.org/dienste/vernetzung/rechtsprechung?Text=C-634/21)
- [SCHUFA-Urteil Folgen (LTO)](https://www.lto.de/recht/meinung/m/eugh-c63421-schufa-scoring-folgen-ki-automatisierte-verarbeitung-kreditauskunft)
- [SCHUFA-Urteil Auswirkungen (CMS Blog)](https://www.cmshs-bloggt.de/tmc/datenschutzrecht/das-schufa-urteil-des-eugh-und-dessen-auswirkungen/)
- [EuGH-Urteil (Noerr)](https://www.noerr.com/de/insights/eugh-urteil-zum-schufa-score---was-unternehmen-jetzt-beachten-muessen)
- [EuGH-Urteil (dhpg)](https://www.dhpg.de/de/newsroom/blog/eugh-urteil-zum-schufa-score)
- [Verbraucherzentrale (vzbv)](https://www.vzbv.de/meldungen/eugh-urteil-sorgt-fuer-nachvollziehbare-scoring-ergebnisse)

### Informationsfreiheit
- [FragDenStaat — Vergabe-Anfragen](https://fragdenstaat.de/anfragen/tag/vergabe/)
- [FragDenStaat — Informationsfreiheit](https://fragdenstaat.de/informationsfreiheit/)
- [BMI — Informationsfreiheitsgesetz](https://www.bmi.bund.de/DE/themen/moderne-verwaltung/open-government/informationsfreiheitsgesetz/informationsfreiheitsgesetz-node.html)

### Widerspruchsverfahren / Referenzprojekte
- [Dozorro (OECD OPSI)](https://oecd-opsi.org/innovations/dozorro/)
- [Dozorro — Transparency International Ukraine](https://ti-ukraine.org/en/project/public-procurement-oversight/)
- [DIGIWHIST Forschungspapiere](https://digiwhist.eu/resources/research-and-policy-papers/)
- [OpenTender.eu](https://opentender.eu/)
- [Red Flags Guide 2024 (Open Contracting Partnership)](https://www.open-contracting.org/resources/red-flags-in-public-procurement-a-guide-to-using-data-to-detect-and-mitigate-risks/)
- [Cardinal Open-Source Library (OCP)](https://www.open-contracting.org/2024/06/12/cardinal-an-open-source-library-to-calculate-public-procurement-red-flags/)
- [Integrity Watch Red Flags (TI EU)](https://transparency.eu/integrity-watch-red-flags/)
- [Fazekas — Publications](http://mihalyfazekas.eu/publications/)
- [Fazekas/Toth (2016): From Corruption to State Capture](https://journals.sagepub.com/doi/10.1177/1065912916639137)

### UWG / BGB
- [§824 BGB — Kreditgefaehrdung (dejure.org)](https://dejure.org/gesetze/BGB/824.html)
- [§824 BGB — Kreditgefaehrdung (gesetze-im-internet.de)](https://www.gesetze-im-internet.de/bgb/__824.html)
- [Aeusserungsrecht §824 BGB (Uni Greifswald)](https://rsf.uni-greifswald.de/storages/uni-greifswald/fakultaet/rsf/lehrstuehle/ls-beater/AEusserungsR_VIII_SS_21.pdf)
