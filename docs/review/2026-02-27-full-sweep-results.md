# Full Sweep — Ergebnisse

> **Datum:** 2026-02-27 | **Scoring-Version:** v1.2 | **Datenbasis:** 115.494 Records (CPV 45, DE, 2018–2023)
>
> **Terminologie:** Alle Befunde sind statistische Auffaelligkeiten, keine Tatsachenbehauptungen.

---

## Zusammenfassung

| Hypothese | Status | p-Wert (roh) | p-Wert (Bonferroni, n=6) | Effektgroesse | Bewertung |
|-----------|--------|--------------|--------------------------|---------------|-----------|
| H1 Zentraleinkauf | NICHT SIGNIFIKANT | 0.508 | 1.000 | 0.002 (negligible) | Kein Effekt auf ind_4 |
| H2 Vergabekriterium | SIGNIFIKANT | 8.0e-17 | 4.8e-16 | 0.124 (medium) | CRIT_CODE beeinflusst Single-Bidder-Rate |
| H3 Losvergabe | SIGNIFIKANT | 2.5e-209 | 1.5e-208 | 0.008 (negligible) | Statistisch signifikant, praktisch irrelevant |
| H4 Bietergemeinschaften | SIGNIFIKANT | 4.8e-14 | 2.9e-13 | 1.766 (large) | Weniger Angebote bei Bietergemeinschaften |
| H5 EU-Fonds | Differenziert | — | — | — | Ind 1, 2, 6 signifikant; ind 4, 8 nicht |
| H6 Rahmenvereinbarung | SIGNIFIKANT | 5.2e-3 | 3.1e-2 | 0.018 (negligible) | Knapp signifikant, vernachlaessigbare Effektgroesse |
| H7–H8 Kontext-Flags | Nicht getestet | — | — | — | Flags nicht in Datenbasis verfuegbar |
| H9 Geographie | SIGNIFIKANT | 4.2e-11 | 2.5e-10 | 0.003 (negligible) | Statistisch signifikant, praktisch irrelevant |

**Kern-Erkenntnis:** 5/6 getestete Hypothesen sind nach Bonferroni signifikant, aber nur H2 (Vergabekriterium, medium) und H4 (Bietergemeinschaften, large) haben praktisch relevante Effektgroessen. Die uebrigen (H3, H6, H9) sind statistisch signifikant bei vernachlaessigbaren Effekten — typisch fuer grosse Stichproben (N > 90.000).

---

## Phase 0: Domain-Recherche

**Quelle:** `docs/research/2026-02-27-baubranche-vergabetricks.md`

7 dokumentierte Vergabe-Mechanismen aus Literatur und Rechtsprechung:
1. **Ringbieten/Submissionsabsprachen** — Abgedeckt durch ind_1 (Single Bidder) + ind_4 (Repeat Winner)
2. **Preisabsprachen** — Teilweise durch ind_5 (Price Anomaly)
3. **Leistungsaenderung nach Zuschlag** — Abgedeckt durch ind_8 (Amendments)
4. **Verfahrensmanipulation** — Abgedeckt durch ind_2 (Short Deadline) + ind_3 (Procedure Transparency)
5. **Auftragssplitting** — Abgedeckt durch ind_6, aber TED = nur Oberschwelle
6. **Kartellbildung** — Teilweise durch Netzwerk-Analyse (nicht im Kern-Score)
7. **Bietergemeinschaften als Absprache-Vehikel** — Neu getestet als H4

**Strategische Luecken:** Preismuster zwischen Bietern (nicht in TED), Sub-Unternehmer-Ketten (nicht in TED), Rot-Gruen-Wechsel bei Personalien (nicht in TED).

---

## Phase 1: Confounder-Bereinigung

### H6: Rahmenvereinbarungen

**Hypothese:** Rahmenvereinbarungen erhoehen ind_4 (Repeat Winner) ohne Integritaetsrisiko.

**Ergebnis:** Framework-Vergaben (N=34.117) vs. Einzelvergabe (N=71.899)
- ind_4 Mean: Framework 0.482 vs. Einzel 0.464 (p=5.2e-3)
- Integrity Index: Framework 0.233 vs. Einzel 0.226
- Effektgroesse: 0.018 — **vernachlaessigbar**

**Bewertung:** Rahmenvereinbarungen erhoehen ind_4 statistisch signifikant, aber der Effekt ist minimal. Kein Confounder-Problem fuer den Gesamtscore.

### H1: Zentraleinkauf

**Hypothese:** Zentraleinkauf erhoehen ind_4 durch strukturelle Wiederbeauftragung.

**Ergebnis:** Zentraleinkauf (N=9.437) vs. Einzelvergabestelle (N=96.579)
- ind_4 Mean: 0.475 vs. 0.473 (p=0.508)
- ind_6 Mean: 0.026 vs. 0.031 (p=1.0e-35) — weniger Splitting bei Zentraleinkauf
- **NICHT SIGNIFIKANT** fuer ind_4

**Bewertung:** Zentraleinkauf hat keinen Effekt auf Repeat Winner. Ueberraschend: Zentraleinkauf reduziert Splitting signifikant (logisch — zentrale Buendelung verhindert Auftragsteilung).

### H3: Losvergabe vs. echtes Splitting

**Hypothese:** Losvergaben (mehrere Lose, ein Verfahren) haben niedrigere ind_6 als Einzelvergaben.

**Ergebnis:** 3 Kategorien (Single-Lot, Multi-Lot, Many-Lot), Kruskal-Wallis p=2.5e-209
- Effektgroesse: 0.008 — **vernachlaessigbar**

**Bewertung:** Statistisch hochsignifikant bei trivialer Effektgroesse. Losvergabe ist kein praktisch relevanter Confounder.

---

## Phase 2: Neue Hypothesen

### H2: Vergabekriterium x Single Bidder

**Hypothese:** Bestimmte CRIT_CODE-Kategorien foerdern Alleanbietungen.

**Ergebnis:** Chi-Quadrat-Test p=8.0e-17
- Heatmap zeigt deutliche Unterschiede im Integrity Index nach CRIT_CODE
- Effektgroesse: 0.124 — **medium**

**Bewertung:** HAELT. Das Vergabekriterium hat einen praktisch relevanten Zusammenhang mit der Single-Bidder-Rate. Moegliche Erklaerung: Restriktive Kriterien (z.B. nur Preis) koennten Bieterfeld verengen.

### H4: Bietergemeinschaften

**Hypothese:** Bietergemeinschaften haben weniger Konkurrenzangebote.

**Ergebnis:** Mann-Whitney U p=4.8e-14
- Einzelbieter: 5.94 Angebote im Schnitt
- Bietergemeinschaft: 4.17 Angebote (N=757)
- Single-Bidder-Rate: 11.5% vs. 12.9%
- Effektgroesse: 1.766 — **large**

**Bewertung:** HAELT. Bietergemeinschaften haben signifikant weniger Konkurrenz. Zwei Erklaerungen: (a) Komplexe Auftraege mit natuerlich weniger Bietern, (b) Bietergemeinschaften reduzieren Wettbewerberdichte. Ohne Kausalanalyse nicht trennbar.

### H5: EU-Fonds

**Hypothese:** EU-kofinanzierte Vergaben haben hoehere Integritaetsindikatoren.

**Ergebnis:** Differenziertes Bild (N=6.648 EU-kofinanziert):
- ind_1 (Single Bidder): p=1.6e-13 — EU-Vergaben haben mehr Single Bidder
- ind_2 (Short Deadline): p=3.8e-12 — EU-Vergaben haben kuerzere Fristen
- ind_6 (Splitting): p=1.2e-111 — EU-Vergaben haben MEHR Splitting
- ind_4, ind_8: nicht signifikant

**Bewertung:** HAELT TEILWEISE. EU-Vergaben sind nicht generell auffaelliger, aber spezifische Indikatoren zeigen Unterschiede. ind_6-Effekt ueberraschend stark — moeglicherweise durch EU-Foerderrichtlinien bedingt, die zu kleineren Losen fuehren.

### H7–H8: Kontext-Flags (Not-/Dringlichkeitsvergabe)

**Ergebnis:** Flags (B_GPA, EU_INST_CODE) nicht in ausreichender Abdeckung verfuegbar. **Nicht testbar** mit aktueller Datenbasis.

### H9: Geographische Naehe

**Hypothese:** Lokale Vergaben (Buyer und Supplier im gleichen PLZ-Bereich) haben hoehere Scores.

**Ergebnis:** Lokal (N=22.727) vs. Entfernt (N=51.963), p=4.2e-11
- Mean Integrity: 0.245 vs. 0.242
- Effektgroesse: 0.003 — **vernachlaessigbar**

**Bewertung:** Statistisch signifikant, praktisch irrelevant. Keine lokale Verzerrung im Score.

---

## Phase 3: Interaktionsterme

### Ind 5 x Ind 8: Low-Ball + Nachtrag

72.440 Records mit beiden Indikatoren. Top-20 Faelle identifiziert, bei denen sowohl Preisanomalien als auch Vertragsnachtraege hoch scoren.

**Bewertung:** Explorativ. Die Kombination ist theoretisch plausibel (Auftrag billig gewinnen, ueber Nachtraege kompensieren). Keine statistische Haertung moeglich, da kein a-priori-Schwellenwert definiert.

### Ind 1 x Ind 3: Single Bidder nach Verfahrenstyp

93.038 Records analysiert. Single-Bidder-Rate variiert stark nach Verfahrenstyp.

**Bewertung:** Bekannter Zusammenhang — weniger transparente Verfahren haben naturgemaess weniger Bieter. Bestaetigt ind_3 als wichtigen Kontextfaktor.

---

## Phase 4: ML-Anomaly-Detection

### Isolation Forest vs. Linearer Score

- **4.929 Anomalien** (5.0% Contamination) identifiziert
- IF nutzt multivariates Profil (7 Indikatoren gleichzeitig)
- Discrepancy-Analyse: Top-20 Faelle, die der IF hoch rankt, aber linear niedrig scoren

**Bewertung:** IF findet Records mit ungewoehnlichen Indikator-KOMBINATIONEN, die der lineare Gleichgewichtungsansatz verpasst. Nuetzlich als komplementaerer Screening-Ansatz, aber kein Ersatz fuer den theoriegeleiteten Score.

---

## Phase 5: Lead-Vertiefung

### Lead 3: Buyer-Supplier-Paare nach Confounder-Bereinigung

- 214 Paare vor Cleaning (min_count=3, min_score=0.35)
- 10 (4.7%) Framework-getrieben
- 20 (9.3%) Zentraleinkauf-getrieben
- **189 (88.3%) bleiben nach Confounder-Bereinigung**

Top-Paar: EnBW Energie Baden-Wuerttemberg AG × Klostermann GmbH (mean_score=0.762)
Bundesbank erscheint weiterhin prominent (3 Paare in Top-10) — konsistent mit Findings aus Stufe 2a.

### Lead 6: OPE-Stichprobe

20 OPE-Anomalien mit TED-Links bereitgestellt (aus Stufe 2a). Manuelle Validierung durch Fachexperten empfohlen.

---

## Gate-Bewertung

### Was haelt?

| Finding | Evidenz | Naechster Schritt |
|---------|---------|-------------------|
| H2 Vergabekriterium | Medium effect, Bonferroni-signifikant | In Scoring als Kontextvariable erwaegen |
| H4 Bietergemeinschaften | Large effect, Bonferroni-signifikant | Kausalanalyse (Auftragskomplexitaet als Confounder) |
| H5 EU-Fonds (ind_6) | Starker Splitting-Effekt | Foerderrichtlinien-bedingt? Recherche |
| Lead 3 (189 Paare) | 88% halten nach Confoundern | Manuelle Stichprobenvalidierung |
| IF-Anomalien | 4.929 multivariat auffaellig | Als Screening-Layer neben linearem Score |

### Was faellt?

| Finding | Grund |
|---------|-------|
| H1 Zentraleinkauf (ind_4) | p=0.508, kein Effekt |
| H3 Losvergabe | Negligible effect trotz p < 1e-200 |
| H6 Rahmenvereinbarung | Negligible effect (0.018) |
| H9 Geographie | Negligible effect (0.003) |
| H7–H8 Kontext-Flags | Nicht testbar (fehlende Daten) |

### Gesamtbewertung

**GO fuer naechste Phase** unter folgenden Bedingungen:

1. **Scoring-Modell stabil:** Kein Confounder (H1, H3, H6, H9) hat praktisch relevanten Effekt auf den Gesamtscore. Die Gleichgewichtung der 7 Indikatoren bleibt valide.

2. **Zwei neue Kontextvariablen empfohlen:**
   - CRIT_CODE (H2) als Stratifizierungsvariable
   - Bietergemeinschaft-Flag (H4) als Kontextvariable

3. **ML-Layer als Ergaenzung:** Isolation Forest als komplementaeres Screening, nicht als Score-Ersatz.

4. **Verbleibende Validierung:**
   - 20 OPE-Stichproben manuell validieren
   - Top-10 bereinigte Paare manuell pruefen
   - Top-20 IF-Discrepancy-Faelle manuell pruefen

### Test-Coverage

- **37 Tests** in `test_full_sweep.py` + `test_anomaly_detection.py`
- **Alle Tests gruen** (264+ gesamt)
- **Notebook 08** vollstaendig ausfuehrbar (6 Figuren generiert)
