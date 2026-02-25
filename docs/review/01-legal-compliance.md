# Legal & Compliance Review: OSINT Vergabedaten-Analyse

**Projekt:** Red-Flag-Scoring fuer deutsche Bauauftraege (CPV 45), 2018-2023
**Datenquellen:** OpenTender.eu (CC BY-NC-SA 4.0), TED API (EU Open Data)
**Zweck:** Nicht-kommerzielles Forschungsprojekt mit oeffentlichem Dashboard
**Datum:** 2026-02-25
**Status:** Draft -- keine Rechtsberatung, nur Orientierungshilfe

---

## Zusammenfassung Risikomatrix

| ID | Thema | Severity | Handlungsbedarf |
|----|-------|----------|-----------------|
| LC-01 | CC BY-NC-SA 4.0 Lizenz | MEDIUM | ShareAlike + Attribution implementieren |
| LC-02 | Kommerzialisierungs-Sperre | HIGH | Kein kommerzieller Pivot ohne Lizenzwechsel |
| LC-03 | DSGVO Personenbezug | HIGH | Pseudonymisierung Einzelunternehmer/GF |
| LC-04 | DSGVO Rechtsgrundlage | MEDIUM | Art. 6 Abs. 1 lit. f dokumentieren |
| LC-05 | UWG Geschaeftsschaedigung | CRITICAL | Score-Methodik + Disclaimer zwingend |
| LC-06 | BGB Kreditgefaehrdung | HIGH | Keine Tatsachenbehauptungen, nur Risikoindikatoren |
| LC-07 | Forschungsfreiheit Art. 5 GG | LOW | Forschungskontext sicherstellen |
| LC-08 | TED API Datennutzung | LOW | CC BY 4.0 Attribution genuegt |
| LC-09 | Vergaberechtliche Einschraenkungen | LOW | Keine direkten Einschraenkungen |
| LC-10 | Dual-Source Lizenzkonflikt | MEDIUM | TED-Daten als primaere Quelle bevorzugen |

---

## Findings

### LC-01: CC BY-NC-SA 4.0 -- Pflichten bei OpenTender-Daten

- **Severity**: MEDIUM
- **Risiko**: Lizenzverstoss bei fehlender Attribution oder fehlendem ShareAlike. OpenTender (Government Transparency Institute) lizenziert alle Inhalte und Daten unter CC BY-NC-SA 4.0. Bei Verarbeitung und Veroeffentlichung muessen drei Pflichten erfuellt werden: (1) Namensnennung/Attribution, (2) keine kommerzielle Nutzung, (3) Weitergabe unter gleichen Bedingungen.
- **Mitigation**:
  - Attribution auf jeder Dashboard-Seite und in allen Publikationen: "Datenquelle: OpenTender.eu, Government Transparency Institute"
  - Dashboard und abgeleitete Datensaetze unter CC BY-NC-SA 4.0 veroeffentlichen
  - Aenderungen an den Originaldaten kennzeichnen (z.B. "Angereichert um Red-Flag-Score")
  - LICENSE-Datei im Repository mit vollstaendigem Lizenztext
- **Nachweis**: [CC BY-NC-SA 4.0 Legal Code](https://creativecommons.org/licenses/by-nc-sa/4.0/legalcode.en), [OpenTender.eu](https://opentender.eu)

---

### LC-02: Kommerzialisierungs-Sperre durch NC-Klausel

- **Severity**: HIGH
- **Risiko**: Die NC-Klausel (NonCommercial) verbietet Nutzung, die "primaer auf kommerziellen Vorteil oder monetaere Kompensation gerichtet" ist. Der genaue Umfang ist rechtlich umstritten -- Creative Commons selbst hat 2009 eine Studie veroeffentlicht ("Defining Noncommercial"), die zeigt, dass die Grenze zwischen kommerziell und nicht-kommerziell unscharf ist. Konkret bedeutet das:
  - **Erlaubt**: Akademische Forschung, Publikation in Open-Access-Journals, kostenloses oeffentliches Dashboard, NGO-Nutzung
  - **Grauzone**: Oeffentlich gefoerdertes Forschungsprojekt mit Drittmitteln, Dashboard mit Spenden-Button, Nutzung durch Journalisten kommerzieller Medien
  - **Verboten**: SaaS-Produkt auf Basis der Daten, kostenpflichtiger API-Zugang, Beratungsleistungen auf Datenbasis
- **Mitigation**:
  - Projekt klar als nicht-kommerziell positionieren (README, Impressum, About-Seite)
  - Bei spaeterem Kommerzialisierungswunsch: Datenquelle auf TED API wechseln (CC BY 4.0, keine NC-Beschraenkung) oder Lizenzvereinbarung mit Government Transparency Institute anstreben
  - Keine Werbung oder Monetarisierung auf dem Dashboard
- **Nachweis**: [CC BY-NC-SA 4.0 Deed](https://creativecommons.org/licenses/by-nc-sa/4.0/deed.en), [Creative Commons NonCommercial Definition](https://en.wikipedia.org/wiki/Creative_Commons_NonCommercial_license)

---

### LC-03: DSGVO -- Personenbezug bei Vergabedaten

- **Severity**: HIGH
- **Risiko**: Vergabedaten enthalten Firmennamen, die in bestimmten Konstellationen personenbezogene Daten darstellen:
  - **Einzelunternehmer** (z.B. "Bauunternehmen Max Mueller"): Rechtliche Identitaet zwischen Person und Firma -- DSGVO greift vollstaendig
  - **Geschaeftsfuehrer/Vertretungsberechtigte**: EuGH-Rechtsprechung bestaetigt, dass Namen, Unterschriften und Kontaktdaten von GFs personenbezogene Daten sind, auch im geschaeftlichen Kontext
  - **GmbH/AG mit mehreren Gesellschaftern**: Firmenname allein ist kein personenbezogenes Datum, aber Kombination mit Anschrift/Handelsregisternummer kann Rueckschluesse auf natuerliche Personen erlauben
- **Mitigation**:
  - Einzelunternehmer-Namen in der Datenbank pseudonymisieren (Hash + Lookup-Tabelle)
  - GF-Namen nicht im Dashboard anzeigen, nur Firmennamen juristischer Personen
  - Verarbeitungsverzeichnis (Art. 30 DSGVO) fuehren
  - Datenschutzerklaerung auf dem Dashboard mit Auskunftsrecht-Hinweis
  - Loeschkonzept implementieren (Anfragen betroffener Personen innerhalb 1 Monat beantworten)
- **Nachweis**: [DSGVO Art. 4 Nr. 1](https://dsgvo-gesetz.de/art-4-dsgvo/), EuGH-Rechtsprechung zu GF-Daten, [BayLDA Orientierungshilfe Vergabe](https://www.datenschutz-bayern.de/datenschutzreform2018/OH_Vergabe.pdf)

---

### LC-04: DSGVO -- Rechtsgrundlage fuer Verarbeitung

- **Severity**: MEDIUM
- **Risiko**: Jede Verarbeitung personenbezogener Daten braucht eine Rechtsgrundlage nach Art. 6 Abs. 1 DSGVO. Fuer dieses Projekt kommen in Frage:
  - **Art. 6 Abs. 1 lit. f (Berechtigtes Interesse)**: Staerkste Grundlage. Berechtigtes Interesse an Transparenz und Korruptionspraevention bei oeffentlicher Auftragsvergabe. Dreistufiger Test erforderlich: (1) Berechtigtes Interesse benennen, (2) Erforderlichkeit der Verarbeitung, (3) Interessenabwaegung gegen Rechte der Betroffenen.
  - **Art. 6 Abs. 1 lit. e (Oeffentliches Interesse)**: Nur bei gesetzlicher Grundlage oder hoheitlicher Aufgabe -- fuer private Forschungsprojekte schwer anwendbar.
  - **Art. 89 (Forschungsprivileg)**: Erleichterte Verarbeitung fuer wissenschaftliche Forschung, aber nur mit "angemessenen Garantien" (Pseudonymisierung, Datenminimierung).
- **Mitigation**:
  - Dokumentierte Interessenabwaegung nach Art. 6 Abs. 1 lit. f erstellen und im Projekt ablegen
  - Berechtigtes Interesse: "Transparenz oeffentlicher Ausgaben und Korruptionspraevention dient dem oeffentlichen Interesse"
  - Gegenueberliegendes Interesse: "Vergabedaten sind ohnehin oeffentlich zugaenglich, Beeintraechtigung der Betroffenen gering"
  - Datenminimierung: Nur fuer Score-Berechnung notwendige Felder verarbeiten
  - Falls universitaer angebunden: Art. 89 DSGVO als zusaetzliche Absicherung
- **Nachweis**: [Art. 6 DSGVO](https://dsgvo-gesetz.de/art-6-dsgvo/), [EDSA-Leitlinien berechtigtes Interesse](https://www.activemind.de/magazin/edsa-berechtigtes-interesse/), [Praxisleitfaden Art. 6 Abs. 1 lit. f](https://www.thomashelbing.com/de/blog/rechtsgrundlage-berechtigten-interesses-art-6-abs-1-lit-f-dsgvo-praxisleitfaden)

---

### LC-05: UWG -- Red-Flag-Score als geschaeftsschaedigende Behauptung

- **Severity**: CRITICAL
- **Risiko**: Dies ist das groesste rechtliche Risiko des Projekts. Ein Red-Flag-Score, der oeffentlich einer konkreten Firma zugeordnet wird, kann als geschaeftsschaedigende Behauptung gewertet werden:
  - **SS 4 Nr. 1 UWG (Herabsetzung)**: Betrifft sowohl wahre als auch unwahre Tatsachenbehauptungen UND Werturteile, die geeignet sind, den Ruf eines Mitbewerbers zu mindern. Ein "hohes Korruptionsrisiko"-Label kann den Ruf eines Unternehmens erheblich schaedigen.
  - **SS 4 Nr. 2 UWG (Anschwaerzung)**: Verbreitung nicht erweislich wahrer Tatsachen ueber Geschaeftsverhaeltnisse eines Mitbewerbers.
  - **Problem Wettbewerbsverhaeltnis**: UWG greift primaer im Wettbewerbsverhaeltnis. Ein unabhaengiges Forschungsprojekt steht nicht im Wettbewerb mit Baufirmen -- ABER: Klagebefugnis haben auch Verbaende (z.B. Bauindustrieverband).
  - **Abmahnung-Risiko**: Eine einzelne Firma mit hohem Score koennte ueber einen Anwalt eine Abmahnung senden. Kosten: 1.000-5.000 EUR pro Abmahnung, bei einstweiliger Verfuegung deutlich mehr.
- **Mitigation**:
  - **ZWINGEND**: Score als "Risikoindikator basierend auf statistischen Auffaelligkeiten" formulieren, NIEMALS als "Korruptionsverdacht" oder "Betrugswahrscheinlichkeit"
  - **ZWINGEND**: Prominenter Disclaimer: "Ein hoher Score bedeutet nicht, dass Korruption vorliegt. Der Score zeigt statistische Abweichungen von Normalwerten in oeffentlichen Vergabedaten."
  - **ZWINGEND**: Methodik vollstaendig offenlegen (welche Indikatoren, welche Gewichtung, welche Referenzwerte)
  - Score-Darstellung ohne namentliche Zuordnung erwaegen (z.B. nur aggregiert nach Region/CPV/Zeitraum)
  - Falls namentlich: Widerspruchsmoeglichkeit einraeumen (Kontaktformular)
  - Rechtsschutzversicherung oder Ruecklagen fuer Rechtsstreitigkeiten einplanen
- **Nachweis**: [SS 4 UWG](https://www.gesetze-im-internet.de/uwg_2004/__4.html), [IHK Frankfurt: Herabsetzung und Verunglimpfung](https://www.frankfurt-main.ihk.de/recht/uebersicht-alle-rechtsthemen/wettbewerbsrecht/unlauterer-wettbewerb/mitbewerberschutz/herabsetzung-und-verunglimpfung-5196506)

---

### LC-06: BGB -- Kreditgefaehrdung durch Scoring

- **Severity**: HIGH
- **Risiko**: Unabhaengig vom UWG besteht ein zivilrechtliches Risiko nach SS 824 BGB (Kreditgefaehrdung):
  - Wer unwahre Tatsachen behauptet oder verbreitet, die geeignet sind, den Kredit eines anderen zu gefaehrden oder sonstige Nachteile fuer dessen Erwerb herbeizufuehren, haftet auf Schadensersatz -- auch bei Fahrlaessigkeit.
  - Ergaenzend: SS 823 Abs. 1 BGB (Recht am eingerichteten und ausgeuebten Gewerbebetrieb) kann bei rechtswidrigen Eingriffen in den Geschaeftsbetrieb greifen.
  - **Entscheidend**: SS 824 BGB erfasst nur TATSACHENBEHAUPTUNGEN, keine Werturteile. Ein Score ist ein Werturteil -- ABER nur, wenn er klar als solches erkennbar ist.
- **Mitigation**:
  - Score explizit als "automatisiert berechneter Risikoindikator (Werturteil)" kennzeichnen
  - Keine Formulierungen verwenden, die als Tatsachenbehauptung gelesen werden koennen ("Firma X ist korrupt", "Firma X hat betrogen")
  - Stattdessen: "Vergabe Y zeigt statistische Auffaelligkeiten bei Indikator Z"
  - Methodik-Dokumentation als Nachweis der sorgfaeltigen Herleitung
  - Yelp-Urteil des BGH als Referenz: Bewertungsportale geniessen grundsaetzlich Schutz, wenn Methodik transparent und Score als Meinung/Werturteil erkennbar
- **Nachweis**: [SS 824 BGB](https://www.gesetze-im-internet.de/bgb/__824.html), [BGH Yelp-Urteil](https://www.telemedicus.info/article/3483-BGH-Das-Yelp-Urteil-im-Detail.html), [Kreditgefaehrdung dejure.org](https://dejure.org/gesetze/BGB/824.html)

---

### LC-07: Forschungsfreiheit nach Art. 5 Abs. 3 GG

- **Severity**: LOW
- **Risiko**: Die Forschungsfreiheit ist ein vorbehaltlos gewaehrleistetes Grundrecht. Sie schuetzt Forschung, Lehre und Veroeffentlichung wissenschaftlicher Ergebnisse. Einschraenkungen sind nur durch kollidierendes Verfassungsrecht moeglich (z.B. Menschenwuerde, allgemeines Persoenlichkeitsrecht). Fuer das Projekt bedeutet das:
  - Forschungsfreiheit deckt die Analyse oeffentlicher Vergabedaten und Publikation der Ergebnisse
  - ABER: Forschungsfreiheit ist kein Freibrief fuer Anprangerung einzelner Firmen
  - Grenze: Wenn das Dashboard primaer der "oeffentlichen Anprangerung" dient statt wissenschaftlicher Erkenntnis, entfaellt der Schutz
  - Auch auf EU-Ebene: Art. 13 EU-Grundrechtecharta schuetzt die Forschungsfreiheit
- **Mitigation**:
  - Projekt klar als Forschungsprojekt positionieren (Methodik-Paper, wissenschaftliche Fragestellung dokumentieren)
  - Falls moeglich: Anbindung an Universitaet/Forschungseinrichtung (staerkt den Forschungscharakter erheblich)
  - Dashboard als "Forschungsinstrument zur Transparenz oeffentlicher Vergabe" framen, nicht als "Korruptions-Datenbank"
  - Ergebnisse kontextualisieren (nicht nur Scores zeigen, sondern Methodik und Limitationen)
- **Nachweis**: [Art. 5 Abs. 3 GG](https://www.gesetze-im-internet.de/gg/art_5.html), [Forschungsfreiheit Wikipedia](https://de.wikipedia.org/wiki/Forschungsfreiheit), [Uni Potsdam: Wissenschaftsfreiheit](https://www.uni-potsdam.de/de/rechtskunde-online/rechtsgebiete/oeffentliches-recht/grundrechte/kunst-und-wissenschaftsfreiheit-art-5-abs-3-gg)

---

### LC-08: TED API -- EU Open Data Rechtsrahmen

- **Severity**: LOW
- **Risiko**: TED-Daten (Tenders Electronic Daily) unterliegen der Commission Decision 2011/833/EU und sind unter CC BY 4.0 lizenziert. Das bedeutet:
  - Freie Weiterverwendung fuer kommerzielle UND nicht-kommerzielle Zwecke
  - Nur Attribution erforderlich (Quellenangabe + Aenderungskennzeichnung)
  - Keine ShareAlike-Pflicht (anders als OpenTender)
  - Keine NC-Beschraenkung
  - Bulk-Download seit 1993 verfuegbar (XML + CSV)
- **Mitigation**:
  - Attribution: "Datenquelle: TED (Tenders Electronic Daily), Amt fuer Veroeffentlichungen der EU"
  - Bei Nutzung der API: TED API Terms of Service beachten (Rate Limits, Fair Use)
  - Keine zusaetzlichen Rechte Dritter in den Daten verletzen (z.B. Markenrechte in Firmennamen)
- **Nachweis**: [TED Legal Notice](https://ted.europa.eu/en/legal-notice), [Commission Decision 2011/833/EU](https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:32011D0833), [TED Data Reuse](https://ted.europa.eu/en/help/data-reuse)

---

### LC-09: Vergaberechtliche Einschraenkungen

- **Severity**: LOW
- **Risiko**: Das deutsche und europaeische Vergaberecht (GWB Teil 4, VgV, VOB/A) regelt primaer das VERFAHREN der oeffentlichen Auftragsvergabe, nicht die Weiterverarbeitung veroeffentlichter Vergabedaten durch Dritte. Es gibt:
  - Keine expliziten Verbote der Analyse veroeffentlichter Vergabedaten
  - Veroeffentlichungspflichten (EU-weit ab Schwellenwerten) implizieren sogar die Absicht der Transparenz
  - Vertraulichkeitsschutz (SS 5 VgV) gilt fuer den Vergabeprozess selbst, nicht fuer bereits veroeffentlichte Ergebnisse
  - Bieterschutz betrifft Angebotsinhalte waehrend des Verfahrens, nicht veroeffentlichte Zuschlagsinformationen
- **Mitigation**:
  - Nur bereits oeffentlich zugaengliche Daten verwenden (keine FOI-Anfragen fuer vertrauliche Verfahrensdaten)
  - Keine Daten aus laufenden Vergabeverfahren verwenden (nur abgeschlossene)
  - Dokumentieren, dass alle Daten aus oeffentlichen Quellen stammen
- **Nachweis**: [GWB Teil 4](https://www.gesetze-im-internet.de/gwb/BJNR252110998.html#BJNR252110998BJNG004804123), [SS 5 VgV](https://www.gesetze-im-internet.de/vgv_2016/__5.html), [Transparency International: Vergabe](https://www.transparency.de/themen/vergabe)

---

### LC-10: Dual-Source Lizenzkonflikt (OpenTender vs. TED)

- **Severity**: MEDIUM
- **Risiko**: OpenTender-Daten (CC BY-NC-SA 4.0) und TED-Daten (CC BY 4.0) haben unterschiedliche Lizenzbedingungen. Wenn beide Quellen im selben Datensatz vermischt werden:
  - ShareAlike-Pflicht von OpenTender "infiziert" den gesamten abgeleiteten Datensatz (Copyleft-Effekt)
  - NC-Klausel von OpenTender beschraenkt den gesamten Output
  - Spaetere Kommerzialisierung wird durch OpenTender-Anteil blockiert
- **Mitigation**:
  - **Empfehlung**: TED API als primaere Datenquelle verwenden (liberalere Lizenz)
  - OpenTender nur fuer Daten nutzen, die ueber TED nicht verfuegbar sind (z.B. bereinigte/enriched Felder)
  - Datenherkunft pro Record tracken (Feld `data_source: "ted" | "opentender"`)
  - Falls OpenTender-Daten enthalten: Gesamtoutput unter CC BY-NC-SA 4.0
  - Sauber trennen: TED-only Datensatz separat halten fuer moegliche spaetere Nutzung
- **Nachweis**: [CC BY-NC-SA 4.0 ShareAlike Clause](https://creativecommons.org/licenses/by-nc-sa/4.0/legalcode.en), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/legalcode.en)

---

## Handlungsempfehlungen (priorisiert)

### Sofort (vor Projektstart)

1. **Disclaimer + Methodik-Dokument erstellen** (adressiert LC-05, LC-06)
   - Score-Methodik vollstaendig dokumentieren
   - Prominenten Disclaimer formulieren
   - Score als "statistischer Risikoindikator (Werturteil)" definieren

2. **DSGVO-Interessenabwaegung dokumentieren** (adressiert LC-04)
   - Art. 6 Abs. 1 lit. f Abwaegung schriftlich festhalten
   - Verarbeitungsverzeichnis nach Art. 30 anlegen

3. **Datenquellen-Strategie festlegen** (adressiert LC-10)
   - TED API als primaere Quelle bevorzugen
   - Herkunftsfeld pro Datensatz implementieren

### Vor Dashboard-Launch

4. **Pseudonymisierung implementieren** (adressiert LC-03)
   - Einzelunternehmer-Erkennung und Pseudonymisierung
   - GF-Namen aus Dashboard-Anzeige entfernen

5. **Attribution und Lizenz implementieren** (adressiert LC-01, LC-08)
   - Quellennachweise auf jeder Seite
   - LICENSE-Datei im Repository
   - Datenschutzerklaerung mit Auskunftsrecht

6. **Score-Darstellung ueberarbeiten** (adressiert LC-05, LC-06)
   - Aggregierte Darstellung bevorzugen (Region/CPV/Zeitraum statt Einzelfirma)
   - Falls namentlich: Widerspruchsmoeglichkeit einrichten

### Langfristig

7. **Forschungsanbindung pruefen** (adressiert LC-07)
   - Kooperation mit Universitaet/Forschungseinrichtung anstreben
   - Methodik-Paper veroeffentlichen

8. **Kommerzialisierung planen** (adressiert LC-02)
   - Falls gewuenscht: Reinen TED-Datensatz ohne OpenTender-Anteile aufbauen
   - Oder: Lizenzvereinbarung mit Government Transparency Institute

---

## Offene Fragen fuer Rechtsberatung

Die folgenden Punkte sollten mit einem Fachanwalt fuer IT-Recht oder Medienrecht geklaert werden:

1. **Schwellenwert fuer Pseudonymisierung**: Ab welcher Firmengroesse entfaellt der Personenbezug sicher?
2. **Score-Granularitaet**: Ist ein Score pro Einzelvergabe oder nur pro Aggregat vertretbar?
3. **Impressumspflicht**: Welche Angaben sind fuer ein Forschungsdashboard erforderlich (TMG/DDG)?
4. **Haftungsausschluss**: Wie weit kann ein Disclaimer die Haftung nach SS 824 BGB wirksam begrenzen?
5. **Abmahnschutz**: Welche organisatorische Form (e.V., Universitaetsprojekt) bietet den besten Schutz?

---

*Dieses Dokument dient der Orientierung und ersetzt keine Rechtsberatung. Bei CRITICAL und HIGH Findings wird empfohlen, vor der Umsetzung anwaltlichen Rat einzuholen.*
