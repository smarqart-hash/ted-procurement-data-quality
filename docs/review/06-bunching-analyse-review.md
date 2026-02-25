# Adversarial Review: Schwellenwert-Bunching-Analyse

> **Datum:** 2026-02-25
> **Reviewer:** Adversarial Review (automatisiert)
> **Gegenstands-Dateien:**
> - `notebooks/01_schwellenwert_bunching.ipynb`
> - `docs/deliverables/schwellenwert-bunching-report.md`
> - `docs/deliverables/pre-analysis-plan-bunching.md`

## Severity-Uebersicht

| Severity | Anzahl | IDs |
|----------|-------:|-----|
| CRITICAL | 2 | B-01, A-01 |
| HIGH | 5 | A-02, A-03, A-04, B-02, C-01 |
| MEDIUM | 6 | A-05, A-06, B-03, B-04, C-02, C-03 |
| LOW | 4 | B-05, D-01, D-02, D-03 |

---

## Findings

### A. Statistische Methodik

---

#### A-01 — Fehlende Integrationsbedingung im Kontrafaktischen Fit

**Severity:** CRITICAL

**Beschreibung:**
Kleven/Waseem (2013) fordern, dass die kontrafaktische Verteilung die gleiche Gesamtmasse hat wie die beobachtete Verteilung (Integration Constraint). Diese Bedingung stellt sicher, dass die "fehlenden" oder "ueberschuessigen" Auftraege im Bunching-Bereich an anderer Stelle der Verteilung kompensiert werden. Ohne diese Bedingung ist die Excess Mass nicht korrekt identifiziert — das Polynom kann systematisch ueber- oder unterschaetzen.

Im Code (`bunching_estimator()`) wird das Polynom per `np.polyfit` auf die Bins ausserhalb des Bunching-Bereichs gefittet, ohne die Integrationsbedingung zu erzwingen. Das bedeutet: Die Gesamtmasse der kontrafaktischen Verteilung kann von der beobachteten Gesamtmasse abweichen, was die Excess Mass verzerrt.

**Code-Stelle:**
```python
coeffs = np.polyfit(bin_centers[included_mask], counts[included_mask], poly_degree)
counterfactual = np.polyval(coeffs, bin_centers)
```

**Empfehlung:**
Integrationsbedingung implementieren: Iterativer Algorithmus, bei dem das Polynom gefittet wird, dann die Gesamtmasse verglichen und der Bunching-Bereich angepasst wird, bis Konvergenz erreicht ist. Alternativ: Constrained Least Squares (z.B. mit `scipy.optimize.minimize`). Dies ist eine Kernanforderung der Kleven/Waseem-Methode.

---

#### A-02 — Bootstrap-Methode: Nonparametric statt Residual-Bootstrap

**Severity:** HIGH

**Beschreibung:**
Der Code verwendet einen Nonparametric Bootstrap: Fuer jede Iteration wird aus den Rohdaten (`windowed`) mit Zuruecklegen gezogen, ein neues Histogramm erstellt und ein neuer Polynom-Fit durchgefuehrt.

Kleven/Waseem (2013) verwenden einen Residual-Bootstrap: Die Residuen des Polynom-Fits (Differenz zwischen beobachteten und gefitteten Werten der Bins ausserhalb des Bunching-Bereichs) werden resampled und auf die gefitteten Werte addiert. Dann wird auf diesen synthetischen Histogrammen die Excess Mass berechnet.

**Konsequenz:**
Der Nonparametric Bootstrap unterschaetzt moeglicherweise die Standardfehler, da er die Korrelationsstruktur der Bins (die durch das Histogramm-Binning entsteht) nicht korrekt abbildet. Gleichzeitig kann er zu breiten KI fuehren, wenn die Stichprobenvarianz hoch ist.

**Empfehlung:**
Residual-Bootstrap implementieren, wie in der Originalmethode beschrieben. Als Minimum: Beide Bootstrap-Varianten ausfuehren und die Ergebnisse vergleichen. Wenn die SE-Werte stark abweichen, ist das ein Warnsignal.

---

#### A-03 — Bandbreiten-Sensitivitaet systematisch defekt

**Severity:** HIGH

**Beschreibung:**
Die Bandbreiten-Sensitivitaet (±5%, ±10%, ±20%, ±30%) scheitert bei den engen Fenstern, weil der Bunching-Bereich (`bunching_lower_pct=-0.10`, `bunching_upper_pct=0.05`) FEST ist, waehrend das Analysefenster variiert wird.

Konkret:
- ±5%-Fenster: ratio 0.95 bis 1.05 = 10 Bins (bei bin_width=0.01). Der Bunching-Bereich (0.90-1.05) liegt TEILWEISE AUSSERHALB des Fensters.
- ±10%-Fenster: ratio 0.90 bis 1.10 = 20 Bins. Bunching-Bereich = 15 Bins (0.90-1.05). Nur 5 Bins ausserhalb — weniger als `poly_degree + 1 = 8`. Daher der Fehler.

Das Ergebnis: 2 von 4 Bandbreiten scheitern nicht wegen Datenmangel, sondern wegen eines Designfehlers in der Parametrisierung. Der Pre-Analysis-Plan verlangt "Ergebnis konsistent in >=2 von 3 [Bandbreiten]" — faktisch ist die Bandbreiten-Sensitivitaet mit nur 2 berechenbaren Punkten nicht aussagekraeftig.

**Empfehlung:**
Zwei Loesungswege:
1. **Bunching-Bereich skalieren:** `bunching_lower_pct` und `bunching_upper_pct` proportional zum `window_pct` anpassen.
2. **Absolute EUR-Bins:** Die Perioden-Analyse mit absoluten EUR-Werten (bin_width=50.000) und schmalen Fenstern wiederholen. Dort sind genug Bins vorhanden.

Mindestens den Fehler im Report staerker problematisieren — "nicht berechenbar" suggeriert Datenmangel, nicht Designfehler.

---

#### A-04 — p-Wert-Berechnung: Normalverteilungsannahme nicht validiert

**Severity:** HIGH

**Beschreibung:**
Der p-Wert wird ueber einen z-Test berechnet:
```python
z_stat = excess_mass_ratio / se
p_value = 2 * (1 - stats.norm.cdf(abs(z_stat)))
```

Das setzt voraus, dass die Bootstrap-Verteilung der Excess-Mass-Ratios normalverteilt ist. Bei nur ~3.500 Records im Fenster und einem asymmetrischen Bunching-Bereich ([-10%, +5%]) ist das nicht selbstverstaendlich. Der Vorzeichenwechsel bei Polynom-Grad 9 (Excess Mass = +0.419 vs. -0.093) deutet auf instabile Schaetzungen hin, die eine schiefe Bootstrap-Verteilung erzeugen koennten.

**Empfehlung:**
1. Shapiro-Wilk-Test oder QQ-Plot der Bootstrap-Verteilung ergaenzen.
2. Alternativ: Percentile-basierter Bootstrap-p-Wert (Anteil der Bootstrap-Ratios, die extremer als 0 sind). Dieser ist robuster gegenueber Schiefe.
3. Beide p-Werte reporten und Differenz diskutieren.

---

#### A-05 — Polynom-Grad 9: Vorzeichenwechsel verletzt Pre-Analysis-Plan

**Severity:** MEDIUM

**Beschreibung:**
Der Pre-Analysis-Plan definiert als Konsistenz-Kriterium fuer Polynom-Grad-Sensitivitaet: "Excess Mass variiert <30%". Die Ergebnisse:
- Grad 5: -0.067
- Grad 7: -0.093
- Grad 9: +0.419

Von Grad 7 zu Grad 9 liegt nicht nur eine >30%-Abweichung vor, sondern ein Vorzeichenwechsel. Der Report bewertet die Polynom-Grad-Konsistenz als "Teilweise" — korrekt waere "Nicht bestanden" nach dem eigenen Kriterium.

**Empfehlung:**
Im Report klar benennen, dass das <30%-Kriterium bei Grad 9 verletzt ist. Dies ist ein bekanntes Overfitting-Problem und schwaecht die Analyse nicht fundamental, MUSS aber transparent berichtet werden. Empfehlung: Grad 7 als Primaer beibehalten, Grad 9 als Warnsignal diskutieren, ggf. BIC/AIC fuer Modellselektion ergaenzen.

---

#### A-06 — Bin-Breite im normalisierten Raum: Kein Sensitivitaetscheck

**Severity:** MEDIUM

**Beschreibung:**
Der Pre-Analysis-Plan listet "Bin-Breite: 25k, 50k, 100k EUR" als Sensitivitaetsanalyse. Im Notebook wird diese Analyse NICHT durchgefuehrt. Fuer die gepoolte (normalisierte) Analyse wird bin_width=0.01 verwendet, ohne Variation.

Bin-Breite kann die Excess Mass erheblich beeinflussen: Zu schmale Bins fuehren zu verrauschten Histogrammen, zu breite Bins verwischen den Bunching-Bereich.

**Empfehlung:**
Bin-Breiten-Sensitivitaet nachholen (z.B. 0.005, 0.01, 0.02 im normalisierten Raum) und dokumentieren, ob das Ergebnis stabil bleibt. Alternativ fuer die absolute Analyse: 25k, 50k, 100k EUR wie im PAP vorgesehen.

---

### B. Daten-Handling

---

#### B-01 — VALUE_EURO statt estimated_value: Theoretisch falsches Wertfeld

**Severity:** CRITICAL

**Beschreibung:**
Der Pre-Analysis-Plan spezifiziert `estimated_value` (AWARD_EST_VALUE_EURO) als Primaerfeld mit der Begruendung: "vergaberechtlich relevant, da Schwellenwertpruefung VOR Zuschlag erfolgt". Das Notebook weicht davon ab und verwendet `VALUE_EURO` (84% Coverage statt 14%).

Das Problem ist nicht nur die Abweichung vom Plan, sondern die theoretische Implikation:

- **estimated_value** ist der Wert, auf dem die Schwellenwert-Entscheidung basiert. Wenn Vergabestellen strategisch manipulieren, geschieht das beim Schaetzwert.
- **VALUE_EURO** ist ein berechneter Endwert (nahe am award_value). Dieser reflektiert den tatsaechlichen Vergabepreis, der durch Wettbewerb, Nachverhandlung und Losaufteilung vom Schaetzwert abweichen kann.
- Bunching-Analysen in der Literatur (Kleven/Waseem, Tas 2022, Fazekas) verwenden den *ex-ante* Wert (Schaetzwert oder Ausschreibungswert), nicht den *ex-post* Zuschlagswert.

Mit VALUE_EURO testet die Analyse nicht die Forschungsfrage ("strategisches Verhalten der Vergabestellen bei der Schwellenwert-Entscheidung"), sondern eine andere Frage ("sind Zuschlagswerte ungewoehnlich um den Schwellenwert verteilt?"). Das Null-Ergebnis koennte schlicht daran liegen, dass Zuschlagswerte durch Marktprozesse geglaettet werden.

**Empfehlung:**
1. Die theoretische Implikation der Wertfeld-Aenderung MUSS im Report explizit diskutiert werden — nicht nur als "Coverage-Problem", sondern als fundamentale Aenderung der getesteten Hypothese.
2. Pruefen, ob AWARD_EST_VALUE_EURO in Kombination mit VALUE_EURO als Fallback eine bessere Loesung waere (z.B. estimated_value wenn vorhanden, sonst VALUE_EURO).
3. Die Robustheitspruefung mit AWARD_EST_VALUE_EURO (n=487) zeigt zwar ebenfalls kein Bunching, aber die statistische Power bei n=487 ist minimal — das kann nicht als Validierung gelten.

---

#### B-02 — Validierungsfehler: 55% "ungueltig" ist ein Fehler im Validator

**Severity:** HIGH

**Beschreibung:**
Die Validierung (`validate_tender_df`) meldet 62.937 Records (54,5%) als ungueltig, weil `award_date < publication_date`. Der Validator vergleicht `DT_AWARD` mit `DT_DISPATCH`.

In TED-Daten:
- `DT_DISPATCH` = Absendedatum der Bekanntmachung (wann die Notice an TED geschickt wurde)
- `DT_AWARD` = Datum der Zuschlagsentscheidung

Bei Contract Award Notices (CAN) ist es der Normalfall, dass der Zuschlag (DT_AWARD) VOR der Veroeffentlichung der CAN (DT_DISPATCH) erfolgt. Die EU-Richtlinie 2014/24/EU gibt eine Frist von 30 Tagen nach Zuschlag fuer die Veroeffentlichung. Dass 55% der Records dieses Muster zeigen, ist also kein Fehler in den Daten, sondern korrektes Verhalten.

**Konsequenz:**
- Der Validator empfiehlt `abort_recommended: True` — irreführend.
- Der Report erwaehnt das als "vermutlich ein Datumsformat-Problem" (Limitation 4) — das ist falsch. Es ist kein Format-Problem, sondern ein Logik-Fehler im Validator.
- Der Validator zaehlt 55% als "ungueltig", was das Vertrauen in die Datenqualitaet unnoetig erschuettert.

**Empfehlung:**
1. `validate_tender.py` anpassen: Bei CANs ist `award_date < publication_date` ERWARTETES Verhalten. Entweder die Pruefung entfernen oder auf Notice-Typ konditionieren.
2. Im Report korrigieren: Es handelt sich NICHT um ein Datumsformat-Problem, sondern um normales Vergabeverfahren.
3. Klarstellen, dass die tatsaechliche Invaliden-Rate nahe 0% liegt (keine fehlenden Pflichtfelder).

---

#### B-03 — Analyse-Ebene unklar: Lot vs. Notice

**Severity:** MEDIUM

**Beschreibung:**
TED CSV-Daten koennen mehrere Lots pro Notice enthalten. Der Code liest `ted_cpv45_de_2018_2023.parquet` und arbeitet direkt auf den Records, ohne explizit zu pruefen, ob diese auf Lot- oder Notice-Ebene vorliegen.

Wenn VALUE_EURO den Gesamtwert einer Notice (mehrere Lots zusammen) repraesentiert, kann eine Notice mit 3 Lots a 2M EUR = 6M EUR einen kuenstlichen Datenpunkt im Schwellenwert-Bereich erzeugen, obwohl kein einzelnes Lot dort liegt.

Die 115.494 Records bei ~19k/Jahr sind fuer CPV 45 DE Oberschwelle sehr viel — das deutet darauf hin, dass es sich moeglicherweise um Lot-Ebene handelt. Dies muesste aber verifiziert werden.

**Empfehlung:**
1. Dokumentieren, ob die Parquet-Datei Lot- oder Notice-Ebene enthaelt.
2. Pruefen, ob es eine LOT_NUMBER oder AWARD_NUMBER Spalte gibt und ob VALUE_EURO pro Lot oder pro Notice gilt.
3. Falls Notice-Ebene: Analyse auf Lot-Ebene wiederholen oder explizit begruenden, warum Notice-Ebene korrekt ist.

---

#### B-04 — Kein Duplikat-Check

**Severity:** MEDIUM

**Beschreibung:**
Es gibt keinen expliziten Check auf doppelte Records (z.B. per `ID_NOTICE_CAN`). TED-Daten koennen Duplikate enthalten durch:
- Korrigierte Notices (gleiche Notice-ID, verschiedene Versionen)
- Mehrfach-Downloads bei jahrweisem CSV-Bulk-Download

Bei einer Bunching-Analyse koennen Duplikate kuenstliche Haeufungen erzeugen.

**Empfehlung:**
Duplikat-Check auf `ID_NOTICE_CAN` (oder geeignetem Primaerschluessel) einfuegen und Ergebnis dokumentieren.

---

#### B-05 — Records-Anzahl: 115k uebersteigt Erwartung um Faktor 8

**Severity:** LOW

**Beschreibung:**
Der Pre-Analysis-Plan schaetzt 8.000-15.000 Records. Tatsaechlich sind es 115.494 — ca. 8x mehr als erwartet. Das ist an sich kein Problem (mehr Daten = mehr Power), aber die massive Abweichung sollte erklaert werden:
- Sind es Lot-Ebene-Records statt Notice-Ebene?
- Sind Unterschwellenvergaben oder andere Notice-Types enthalten?
- Sind Rahmenvereinbarungen oder Vorinformationen dabei?

**Empfehlung:**
Kurze Erklaerung im Report, warum die tatsaechliche Datenmenge so stark von der Schaetzung abweicht. Das stellt die Glaubwuerdigkeit der Datenaufbereitung sicher.

---

### C. Interpretation und Framing

---

#### C-01 — Design-Beschraenkung: Linke Zensierung verzerrt kontrafaktisches Polynom

**Severity:** HIGH

**Beschreibung:**
TED enthaelt nur Oberschwellenvergaben. Das bedeutet: Werte unterhalb des Schwellenwerts sind nicht beobachtbar (linke Zensierung). Im ±30%-Fenster (ratio 0.7-1.3) liegen Werte von 0.7 bis 1.0 unterhalb des Schwellenwerts.

Diese Werte sind in TED NUR vorhanden, wenn:
1. Der Zuschlagswert unter dem Schwellenwert liegt (weil der Schaetzwert darueber lag)
2. Freiwillige Meldung (selten)
3. Rahmenvereinbarungen mit anderem Schwellenwert

Das Polynom wird auf die beobachtete Verteilung im Fenster gefittet — INKLUSIVE der linkszensierte Region (0.7-0.9). Diese Region hat eine kuenstlich verzerrte Verteilung (weniger Beobachtungen als bei voller Beobachtbarkeit). Der Polynom-Fit "lernt" diese Verzerrung und uebertraegt sie auf die kontrafaktische Schaetzung im Bunching-Bereich.

Der Pre-Analysis-Plan erwaehnt die Design-Beschraenkung korrekt, aber weder Notebook noch Report diskutieren, wie die Linkszensierung den Polynom-Fit und damit die Excess-Mass-Schaetzung KONKRET verzerrt.

**Empfehlung:**
1. Explizit diskutieren, dass der Polynom-Fit in einer linkszensierte Verteilung operiert.
2. Robustheitscheck: Analyse nur mit dem rechten Teil des Fensters (ratio 1.0-1.3) wiederholen und pruefen, ob das Ergebnis stabil bleibt.
3. Alternativ: McCrary (2008) Density Test, der explizit fuer Zensierungseffekte an Schwellenwerten entwickelt wurde.

---

#### C-02 — Anti-Bunching nicht diskutiert

**Severity:** MEDIUM

**Beschreibung:**
Zwei von drei Perioden zeigen negative Excess Mass (2018-2019: -0.126, 2020-2021: -0.237). Die gepoolte Analyse zeigt -0.093. Das bedeutet: Im Schwellenwert-Bereich werden WENIGER Auftraege beobachtet als erwartet.

Moegliche Erklaerungen fuer Anti-Bunching:
1. **Aufmerksamkeits-Effekt:** Vergabestellen meiden den Schwellenwert-Bereich, weil er erhoehte Pruefung durch Vergabekammern/Rechnungshoefe ausloest.
2. **Artefakt der Linkszensierung:** Die kontrafaktische Verteilung ist durch fehlende Unterschwellendaten nach oben verzerrt, was negative Excess Mass erzeugt.
3. **Losaufteilung:** Grosse Auftraege werden in Lose unterteilt, die einzeln unter dem Schwellenwert liegen (contract splitting), was den Bereich knapp oberhalb "leert".

Keine dieser Erklaerungen wird im Report diskutiert. "Kein Bunching" und "Anti-Bunching" sind unterschiedliche Befunde mit unterschiedlichen Implikationen.

**Empfehlung:**
Im Report einen Absatz zu moeglichen Erklaerungen fuer die negative Excess Mass ergaenzen. Insbesondere Erklaerung 3 (Losaufteilung) ist fuer das OSINT-Projekt hochrelevant, da "Auftragssplitting" ein Kern-Indikator ist.

---

#### C-03 — Power-Analyse fehlt

**Severity:** MEDIUM

**Beschreibung:**
Das Null-Ergebnis wird als "kein Bunching nachweisbar" interpretiert. Es fehlt eine Abschaetzung der statistischen Power: Wie gross muesste der Bunching-Effekt sein, damit er bei n=3.525 Records mit 80% Power detektiert werden koennte?

Der Pre-Analysis-Plan nennt eine erwartete Effektstaerke von 0-15% (Excess Mass). Die beobachtete SE betraegt ca. 0.09. Damit koennte ein Effekt von ~18% (2 * SE) mit 80% Power bei alpha=0.05 detektiert werden. Ein schwacher Effekt (5-10%) wuerde mit dieser Stichprobengroesse NICHT detektiert werden.

**Empfehlung:**
Post-hoc-Power-Analyse oder minimale detektierbare Effektstaerke (MDE) berechnen und im Report dokumentieren. Das ist Standard bei Null-Ergebnissen und erlaubt dem Leser, das Null-Ergebnis einzuordnen.

---

### D. Code-Qualitaet

---

#### D-01 — np.polyfit numerische Instabilitaet bei hohem Grad

**Severity:** LOW

**Beschreibung:**
`np.polyfit` verwendet Vandermonde-Matrizen, die bei hohem Polynomgrad schlecht konditioniert sein koennen. Bei Grad 9 und ~45 Bins (nach Ausschluss des Bunching-Bereichs) ist die Matrix grenzwertig konditioniert. NumPy gibt in solchen Faellen eine `RankWarning` aus, die im Notebook nicht behandelt wird.

**Empfehlung:**
`numpy.polynomial.polynomial.polyfit` oder `np.polyfit` mit `cov=True` verwenden, um die Kondition zu pruefen. Alternativ: Warnung abfangen und als Hinweis auf Overfitting loggen.

---

#### D-02 — Bin-Rand-Artefakt durch Floating-Point-Arithmetik

**Severity:** LOW

**Beschreibung:**
```python
bins = np.arange(lower_bound, upper_bound + bin_width, bin_width)
```
Bei Floating-Point-Arithmetik kann der letzte Bin ueber `upper_bound` hinausragen oder fehlen. Das ist ein bekanntes Problem mit `np.arange` fuer Float-Werte.

**Empfehlung:**
`np.linspace` verwenden (z.B. `np.linspace(lower_bound, upper_bound, n_bins + 1)`) oder die Bin-Anzahl vorab berechnen.

---

#### D-03 — n_bunching_region doppelt belegt

**Severity:** LOW

**Beschreibung:**
Im Return-Dict wird `n_bunching_region` auf `int(observed_bunching)` gesetzt — das ist identisch mit `observed_bunching`. Die Benennung suggeriert "Anzahl Records im Bunching-Bereich", aber `observed_bunching` ist die Summe der Bin-Counts (was korrekt die Anzahl Records ist). Es ist nur redundant.

**Empfehlung:**
Einen der beiden Keys entfernen oder `n_bunching_region` als die Anzahl der Bins im Bunching-Bereich verwenden (was nuetzlicher waere).

---

## Empfohlene Massnahmen (priorisiert)

### CRITICAL (vor naechstem Gate)

| ID | Massnahme | Aufwand |
|----|-----------|---------|
| B-01 | Theoretische Implikation der Wertfeld-Aenderung (VALUE_EURO statt estimated_value) im Report explizit diskutieren; Hypothese anpassen oder Einschraenkung klar benennen | 1h (Text) |
| A-01 | Integrationsbedingung (Integration Constraint) im bunching_estimator implementieren und Analyse wiederholen | 2-4h (Code) |

### HIGH (vor Veroeffentlichung)

| ID | Massnahme | Aufwand |
|----|-----------|---------|
| A-02 | Residual-Bootstrap als Alternative implementieren, Ergebnisse vergleichen | 2h |
| A-03 | Bandbreiten-Sensitivitaet reparieren (Bunching-Bereich skalieren oder absolute EUR-Bins verwenden) | 1-2h |
| A-04 | Bootstrap-Verteilung auf Normalitaet pruefen, Percentile-basierter p-Wert ergaenzen | 1h |
| B-02 | validate_tender.py fixen: DT_AWARD < DT_DISPATCH ist bei CANs normales Verhalten; Report-Limitation 4 korrigieren | 1h |
| C-01 | Linkszensierung und deren Effekt auf Polynom-Fit explizit diskutieren; Robustheitscheck mit rechtem Fenster-Halbraum | 2h |

### MEDIUM (empfohlen)

| ID | Massnahme | Aufwand |
|----|-----------|---------|
| A-05 | Polynom-Grad-Konsistenz als "Nicht bestanden" (nach eigenem Kriterium) dokumentieren | 15min |
| A-06 | Bin-Breiten-Sensitivitaet aus Pre-Analysis-Plan nachholen | 1h |
| B-03 | Lot- vs. Notice-Ebene klaeren und dokumentieren | 30min |
| B-04 | Duplikat-Check auf ID_NOTICE_CAN einfuegen | 15min |
| C-02 | Anti-Bunching-Erklaerungen diskutieren (Aufmerksamkeits-Effekt, Linkszensierung, Losaufteilung) | 30min |
| C-03 | Post-hoc-Power-Analyse / MDE berechnen und dokumentieren | 1h |

### LOW (optional)

| ID | Massnahme | Aufwand |
|----|-----------|---------|
| B-05 | Erklaerung fuer 115k vs. erwartete 8-15k Records | 15min |
| D-01 | np.polyfit durch robustere Alternative ersetzen oder Konditionswarnung abfangen | 15min |
| D-02 | np.arange durch np.linspace ersetzen | 5min |
| D-03 | n_bunching_region Redundanz bereinigen | 5min |

---

## Gesamtbewertung

Die Analyse ist handwerklich solide aufgesetzt (Pre-Analysis-Plan, Reproduzierbarkeit, Disclaimer, Sensitivitaetsanalysen), aber weist zwei CRITICAL-Schwaechen auf:

1. **Falsches Wertfeld (B-01):** Die Analyse testet faktisch eine andere Hypothese als im Pre-Analysis-Plan formuliert. Der Wechsel von estimated_value auf VALUE_EURO ist durch die Datenlage erzwungen, aber die theoretische Konsequenz wird im Report nicht ausreichend diskutiert. Das Null-Ergebnis koennte schlicht daran liegen, dass Zuschlagswerte (ex-post) weniger Bunching zeigen als Schaetzwerte (ex-ante).

2. **Fehlende Integrationsbedingung (A-01):** Ohne Integration Constraint ist der kontrafaktische Fit nicht korrekt nach Kleven/Waseem (2013). Die Excess-Mass-Schaetzung kann dadurch systematisch verzerrt sein.

Das **Null-Ergebnis ("kein Bunching") ist plausibel** und waere auch bei korrekter Implementierung wahrscheinlich — allein schon wegen der Design-Beschraenkung (nur Oberschwellendaten). Die Analyse ist als explorativer erster Schritt wertvoll, sollte aber vor einer Veroeffentlichung die CRITICAL- und HIGH-Findings adressieren.

---

## Fix-Status (2026-02-25)

| ID | Severity | Fix | Ort |
|----|----------|-----|-----|
| A-01 | CRITICAL | Integration Constraint (Shift-Methode) | `scripts/analysis/bunching.py` |
| B-01 | CRITICAL | Theoretische Diskussion Wertfeld im Report | `docs/deliverables/schwellenwert-bunching-report.md` Abschnitt 4 |
| A-02 | HIGH | Residual-Bootstrap implementiert | `scripts/analysis/bunching.py` |
| A-03 | HIGH | `scaled_bunching_params()` — alle 4 Fenster berechenbar | `scripts/analysis/bunching.py` |
| A-04 | HIGH | Percentile-p-Wert + Shapiro-Wilk | `scripts/analysis/bunching.py` |
| B-02 | HIGH | validate_tender.py CAN-Logik (award_date vor dispatch OK) | `scripts/utils/validate_tender.py` |
| C-01 | HIGH | Linkszensierung-Diskussion + Rechter-Halbraum-Check | Report Abschnitt 7, Notebook Zelle 23 |
| A-05 | MEDIUM | Polynom-Grad als "NICHT BESTANDEN" dokumentiert | Report Abschnitt 6.5 |
| A-06 | MEDIUM | Bin-Breiten-Sensitivitaet (0.5%, 1%, 2%) | Notebook Zelle 22 |
| B-03 | MEDIUM | `check_analysis_level()` — Notice-Ebene bestimmt | `scripts/utils/data_checks.py` |
| B-04 | MEDIUM | `check_duplicates()` — 11.017 Duplikate identifiziert | `scripts/utils/data_checks.py` |
| C-02 | MEDIUM | Anti-Bunching-Erklaerungen (3 Hypothesen) | Report Abschnitt 8 |
| C-03 | MEDIUM | Post-hoc-Power-Analyse: MDE = 35.1% | Report Abschnitt 9, Notebook Zelle 24 |
| B-05 | LOW | Record-Count-Erklaerung (Lot-Ebene vs. Notice-Ebene) | Report Abschnitt 2, Notebook Zelle 3 |
| D-01 | LOW | `numpy.polynomial` statt `np.polyfit` | `scripts/analysis/bunching.py` |
| D-02 | LOW | `np.linspace` statt `np.arange` | `scripts/analysis/bunching.py` |
| D-03 | LOW | `n_bunching_region` Redundanz entfernt | `scripts/analysis/bunching.py` |

**Status: Alle 17 Findings adressiert.**
