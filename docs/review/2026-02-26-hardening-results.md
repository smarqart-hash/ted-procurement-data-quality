# Statistische Haertung — Ergebnisse

> Datum: 2026-02-26
> Scoring: v1.2.0
> Datenbasis: 98,563 Records

## 1. Monte-Carlo Splitting-Cluster

- **Beobachtet:** 30 Cluster mit <= 1.3% Schwellenwert-Naehe
- **Erwartet (Zufall):** 48.1 (Std: 5.4)
- **Ratio:** 0.62x
- **p-Wert:** 1.0
- **Signifikant (alpha=0.05):** False
- **Signifikant (alpha=0.01):** False

**Interpretation:** Die beobachtete Anzahl Splitting-Cluster liegt NICHT signifikant ueber der Zufallserwartung. Das Finding ist ein Base-Rate-Artefakt.

## 2. Regionale Vergleiche (Bonferroni)

- **National:** Mean=0.2267, Std=0.0843
- **Regionen getestet:** 19
- **Signifikant (Bonferroni, alpha=0.05):** 9
- **Signifikant (BH, alpha=0.05):** 10

| Region | n | Mean | z-Score | p (korrigiert) | Cohen's d | Sig. |
|--------|---|------|---------|----------------|-----------|------|
| Non | 1,524 | 0.2521 | +11.75 | 0.000000 | +0.301 | Ja |
| DE8 | 2,906 | 0.2388 | +7.70 | 0.000000 | +0.143 | Ja |
| DE1 | 13,103 | 0.2360 | +12.57 | 0.000000 | +0.110 | Ja |
| DE3 | 4,450 | 0.2351 | +6.62 | 0.000000 | +0.099 | Ja |
| DED | 7,001 | 0.2330 | +6.17 | 0.000000 | +0.074 | Ja |
| DE6 | 2,961 | 0.2351 | +5.37 | 0.000001 | +0.099 | Ja |
| DEC | 772 | 0.2111 | -5.17 | 0.000005 | -0.186 | Ja |
| DE7 | 6,834 | 0.2233 | -3.43 | 0.011591 | -0.041 | Ja |
| DEA | 14,933 | 0.2291 | +3.41 | 0.012547 | +0.028 | Ja |
| DEG | 2,381 | 0.2310 | +2.47 | 0.257440 | +0.051 | Nein |
| DEB | 3,170 | 0.2299 | +2.10 | 0.682490 | +0.037 | Nein |
| DE5 | 500 | 0.2331 | +1.67 | 1.000000 | +0.075 | Nein |
| DEE | 3,346 | 0.2292 | +1.66 | 1.000000 | +0.029 | Nein |
| DEF | 3,008 | 0.2287 | +1.25 | 1.000000 | +0.023 | Nein |
| DE, | 1,718 | 0.2298 | +1.51 | 1.000000 | +0.037 | Nein |
| DE | 679 | 0.2306 | +1.19 | 1.000000 | +0.046 | Nein |
| DE9 | 6,004 | 0.2281 | +1.24 | 1.000000 | +0.016 | Nein |
| DE4 | 3,534 | 0.2282 | +1.02 | 1.000000 | +0.017 | Nein |
| DE2 | 27,161 | 0.2270 | +0.51 | 1.000000 | +0.003 | Nein |

## 3. Zirkularitaets-Check (Paare ohne ind_4)

- **Original-Paare (mit ind_4):** 214
- **Bereinigte Paare (ohne ind_4):** 157
- **Weggefallen:** 62 (29.0%)

**Interpretation:** 29.0% der Paare waren NUR durch den zirkulaeren Repeat-Winner-Indikator auffaellig.

### Top-10 bereinigte Paare

| Buyer | Supplier | n | Score (clean) | Score (orig) | Delta |
|-------|----------|---|---------------|--------------|-------|
| Deutsches Museum von Meisterwerken der N | Alpha Grundbesitz GmbH & Co. K | 45 | 0.477 | 0.475 | -0.002 |
| Deutsche Bundesbank, Beschaffungszentrum | KAEFER Construction GmbH | 25 | 0.480 | 0.481 | +0.000 |
| Deutsche Bundesbank, Beschaffungszentrum | Augustin Bau GmbH | 21 | 0.490 | 0.479 | -0.011 |
| Deutsche Bundesbank, Beschaffungszentrum | Siemens AG | 19 | 0.477 | 0.490 | +0.013 |
| SBH | Schulbau Hamburg | Otto Wulff Bauunternehmung Gmb | 17 | 0.389 | 0.387 | -0.002 |
| Deutsche Bundesbank, Beschaffungszentrum | PKE Deutschland GmbH | 16 | 0.476 | 0.459 | -0.017 |
| Deutsche Bundesbank, Beschaffungszentrum | Kaefer Construction GmbH | 16 | 0.473 | 0.461 | -0.012 |
| Deutsche Bundesbank, Beschaffungszentrum | Kuhr + Kuhr GmbH | 15 | 0.479 | 0.480 | +0.001 |
| Deutsche Bundesbank, Beschaffungszentrum | Ebert-Bau GmbH | 12 | 0.495 | 0.490 | -0.005 |
| Deutsche Bundesbank, Beschaffungszentrum | KBS Infra GmbH | 11 | 0.490 | 0.486 | -0.003 |
