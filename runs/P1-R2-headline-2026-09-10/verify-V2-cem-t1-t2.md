# Verify V2 — H3 (CEM/Bietergemeinschaften), T1 (OpenTender Decision-Period), T2 (CRI-Proxy value-independence)

Rolle: unabhaengiger Claim-Checker (STRICT). Nur Evidenzquellen gelesen (kein Manuskript/Letter/Review).
Repo: `C:/Users/stefa/Documents/Claude Code Test/osint vergabe` (Branch `revision/paper1-minor-r2`).
Datum: 2026-09-10.

---

## Claim H3 (stat) — Joint Bidding / CEM-Matching

**Wortlaut:** naive Differenz −1,94; CEM-ATE −0,446 (mit Platzhaltern); CEM-ATE nach Platzhalter-Ausschluss
(VALUE_EURO < 100) und Rematching −0,260; 42% relative Reduktion.

### 1) JSON-Abgleich (`data/processed/h4_live_results.json`)

| Groesse | Mit Platzhaltern | Ohne Platzhalter |
|---|---|---|
| N | 88.462 | 74.347 |
| naive ATE | −1.9425073919492233 | −0.9172580523208147 |
| CEM ATE | −0.4455778248067165 | −0.25973360346280694 |
| n_matched (CEM) | 3.999 | 2.903 |
| match_rate (CEM) | 0.0452058510999073 (4,52%) | 0.0390466326818836 (3,90%) |

Alle im Claim genannten Zahlen (−1,94 / −0,446 / −0,260 / N / n_matched / match rate) stehen **exakt** so im JSON
(gerundet auf 2–3 Nachkommastellen wie im Claim). Kein Wert erfunden oder verzerrt gerundet.

**42%-Reduktion:** steht NICHT woertlich im JSON — nachgerechnet:

```
diff = 0.4455778248067165 - 0.25973360346280694 = 0.18584422134390957
pct  = diff / 0.4455778248067165 * 100 = 41.70858848833542
```

→ 41,7%, korrekt auf "42%" gerundet. Rechnung stimmt.

### 2) Frische Reproduktion (Zeitbudget < 10 min)

Direkt aus `scripts/analysis/h4_causal.py` importiert (`prepare_matching_data`, `compare_matching_methods`)
und auf `integrity_scores.parquet` + `ted_cpv45_de_2018_2023_clean.parquet` neu laufen lassen — unabhaengig vom
Runner-Script, gleiche Kernfunktionen:

```
-- mit_platzhalter -- n_total=88462, n_treated=655
method       ate  n_matched  match_rate
 naive -1.942507      88462    1.000000
   cem -0.445578       3999    0.045206
   psm -0.885965       1140    0.012887

-- ohne_platzhalter -- n_total=74347, n_treated=552
method       ate  n_matched  match_rate
 naive -0.917258      74347    1.000000
   cem -0.259734       2903    0.039047
   psm -0.648305        944    0.012697
```

Exakte Uebereinstimmung mit dem JSON auf alle berichteten Nachkommastellen. CEM ist deterministisch (reine
Gruppen-Mittelwertdifferenzen je Stratum, kein Zufallsanteil); PSM nutzt festen `seed=42` in
`compute_psm_ate` — ebenfalls reproduzierbar. **Frische-Kriterium erfuellt**, kein NOT_ENOUGH_INFO noetig.

### 3) Kanal-Frage: laeuft der Shift ueber die Wert-Kovariate im CEM-Stratum?

`coarsen_variables()` in `h4_causal.py` (Z. 50–80) bildet `cem_stratum` aus:
`value_bin` (= `pd.qcut(log_value, q=4)`, Quartile von VALUE_EURO/log1p) **+** `cpv_div`, `TOP_TYPE`, `nuts2`,
`YEAR`, `CAE_TYPE`, `B_FRA_AGREEMENT` (Z.-verkettet zu einem String-Schluessel).

→ **Ja, VALUE_EURO (als log-Quartil) ist eine exakte Matching-Dimension.** Platzhalter (EUR 0,01) fallen
zwingend ins unterste Quartil.

**(b) Verteilung der Platzhalter ueber value_bin (mit_platzhalter-Lauf):**

```
n Platzhalter-Records (VALUE_EURO<100) im Matching-Datensatz: 14.114
ALLE 14.114 liegen in value_bin 0 (n=0 in bin 1-3)
value_bin 0 Gesamtgroesse: n=22.116 -> Platzhalter-Anteil in bin0 = 63,8%
Grenzen: bin0 [0.01, 58.416.93], bin1 [58.420.30, 225.304.00], bin2 [225.304.80, 748.488.51], bin3 [748.554.23, 1.376.344.537.00]
```

**(a) CEM OHNE value_bin (nur die 6 exakten Kovariaten, kein Wert-Quartil):**

```
mit_platzhalter: CEM-ATE ohne value_bin = -4.0735, n_matched=10.083, n_strata=376
ohne_platzhalter: CEM-ATE ohne value_bin = -0.2885, n_matched=7.156, n_strata=320
```

Ein Shift bleibt — er wird sogar **groesser** (Delta 3,79 statt 0,186), nicht kleiner. D.h. das Wegfallen der
Wert-Kontrolle macht die Platzhalter-Kontamination sichtbarer, nicht die Wert-Kontrolle selbst erzeugt den
mit/ohne-Unterschied. Die Wert-Quartilbildung im Haupt-Setup daempft den Effekt eher, als ihn kuenstlich
zu erzeugen.

**Stratum-Zerlegung im Haupt-Setup (mit value_bin, mit Platzhaltern):**

```
n_strata = 342, n_matched = 3.999, ATE_gesamt = -0.4456
Stratum-Praefix bin0 (unterstes Wert-Quartil, enthaelt alle Platzhalter):
  n_matched(bin0) = 810 (20,3% aller gematchten Paare), ATE(bin0) = -1.0279
Strata bin1-3 (Rest):
  n_matched(rest) = 3.189 (79,7%), ATE(rest) = -0.2977
Gewichteter Check: -1.0279*0.2026 + (-0.2977)*0.7975 = -0.4453 ~= -0.4456 (Rundung) -- konsistent
```

→ Das unterste Wert-Quartil (in dem alle Platzhalter sitzen, plus 8.002 echte Niedrigwert-Vertraege) traegt
einen deutlich staerkeren negativen ATE (−1,03) als der Rest (−0,30). Der Rest-ATE (−0,30) liegt schon nahe am
"ohne Platzhalter"-CEM-ATE (−0,26), aber nicht identisch — die Differenz (−0,30 vs. −0,26) ist der reine
Rematching-Anteil (neue Quartilgrenzen, neue Strata-Zusammensetzung nach Filterung), waehrend der Abstand
zwischen Gesamt-ATE (−0,45) und Rest-ATE (−0,30) primaer der Kompositionsanteil ist (bin0-Strata mit sehr
negativem Effekt fallen weitgehend weg).

**Naive ATE-Shift (−1,94 → −0,92): reiner Kompositionseffekt per Definition** — die naive Schaetzung matched
nicht, sie ist die Mittelwertdifferenz ueber die (ungefilterte vs. gefilterte) Grundgesamtheit:

```
mit_platzhalter:  treated_mean=4.1420 (n=655), control_mean=6.0845 (n=87.807), naive=-1.9425
ohne_platzhalter: treated_mean=4.1159 (n=552), control_mean=5.0332 (n=73.795), naive=-0.9173
```

Kein Matching-Mechanismus beteiligt → dieser Shift ist zu 100% Komposition (Entfernen von 14.115
Platzhalter-Records veraendert die Kontrollgruppen-Mittelwerte).

**Fazit Kanal-Frage:** Komposition und Rematching lassen sich NICHT sauber trennen (beide wirken gleichzeitig
und teilweise gegenlaeufig), aber die Stratum-Zerlegung liefert eine belastbare quantitative Naeherung: rund
20% der gematchten CEM-Paare stammen aus dem platzhalter-kontaminierten untersten Wert-Quartil und ziehen
den Gesamt-ATE dort um etwa das 3,5-fache (−1,03 vs. −0,30) staerker negativ. Die "42%-Reduktion" ist also
plausibel, aber nicht allein durch die Wert-Kovariate im Matching-Mechanismus verursacht (das Ohne-value_bin-
Experiment zeigt sogar den gegenteiligen Effekt) — sie ist eine Mischung aus (i) der veraenderten
Stichprobenzusammensetzung im untersten Wert-Quartil und (ii) Rematching durch neu berechnete Quartilgrenzen.
Keine Hochrechnung ueber diese Zahlen hinaus.

### Status H3: **SUPPORTS_WITH_LIMITS**

*scope_limit:* Alle berichteten Zahlen (naive, CEM-ATE, N, n_matched, match rate, 42%) sind exakt belegt und
frisch reproduziert. Die implizite Deutung "Ausschluss der Platzhalter bereinigt eine kontaminierte
Matching-Kovariate" ist nur teilweise zutreffend: VALUE_EURO/log_value-Quartil ist tatsaechlich eine exakte
CEM-Dimension und Platzhalter landen komplett im untersten Quartil (63,8% von bin0), aber ein CEM ohne
Wert-Kovariate zeigt einen GROESSEREN, nicht kleineren mit/ohne-Unterschied — die Wert-Quartilbildung ist also
nicht der alleinige Treiber des 42%-Shifts. Komposition (20% der gematchten Paare aus dem
platzhalter-belasteten bin0 mit ATE −1,03 vs. Rest −0,30) und Rematching-Effekt (Rest-ATE −0,30 vs.
"ohne Platzhalter"-CEM −0,26) sind beide beteiligt, aber nicht sauber separierbar mit den vorhandenen Mitteln
in der Zeitbudget-Grenze. Der Claim selbst behauptet keine Kausal-Attribution auf diesen Mechanismus — er
berichtet nur die beiden Ergebnisse und die Differenz, insofern ist er faktisch exakt; die Limitation betrifft
nur eine ueber den Claim hinausgehende mechanistische Interpretation, falls das Paper eine solche zieht.

---

## Claim T1 (stat) — OpenTender Decision-Period, Spearman zu ind_2

**Wortlaut:** OpenTender-Decision-Period nimmt bei 72% der berechneten Records einen einzigen mittleren Wert
an; Spearman ρ (OpenTender Decision Period vs. Framework-Indikator ind_2) = −0,036 auf n = 80.016.

### Evidenz (`runs/P1-R2-measurements-2026-09-09/c1c_opentender_benchmark.json`)

**Spearman (Population "all_reliable"):**

```json
{
  "pair": "decision_period_vs_ind_2",
  "ot_indicator": "INTEGRITY_DECISION_PERIOD",
  "our_column": "ind_2_short_deadline",
  "n_pairs": 80016,
  "spearman_rho": -0.03649556741618187,
  "spearman_p": 5.330040776682306e-25
}
```

→ ρ = −0,0365 (gerundet −0,036), n = 80.016. **Exakt belegt**, inkl. p-Wert (5,3e-25, hoch signifikant trotz
kleinem Effekt — typisch fuer grosses n).

**Verteilung (`scale_verification.decision_period.value_distribution`), nachgezaehlt:**

```
n total (alle Werte summiert) = 87.258
Wert 50.0:  62.946 Records -> 72,14%
Wert 100.0: 15.743 Records -> 18,04%
Wert 0.0:    8.269 Records ->  9,48%
Rest (alle anderen ~29 Werte): 300 Records -> 0,34%
```

→ 72,14% der Records nehmen exakt den Wert **50,0** an (ein einzelner "mittlerer" Wert zwischen 0=kein Risiko
und 100=hohes Risiko). Der Rest verteilt sich fast vollstaendig auf 0,0 (kein Risiko) und 100,0 (hohes Risiko),
mit nur 300 Records (0,34%) auf ~29 Zwischenwerten. Das Muster stuetzt die Formulierung "takes a single middle
value for 72% of calculated records" praezise — 50,0 ist tatsaechlich der mittlere Wert der Skala und tritt
klar dominant auf (naechstgroesserer Wert 100,0 mit nur 18%).

Anmerkung: `note` im JSON — "kein Rohwert-Anker im Export; Richtung per Systemkonvention der uebrigen
Indikatoren angenommen" — betrifft die Risiko-Richtung (0=kein Risiko/100=Risiko), nicht die Groessenordnung
der 72%-Zahl selbst.

### Status T1: **SUPPORTS_EXACT**

Beide Zahlen (72%-Anteil auf Wert 50,0 und ρ=−0,036 auf n=80.016) exakt im JSON verifiziert bzw. direkt daraus
nachgezaehlt.

---

## Claim T2 (spec) — Value-Unabhaengigkeit der CRI-Proxy-Komponenten "no-call-for-tenders" und "decision period"

**Wortlaut:** Weder die Call-for-Tender-Komponente noch die Decision-Period-Komponente ist wertabhaengig;
keine der beiden konsumiert VALUE_EURO.

### Code-Belege

**`scripts/analysis/cri_proxy.py`** (Z. 19–41, `compute_cri_proxy`): Docstring explizit
"WICHTIG: VALUE_EURO wird NICHT fuer den CRI verwendet." Komponenten werden ueber
`compute_no_publication`, `compute_procedure_type`, `compute_single_bidder`, `compute_short_deadline`
aus `scripts/scoring/indicators.py` berechnet — Kommentar im Code: "haengen NICHT von VALUE_EURO ab".

**`scripts/scoring/indicators.py`:**

- `compute_no_publication(df)` (Z. 207–217): liest ausschliesslich **TOP_TYPE**
  (`TOP_TYPE in NO_PUBLICATION_TYPES` -> binaer 1,0/0,0). Kein VALUE_EURO-Zugriff.
- `compute_short_deadline(df, use_temporal=...)` (Z. 233ff): liest **DT_DISPATCH, DT_AWARD, CPV, TOP_TYPE**
  (Dauer in Tagen, Z-Score je CPV+Verfahrensart[+Halbjahres-Kohorte via `assign_temporal_cohort`, die nur
  auf Datumswerten arbeitet]). Kein VALUE_EURO-Zugriff.

**`scripts/scoring/compute_scores.py`** (Z. 93): `ind_2_short_deadline = compute_short_deadline(df,
use_temporal=True)` — derselbe Kernindikator wie `cri_decision_period`, nur mit Kohorten-Split; ebenfalls
ohne VALUE_EURO.

**`scripts/analysis/anomaly_detection.py`**: enthaelt keine `ind_2`- oder VALUE_EURO-spezifische Logik
(nur generische Isolation-Forest-/Linear-Vergleichsfunktionen); die eigentliche `ind_2`-Definition liegt in
`scripts/scoring/indicators.py::compute_short_deadline`, aufgerufen aus `compute_scores.py` — dort ebenfalls
kein VALUE_EURO-Input.

### Status T2: **SUPPORTS_EXACT**

Beide Komponenten (no-call-for-tenders = `compute_no_publication`, TOP_TYPE-basiert; decision period =
`compute_short_deadline`, Datums-/CPV-/Verfahrenstyp-basiert) konsumieren nachweislich kein VALUE_EURO —
weder direkt noch indirekt (keine abgeleitete Spalte aus VALUE_EURO wird verwendet). Docstring- und
Code-Ebene stimmen ueberein.

---

## Zusammenfassung Status-Zeilen

| Claim | Status |
|---|---|
| H3 (CEM Bietergemeinschaften) | SUPPORTS_WITH_LIMITS — Zahlen exakt+frisch reproduziert; Kanal-Attribution (Wert-Kovariate als alleiniger Treiber) nur teilweise, Komposition/Rematching nicht sauber trennbar |
| T1 (OpenTender Decision-Period) | SUPPORTS_EXACT — 72,14% auf Wert 50,0 nachgezaehlt; ρ=−0,0365 (n=80.016) exakt im JSON |
| T2 (CRI-Proxy value-independence) | SUPPORTS_EXACT — Code-Audit bestaetigt: keine der beiden Komponenten liest VALUE_EURO |

## Nebenbefund (nicht Teil der Aufgabenstellung, zur Kenntnis)

In `h4_live_results.json` sind die `subgroup_effects`-Bloecke fuer `mit_platzhalter` und `ohne_platzhalter`
**byte-identisch** (gleiche quartile-Grenzen, n, mean_diff, p-Werte). Das ist plausibel, WEIL
`compute_subgroup_effects()` selbst intern nochmal auf `VALUE_EURO >= 100` filtert (Z. 489 in
`h4_causal.py`) — die beiden Varianten liefern in dieser Funktion also per Konstruktion denselben
gefilterten Datensatz. Kein Fehler, aber falls im Paper Subgroup-Zahlen aus beiden Varianten separat als
Beleg fuer eine Sensitivitaet zitiert wuerden, waere das irrefuehrend (sie sind identisch by design).
