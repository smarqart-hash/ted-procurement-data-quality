# VERIFY (STRICT) — H1/H2 Länder-Headline-Claims

Rolle: unabhängiger Claim-Checker. Keine Manuskript-/Letter-/Review-Dateien gelesen — nur
`scripts/analysis/country_comparison.py` (Rate-Definitionen) und die Parquet-Rohdaten. Alle
Zahlen unten sind frisch aus den Daten berechnet, nicht aus dem Paper übernommen.

Repo: `C:/Users/stefa/Documents/Claude Code Test/osint vergabe`
Python 3.14, pandas, scipy.stats.

## 1. H1 — DE-Platzhalterrate

| Größe | Wert |
|---|---|
| n gesamt (DE, CPV45, 2018–2023) | 115.494 |
| n non-null VALUE_EURO | 96.838 |
| n < 100 EUR | 15.983 |
| n < 100 EUR, % von n gesamt | 13.8388% → **13.8%** |
| n < 100 EUR, % von n non-null | 16.5049% → **16.5%** |
| n < 2 EUR | 15.953 |
| n < 2 EUR, % von n gesamt | 13.8128% → **13.8%** |

Exakter Code:

```python
de_clean = pd.read_parquet(".../data/processed/ted_cpv45_de_2018_2023_clean.parquet")
n_total   = len(de_clean)                              # 115494
n_nonnull = de_clean["VALUE_EURO"].notna().sum()        # 96838
n_lt100   = (de_clean["VALUE_EURO"] < 100).sum()         # 15983
n_lt2     = (de_clean["VALUE_EURO"] < 2).sum()           # 15953
```

**Status H1: SUPPORTS_EXACT.** Alle vier Zahlen (115.494 / 15.983 / 13,8% / 16,5%) sowie der
Zusatz (15.953 / 13,8% bei < 2 EUR) treffen exakt (bis auf normale Rundung auf 1 Nachkommastelle).

## 2. H2 — Ländervergleich DE/FR/IT/ES

Denominator-Konvention aus `compute_placeholder_rate()` (Zeile 41: `n_placeholder / total`,
d.h. **alle Records**, nicht nur non-null VALUE_EURO) übernommen und durchgängig verwendet.
FR/IT/ES aus `data/raw/ted_cpv45_{fr,it,es}_2018_2023.parquet`, gefiltert exakt wie
`load_ted_country_csv()`: `ISO_COUNTRY_CODE == <Land>` + `CPV.startswith("45")` (beide Filter
waren bei allen vier Ländern bereits redundant — die Rohdateien sind pro Land/CPV45 vorgefiltert).

| Land | n gesamt | n < 100 | Rate < 100 (Claim) | n < 2 | Rate < 2 (Claim) |
|---|---|---|---|---|---|
| DE | 115.494 | 15.983 | **13.839%** (13.8%) | 15.953 | **13.813%** (13.8%) |
| FR | 149.228 | 3.419 | **2.291%** (2.3% - ok) | 3.338 | **2.237%** (Claim: 2.3% - ABWEICHUNG, korrekt gerundet 2.2%) |
| IT | 9.096 | 85 | **0.934%** (0.9% - ok) | 84 | **0.923%** (0.9% - ok) |
| ES | 8.182 | 530 | **6.478%** (6.5% - ok) | 134 | **1.638%** (1.6% - ok) |

Wilson-CI FR < 100 EUR (Denominator = totale Records, wie `compute_placeholder_rate`):

```python
compute_wilson_ci(3419, 149228)  # -> (0.02216, 0.02368)
```
→ [2.216%, 2.368%] → **[2.2%, 2.4%]** — deckt sich exakt mit dem Claim.

**Ratio DE/Land bei < 2 EUR** (gleicher Denominator: Gesamt-Records):

| Vergleich | Ratio |
|---|---|
| DE vs. FR | 6.18x |
| DE vs. ES | 8.43x |
| DE vs. IT | 14.96x (≈ **15x**) |

→ Spannweite 6,18x–14,96x deckt "6–15x" ab. FR liefert das untere Ende (~6x), IT das obere Ende
(~15x) — Claim "6–15x higher than any comparator" ist mit den frischen Zahlen konsistent.
"Fifteen times higher than Italy's 0.9%" (13,8% / 0,9% je nach Basis 14,8x–15,3x; exakt bei <2 EUR
14,96x) → rundet korrekt auf **fünfzehn**.

**Fisher exact (2x2, Gesamt-Records-Denominator), DE vs. Land bei < 2 EUR:**

```python
scipy.stats.fisher_exact([[15953, 99541], [n_land, total_land - n_land]])
```

| Vergleich | p-Wert |
|---|---|
| DE vs. FR | p ≈ 0 (≪ 0.001) |
| DE vs. IT | p ≈ 0 (≪ 0.001) |
| DE vs. ES | p ≈ 0 (≪ 0.001) |

Bei diesen Stichprobengrößen (n in Zehntausenden, Effekt 6–15x) sind alle drei p-Werte de facto
Null (Python-Float-Unterlauf) — "all Fisher p < 0.001" ist trivial erfüllt.

**Einzelbefund (Abweichung):** Der Claim listet für FR bei < 2 EUR **2.3%**. Die frisch berechnete
Zahl ist **2.237%**, was korrekt auf **2.2%** rundet, nicht auf 2.3%. Das ist derselbe gerundete Wert
wie FR bei < 100 EUR (2.291% → 2.3%) — starker Hinweis, dass im Claim/in der Tabelle die < 100-EUR-
Zeile versehentlich in die < 2-EUR-Zeile für FR dupliziert wurde. Alle anderen Zellen (DE, IT, ES bei
beiden Schwellen; FR bei < 100 EUR) matchen exakt.

**Status H2: SUPPORTS_WITH_LIMITS.**
scope_limit: Die < 100-EUR-Tabelle (inkl. Wilson-CI FR) sowie die Kernaussagen ("6–15x", "fifteen
times [...] Italy's 0.9%", "all Fisher p < 0.001") sind exakt gedeckt. Ein Tabellenwert
(FR, < 2 EUR = 2.3%) ist numerisch falsch — korrekt wäre 2.2% (Differenz 0,05 Prozentpunkte,
über reine Rundungstoleranz hinaus). Das ändert an der Gesamtaussage (DE-Rate 6–15x höher als jeder
Komparator) nichts, da FR bei < 2 EUR mit dem korrigierten Wert (2.2%) das Verhältnis DE/FR nur
geringfügig auf 6.27x statt 6.18x verschiebt — weiterhin innerhalb "6–15x".

## 3. Kanal-Frage

| Zahl im Claim | Konsumierte Felder | Denominator | Kanal-Abhängigkeit |
|---|---|---|---|
| DE n=115.494 | Zeilenzahl DE-Parquet | — | Lot-Ebene (`ID_LOT`), nicht Notice-Ebene: 11.017 doppelte `ID_NOTICE_CAN` in DE (mehrere Lots/Notice). Konsistent für alle 4 Länder (FR: 115.118, IT: 4.426, ES: 4.283 Duplikate) — kein länderspezifischer Bias. |
| n < 100 / n < 2 | `VALUE_EURO` | Gesamt-Records (`compute_placeholder_rate`) | Bestätigt: Skript nutzt `n_placeholder/total`, NICHT `/n_nonnull`. Non-null-Denominator hätte andere Zahlen ergeben (z. B. DE 16,5% statt 13,8% bei < 100 EUR — genau der Unterschied, den H1 als Zusatzzahl explizit ausweist). |
| DE-clean vs. DE-raw | — | — | **Identisch** in n, n_nonnull, n<100, n<2, YEAR-Verteilung. Einziger struktureller Unterschied: `data_source`-Spalte (76 statt 75 Spalten) in der Clean-Version — reines Metadaten-Add, keine Zeilen gefiltert/dedupliziert. Für diese Kennzahlen ist "clean" und "raw" bei DE also austauschbar. |
| FR/IT/ES | — | — | Nur Raw-Parquets vorhanden (kein `_clean`-Pendant) — für den Ländervergleich also zwangsläufig Raw-Daten, wie im Claim-Kontext auch beabsichtigt (Vergleichsbasis identisch: alle vier Länder ungefiltert außer Land+CPV45). |
| ID_TYPE (CAN vs. Modification) | `ID_TYPE` | — | Alle Länder mischen ID_TYPE 3 (CAN) mit 6 (Modification) unverändert in der Zeilenzahl (DE: 91,8%/8,0%; FR/IT/ES ähnlich anteilig). Keine ID_TYPE-Filterung angewandt — Vergleichsbasis ist also über alle vier Länder konsistent "ungefiltert", nicht nur DE-spezifisch kontaminiert. |
| Währung | `VALUE_EURO` | — | Keine `CURRENCY`-Spalte im Datensatz; `VALUE_EURO` ist bereits die TED-seitig umgerechnete Eurogröße. Umrechnungsmethodik selbst nicht im Skript-/Datenscope prüfbar (liegt vor der TED-CSV-Extraktion) — hierzu NOT_ENOUGH_INFO, aber irrelevant für die hier geprüften Zählungen, da alle vier Länder dieselbe Spalte/Konvention nutzen. |
| Jahr-Filter | `YEAR` | — | DE 2018–2023 identisch in raw/clean. FR/IT/ES ebenfalls 2018–2023 (aus denselben Rohdateien `ted_cpv45_{land}_2018_2023.parquet`) — kein asymmetrischer Jahresfilter zwischen Ländern. |

**Fazit Kanal:** Keine der geprüften Zahlen hängt von einer versteckten Dedup-, Lot/Notice- oder
Währungs-Sonderregel ab, die zwischen DE und den Vergleichsländern unterschiedlich wirkt. Die einzige
denominator-relevante Design-Entscheidung (Gesamt-Records statt non-null) ist im Skript explizit so
kodiert und wird in H1 durch die explizite Doppelangabe (13,8%/16,5%) transparent gemacht. Die
identifizierte FR-<2EUR-Abweichung ist ein isolierter Tabellenwert-Fehler, kein Kanal-/Methodikfehler.

## Zusammenfassung Status

- **H1: SUPPORTS_EXACT**
- **H2: SUPPORTS_WITH_LIMITS** — scope_limit: FR-Tabellenwert bei < 2 EUR ist 2.2%, nicht die im
  Claim genannten 2.3% (vermutlich Duplikat der < 100-EUR-Zeile); alle übrigen Zahlen, Ratios,
  Wilson-CI und Fisher-p-Werte exakt/konsistent bestätigt.
