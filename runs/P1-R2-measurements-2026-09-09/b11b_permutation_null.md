# B1.1b -- Selektionskorrigierter Permutationstest zu B1.1 (DAP-2026-0083.R1)

**Datum:** 2026-09-09
**Anlass:** Codex-Review Befunde 2 + 6: Die 46 Platzhalter-Records aus B1.1 wurden ueber den
7er-Composite selektiert, der die Prozessindikatoren enthaelt. Ihre Prozess-Retention im
wertfreien 5er-Score braucht eine auf dieselbe Selektion konditionierte Nullverteilung, keine
unkonditionierte Basisrate.
**Datenquelle:** `integrity_scores_v1.1.parquet` (pre-filter) + `ted_cpv45_de_2018_2023_clean.parquet`;
Open-Procedure-Universum n = 93,619; Top-N = 50.
**Laufzeit:** 154.1 s fuer 2 x 1,000 Permutationen
(Seed 20260909).

## Design

- **H0:** Der Wertkanal traegt keine Information ueber das Prozessprofil eines Records.
- **Permutierte Einheit:** Tripel `ind_5_price_anomaly`, `ind_6_contract_splitting`, `is_placeholder` wird als Ganzes
  zwischen Records vertauscht, innerhalb von Strata.
- **Fix (nicht permutiert):** Prozessindikatoren `ind_1_single_bidder`, `ind_2_short_deadline`, `ind_3_procedure_transparency`, `ind_4_repeat_winner`, `ind_8_contract_amendments`
  und der daraus gebildete 5er-Score samt Raengen (average-Ties, wie B1.1).
- **Strata:** cpv_div (CPV[:5]) x cohort (Halbjahr aus DT_DISPATCH) x missing_pattern (NaN-Bitmuster ueber ['ind_1_single_bidder', 'ind_2_short_deadline', 'ind_3_procedure_transparency', 'ind_4_repeat_winner', 'ind_8_contract_amendments']).
  91 CPV-Divisionen x 13 Kohorten
  (2017-H2, 2018-H1, 2018-H2, 2019-H1, 2019-H2, 2020-H1, 2020-H2, 2021-H1, 2021-H2, 2022-H1, 2022-H2, 2023-H1, 2023-H2) x 7 Missingness-Muster
  (Reihenfolge ind_1, ind_2, ind_3, ind_4, ind_8; '1' = NaN): `00000`: 74,296, `00010`: 8,663, `11000`: 8,628, `11010`: 1,086, `01000`: 839, `10000`: 55, `01010`: 52.
  **Besetzte Strata: 1,998**; Groesse min 1,
  Median 9, max 867.
  Strata mit < 2 Records bleiben unpermutiert:
  313 Strata = 313 Records
  (davon 9 Platzhalter).
- **Je Permutation:** 7er-Composite = Mittel skipna neu; Top-50 OPE per
  Paper-Methode (sort + head, ID-Tiebreak); darin Records mit permutiertem Platzhalter-Flag;
  fuer diese Anzahl im 5er-Top-50 / Top-500 / Top-1% (Rang <= 936) und
  Median-Perzentil im 5er.
- **p-Werte:** Permutations-p mit +1-Korrektur; zweiseitig = min(1, 2 * min(p(>=), p(<=))).
  Lage = Position des beobachteten Werts relativ zum 2,5-97,5%-Intervall der Null.
- **Zweite Null:** globale Permutation ohne Strata (schwaechere Referenz).
- **Beobachtung:** Identitaets-Permutation durch dieselbe Pipeline. Reproduziert die
  Paper-Top-50 (integrity_index-Selektion) exakt: **JA**
  (Overlap 50/50;
  Platzhalter 46/50).

## Stratifizierte Null (CPV x Halbjahr x Missingness)

| Kenngroesse | beobachtet | Null-Mittel | Null-SD | Null 2,5-97,5% | p(>=) / p(<=) | p zweiseitig | Lage |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Platzhalter in Top-50 (Composite) | 46.00 | 45.45 | 1.51 | [42.00, 48.00] | 0.5155 / 0.7413 | 1.0000 | INNERHALB |
| davon im 5er-Top-50 | 5.00 | 5.62 | 2.07 | [2.00, 10.00] | 0.6903 / 0.4855 | 0.9710 | INNERHALB |
| davon im 5er-Top-500 | 38.00 | 38.89 | 2.64 | [33.98, 44.00] | 0.6963 / 0.4286 | 0.8571 | INNERHALB |
| davon im 5er-Top-1% | 38.00 | 39.93 | 2.44 | [35.00, 44.00] | 0.8482 / 0.2777 | 0.5554 | INNERHALB |
| Anteil im 5er-Top-50 | 0.1087 | 0.1235 | 0.0452 | [0.0426, 0.2128] | 0.6454 / 0.3976 | 0.7952 | INNERHALB |
| Anteil im 5er-Top-500 | 0.8261 | 0.8555 | 0.0492 | [0.7500, 0.9362] | 0.7483 / 0.2877 | 0.5754 | INNERHALB |
| Anteil im 5er-Top-1% | 0.8261 | 0.8784 | 0.0440 | [0.7872, 0.9565] | 0.8871 / 0.1389 | 0.2777 | INNERHALB |
| Median-Perzentil im 5er | 99.84 | 99.80 | 0.03 | [99.73, 99.87] | 0.1838 / 0.8412 | 0.3676 | INNERHALB |

## Globale Null (ohne Strata, Referenz)

| Kenngroesse | beobachtet | Null-Mittel | Null-SD | Null 2,5-97,5% | p(>=) / p(<=) | p zweiseitig | Lage |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Platzhalter in Top-50 (Composite) | 46.00 | 44.96 | 2.14 | [41.00, 49.00] | 0.4356 / 0.7493 | 0.8711 | INNERHALB |
| davon im 5er-Top-50 | 5.00 | 6.53 | 2.29 | [2.00, 11.00] | 0.8122 / 0.3397 | 0.6793 | INNERHALB |
| davon im 5er-Top-500 | 38.00 | 38.19 | 3.00 | [32.00, 44.00] | 0.6014 / 0.5365 | 1.0000 | INNERHALB |
| davon im 5er-Top-1% | 38.00 | 39.38 | 2.85 | [34.00, 45.00] | 0.7522 / 0.3646 | 0.7293 | INNERHALB |
| Anteil im 5er-Top-50 | 0.1087 | 0.1455 | 0.0509 | [0.0444, 0.2553] | 0.7732 / 0.2527 | 0.5055 | INNERHALB |
| Anteil im 5er-Top-500 | 0.8261 | 0.8494 | 0.0502 | [0.7499, 0.9362] | 0.6943 / 0.3367 | 0.6733 | INNERHALB |
| Anteil im 5er-Top-1% | 0.8261 | 0.8758 | 0.0444 | [0.7856, 0.9565] | 0.8761 / 0.1449 | 0.2897 | INNERHALB |
| Median-Perzentil im 5er | 99.84 | 99.80 | 0.04 | [99.72, 99.87] | 0.1648 / 0.8482 | 0.3297 | INNERHALB |

## Platzhalter-Anzahl in den Null-Top-50

- stratifiziert: Mittel 45.45, SD 1.51, Spanne [40, 48], 2,5-97,5% [42, 48] (beobachtet 46)
- global: Mittel 44.96, SD 2.14, Spanne [38, 50], 2,5-97,5% [41, 49] (beobachtet 46)

## Interpretation

davon im 5er-Top-50: beobachtet 5.00 vs. Null 5.62 [2.00, 10.00], p = 0.971 (INNERHALB); davon im 5er-Top-500: beobachtet 38.00 vs. Null 38.89 [33.98, 44.00], p = 0.857 (INNERHALB); davon im 5er-Top-1%: beobachtet 38.00 vs. Null 39.93 [35.00, 44.00], p = 0.555 (INNERHALB); Median-Perzentil im 5er: beobachtet 99.84 vs. Null 99.80 [99.73, 99.87], p = 0.368 (INNERHALB).

Unter dem Null-Mittel liegen: davon im 5er-Top-50, davon im 5er-Top-500, davon im 5er-Top-1%; darueber: Median-Perzentil im 5er.

Alle vier Retentions-Kenngroessen liegen innerhalb des 2,5-97,5%-Intervalls der stratifizierten Null. Die hohe Prozess-Auffaelligkeit der 46 Platzhalter-Records ist damit durch die Konditionierung auf den 7er-Composite erklaert; sie ist kein Merkmal der Platzhalter-Records selbst, sondern das, was der Composite unter H0 ohnehin selektiert.

Die globale (unstratifizierte) Null ist als schwaechere Referenz mitgefuehrt: davon im 5er-Top-50 beobachtet 5.00 vs. Null 6.53 [2.00, 11.00], p = 0.679; davon im 5er-Top-500 beobachtet 38.00 vs. Null 38.19 [32.00, 44.00], p = 1.000; davon im 5er-Top-1% beobachtet 38.00 vs. Null 39.38 [34.00, 45.00], p = 0.729; Median-Perzentil im 5er beobachtet 99.84 vs. Null 99.80 [99.72, 99.87], p = 0.330. Verschiebung der Null-Mittel durch die Stratifizierung (stratifiziert minus global): davon im 5er-Top-50 -0.92; davon im 5er-Top-500 +0.70; davon im 5er-Top-1% +0.55; Median-Perzentil im 5er +0.01. Die Lage-Einordnung ist unter beiden Nullen dieselbe.
