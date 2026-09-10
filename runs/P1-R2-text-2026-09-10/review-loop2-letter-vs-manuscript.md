# Abgleich-Review: Response-to-Reviewers-R2 vs. draft.md (Loop 2)

Geprüft: `paper/submission/response-to-reviewers-R2.md` gegen `paper/draft.md`
(Arbeitsstand, unstaged modifiziert) und `paper/submission/reviewer-reports-DAP-2026-0083-R1.md`.
Branch `revision/paper1-minor-r2`.

## Tabelle: Zusage/Zahl vs. Manuskript

| Letter-Stelle | Zusage/Zahl | Manuskript-Fundstelle | Status | Fix |
|---|---|---|---|---|
| R1 | "Common Procurement Vocabulary (CPV)" und "Datenservice Öffentlicher Einkauf (DÖE)" expandiert bei Erstnennung im Abstract | Abstract Z.19: beide Termini voll ausgeschrieben | MATCH | — |
| R1 | Alle Abkürzungen (TED, CPV, DÖE, eForms, CRI, ECA, OPE, CAN, IS, XML) bei Erstnennung geprüft/definiert; CRI konsistent | TED §1 Z.29 ("Tenders Electronic Daily (TED)"); CRI §1 Z.31; IS §2 Z.57 ("information systems (IS)"); OPE/NIC/NOC/RES §3.1 Z.72; CAN §3.1 Z.70 ("contract award notices (CANs)") | MATCH (mit Einschränkung ECA/XML, s. u.) | — |
| R1 | "ECA" bei Erstnennung definiert | §1 Z.31/35: "European Court of Auditors (ECA, 2023)" — ECA erscheint NUR als Zitat-Schlüssel "(ECA, 2023)", nie als Fließtext-Kürzel; volle Bezeichnung wird an beiden Stellen ausgeschrieben | MATCH (schwach) | Kein Fix nötig — ECA wird faktisch nie bar verwendet, daher ist "Definition" gegenstandslos, aber auch keine Verletzung |
| R1 | Zwei neue Abkürzungen κ (Cohen's kappa) und OJS bei Erstnennung definiert | OJS: §4.8 Z.216 "Official Journal Supplement (OJS)" — vollständig ausgeschrieben. κ: §4.8 Z.216 nur "Cohen's κ = 0.909"/Table-14-Caption Z.582 "Cohen's κ" — das Wort "kappa" wird NIRGENDS ausgeschrieben | ABWEICHUNG (LOW) | "Cohen's kappa (κ)" bei Erstnennung in §4.8 oder Table-14-Caption ausschreiben |
| R1 | Location "Abstract; §1–§4" | κ/OJS-Definitionen liegen in §4.8, also innerhalb §1–§4 | MATCH | — |
| R3.1a | Wörtliches Zitat: "not an empirical discovery but an analytic consequence of the indicator's definition" | §4.6 Z.184, exaktes Zitat vorhanden | MATCH | — |
| R3.1a | "The previous wording ('the dominant driver') has been removed" | grep bestätigt: "dominant driver" kommt im gesamten draft.md nicht mehr vor | MATCH | — |
| R3.1a | Change-Ort "§4.6 ¶2 (rewritten)" | Korrekt, betroffener Absatz beginnt Z.184 | MATCH | — |
| R3.1b | "5 remain in the top 50, 14 in the top 100, and 38 in the top 500 and in the top 1% ... median rank percentile 99.84" | §4.6 Z.184 und Table 9 Z.525: identische Zahlen (5/14/38, rank ≤936, 99.84) | MATCH | — |
| R3.1b | Permutationstest: "5 in the value-free top 50 against a null mean of 5.6 [2, 10]; median percentile 99.84 against 99.80 [99.73, 99.87]" | §4.6 Z.186: identische Werte plus zusätzliche p-Werte (p=0.97, p=0.56, p=0.37) und 38-in-top-1%-Vergleich (39.9 [35,44]) — Manuskript ist detaillierter, nicht widersprüchlich | MATCH | — |
| R3.1b | Self-correction: alte "1 of 46"-Zahl beruhte auf sechs-Indikator-Komposit, das ind_6 (noch wertabhängig in v1.1) enthielt, "lies below the record's own process mean for 41 of the 46 records" | §4.6 Z.184 und Table 9 Z.525: identische Korrektur-Formulierung und Zahl (41 von 46) | MATCH | — |
| R3.1b | Change-Ort "§4.6 ¶2–3; Table 9 caption and leave-one-out note" | Table-9-Caption Z.513 und Leave-one-out-Notiz Z.525 tragen beide die neue Fünf-Indikator-Zahl | MATCH | — |
| R3.1c | "§3.3 now states that equal weighting is adopted as a convention (Fazekas and Kocsis, 2020, describe the CRI as 'a simple arithmetic average of its components')" | §3.3 Z.82, wörtliches Zitat identisch übernommen | MATCH | — |
| R3.1c | Neue §4.9 mit Table 15, vier Spezifikationen (a)-(d) | §4.9 Z.222–226, Table 15 Z.606–617 vorhanden, vier Varianten exakt wie im Letter beschrieben | MATCH | — |
| R3.1c | "ρ = 0.901 ... top-1% overlap 63%" (Variante ohne ind_5) | §4.9 Z.224 und Table 15 Z.610: ρ=0.901, top-1%-overlap 63.1% (gerundet 63%) | MATCH | — |
| R3.1c | "ind_5 has low rank correlation with the process composite (ρ = 0.028)" | §4.9 Z.224 / Table-15-Notiz Z.617: identisch ρ=0.028 | MATCH | — |
| R3.1c | "the strictly highest single indicator for 6.5% of top-1% records" | §4.9 Z.224 und Table-15-Notiz Z.617: 6.5% (Letter nennt keine 5.4%-Ergänzung, Manuskript fügt "5.4% in der Population" hinzu — Ergänzung, kein Widerspruch) | MATCH | — |
| R3.1c | Neue Limitation "Composite weighting" in §5.5 | §5.5 Z.286, Überschrift und Inhalt vorhanden | MATCH | — |
| R3.1c | Neuer Bullet in §5.3 "Value-dependent indicators are a distinct measurement class" | §5.3 Z.254, Formulierung entspricht Letter-Zusammenfassung | MATCH | — |
| R3.2a | Zahl konsistent "the framework shares three core process indicators plus contract modification" in §4.7 und §4.8 | §4.7 Z.198 und §4.8 Z.208: identische Formulierung "three ... plus contract modification" an beiden Stellen | MATCH | — |
| R3.2a | Table 12–13 captions "wording aligned" | Table-12-Caption Z.558 neutral; Table-13-Caption Z.570 spricht von "four core process indicators" (bezieht sich auf die 4 ORIGINALEN, ungemergten CRI-Komponenten der Proxy-Konstruktion, nicht auf die "drei plus eins" des Frameworks) | ABWEICHUNG (LOW, Leserverwirrung) | Table-13-Caption könnte einen Klammerzusatz erhalten, der klarstellt, dass "vier" sich auf die ungemergten CRI-Originalkomponenten bezieht, nicht auf die im Framework geteilten drei Prozessindikatoren |
| R3.2b | "three-indicator core correlates with the proxy at ρ = 0.967" | §4.8 Z.214: identisch ρ=0.967, n=97,406 | MATCH | — |
| R3.2b | Shapley: "repeat winner (ind_4) as the largest driver (−0.167) and price anomaly (ind_5) as the second-largest (−0.059)... contract splitting and contract amendments negligible" | §4.8 Z.214: identische Werte (−0.167, −0.059, −0.002, +0.009) plus Zusatz zu Top-5%-Overlap (−0.070) | MATCH | — |
| R3.2b | Paragraph "Where the added value lies" mit Kernaussage "framework is not offered as an improvement on the CRI; it is the vehicle for the audit" | §4.8 Z.220, wortnah identisch | MATCH | — |
| R3.2b | "The reviewer's observation that the circularity and cascade issues become central if the contribution rests on ind_5 and ind_6 is accepted" | Im Manuskript selbst nicht als expliziter Satz reproduziert (das ist Letter-Text), aber inhaltlich in §4.8/§6 umgesetzt (Audit statt Indikatoren als Beitrag) | MATCH (Letter-Aussage referenziert eigene Reformulierung, keine Manuskript-Wörtlichkeit erwartet) | — |
| R3.2c | "linking 96,814 of the 98,563 framework notices (98.2%)" | §4.8 Z.216: identisch, plus Zusatzdetail (90.3% in 2018 bis 99.9% in 2022–2023) | MATCH | — |
| R3.2c | "single-bidder (κ = 0.909) and procedure-type (κ = 0.933)... call-for-tender flag (κ = 0.440; OpenTender flags 3,395 notices)... decision-period (ρ ≈ −0.03)" | §4.8 Z.216 und Table 14 Panel A Z.584-589: 0.909, 0.933, 0.440, 3395 identisch; ρ Text "−0.03" vs. Tabellenwert "−0.036" (Rundungsdifferenz) | MATCH (Rundung beachten) | Optional: Text auf "−0.036" statt "−0.03" präzisieren, um Text/Tabelle exakt gleichlautend zu machen |
| R3.2c | "index level ... not comparable (ρ = 0.25–0.34)" | Table 14 Panel B Z.593-597: ρ 0.341/0.278/0.254 → Bereich 0.254–0.341, Letter rundet auf 0.25–0.34 | MATCH | — |
| R3.2c | "final price is empty in 97.8% of cases, never equals the TED value and is never below 100 EUR ... value-missing flag ... 96.5% ... 1.4% ... 89.8%" | §4.8 Z.218 und Table 14 Panel C Z.599-602: alle Zahlen identisch | MATCH | — |
| R3.2c | "2,917 award references in its 2023 export use an identifier format outside the OJS pattern" | §5.5 Z.284: identisch | MATCH | — |
| AE | CRediT-Format, 12 Terms, "Term: Initials", alle "Lead" | Author Contributions Z.656: genau 12 Terms im Format "Term: S.M.", Zusatz "all roles Lead" — deckt sich mit Decision-Mail-Vorgabe (Reviewer-Report Z.5: "12 terms ... all Lead") | MATCH | — |
| Self-correction 1 | Location "§4.6 ¶2; Table 9" | bestätigt | MATCH | — |
| Self-correction 2 | "exposure now scoped to analyses that use the TED CSV value fields directly" | §5.5 Z.284: nahezu wörtlich "The exposure documented here applies to analyses that compute value-dependent measures directly from the TED CSV value fields" | MATCH | — |
| Self-correction 2 | Location "§4.8; §5.5; §6" | §4.8 Z.218, §5.5 Z.284, §6 Z.306 — alle drei enthalten die korrigierte Aussage | MATCH | — |
| Citation correction | "Red flags in public procurement: A guide to using data to detect and mitigate risks" (2024-Titel + URL) | References Z.350: exakt dieser Titel und die 2024er-PDF-URL | MATCH | — |

## Wortzählung (eigene Nachzählung per Skript, whitespace-split)

- **Body §1–§6** (Introduction bis Ende Conclusion, ohne References/Appendices/Tabellen): **12.639 Wörter**.
  Letter behauptet "≈10.760 → ≈12.630" — Differenz 9 Wörter, im Rahmen von "approximately". **MATCH.**
- **Abstract** (reine Absatzzeile, ohne "## Abstract"-Header): **250 Wörter** exakt am Limit.
  Letter: "The abstract remains within the 250-word limit." Bei einem Limit "≤250" trifft das exakt zu,
  aber ohne jede Marge. **MATCH, aber Null-Puffer — Risiko bei künftigen Kleinst-Edits.**
- **Policy Significance Statement** (Inhalt ohne Label "Policy Significance Statement:"): **118 Wörter**.
  Letter: "the Policy Significance Statement within 120 words." **MATCH** (deckt sich mit MEMORY.md-Notiz
  vom 2026-06-09: PSS bereits auf 118 getrimmt).

Hinweis (Housekeeping, kein Letter-Zusage-Fehler): Der Draft-Header (Z.13) trägt noch das veraltete Feld
`**Word Count Target:** 6,000–8,000 (excl. Appendix)` — steht im Widerspruch zum tatsächlichen Body-Umfang
von 12.639 Wörtern und zur eigenen Argumentation des Letters (Journal-Richtwert ≈8.000, als Guideline
bezeichnet). Der Letter macht dazu keine Aussage, aber die Zeile sollte vor Einreichung entfernt oder
aktualisiert werden.

## Unadressierte Reviewer-Sätze

Reviewer-3-Wortlaut (`reviewer-reports-DAP-2026-0083-R1.md`, Z.23 und Z.25) Satz für Satz gegen den
Letter geprüft. Zwei Teilforderungen bleiben unadressiert:

1. **Absatz 1, Beispiel-Satz:** "For instance, a value of 0.01 or 1 EUR in a distribution where typical
   contracts range in the thousands or millions will necessarily yield an extreme z-score (particularly
   in some cases, e.g. Germany, that requires publication of tenders only above a certain threshold)."
   Der Letter (R3.1a-Antwort) adressiert die generelle Inevitabilitäts-Aussage vollständig, geht aber auf
   den Klammerzusatz zu Deutschlands Oberschwellen-Publikationspflicht als verschärfenden Faktor für die
   Extremität der z-Scores nicht explizit ein. Das Manuskript nennt den EU-Schwellenwert (§4.1, Z.132) als
   allgemeinen Fakt, aber nicht als Antwort auf genau diesen Reviewer-Punkt (warum die Schwellenwert-Logik
   die z-Score-Extremität zusätzlich verstärkt, jenseits der reinen Formel-Mechanik).

2. **Absatz 2, expliziter Doppel-Begriff:** "Without convergent or discriminant validity evidence
   against an external benchmark, the reader cannot determine whether the framework improves upon, merely
   replicates, or potentially degrades the measurement quality of the established CRI..." Der Letter und
   §4.8/Table 14 liefern ausführlich convergent validity (komponentenweise Übereinstimmung mit
   OpenTender.eu, κ-/ρ-Werte). Der Begriff "discriminant validity" kommt weder im Letter noch im
   Manuskript irgendwo vor — es gibt keine Analyse, die zeigt, dass die zusätzlichen Indikatoren (ind_4,
   ind_5, ind_6) etwas messen, das sich von unabhängigen/unverwandten Konstrukten unterscheidet. Diese
   Hälfte der Reviewer-Forderung bleibt unbeantwortet, auch wenn die Gesamtantwort (Shapley-Attribution +
   externes Benchmark) den Geist der Frage weitgehend bedient.

Alle übrigen Sätze/Teilforderungen (Analytic-inevitability-Kritik, Prozessgrund-Alternative,
Zirkularitäts-/Gewichtungsfrage, "only 3 shared", Repeat-Winner-Namensqualität-Abhängigkeit,
Zirkularitäts-/Kaskaden-Zentralität bei ind_5/ind_6-Abhängigkeit, "discuss more candidly") sind im Letter
mit konkreten §-Verweisen und im Manuskript mit entsprechendem Text/Tabellen abgedeckt (s. Tabelle oben).

## Ton

Der Letter ist über weite Strecken vorbildlich konzessiv: "The reviewer is right, and the manuscript now
says so..."; "This alternative reading was tested directly rather than argued against"; "The author
apologises for the imprecision and is grateful that the reviewer's question exposed it."; "The reviewer's
observation ... is accepted." Keine Stelle widerlegt den Reviewer im Sinne von "der Reviewer irrt" — auch
dort, wo eine reviewer-vorgeschlagene Lesart nur teilweise bestätigt wird (R3.1b: Permutationstest zeigt
"kann weder bestätigt noch widerlegt werden"), bleibt der Ton sachlich-methodisch statt abwehrend.

Eine Stelle mit leichtem Framing-Risiko: Am Ende der R3.2c-Antwort (Z.102) heißt es zur zweiten
Selbstkorrektur: "The author considers this correction a strengthening of the paper's thesis—the
fabricated value disappears rather than propagates, and its only trace is a transparency flag—but reports
it as a correction of the previous claim." Das ist inhaltlich vertretbar und wird korrekt als Korrektur
deklariert, liest sich aber als "Silberstreifen"-Umdeutung eines eigenen Fehlers. Kein belehrender oder
den Reviewer widerlegender Ton, aber eine Stelle, an der ein strengerer Editor nachfragen könnte, ob die
positive Umdeutung nötig ist neben der reinen Korrektur-Meldung.

Keine weiteren belehrenden, herablassenden oder den Reviewer explizit widerlegenden Passagen gefunden.

## Zusammenfassung

Von den geprüften ca. 35 Einzelzusagen/Zahlen im Letter: **33 MATCH**, **2 ABWEICHUNG (beide LOW-severity,
kein Blocker)**:
1. κ ("Cohen's kappa") wird nie als Wort ausgeschrieben, obwohl der Letter das als "defined where it
   first appears" behauptet.
2. Table-13-Caption "four core process indicators" kann mit der "three core process indicators plus
   contract modification"-Sprache aus §4.7/§4.8 verwechselt werden (unterschiedliche Bezugsgrößen, aber
   gleicher Zahlenraum "drei" vs. "vier").

Zwei Teilforderungen aus dem Reviewer-3-Wortlaut bleiben unadressiert (Schwellenwert-Verstärkungs-Beispiel;
"discriminant validity" explizit). Wordcounts (Body, Abstract, PSS) bestätigen die Letter-Angaben; das
Abstract liegt exakt auf dem 250-Wort-Limit ohne Puffer. Ton ist durchgehend konzessiv, keine defensiven
oder belehrenden Passagen außer einer milden "Silberstreifen"-Formulierung bei der zweiten
Selbstkorrektur.
