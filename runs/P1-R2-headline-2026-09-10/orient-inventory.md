# Orient-Inventory — P1-R2-headline (Kanal-Pass Headline-Zahlen + Table-14-Umformulierung)

Datum 2026-09-10, Modus STRICT, Block-Modus (verify-only auf Bestandsclaims + 2 kleine Textaenderungen).
Ausloeser: simulierte R3-Akzeptanz-Linse (`runs/P1-R2-text-2026-09-10/review-final-r3-acceptance-lens.md`, Part 2):
"the pattern that produced both corrections is the paper's own thesis applied to itself" — Bitte um einen weiteren
adversarialen Pass ueber die anderen Headline-Zahlen; und "absent for one (decision period)" in Table-14-Caption laedt
zur Degradations-Lesart ein. Stefan-Freigabe 2026-09-10: Massnahmen 1 + 2A.

## Was schon existiert (nicht duplizieren)
- R1 (Juni): `runs/P1-final-lenses-2026-06-09/review-codex-consistency.md` prueft Text↔Text-Konsistenz der 42 %/92 %-Zahlen
  ueber Sektionen — NICHT die Ableitungskette und NICHT die Kanal-Frage.
- R2 (Sept.): `runs/P1-R2-text-2026-09-10/claim-ledger.md` (27 C-Claims) + `verify-draft-nc-ledger.md` (25 NC) decken nur
  die NEUEN Cluster-B/C-Claims; 46/50 ist dort als C-Claim (b11) geprueft, 1/46→5/46 korrigiert.
- `docs/review/2026-06-04-top50-indicator-breakdown.json` hat `assert_92pct_reproduction`.

## Neue Linse dieses Runs: Kanal-Frage
Beide R2-Selbstkorrekturen waren Kanal-Fehler (ind_6 trug den Platzhalterwert in die "wertfreie" 6er-Zahl; OpenTender-
Ingestion war angenommen, nicht getestet). Pro Headline-Zahl: (a) frisch aus Ableitungsartefakt reproduziert? (b) welche
Eingabefelder konsumiert die Zahl? (c) ist eines davon wertkontaminiert oder nur angenommen? (d) stimmt die Text-
Attribution (welchem Indikatorset/Population wird die Zahl zugeschrieben) mit dem Script ueberein?

## Vorab-Verdacht aus eigener Lesung (NICHT als Verdict werten — Verifier pruefen blind)
- H7 ρ 0,995: `run_random_removal_recompute.py` SIX_INDICATORS = ind_1,2,3,5,6,8 (inkl. ind_5/ind_6, wertabhaengig);
  Text §4.7 Z.196, §4.8 Z.208, §5.5 Z.282, Table-11-Note Z.578 schreiben 0,995 dem "core process"/"process-based core"
  (4 Indikatoren ohne Wert) zu. Moeglicher Attributions-Kanalfehler.
- H3 42 % CEM: `h4_causal.coarsen_variables` matcht auf log_value-Quartile → Platzhalter-Records sitzen im untersten
  Wert-Quartil; der Shift laeuft konstruktionsbedingt ueber den Wert-Kanal. Text §4.5 Z.174 nennt "re-matching", aber
  nicht, dass der Wert selbst Matching-Kovariate ist. Kein Deletion-Kontroll (Random-Removal) fuer H4.

## Claims dieses Runs
H1 13,8 % · H2 6–15× · H3 42 % · H4 46/50 · H5 20/20 · H6 10,5 % DÖE · H7 ρ 0,995 · T1/T2 (2A-Textaenderung §4.8/Table 14).
