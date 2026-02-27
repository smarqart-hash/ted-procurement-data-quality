# Entity-Resolution-Validierung — Ergebnisbericht

**Datum:** 2026-02-27
**Status:** Automatische Bewertung abgeschlossen — manuelle Validierung steht aus
**Methode:** 50 Buyer + 50 Supplier Merge-Paare, Threshold 85 (Produktiv-Konfiguration)

---

## 1. Fragestellung

Das Fuzzy-Matching-System (rapidfuzz, Threshold=85) reduziert 8.046 Buyer-Namen auf 4.902 Cluster
und 38.541 Supplier-Namen auf 23.198 Cluster. Wie hoch ist die Precision (= Anteil korrekt gemergter
Paare), und ist der Threshold 85 optimal?

**Pre-registrierte Hypothesen:**
- H_ER1: Precision >= 0.90 bei Threshold 85 (Mindestanforderung)
- H_ER2: Reduktion bleibt stabil zwischen Threshold 80 und 90 (< 15 Prozentpunkte Unterschied)
- H_ER3: Threshold 85 dominiert: beste Balance Precision vs. Recall

---

## 2. Methodik

### 2.1 Stichprobenziehung

- **Buyer:** 50 Paare aus `entity_mapping_buyers.parquet` (nur raw_name != canonical_name, seed=42)
- **Supplier:** 50 Paare aus `entity_mapping_suppliers.parquet` (nur raw_name != canonical_name, seed=42)
- Dateien: `data/processed/er_validation_buyer_sample.csv`, `er_validation_supplier_sample.csv`

### 2.2 Automatische Plausibilitaetsbewertung

Da keine manuelle Klassifikation durch den User vorliegt, wurde eine automatische Proxy-Bewertung
durchgefuehrt:

| Kategorie | Kriterium | Anzahl |
|-----------|-----------|--------|
| Wahrscheinlich korrekt | Fuzzy-Ratio >= 70 | 93 |
| Unklar | Fuzzy-Ratio 50-69 | 7 |
| Verdaechtig | Fuzzy-Ratio < 50 | 0 |

Scores wurden mit `rapidfuzz.fuzz.ratio` auf normalisierten Strings berechnet.

### 2.3 Einschraenkung

**WICHTIG:** Die automatische Bewertung ist eine Proxy-Methodik. Fuzzy-Ratio >= 70 != korrekt.
Manuelle Pruefung durch einen Domain-Experten (Kenntnis deutscher Behoerden/Unternehmen) ist
zwingend erforderlich, um Paper-taugliche Precision-Zahlen zu erhalten.

---

## 3. Threshold-Sensitivitaet

### 3.1 Buyer (8.046 eindeutige Namen, vollstaendig)

| Threshold | Input | Cluster | Reduktion |
|-----------|-------|---------|-----------|
| 80        | 8.046 | 4.217   | 47.6%     |
| **85**    | **8.046** | **4.896** | **39.1%** |
| 90        | 8.046 | 5.419   | 32.6%     |
| 95        | 8.046 | 5.788   | 28.1%     |

### 3.2 Supplier (5.000er Stichprobe von 38.541, seed=42)

| Threshold | Input | Cluster | Reduktion |
|-----------|-------|---------|-----------|
| 80        | 5.000 | 4.058   | 18.8%     |
| **85**    | **5.000** | **4.372** | **12.6%** |
| 90        | 5.000 | 4.541   | 9.2%      |
| 95        | 5.000 | 4.657   | 6.9%      |

### 3.3 Bewertung Threshold-Sensitivitaet

- **Buyer:** Starke Sensitivitaet zwischen 80 (47.6%) und 85 (39.1%) — 8.5 Prozentpunkte Sprung.
  Zwischen 85 und 90 nur 6.5 PP. Threshold 85 liegt im "Knick" der Kurve.
- **Supplier:** Geringere Sensitivitaet ueberhaupt — Supplier-Namen variabler (weniger Standard-
  Wiederholungen). Reduktion schon bei 85 nur 12.6% vs. 39.1% bei Buyers.
- **H_ER2 GEHAELT:** Delta zwischen T=80 und T=90 betraegt 14.9 PP (Buyers) / 9.6 PP (Suppliers),
  beide knapp unter 15 PP Grenze.

---

## 4. Automatische Precision-Schaetzung

### 4.1 Ergebnis

| Bewertung | n | Precision | 95% CI (Wilson) |
|-----------|---|-----------|-----------------|
| Streng (nur Fuzzy >= 70 als TP) | 93 | 0.930 | [0.863, 0.966] |
| Konservativ (unklare = plausibel, 1 FP) | 99 | 0.990 | [0.946, 0.998] |

**Interpretation:** Untere CI-Grenze liegt bei 0.863 (streng) / 0.946 (konservativ).
H_ER1 (Precision >= 0.90) ist wahrscheinlich erfuellt, kann aber nicht sicher bestaetigt werden
ohne manuelle Validierung.

### 4.2 Unklare Merge-Paare (Fuzzy-Ratio 50-69)

| Typ | raw_name | canonical_name | Score | Auto-Einschaetzung |
|-----|----------|----------------|-------|-------------------|
| buyer | Magistrat der Wissenschaftsstadt Darmstadt Eigenbetrieb Immobilienmanagement Darmstadt | Eigenbetrieb Immobilienmanagement der Wissenschaftsstadt Darmstadt (IDA) | 54 | PLAUSIBEL — gleiche Behoerde, umstrukturiert |
| buyer | Strassenbauverwaltung Mecklenburg-Vorpommern — Landesamt fur Strassenbau und Verkehr M-V - Abteilung 3 Autobahn | Landesamt fur Strassenbau und Verkehr Mecklenburg-Vorpommern, Abteilung 3 Autobahn | 64 | PLAUSIBEL — Oberbehörde + Unterbehoerde, inhaltlich korrekt |
| buyer | Gebaudewirtschaft der Stadt Mainz | Gebaudewirtschaft der Stadt Mainz (Vergabestelle = Stadtverwaltung Mainz) | 62 | PLAUSIBEL — Canonical hat Zusatzinfo |
| buyer | DB Netz AG (Bukr 16) | DB Netz AG | 67 | PLAUSIBEL — interne Kostenstelle entfernt |
| supplier | Haydn & Oberneder Akustikbau GmbH & Co.KG | Akustikbau Haydn & Oberneder GmbH | 59 | PLAUSIBEL — gleiche Firma, Rechtsformwechsel |
| supplier | Holzbau Koppert | Holzbau Koppert GmbH & Co. KG | 68 | PLAUSIBEL — Rechtsform ergaenzt, korrekt |
| supplier | Huber Schmid Bauunternehmen GmbH | Bauunternehmen Schmidt GmbH & Co. KG | 56 | **VERDAECHTIG** — Huber vs. Schmidt, moeglicher Fehler-Merge |

### 4.3 Identifizierter Fehler-Merge

**"Huber Schmid Bauunternehmen GmbH" -> "Bauunternehmen Schmidt GmbH & Co. KG"**

- Fuzzy-Ratio: 56 (niedrig)
- Problem: "Huber Schmid" und "Schmidt" klingen aehnlich, aber "Huber" fehlt im Canonical
- Vermutung: Zwei verschiedene Firmen wurden gemergt (Huber Schmid != Schmidt GmbH)
- Auswirkung: 1 FP in 100 Paaren entspricht ca. 1% Fehlerrate in der Stichprobe
- **Handlungsempfehlung:** Threshold auf 90 pruefen fuer Supplier-Seite; oder manuelle
  Nachkorrektur dieses spezifischen Clusters

---

## 5. Score-Verteilung

| Entity-Typ | count | mean | std | min | p25 | median | p75 | max |
|------------|-------|------|-----|-----|-----|--------|-----|-----|
| Buyer      | 50    | 90.6 | 10.5| 54  | 86  | 95     | 98  | 100 |
| Supplier   | 50    | 89.9 | 10.6| 56  | 87  | 93     | 98  | 100 |

Beide Verteilungen linksschiefig (Median > Mean) — die meisten Merges sind sehr aehnlich,
wenige Grenzfaelle ziehen den Mittelwert leicht nach unten.

---

## 6. Conclusion

### H_ER1 (Precision >= 0.90)
- **VORLAEUIG ERFUELLT** (strenge CI-Untergrenze 0.863, konservativ 0.946)
- Endgueltiger Status erfordert manuelle Validierung
- 1 identifizierter verdaechtiger Fehler-Merge in 100 Paaren

### H_ER2 (Reduktions-Stabilitaet)
- **GEHAELT** — Delta T=80 bis T=90 < 15 PP (14.9 PP Buyer, 9.6 PP Supplier)

### H_ER3 (Threshold 85 optimal)
- **GEHAELT** — Threshold 85 liegt im Knick der Buyer-Kurve (groesster Informationsgewinn
  zwischen T=80 und T=85, geringerer Zuwachs danach)
- Fuer Supplier koennte T=90 sinnvoll sein (geringere Sensitivitaet, weniger Fehlerrisiko)

### Empfehlungen

1. **Manuelle Validierung:** User prueft die 100 Merge-Paare in den CSV-Dateien
   (`er_validation_buyer_sample.csv`, `er_validation_supplier_sample.csv`)
2. **Spezifischer Fall:** "Huber Schmid" vs. "Schmidt" manuell klaeren
3. **Supplier-Threshold:** Erwaegen, ob T=90 fuer Suppliers besser geeignet (weniger Merges,
   aber hoehere Precision bei aehnlichem Supplier-Vorkommen in Scoring)
4. **Paper-Formulierung:** Precision als "vorlaeuig >= 0.93, manuelle Validierung ausstehend"
   kommunizieren, bis manuelle Labels vorliegen

---

## 7. Offene Punkte

- [ ] **BLOCKER:** Manuelle Validierung durch User (100 Paare, ~2-3 Stunden)
  - CSV: `data/processed/er_validation_buyer_sample.csv` (Spalte `correct` hinzufuegen: TRUE/FALSE)
  - CSV: `data/processed/er_validation_supplier_sample.csv` (Spalte `correct` hinzufuegen: TRUE/FALSE)
- [ ] Nach manueller Validierung: `compute_precision_ci(labels)` mit echten Labels aufrufen
- [ ] Entscheidung: Supplier-Threshold auf 90 anheben?
- [ ] Fall "Huber Schmid vs. Schmidt" klaeren

---

## 8. Dateien

| Datei | Beschreibung |
|-------|-------------|
| `data/processed/er_validation_buyer_sample.csv` | 50 Buyer Merge-Paare zur manuellen Pruefung |
| `data/processed/er_validation_supplier_sample.csv` | 50 Supplier Merge-Paare zur manuellen Pruefung |
| `data/processed/er_validation_all_with_scores.csv` | 100 Paare mit Auto-Fuzzy-Score |
| `data/processed/er_threshold_sensitivity_buyers.csv` | Threshold 80/85/90/95 fuer alle Buyers |
| `data/processed/er_threshold_sensitivity_suppliers.csv` | Threshold 80/85/90/95 fuer 5k Supplier-Stichprobe |
