# VERIFY (STRICT) — H7 Claim "rho = 0.995" (4 Textvarianten)

Rolle: unabhaengiger Claim-Checker, nur Claims + Evidenzquelle gesehen. Kein Zugriff auf
Manuskript/Letter/Review-Dateien. Alle Berechnungen frisch in diesem Repo ausgefuehrt
(Python 3.14, pandas/scipy), Datenbasis `C:/Users/stefa/Documents/Claude Code Test/osint vergabe`.

## 1. Welche Indikatoren gehen in `composite_rho_without_ind4` ein?

Exakt aus `scripts/analysis/run_random_removal_recompute.py`:

```python
IND4 = "ind_4_repeat_winner"
SIX_INDICATORS = [
    "ind_1_single_bidder", "ind_2_short_deadline", "ind_3_procedure_transparency",
    "ind_5_price_anomaly", "ind_6_contract_splitting", "ind_8_contract_amendments",
]

def compute_composite_without_ind4_rho(
    scores_with: pd.DataFrame, scores_without: pd.DataFrame
) -> float:
    """Spearman rho des Composite OHNE ind_4 (gleichgewichtet ueber 6 Indikatoren)."""
    def comp6(df):
        cols = [c for c in SIX_INDICATORS if c in df.columns]
        return df.set_index("ID_NOTICE_CAN")[cols].mean(axis=1)

    a, b = comp6(scores_with), comp6(scores_without)
    merged = pd.concat([a.rename("a"), b.rename("b")], axis=1, join="inner").dropna()
    if len(merged) < 3:
        return float("nan")
    return float(stats.spearmanr(merged["a"], merged["b"])[0])
```

**Antwort:** `composite_rho_without_ind4` beruht auf **6 Indikatoren**
(`ind_1_single_bidder, ind_2_short_deadline, ind_3_procedure_transparency,
ind_5_price_anomaly, ind_6_contract_splitting, ind_8_contract_amendments`),
gleichgewichtetes arithmetisches Mittel, Zeilen mit `dropna()` verworfen.

**Ja** — das Set enthaelt sowohl `ind_5_price_anomaly` als auch `ind_6_contract_splitting`,
und beide konsumieren `VALUE_EURO` (Preis-Anomalie direkt; Contract-Splitting nutzt eine
auftragswert-basierte Heuristik). Das Set ist also **nicht** wertfrei — es ist "6 von 7
Indikatoren, nur ind_4 raus", nicht "die 4 Prozessindikatoren ohne Vertragswert".

## 2. rho = 0.995 aus dem JSON + Reproduktion

Quelle `docs/review/2026-06-03-random-removal-recompute.json`, Feld
`ph_removal.composite_rho_without_ind4`:

```json
"composite_rho_without_ind4": 0.9950144872423011
```

Reproduktion mit derselben Methode (Mittelwert der 6 SIX_INDICATORS-Spalten je Notice,
Inner-Join auf `ID_NOTICE_CAN` zwischen `integrity_scores.parquet` (Original, n=98.563)
und `integrity_scores_without_ph.parquet` (n=73.651), `dropna()`, `scipy.stats.spearmanr`):

```python
import pandas as pd
from scipy import stats

scores_with = pd.read_parquet("data/processed/integrity_scores.parquet")
scores_without = pd.read_parquet("data/processed/integrity_scores_without_ph.parquet")

def comp(df, cols):
    return df.set_index("ID_NOTICE_CAN")[cols].mean(axis=1)

SIX = ["ind_1_single_bidder","ind_2_short_deadline","ind_3_procedure_transparency",
       "ind_5_price_anomaly","ind_6_contract_splitting","ind_8_contract_amendments"]

a, b = comp(scores_with, SIX), comp(scores_without, SIX)
merged = pd.concat([a.rename("a"), b.rename("b")], axis=1, join="inner").dropna()
rho, p = stats.spearmanr(merged["a"], merged["b"])
# -> n=73651, rho=0.9950144872423011  (BIT-IDENTISCH zum JSON-Feld)
```

**Reproduktion exakt erfolgreich** — `rho=0.9950144872423011`, bit-identisch zum
gespeicherten JSON-Wert. `n=73.651` stimmt mit `ph_removal.n_matched` im JSON ueberein.

Zusatzbefund (Kontext, nicht separat im Repo gespeichert): der Composite ueber alle 7
Indikatoren (inkl. ind_4, ueber Spalte `integrity_index`) hat rho=0.736 — das ist die
"instabile" Baseline, die durch Herausnahme von ind_4 auf 0.995 springt.

## 3. Frisch berechnete Sub-Sets (nicht im Repo persistiert — eigene Reproduktion)

Gleiche Methode (Mittelwert, Inner-Join, `dropna()`, `spearmanr`), angewandt auf drei
weitere Indikator-Sets, die keine der bestehenden Repo-Artefakte (JSON, Skript-Output)
enthalten — diese Zahlen existieren nur durch die Ad-hoc-Reproduktion in diesem
Verify-Schritt:

| Set | Indikatoren | n (gemeinsame Notices) | rho (volle Praezision) | rho gerundet (3 Dez.) | Top-1%-Overlap (k=737) |
|---|---|---|---|---|---|
| SIX (Skript-Set, Kontrolle) | ind_1, ind_2, ind_3, ind_5, ind_6, ind_8 | 73.651 | 0.9950144872423011 | 0.995 | 95.66% |
| FOUR — wertfreier Prozesskern | ind_1, ind_2, ind_3, ind_8 | 73.651 | 0.9952128309796032 | 0.995 | 94.44% |
| THREE — 3er-Prozesskern | ind_1, ind_2, ind_3 | 73.651 | 0.9956363749004419 | 0.996 | 89.82% |

Alle drei Sets teilen n=73.651 (identischer gemeinsamer Notice-Pool wie im Skript, da
`integrity_scores_without_ph.parquet` vollstaendig Teilmenge der IDs von
`integrity_scores.parquet` ist).

Bemerkenswert: FOUR (0.9952) rundet bei 3 Dezimalstellen zufaellig auf denselben
Anzeigewert "0.995" wie das SIX-Set — es ist aber eine andere, eigenstaendig berechnete
Zahl (0.9952 ungleich 0.9950), die in keinem Repo-Evidenzartefakt steht. THREE liegt
bereits sichtbar hoeher und rundet auf 0.996, nicht 0.995.

## 4. Bewertung der vier Textvarianten

**(a)** "When the composite is recomputed excluding ind_4, the ranking is almost
perfectly stable (rho = 0.995)"

Beschreibt praezise "Composite ohne ind_4" = exakt SIX_INDICATORS (6 Indikatoren, inkl.
ind_5/ind_6). Zahl bit-identisch reproduziert.

Status: SUPPORTS_EXACT.

---

**(b)** "The core indicator set—three process indicators (single bidder, decision
period, and the merged procedure-transparency indicator) plus contract
modification—remains near-perfectly stable (rho = 0.995 excluding ind_4; controls not
recomputed for this diagnostic subset)"

Benennt explizit 4 Indikatoren (ind_1, ind_2, ind_3, ind_8 = "core") und fuegt den
Klammerzusatz "controls not recomputed for this diagnostic subset" an — das ist eine
korrekte Selbstauskunft: die zitierte Zahl 0.995 stammt aus der SIX-Statistik (4 Core +
2 "Controls" ind_5/ind_6), nicht aus einer eigens berechneten 4er-Zahl. Der Satz
behauptet nicht explizit, 0.995 sei fuer die reinen 4 Indikatoren berechnet worden — er
sagt korrekt, dass die Controls (ind_5, ind_6) fuer diese Diagnose nicht separat
herausgerechnet wurden. Das deckt sich mit dem Skript (kein separater 4er-Wert existiert
dort). Die vorangestellte Formulierung "the core indicator set ... remains ... stable
(rho = 0.995 ...)" kann beim Leser dennoch den Eindruck erzeugen, 0.995 gelte fuer den
4er-Core selbst — der Klammerzusatz korrigiert das zwar, bleibt aber implizit (kein
expliziter Satz "diese Zahl gilt fuer 6, nicht 4 Indikatoren"). Unsere Reproduktion zeigt
zusaetzlich, dass der reine 4er-Wert (0.9952) numerisch praktisch identisch ist (rundet
ebenfalls auf 0.995) — die Aussage ist in der Sache also nicht falsch, aber die
Attribution ist unpraezise formuliert (Zahl kommt nachweislich aus dem 6er-Set, wird
aber im Kontext des 4er-Core praesentiert).

Status: SUPPORTS_WITH_LIMITS (scope_limit: rho=0.995 ist der Skript-Wert fuer das
6er-Set inkl. ind_5/ind_6; ein eigens berechneter 4er-Wert existiert in keinem
Repo-Artefakt — er wurde in diesem Verify-Schritt erstmals berechnet und liegt bei
0.9952, was ebenfalls auf 0.995 rundet, aber eine andere Zahl ist).

---

**(c)** "the core process indicators (excluding the frequency-based repeat-winner
extension) are near-perfectly stable under placeholder removal (composite rho = 0.995)"

Set-Beschreibung ist vage ("core process indicators ... excluding ind_4") und laesst
offen, ob ind_5/ind_6 eingeschlossen sind. Strukturell am naechsten an (a) ("excluding
ind_4" = alles ausser ind_4 = SIX-Set), aber das Label "process indicators" ist fachlich
irrefuehrend: ind_5 (price anomaly) und ind_6 (contract splitting) sind wertbasierte /
frequenzbasierte Indikatoren, keine reinen Verfahrens-/Prozessindikatoren wie ind_1,
ind_2, ind_3, ind_8. Wenn "core process indicators" das SIX-Set meint (dann matcht die
Zahl exakt), ist die Benennung sachlich unscharf, weil sie 2 Nicht-Prozess-Indikatoren
mit einschliesst, ohne das zu vermerken. Wenn "core process indicators" hingegen wirklich
nur die 4 Prozessindikatoren meint (Lesart, die der Begriff nahelegt), dann ist die Zahl
0.995 fuer dieses engere Set laut Skript nicht direkt belegt (nur durch die
Ad-hoc-Reproduktion in diesem Schritt, rho=0.9952).

Status: SUPPORTS_WITH_LIMITS (scope_limit: mehrdeutig, welches Set gemeint ist; falls
SIX gemeint — Zahl exakt, aber Label "process indicators" trifft nicht exakt zu, da 2
wertbasierte Indikatoren mit drin sind; falls echter 4er-Kern gemeint — Zahl nur durch
Ad-hoc-Reproduktion bestaetigt (0.9952), nicht durch ein Repo-Artefakt).

---

**(d)** "its process-based core ranking is highly stable under value-unusable-record
removal (rho = 0.995)" — "process-based core" = 4 Indikatoren ohne Contract-Value
(ind_1, ind_2, ind_3, ind_8).

Das ist die praezisste und zugleich am wenigsten durch die zitierten Repo-Artefakte
gedeckte Formulierung: Das Set ist explizit auf 4 Indikatoren ohne Wertbezug festgelegt
(korrekt benannt, keine Mehrdeutigkeit), aber weder das JSON noch das Skript enthalten
einen fuer genau dieses Set berechneten rho-Wert — `composite_rho_without_ind4` ist der
6er-Wert. Die zitierte Zahl 0.995 kann fuer dieses 4er-Set nicht aus dem Skript/JSON
abgeleitet werden; sie wurde in diesem Verify-Schritt erstmals eigens nachgerechnet
(rho=0.9952128..., rundet ebenfalls auf 0.995). Die Aussage ist also in der Sache nicht
widerlegt (die Zahl stimmt bei genauer Nachrechnung), aber aus den im Prompt genannten
Evidenzquellen allein nicht herleitbar — sie ist durch keine bestehende Artefaktkette
belegt, sondern nur durch eine unabhaengige Neuberechnung.

Status: SUPPORTS_WITH_LIMITS (scope_limit: kein Repo-Artefakt berechnet rho fuer genau
dieses 4er-Set; korrekte Zahl laut Ad-hoc-Reproduktion in diesem Verify-Schritt ist
0.9952128309796032, die bei 3 Dezimalstellen ebenfalls "0.995" anzeigt — die zitierte
Zahl ist numerisch nicht falsch, aber nicht durch die im Prompt genannten
Evidenzquellen selbst abgedeckt, sondern nur durch eine neue Berechnung ausserhalb der
bestehenden Pipeline-Artefakte).

## Zusammenfassung Tabelle

| Variante | Beschriebenes Set | Zahl im Text | Skript/JSON deckt genau dieses Set? | Ad-hoc-Reproduktion (dieser Schritt) | Status |
|---|---|---|---|---|---|
| (a) | 6 Indikatoren (alle ausser ind_4) | 0.995 | Ja — bit-identisch (0.9950144872423011) | deckungsgleich | SUPPORTS_EXACT |
| (b) | 4er-Core benannt + Klammerzusatz "controls not recomputed" | 0.995 | Nein fuer reinen 4er (Skript hat nur 6er); Klammerzusatz gibt das korrekt an | 0.9952128309796032 (rundet auch 0.995) | SUPPORTS_WITH_LIMITS |
| (c) | vage "core process indicators excl. ind_4" (evtl. = 6er, Label irrefuehrend) | 0.995 | mehrdeutig; falls 6er gemeint exakt, Label unscharf; falls 4er gemeint nicht direkt belegt | 0.9952128309796032 (4er) bzw. 0.9950144872423011 (6er) | SUPPORTS_WITH_LIMITS |
| (d) | 4 Indikatoren ohne Contract-Value, klar benannt | 0.995 | Nein — kein Artefakt fuer dieses Set | 0.9952128309796032 (rundet auf 0.995) | SUPPORTS_WITH_LIMITS |

Kein REFUTES: keine der vier Varianten widerspricht den Daten. Kein NOT_ENOUGH_INFO: in
allen Faellen konnte das beschriebene Set eindeutig genug identifiziert und nachgerechnet
werden. Der durchgaengige Befund: nur (a) beschreibt das Set, fuer das die Zahl 0.995
tatsaechlich im Repo (Skript + JSON) berechnet und gespeichert ist. (b)-(d) benennen
stattdessen (explizit oder implizit) einen 4er- bzw. mehrdeutigen Kern; bei Nachrechnung
liegt dessen rho bei 0.9952 (4er) bzw. 0.9956 (3er) — numerisch nahe genug, um bei
3-Dezimalstellen-Rundung ebenfalls "0.995" zu zeigen (4er) bzw. bereits sichtbar hoeher
zu liegen (3er, rundet auf 0.996) — aber diese Zahl steht in keinem bestehenden
Repo-Artefakt und wurde erst in diesem Verify-Schritt eigens berechnet. Empfehlung: falls
(b)/(c)/(d) im Manuskript verwendet werden sollen, entweder (i) auf (a)-Formulierung
("6 Indikatoren, alles ausser ind_4") umstellen, oder (ii) den 4er-Wert explizit als
eigene Kennzahl berechnen und persistieren (z. B. neues JSON-Feld
`composite_rho_process_core_4`) statt den 6er-Wert implizit fuer den 4er-Core zu
verwenden.
