# VERIFY V5 — DÖE 6-Monats-Fenster (H6a–H6d)

Unabhängiger Claim-Checker (paper-cos VERIFY, STRICT). Keine Manuskript-/Letter-/Review-Dateien
gelesen. Datenbasis: `data/raw/doe/doe_{YYYY-MM}.csv.zip` für exakt die sechs Monate
**2023-11, 2024-01, 2024-03, 2024-06, 2024-09, 2024-12** (nicht die vollen 14 Exporte).
Parser: `scripts/analysis/doe_crosscheck.py` (`parse_doe_zip`, `filter_cpv45_notices`,
`compute_doe_placeholder_stats`, `compute_cpv_sector_comparison`, `compute_sector_independence`,
`_wilson_ci`) — für H6c direkt die Library-Funktionen aufgerufen (nicht nur Logik nachgebaut),
Ergebnis stimmt 1:1 mit einer unabhängig nachgebauten Handrechnung überein.

Python 3.14, pandas/scipy/csv-Standardbibliothek. Kein Zeilenzähler aufgerundet.

## Kanal (Feldsemantik, Granularität, Dubletten)

| Frage | Befund |
|---|---|
| Welches Feld trägt den Wert? | `noticeResult.csv` -> Spalte `noticeValue` (String, Notice-Ebene, EIN Wert pro Vergabeergebnis), Währung in `noticeValueCurrency`. NICHT Lot-/Tender-Ebene (`tender.csv`/`tenderValue` existiert separat, wird von den Claims/Skript nicht verwendet). |
| Zählgranularität | Eine Zeile = ein Notice-Result (Join `noticeIdentifier` zwischen `notice.csv`/`classification.csv`/`noticeResult.csv`). Innerhalb eines Monats praktisch dublettenfrei: 0 Dubletten in 3 von 6 Monaten, genau 1 Dubletten-ID je in 2024-06/09/12 (vernachlässigbar). |
| Kritische NULL-Semantik | Zwei verschiedene "NULL"-Konzepte im Umlauf. (a) Alle CPV-45-Notices, die noch KEINE Zeile in `noticeResult.csv` haben (z. B. noch offene Verfahren, formType=competition) — das sind die meisten CPV-45-Notices. (b) Notices, die EINE `noticeResult`-Zeile haben, deren `noticeValue`-Feld aber leer/nicht parsebar ist. Die Claims H6a/H6b zählen NULL nach Definition (b), nicht (a). Das ist notwendig, um die berichteten Zahlen zu reproduzieren (siehe H6b: mit Wert + NULL je Monat = exakt die Anzahl tatsächlich vorhandener `noticeResult`-Zeilen, nicht die Gesamtzahl der CPV-45-Notices). |
| Dubletten über Monate | 42 Notice-IDs (alle Form-Typen) erscheinen in mehr als einem der 6 `notice.csv`-Exporte (Republikation/Versionierung über Monatsgrenzen). Davon sind 17 CPV-45-klassifiziert -> Excess von 17 in einer naiven Monats-Summe der CPV-45-Gesamtzahl (65.823 Summe-pro-Monat vs. 65.806 deduplizierte Union). KEINE dieser 17 doppelten CPV-45-Notices hat in mehr als einem Monat einen parsebaren `noticeValue` — with_value/placeholder sind also NICHT durch Cross-Month-Dubletten verzerrt; nur die rohe Notice-Gesamtzahl trägt bei naiver Summierung ~0,03 % Doppelzählung. |
| Währung | Nahezu ausschließlich EUR. Über alle 6 Monate/alle CPV-Codes gibt es nur 2 Nicht-EUR-Zeilen (1 USD, 1 CHF) in `noticeResult.csv` — keine davon ist CPV-45. Für alle H6a/H6b/H6d-Platzhalterwerte (447 bzw. 516) ist die Währung durchgehend EUR bestätigt. |
| Daten-Anomalie | Eine Notice (id beginnend e4bc5dd6, 2024-03, formType=result, noticeType=can-standard, CPV45) hat KEINE Zeile in `noticeResult.csv` dieses Monats — trotz formType=result. Wird sie aus dem H6a-Nenner ausgeschlossen (konsistent mit NULL-Definition b), reproduziert sich der Claim exakt (14.842 statt 14.843, NULL 10.568 statt 10.569). |
| H6c-Nenner-Kaveat | `compute_cpv_sector_comparison` weist jede Notice GENAU EINER CPV-Division zu (die zuletzt geparste `classification.csv`-Zeile "gewinnt" pro Notice — kein kanonisches "main"-Feld). Dadurch ist CPV-45s "N" in H6c (65.779) kleiner als die CPV-45-Gesamtzahl aus H6a/H6b (65.823 bzw. 65.806 dedupliziert), weil Multi-Lot-Notices mit gemischten CPV-Codes teils in eine andere Division rutschen. Methodische Eigenschaft des bestehenden Skripts (kein von mir eingeführter Fehler), ändert die Kern-Aussage aber nicht. |

## H6a — formType=result AND noticeType=can-standard, CPV45, 6 Monate gepoolt

Nachrechnung je Monat (target = CPV45 ∩ formType=result ∩ noticeType=can-standard):

| Monat | Notices (Ziel-Filter) | mit Wert | NULL | Platzhalter |
|---|---:|---:|---:|---:|
| 2023-11 | 1.815 | 411 | 1.404 | 7 |
| 2024-01 | 2.068 | 604 | 1.464 | 51 |
| 2024-03 | 2.514 (2.513 nach Anomalie-Ausschluss) | 599 | 1.914 | 31 |
| 2024-06 | 3.161 | 691 | 2.470 | 79 |
| 2024-09 | 2.644 | 846 | 1.798 | 117 |
| 2024-12 | 2.641 | 1.123 | 1.518 | 162 |
| Total | 14.842 (nach Ausschluss der 1 Anomalie-Notice ohne noticeResult-Zeile) | 4.274 | 10.568 | 447 |

- Gesamt-Records 14.842: EXAKT (Claim: 14.842) — nur unter der oben beschriebenen NULL-Definition (b) reproduzierbar; naiv (Notice ohne Result-Zeile = NULL) ergäbe 14.843/10.569.
- mit Wert 4.274 (28,8 %): EXAKT. 4.274/14.842 = 28,7968 % -> rundet auf 28,8 %. Match.
- NULL 10.568: EXAKT (nach Anomalie-Ausschluss).
- Platzhalter 447 = 10,5 % der Records mit Wert: 447/4.274 = 10,4586 % -> rundet auf 10,5 %. EXAKT.
- Wilson 95 % CI: Claim [9,7 %, 11,4 %] — Nachrechnung [9,58 %, 11,41 %]. ABWEICHUNG auf der Untergrenze (~0,12 Prozentpunkte), Obergrenze passt. Unabhängig zweifach geprüft: (1) `_wilson_ci()` aus `doe_crosscheck.py` direkt aufgerufen, (2) manuelle Neuherleitung der Standard-Wilson-Score-Formel mit `scipy.stats.norm`. Beide liefern exakt [9,5764 %, 11,4118 %]. 9,5764 % rundet auf 9,6 %, nicht auf 9,7 % — die Abweichung ist kein Rundungsartefakt, sondern eine echte Diskrepanz von rund 0,1–0,15 Prozentpunkten auf der Untergrenze. Mit denselben Inputs (n=447 Erfolge, N=4.274 Versuche, alpha=0,05, unkorrigiert) lässt sich [9,7 %, 11,4 %] nicht reproduzieren.

Status H6a: SUPPORTS_WITH_LIMITS — alle Zählwerte (Records/mit Wert/NULL/Platzhalter/10,5 %) exakt bestätigt (scope_limit: NULL-Definition b muss verwendet werden, plus Ausschluss einer Daten-Anomalie-Notice ohne Result-Zeile). Das Wilson-95%-CI weicht auf der Untergrenze ab (Claim 9,7 % vs. nachgerechnet 9,58 %) und konnte mit Standard-Wilson-Formel nicht reproduziert werden.

## H6b — ALLE Notice-Typen gepoolt, CPV45, 6 Monate

| Monat | CPV-45-Notices | mit Wert | NULL (Def. b) | Platzhalter |
|---|---:|---:|---:|---:|
| 2023-11 | 8.943 | 419 | 1.759 | 7 |
| 2024-01 | 10.018 | 659 | 2.116 | 53 |
| 2024-03 | 13.308 | 700 | 2.561 | 49 |
| 2024-06 | 12.688 | 816 | 3.052 | 97 |
| 2024-09 | 10.879 | 1.004 | 2.423 | 136 |
| 2024-12 | 9.987 | 1.211 | 1.904 | 174 |
| Total | 65.823 | 4.809 | 13.815 | 516 |

Jede Zelle wurde einzeln nachgerechnet und stimmt EXAKT mit dem Claim überein (inkl. aller sechs Monatszeilen und der Totalzeile). PH-Rate = 516/4.809 = 10,7299 % -> rundet auf 10,7 % — EXAKT.

Hinweis zur Konsistenzprüfung: "mit Wert + NULL" je Monat entspricht exakt der Anzahl tatsächlich vorhandener `noticeResult`-Zeilen für CPV-45-Notices dieses Monats (z. B. 2023-11: 419+1.759=2.178 = Anzahl Result-Zeilen). Bestätigt NULL-Definition (b) als korrekte Interpretation.

Status H6b: SUPPORTS_EXACT.

## H6c — Alle Notice-Typen gepoolt, alle CPV-Divisionen (2-stellig), min. N=50

Direkter Aufruf von `compute_cpv_sector_comparison(datasets, min_notices=50, alpha=0.05)` und
`compute_sector_independence(...)` aus dem Original-Skript (nicht nur nachgebaut) — Ergebnis
identisch zu einer unabhängig von Hand nachgebauten Parallelrechnung.

- Divisionen mit N >= 50: 42 — EXAKT (Claim: 42).
- CPV 45 (Bauarbeiten): N=65.779, mit Wert=4.807, Platzhalter=516, PH-Rate=10,73 %, Rang 38 von 42 (absteigend nach PH-Rate sortiert) — EXAKT (Claim: Rang 38 von 42).
- "Rang 38 von 42 heißt 4 Divisionen niedriger": Ränge 39–42 (Land-/Forstwirtschaft 9,90 %, Sicherheitsausrüstung 8,70 %, Chemische Erzeugnisse 6,25 %, CPV 03 0,00 %) haben eine niedrigere PH-Rate als CPV 45 -> genau 4 Divisionen sind niedriger. Bestätigt.
- Klarstellung zu "zweitniedrigste": CPV 45 ist NICHT die zweitniedrigste Division. Von unten gezählt (42 minus 38 plus 1 = 5) ist CPV 45 die FÜNFTNIEDRIGSTE von 42. Die zweitniedrigste wäre Rang 41 (Chemische Erzeugnisse, 6,25 %). Sollte "zweitniedrigste" irgendwo im Manuskript stehen, ist das falsch und muss korrigiert werden.
- Chi²-Test über die 42 Divisionen: df = 41 — EXAKT (Claim: df=41; entspricht n_divisions-1). Zusätzlich (nicht im Claim gefordert, zur Vollständigkeit): chi2=1451,17, p ungefähr 8,81e-278, Cramers V=0,362.

Kaveat (siehe Kanal-Abschnitt): Die CPV-45-Notice-Zahl in dieser Division-Tabelle (65.779) weicht leicht von der CPV-45-Gesamtzahl in H6a/H6b (65.823 bzw. 65.806 dedupliziert) ab, weil die Division-Zuordnung pro Notice nicht kanonisch (main-Code), sondern "letzte geparste Klassifikationszeile" ist. Ändert die Rang-38-von-42-Aussage nicht (PH-Rate 10,73 % liegt weit von Nachbar-Rängen 9,90 %/22,13 % entfernt).

Status H6c: SUPPORTS_EXACT (mit der Korrektur, dass CPV 45 die fünft-, nicht zweitniedrigste Division ist, falls diese Formulierung andernorts verwendet wird).

## H6d — 0,00-EUR-Variante und Wertbuckets

| Scope | N Platzhalter | 0,00 | 0,01 | 1,00 | sonstige (unter 100, ungleich 0/0,01/1,00) |
|---|---:|---:|---:|---:|---:|
| H6a (result+can-standard, CPV45) | 447 | 168 | 202 | 69 | 8 |
| H6b (alle Notice-Typen, CPV45) | 516 | 210 | 210 | 87 | 9 |

Beide Summen stimmen (447 = 168+202+69+8; 516 = 210+210+87+9). Eine 0,00-EUR-Variante EXISTIERT und ist mit 168 (H6a-Scope) bzw. 210 (H6b-Scope) sogar die häufigste oder gleich-häufigste Bucket-Kategorie — Claim-Behauptung bestätigt. Die "sonstigen" Werte sind reale kleine Beträge, z. B. 10,00; 71,04; 7,79; 22,43; 99,52; 46,27; 16,00; 83,25; 66,85 EUR (alle in EUR, keine Fremdwährungskontamination).

Status H6d: SUPPORTS_EXACT.

## Zusammenfassung

| Claim | Status | Kernbefund |
|---|---|---|
| H6a | SUPPORTS_WITH_LIMITS | Alle Zählwerte (14.842/4.274/10.568/447/10,5 %) exakt reproduziert, aber nur unter NULL-Definition (b) + Ausschluss 1 Anomalie-Notice. Wilson-95%-CI-Untergrenze weicht ab: Claim 9,7 % vs. unabhängig zweifach nachgerechnet 9,58 % — echte Diskrepanz, kein Rundungsfehler. |
| H6b | SUPPORTS_EXACT | Alle 6 Monatszeilen + Total exakt, inkl. PH-Rate 10,7 %. |
| H6c | SUPPORTS_EXACT | 42 Divisionen, Rang 38/42, "4 Divisionen niedriger", df=41 — alles exakt. Klarstellung: CPV 45 ist fünft-, nicht zweitniedrigste Division. |
| H6d | SUPPORTS_EXACT | 0,00/0,01/1,00-Buckets exakt (447=168+202+69+8; 516=210+210+87+9), 0,00-EUR-Variante bestätigt. |

Offener Punkt für den Autor: Die Wilson-CI-Untergrenze in H6a (9,7 % im Claim vs. 9,58 % bei unabhängiger Nachrechnung mit Standard-Wilson-Formel und denselben n=447/N=4.274) sollte vor Einreichung neu geprüft werden — z. B. ob im Originaltext versehentlich eine andere Stichprobe, ein anderes alpha oder eine Bonferroni-Korrektur eingeflossen ist.
