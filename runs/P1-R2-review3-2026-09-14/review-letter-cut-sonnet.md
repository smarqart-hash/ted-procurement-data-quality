# Review: Response-Letter Cut (ALT `6a3baea` → NEU `response-to-reviewers-R2.md`)

**Reviewer:** unabhaengiger Sonnet-Reviewer (paper-cos STRICT), separater Akteur
**Scope:** nur die beiden genannten Dateien (ALT/NEU); `paper/draft.md` NICHT gelesen. Zahlen-Cross-Check gegen `claim-ledger.md`/`befund-verifikation.md` nicht noetig — jede Zahl in ALT kommt unveraendert in NEU vor (automatisierter Numeric-Diff, s. Methode unten).

**Methode:** Volltext-Diff (Zeile fuer Zeile) + automatisierte Extraktion aller Zahlen-Tokens (%, ρ=, κ=, n/n, Integer) aus beiden Dateien und Mengenvergleich. Ergebnis: **0 Zahlen nur in ALT, 0 Zahlen nur in NEU** — jede in ALT vorkommende Zahl (inkl. 2.3%→2.2%, 9.7%→9.6%, ρ=0.995, 42%, 46/50 etc.) taucht mindestens einmal in NEU auf, und NEU erfindet keine neue Zahl.

---

## Tabelle

| Pruefpunkt | Status | Beleg (ALT-Zeile → NEU-Zeile) | Fix-Wortlaut |
|---|---|---|---|
| (a) "1 of 46" Korrektur | OK | ALT:34,70–76 → NEU:32,71 | — |
| (a) "existing systems … exposed" Korrektur | OK | ALT:35,104 → NEU:33,101 | — |
| (a) ρ = 0.995 Attribution | OK | ALT:36,126 → NEU:34,123 | — |
| (a) CEM-Kovariate (42%-Zerlegung) | OK | ALT:127 → NEU:124 | — |
| (a) G1 2.3%→2.2% | OK | ALT:129 → NEU:125 | — |
| (a) DÖE CI 9.7%→9.6% | OK | ALT:129 → NEU:125 | — |
| (a) §4.5 "likewise scored 0" Korrektur | OK | ALT:128 → NEU:127 | — |
| (a) §3.3 Herkunft der drei Extensions | OK | ALT:88,128 → NEU:85,127 (auch Summary-Row R3.2a) | — |
| (a) Singleton 9/46 (permutation strata) | OK, fast wortgleich | ALT:128 → NEU:127 | — |
| (a) Figure 1 (drei Pfade, "artifacts"-Label entfernt) | OK | ALT:128,37(Tabelle) → NEU:127,34(Tabelle) | — |
| (a) "safe-to-discard" Korrektur | OK, nahezu wortgleich | ALT:128 → NEU:127 | — |
| (a) Flank 5 (deskriptiv, lead pairs) | OK | ALT:128 → NEU:127 | — |
| (a) Proxy-Reichweite ("reach" des garantierten Effekts / §4.8 proxy-Ergebnis) | OK | ALT:64,94,128 → NEU:61,91,127 | — |
| (a) OCP-Referenz (2016→2024-Titel) | OK | ALT:38,131–133 → NEU:35,129–131 | — |
| (a) Limitation "Composite weighting" | OK | ALT:29(Tabelle),80,84 → NEU:27(Tabelle),77,81 | — |
| (a) Limitation "above-threshold" (R3.1a) | OK | ALT:64 → NEU:61 | — |
| (a) Limitation "keine diskriminante Validitaet" | OK | ALT:102 → NEU:99 | — |
| (a) Limitation OpenTender 2,917 unkeybare Referenzen | OK | ALT:106 → NEU:103 | — |
| (a) R1/R2/R3.1a/b/c/R3.2a/b/c/AE alle beantwortet | OK | Alle 9 Punkte 1:1 strukturell erhalten | — |
| (a) Summary-Table Zeile "Additional verification": Location-Spalte verliert §1, §3.3, §4.6 gegenueber der Summe aus ALTs zwei getrennten Zeilen ("Additional verification" + "Consistency pass") | CONCERN | ALT:36–37(Tabelle) → NEU:34(Tabelle) | In der Summary-Table-Zeile "Additional verification" die Location-Spalte um "§1; §3.3; §4.6" ergaenzen (Inhalt selbst steht im Fliesstext, Zeile 271, nur die Tabellenzelle ist knapper als in ALT) |
| (b) Neue, nicht durch ALT/Evidenz gedeckte Zahl | OK (keine gefunden) | Automatisierter Numeric-Diff: 0 neue Zahlen-Tokens in NEU | — |
| (b) Neue Behauptung/Scope-Erweiterung (Prosa) | OK (keine substanzielle gefunden) | R1-Summary-Zeile "§1–§5; appendices" statt ALT "§1–§4" ist durch ALT-Fliesstext (§5.2-Beispiel Zeile 46) selbst gedeckt, keine neue Behauptung | — |
| (b) "CC BY" statt generisch "licence names" (R1-Antwort) | CONCERN (sehr gering) | ALT:46 "licence names" → NEU:43 "CC BY" | Falls nicht separat verifiziert, auf generisches "licence names" zurueckstellen oder "CC BY" gegen tatsaechlich verwendete Lizenzbezeichnung im Manuskript pruefen |
| (c) Selbstbewertungen entfernt ("candid", "sharpen rather than weaken", "tested directly rather than argued against", "rather than claiming more than the evidence supports") | OK, bestaetigt entfernt | ALT:11,64,73,96,102,104 → NEU: keine Treffer (grep) | — |
| (c) Prozess-Chronik ("second/third/further pass", Abkuerzungslisten, 4pt-Schriftgroesse) | OK, bestaetigt entfernt | ALT:46,128 → NEU:43,127 | — |
| (c) Zusicherung an Reviewer 2 | OK, bestaetigt entfernt | ALT:56 → NEU:53 (nur noch "Thank you.") | — |
| (c) "consistent with the paper's thesis"-Satz nach OpenTender-Ruecknahme | OK, bestaetigt entfernt | ALT:104 → NEU:101 | — |
| (c) Wiederholungen der Retentionszahlen (5/46, 38/46) | OK, bestaetigt entfernt | ALT:70,72 → NEU:67,69 | — |
| (d) Ton: "I" statt "the author" | OK | grep "the author" in NEU: 1 Treffer, und der liegt im Reviewer-Zitat R3.2b (Zeile 89 "The author should discuss more candidly…"), zulaessige Ausnahme | — |
| (d) Signatur "Stefan Marquart" am Briefende | **PROBLEM** | ALT: letzte Zeile "Stefan Marquart" → NEU: fehlt, Datei endet nach dem Dankes-Satz | Letzte Zeile ergaenzen: Leerzeile + "Stefan Marquart" (formales Briefelement, keine Selbstkommentierung — vermutlich versehentlich beim Kuerzen mitentfernt) |
| (e) "three attribution or reporting imprecisions" (ALT) vs. NEU ohne Zahl | OK | ALT:13 ("three … imprecisions") → NEU:11 (keine Zahl genannt) | Keine Aenderung noetig. ALTs eigene "three"-Angabe war bereits intern nicht eindeutig zuordenbar (4 Bullet-Punkte im Additional-verification-Abschnitt: ρ, CEM, Figure-1/Altpassagen, zwei Reporting-Fehler — unklar ob "three" die Bullet-Punkte oder nur ρ+CEM+"reporting errors" zaehlt). NEU umgeht das Problem, indem es die Zahl komplett weglaesst; die 3 Bullet-Punkte (ρ, CEM, "Two reporting errors") + der separate Altpassagen-Absatz spiegeln ALTs eigene Struktur (getrennte Tabellenzeilen "Additional verification" / "Consistency pass") sauber wider. Kein Inkonsistenz-Fehler in NEU. |

---

## Verdict

**PASS-WITH-FIXES**

Substanziell ist der Brief vollstaendig: jede Zahl, jede offengelegte Korrektur, jede Limitation und jede Reviewer-Antwort aus ALT ist in NEU nachweisbar vorhanden (automatisierter Numeric-Diff findet 0 verlorene und 0 neu erfundene Zahlen-Tokens). Alle in Punkt (c) als bewusst entfernbar benannten Elemente (Selbstbewertungen, Prozess-Chronik, R2-Zusicherung, Thesis-Konsistenz-Satz nach der OpenTender-Ruecknahme, Retentionszahlen-Wiederholungen) sind tatsaechlich entfernt und nichts anderes ist "versehentlich mitgegangen". Ton ist durchgaengig "I" (die einzige verbleibende "the author"-Stelle liegt in einem woertlichen Reviewer-Zitat). Punkt (e) ist kein Fehler — NEU loest ALTs eigene Zaehl-Unschaerfe auf, indem es die Zahlenangabe schlicht weglaesst.

Ein Fix ist vor Einreichung noetig: **die Signatur "Stefan Marquart" am Briefende fehlt** in `response-to-reviewers-R2.md` (in ALT vorhanden). Das ist kein Streichungs-Kandidat aus Kategorie (c) (kein Prozess-Kommentar, sondern ein formales Briefelement) und sollte vor Portal-Upload ergaenzt werden — unabhaengig davon, ob die generierte `.docx` die Signatur ueber eine Vorlage separat einfuegt (das war nicht Teil dieses Reviews, `paper/submission/response-to-reviewers-R2.docx` wurde nicht geprueft). Ein zweiter, unkritischer Punkt: die Location-Spalte der Summary-Table-Zeile "Additional verification" ist knapper als die Summe der zwei ALT-Zeilen (fehlt §1/§3.3/§4.6 als Tabellenverweis, obwohl der Inhalt im Fliesstext steht) — kosmetisch, kein Substanzverlust.
