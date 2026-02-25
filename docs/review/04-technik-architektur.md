# Security & Architektur Review: OSINT Vergabedaten-Analyse

> **Review-Datum:** 25.02.2026
> **Reviewer:** Claude (Security/Architektur)
> **Projekt-Phase:** Pre-Development (Phase 1 noch nicht gestartet)
> **Scope:** 10 Dimensionen (Datenintegritaet bis Dependency Security)

---

## Zusammenfassung

| Severity | Anzahl | Findings |
|----------|--------|----------|
| CRITICAL | 2 | SEC-03, SEC-10 |
| HIGH | 4 | SEC-01, SEC-02, SEC-04, SEC-07 |
| MEDIUM | 3 | SEC-05, SEC-06, SEC-09 |
| LOW | 1 | SEC-08 |

**Gesamtbewertung:** Das Projektdesign ist solide durchdacht (Scope-Definition, DB-Schema, Scoring-Methodik). Die kritischen Luecken liegen in der operativen Security: Supabase-Key-Handling, fehlende Dependency-Locks und unzureichende Datenintegritaets-Sicherung. Diese muessen VOR der Implementierung adressiert werden.

---

## Findings

### SEC-01: Keine Integritaetssicherung der Rohdaten

- **Severity**: HIGH
- **Risiko**: OpenTender-CSVs (3-4 GB) werden in `data/raw/` gespeichert, das per `.gitignore` ausgeschlossen ist. Es gibt keinen Mechanismus, um zu verifizieren, dass die Rohdaten nach dem Download unveraendert sind. Wenn die CSV-Dateien korrupt, unvollstaendig oder nachtraeglich modifiziert werden (versehentlich oder boesartig), propagiert sich der Fehler unsichtbar durch die gesamte Pipeline. Da die Daten Grundlage fuer Korruptionsrisiko-Scores sind, wuerde manipulierte Eingabe direkt zu falschen Beschuldigungen oder verpassten Red Flags fuehren.
- **Mitigation**: SHA-256-Hashing aller Rohdateien unmittelbar nach Download. Hash-Werte versioniert in Git speichern. Vor jedem ETL-Lauf Hash-Verifizierung.
- **Implementation**:
  ```python
  # scripts/utils/integrity.py
  import hashlib
  from pathlib import Path

  def compute_sha256(file_path: Path) -> str:
      """Berechnet SHA-256 Hash einer Datei in 8KB-Chunks."""
      sha256 = hashlib.sha256()
      with open(file_path, "rb") as f:
          for chunk in iter(lambda: f.read(8192), b""):
              sha256.update(chunk)
      return sha256.hexdigest()

  def verify_integrity(file_path: Path, expected_hash: str) -> bool:
      """Prueft ob Datei dem erwarteten Hash entspricht."""
      actual = compute_sha256(file_path)
      if actual != expected_hash:
          raise IntegrityError(
              f"Hash-Mismatch fuer {file_path}: "
              f"erwartet={expected_hash[:16]}..., "
              f"tatsaechlich={actual[:16]}..."
          )
      return True
  ```
  ```
  # data/checksums.sha256 (in Git versioniert)
  a1b2c3d4...  data/raw/opentender_de_tenders.csv
  e5f6a7b8...  data/raw/opentender_de_awards.csv
  c9d0e1f2...  data/raw/opentender_de_parties.csv
  ```
  - Zusaetzlich: Download-Metadaten (URL, Zeitstempel, HTTP-Headers) in `data/raw/download_manifest.json` loggen
  - ETL-Script bricht ab, wenn Hash-Verifizierung fehlschlaegt

---

### SEC-02: Kein Audit-Trail fuer Datentransformationen

- **Severity**: HIGH
- **Risiko**: Die ETL-Pipeline (CSV -> Supabase) und die Scoring-Engine fuehren Transformationen durch, die nicht nachvollziehbar protokolliert werden. Wenn ein Scoring-Ergebnis hinterfragt wird (z.B. durch Journalisten, Behoerden oder betroffene Unternehmen), gibt es keinen Nachweis, welche Rohdaten mit welcher Pipeline-Version zu welchem Score gefuehrt haben. Das untergräbt die Glaubwuerdigkeit des gesamten Projekts. Im DB-Schema (`osint_vergabedaten_analyse.md`) fehlt eine `audit_log`-Tabelle.
- **Mitigation**: Dreistufiges Audit-System: (1) Pipeline-Run-Log in DB, (2) Transformation-Log pro Record, (3) Scoring-Provenance.
- **Implementation**:
  ```sql
  -- Audit-Tabelle: Jeder Pipeline-Lauf
  CREATE TABLE pipeline_runs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    pipeline_name TEXT NOT NULL,       -- 'etl_csv_import', 'scoring_v1', 'embedding_gen'
    pipeline_version TEXT NOT NULL,    -- Git-Commit-Hash oder Semver
    started_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    finished_at TIMESTAMPTZ,
    status TEXT NOT NULL DEFAULT 'running',  -- 'running', 'success', 'failed'
    input_hash TEXT,                   -- SHA-256 der Input-Datei(en)
    records_processed INTEGER DEFAULT 0,
    records_failed INTEGER DEFAULT 0,
    config JSONB,                      -- Scoring-Gewichte, Thresholds etc.
    error_message TEXT,
    metadata JSONB                     -- Zusaetzliche Kontext-Infos
  );

  -- Scoring-Provenance: Welcher Run hat welchen Score erzeugt?
  ALTER TABLE red_flag_scores ADD COLUMN pipeline_run_id UUID REFERENCES pipeline_runs(id);
  ALTER TABLE red_flag_scores ADD COLUMN scoring_version TEXT NOT NULL DEFAULT 'v1.0.0';
  ```
  ```python
  # scripts/utils/audit.py
  import logging
  from datetime import datetime, timezone

  # Strukturiertes Logging (JSON Lines)
  logging.basicConfig(
      format='{"ts":"%(asctime)s","level":"%(levelname)s","msg":"%(message)s"}',
      level=logging.INFO,
      handlers=[
          logging.FileHandler("logs/pipeline.jsonl"),
          logging.StreamHandler()
      ]
  )

  class PipelineAudit:
      """Audit-Kontext fuer einen Pipeline-Lauf."""

      def __init__(self, supabase_client, pipeline_name: str, version: str):
          self.client = supabase_client
          self.run_id = None
          self.pipeline_name = pipeline_name
          self.version = version

      async def __aenter__(self):
          result = await self.client.table("pipeline_runs").insert({
              "pipeline_name": self.pipeline_name,
              "pipeline_version": self.version,
              "status": "running"
          }).execute()
          self.run_id = result.data[0]["id"]
          return self

      async def __aexit__(self, exc_type, exc_val, exc_tb):
          status = "failed" if exc_type else "success"
          await self.client.table("pipeline_runs").update({
              "status": status,
              "finished_at": datetime.now(timezone.utc).isoformat(),
              "error_message": str(exc_val) if exc_val else None
          }).eq("id", self.run_id).execute()
  ```
  - `logs/` Verzeichnis in `.gitignore` aufnehmen (ist bereits der Fall: `*.log`)
  - Log-Dateien mit Rotation (z.B. `logging.handlers.RotatingFileHandler`, 50 MB max)

---

### SEC-03: Supabase Security — Service Key Exposure + fehlende RLS

- **Severity**: CRITICAL
- **Risiko**: Zwei zusammenhaengende Probleme:
  1. **Service Role Key**: Die `.env.local.example` listet `SUPABASE_SERVICE_KEY` als Umgebungsvariable. Dieser Key umgeht Row-Level Security (RLS) vollstaendig und hat vollen DB-Zugriff. Wenn er in einer Client-Anwendung (Dashboard) oder in Logs leakt, hat ein Angreifer Vollzugriff auf alle Vergabedaten, Scoring-Ergebnisse und (in Phase 4) Nutzerdaten.
  2. **Fehlende RLS**: Das DB-Schema in `osint_vergabedaten_analyse.md` definiert keine RLS-Policies. Ohne RLS sind alle Tabellen fuer jeden authentifizierten Nutzer (oder bei Anon-Key-Nutzung fuer jeden) lesbar.
- **Mitigation**: Strikte Trennung von Backend-Keys und Frontend-Keys. RLS von Anfang an aktivieren. Service Key nur in serverseitigen Scripts, nie im Dashboard.
- **Implementation**:
  ```
  # .env.local.example — ANGEPASST
  # === Backend-Only (ETL-Scripts, Scoring) ===
  # WARNUNG: Service Key NIEMALS im Frontend/Dashboard verwenden!
  SUPABASE_SERVICE_KEY=your-service-role-key

  # === Frontend/Dashboard (Phase 4) ===
  NEXT_PUBLIC_SUPABASE_URL=https://xxx.supabase.co
  NEXT_PUBLIC_SUPABASE_ANON_KEY=your-anon-key
  # Anon Key ist sicher im Frontend — RLS regelt Zugriff
  ```
  ```sql
  -- RLS aktivieren auf ALLEN Tabellen
  ALTER TABLE tenders ENABLE ROW LEVEL SECURITY;
  ALTER TABLE awards ENABLE ROW LEVEL SECURITY;
  ALTER TABLE organizations ENABLE ROW LEVEL SECURITY;
  ALTER TABLE red_flag_scores ENABLE ROW LEVEL SECURITY;
  ALTER TABLE org_relationships ENABLE ROW LEVEL SECURITY;
  ALTER TABLE pipeline_runs ENABLE ROW LEVEL SECURITY;

  -- Vergabedaten: oeffentlich lesbar (Public Data), nur Service-Schreibzugriff
  CREATE POLICY "Vergabedaten sind oeffentlich lesbar"
    ON tenders FOR SELECT
    USING (true);

  CREATE POLICY "Nur Service-Role kann Tenders schreiben"
    ON tenders FOR INSERT
    WITH CHECK (auth.role() = 'service_role');

  CREATE POLICY "Nur Service-Role kann Tenders aendern"
    ON tenders FOR UPDATE
    USING (auth.role() = 'service_role');

  -- Gleiche Policies fuer awards, organizations, red_flag_scores, org_relationships

  -- Pipeline-Runs: nur fuer Admins sichtbar
  CREATE POLICY "Pipeline-Runs nur fuer Admins"
    ON pipeline_runs FOR SELECT
    USING (auth.role() = 'service_role');
  ```
  - **Key-Rotation**: Supabase erlaubt Key-Regenerierung im Dashboard. Vierteljährlich rotieren.
  - **Monitoring**: Supabase Log Drains (Pro-Feature) aktivieren, um ungewoehnliche Zugriffsmuster zu erkennen
  - **Pre-Commit Hook**: `.env`-Dateien pruefen, dass kein tatsaechlicher Key committet wird (z.B. via `detect-secrets` oder einfacher Regex-Check)

---

### SEC-04: OpenAI API — Vergabedaten-Uebertragung und Datenschutz

- **Severity**: HIGH
- **Risiko**: Die geplante Embedding-Generierung sendet Ausschreibungstitel und -beschreibungen an die OpenAI API. Obwohl Vergabedaten grundsaetzlich oeffentlich sind, koennen sie personenbezogene Daten enthalten:
  - Einzelunternehmer-Namen (z.B. "Ingenieurbuero Hans Mueller")
  - Geschaeftsfuehrer-Namen in Firmennamen
  - Kontaktdaten in Beschreibungstexten
  OpenAI verarbeitet diese Daten auf US-Servern. Ohne Data Processing Agreement (DPA) und ohne Rechtsgrundlage gemaess Art. 6/Art. 49 DSGVO ist die Uebertragung problematisch. Zudem: OpenAI behaelt sich vor, Daten fuer Modelltraining zu verwenden (es sei denn, API-Nutzung mit DPA).
- **Mitigation**: Vier Massnahmen kombinieren — DPA, Anonymisierung, Alternative pruefen, Dokumentation.
- **Implementation**:
  1. **OpenAI DPA abschliessen**: Ueber [OpenAI Trust Portal](https://trust.openai.com/) verfuegbar. Bestaetigt, dass API-Daten nicht fuer Training genutzt werden.
  2. **Personenbezogene Daten vor Embedding entfernen**:
     ```python
     # scripts/utils/anonymize.py
     import re

     # Bekannte Rechtsformen, die auf Einzelunternehmer hindeuten
     SOLE_PROPRIETOR_PATTERNS = [
         r"\b(Ingenieurbuero|Architekturbuero|Planungsbuero)\s+\w+\s+\w+\b",
         r"\b\w+\s+(e\.K\.|e\.Kfm\.|e\.Kfr\.)\b",
     ]

     def strip_personal_names(text: str) -> str:
         """Entfernt potenzielle Personennamen aus Ausschreibungstexten.
         Konservativer Ansatz: nur bekannte Muster."""
         for pattern in SOLE_PROPRIETOR_PATTERNS:
             text = re.sub(pattern, "[ANONYMISIERT]", text)
         return text

     def prepare_for_embedding(title: str, description: str) -> str:
         """Bereitet Text fuer Embedding vor — ohne personenbezogene Daten."""
         clean_title = strip_personal_names(title or "")
         clean_desc = strip_personal_names(description or "")
         return f"{clean_title} {clean_desc}".strip()
     ```
  3. **Alternative pruefen**: Lokales Embedding-Modell (z.B. `sentence-transformers/all-MiniLM-L6-v2`) vermeidet Datenuebertragung komplett. Trade-off: geringere Qualitaet, aber volle Datenkontrolle. Fuer Titel-Embeddings (kurze Texte) oft ausreichend.
  4. **Verarbeitungsverzeichnis fuehren** (Art. 30 DSGVO): Dokumentieren, welche Daten an OpenAI gesendet werden, Rechtsgrundlage, DPA-Referenz.

---

### SEC-05: Eingeschraenkte Reproduzierbarkeit der Scoring-Pipeline

- **Severity**: MEDIUM
- **Risiko**: Das Scoring-Ergebnis eines Tenders laesst sich nicht zuverlaessig reproduzieren, weil:
  1. **Embeddings nicht deterministisch**: OpenAI kann das Modell `text-embedding-3-small` aktualisieren. Gleicher Input -> leicht anderer Output.
  2. **Scoring-Gewichte hardcoded**: `weights = {'single_bidder': 0.25, ...}` im Code, keine Konfigurationsdatei.
  3. **Mediane aendern sich**: `score_short_deadline()` nutzt CPV-Mediane, die sich bei Datenaktualisierung verschieben.
  4. **Isolation Forest**: `random_state=42` ist gut, aber Ergebnis haengt von Trainingsset ab.
  Konsequenz: Ein Score, der heute 0.85 ist, koennte morgen 0.72 sein, ohne dass sich an der Vergabe etwas geaendert hat. Das untergräbt die Verteidigbarkeit der Ergebnisse.
- **Mitigation**: Scoring-Konfiguration externalisieren, Embedding-Versionen pinnen, Mediane pro Scoring-Run einfrieren.
- **Implementation**:
  ```python
  # config/scoring_v1.yaml
  version: "1.0.0"
  description: "DIGIWHIST-basiertes Scoring mit 7 Indikatoren"
  weights:
    single_bidder: 0.25
    short_deadline: 0.15
    procedure_risk: 0.15
    price_anomaly: 0.15
    repeat_winner: 0.15
    splitting_risk: 0.10
    network_risk: 0.05
  thresholds:
    short_deadline_severe: 0.5    # < 50% des CPV-Medians
    short_deadline_moderate: 0.75 # < 75% des CPV-Medians
    repeat_winner_high: 0.5
    repeat_winner_medium: 0.3
    embedding_similarity: 0.95
  embedding_model: "text-embedding-3-small"
  embedding_model_version: "2024-01-25"  # Pinned version
  isolation_forest:
    contamination: 0.05
    random_state: 42
  ```
  ```sql
  -- Mediane pro Scoring-Run einfrieren
  CREATE TABLE scoring_baselines (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    pipeline_run_id UUID REFERENCES pipeline_runs(id),
    cpv_code TEXT NOT NULL,
    median_deadline_days FLOAT,
    median_award_value FLOAT,
    median_num_bids FLOAT,
    record_count INTEGER,
    computed_at TIMESTAMPTZ DEFAULT NOW()
  );
  ```
  - Scoring-Config-Datei in Git versioniert
  - Jeder Scoring-Run referenziert seine Config-Version in `pipeline_runs.config`
  - Embeddings mit Modellversion taggen (Spalte `embedding_model_version` in `tenders`)

---

### SEC-06: Keine Versionierung des Scoring-Algorithmus

- **Severity**: MEDIUM
- **Risiko**: Das `red_flag_scores`-Schema hat kein `scoring_version`-Feld (im urspruenglichen Design). Wenn Gewichtungen, Thresholds oder Algorithmen geaendert werden:
  - Alte und neue Scores sind nicht unterscheidbar
  - Historische Vergleiche werden unmoeglich ("Warum hat sich der Score geaendert?")
  - Rollback ist nicht moeglich
  Dies ist besonders kritisch, weil das Projekt Red-Flag-Scores an Journalisten/Oeffentlichkeit kommunizieren will. "Der Score war letzte Woche noch anders" ohne Erklaerung zerstoert Vertrauen.
- **Mitigation**: Versioniertes Scoring mit History-Retention. Alte Scores nie loeschen, sondern als historisch markieren.
- **Implementation**:
  ```sql
  -- Erweiterung der red_flag_scores Tabelle
  ALTER TABLE red_flag_scores ADD COLUMN scoring_version TEXT NOT NULL DEFAULT 'v1.0.0';
  ALTER TABLE red_flag_scores ADD COLUMN is_current BOOLEAN NOT NULL DEFAULT TRUE;
  ALTER TABLE red_flag_scores ADD COLUMN superseded_by UUID REFERENCES red_flag_scores(id);

  -- Index fuer schnellen Zugriff auf aktuelle Scores
  CREATE INDEX idx_current_scores ON red_flag_scores(tender_id) WHERE is_current = TRUE;

  -- Bei Re-Scoring: alte Scores als nicht-aktuell markieren
  -- Trigger oder Application-Logic:
  -- 1. UPDATE red_flag_scores SET is_current = FALSE WHERE tender_id = X AND is_current = TRUE
  -- 2. INSERT neuen Score mit is_current = TRUE, scoring_version = 'v1.1.0'
  -- 3. UPDATE alten Score: superseded_by = neuer Score ID
  ```
  ```python
  # Scoring-Changelog fuehren
  # config/scoring_changelog.yaml
  changelog:
    - version: "1.0.0"
      date: "2026-03-15"
      changes: "Initiales DIGIWHIST-basiertes Scoring"
    - version: "1.1.0"
      date: "2026-04-01"
      changes: "Rahmenvertrag-Korrektur bei repeat_winner"
      breaking: true
      affected_indicators: ["repeat_winner", "composite_score"]
  ```

---

### SEC-07: Unzureichender Garbage-In-Garbage-Out-Schutz

- **Severity**: HIGH
- **Risiko**: Die OpenTender-Daten haben bekannte Qualitaetsprobleme (fehlende Felder, inkonsistente Formate, Encoding-Issues). Die `requirements.txt` listet `great-expectations>=1.0`, aber es gibt noch keine Validierungsregeln. Ohne Eingangsvalidierung fliessen fehlerhafte Daten direkt ins Scoring:
  - `estimated_value = 0` oder `NULL` -> Preisanomalie-Score wird unsinnig
  - `num_bids = NULL` -> Single-Bidder-Flag ist unberechenbar
  - Negative Deadline-Differenzen (Publication Date > Submission Deadline)
  - Nicht-EUR-Waehrungen ohne Konversion
  - CPV-Codes mit falscher Laenge oder ungueltiger Struktur
  **Konkretes Szenario**: Ein Tender mit `estimated_value = 1` (Datenfehler, eigentlich 1.000.000) wuerde faelschlicherweise als extreme Preisanomalie gewertet.
- **Mitigation**: Great-Expectations-Suite als Gate vor dem ETL-Load. Validierte Records -> Supabase, invalide Records -> Quarantaene-Tabelle.
- **Implementation**:
  ```python
  # scripts/etl/validation.py
  from dataclasses import dataclass

  @dataclass(frozen=True)
  class ValidationResult:
      is_valid: bool
      errors: tuple[str, ...]
      warnings: tuple[str, ...]

  def validate_tender(row: dict) -> ValidationResult:
      """Validiert einen Tender-Record vor dem DB-Import."""
      errors = []
      warnings = []

      # Pflichtfelder
      if not row.get("title"):
          errors.append("title ist leer")
      if not row.get("cpv_code"):
          errors.append("cpv_code fehlt")
      elif not _is_valid_cpv(row["cpv_code"]):
          errors.append(f"cpv_code ungueltig: {row['cpv_code']}")

      # Numerische Plausibilitaet
      est_value = row.get("estimated_value")
      if est_value is not None:
          if est_value <= 0:
              warnings.append(f"estimated_value <= 0: {est_value}")
          elif est_value < 1000:
              warnings.append(f"estimated_value verdaechtig niedrig: {est_value}")

      # Datums-Konsistenz
      pub_date = row.get("publication_date")
      sub_deadline = row.get("submission_deadline")
      if pub_date and sub_deadline and sub_deadline < pub_date:
          errors.append(
              f"submission_deadline ({sub_deadline}) liegt vor "
              f"publication_date ({pub_date})"
          )

      # Bieter-Anzahl
      num_bids = row.get("num_bids")
      if num_bids is not None and num_bids < 0:
          errors.append(f"num_bids negativ: {num_bids}")

      return ValidationResult(
          is_valid=len(errors) == 0,
          errors=tuple(errors),
          warnings=tuple(warnings),
      )

  def _is_valid_cpv(code: str) -> bool:
      """CPV-Code: 8 Ziffern + optionaler Check-Digit."""
      return bool(code) and code[:2].isdigit() and 8 <= len(code) <= 10
  ```
  ```sql
  -- Quarantaene-Tabelle fuer invalide Records
  CREATE TABLE quarantine_records (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    pipeline_run_id UUID REFERENCES pipeline_runs(id),
    source_row JSONB NOT NULL,          -- Originaldaten
    validation_errors TEXT[] NOT NULL,
    validation_warnings TEXT[],
    resolved BOOLEAN DEFAULT FALSE,
    resolved_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ DEFAULT NOW()
  );
  ```
  - **Regel**: ETL bricht ab, wenn >5% der Records invalide sind (weist auf Quell-Problem hin)
  - **Dashboard**: Quarantaene-Uebersicht in Phase 4 fuer manuelle Nachbearbeitung

---

### SEC-08: Dashboard Security (Phase 4 — Praeventive Planung)

- **Severity**: LOW (noch nicht gebaut, aber frueh planen)
- **Risiko**: Das Dashboard (Next.js 15) wird Red-Flag-Scores oeffentlich zeigen. Potenzielle Risiken:
  1. **Unauthentifizierter Zugriff**: Sensible Detailansichten (Netzwerk-Graphen, Unternehmens-Profile) ohne Login
  2. **Scraping**: Automatisiertes Abgreifen aller Scores fuer Wettbewerbszwecke oder Diffamierung
  3. **Kein Rate Limiting**: Supabase Anon-Key erlaubt unbegrenzte API-Aufrufe
  4. **XSS**: Vergabedaten-Titel koennten Script-Tags enthalten (unwahrscheinlich, aber moeglich)
  5. **IDOR**: Wenn Nutzer-Bookmarks auf Tender-IDs basieren, koennte UUID-Enumeration moeglich sein
- **Mitigation**: Abgestufte Zugangsrechte, Rate Limiting, Standard-Security-Headers.
- **Implementation**:
  ```typescript
  // dashboard/middleware.ts (Next.js 15)
  import { NextResponse } from "next/server";
  import type { NextRequest } from "next/server";
  import { createServerClient } from "@supabase/ssr";

  export async function middleware(request: NextRequest) {
    const response = NextResponse.next();

    // Security Headers
    response.headers.set("X-Content-Type-Options", "nosniff");
    response.headers.set("X-Frame-Options", "DENY");
    response.headers.set("Referrer-Policy", "strict-origin-when-cross-origin");
    response.headers.set(
      "Content-Security-Policy",
      "default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline';"
    );

    // Rate Limiting (einfach, fuer MVP)
    // Produktiv: Vercel Edge Config oder Upstash Redis
    const ip = request.headers.get("x-forwarded-for") ?? "unknown";
    // ... Rate-Limit-Logik ...

    return response;
  }
  ```
  - **Zugangsstufen**:
    - **Oeffentlich**: Aggregierte Statistiken, Top-Level-Scores, keine Unternehmens-Details
    - **Registriert**: Detailansichten, Filter, Suche
    - **Admin**: Quarantaene-Management, Pipeline-Monitoring, Scoring-Konfiguration
  - **Disclaimer**: Auf JEDER Seite mit Scores: "Red-Flag-Score = statistischer Indikator, kein Beweis fuer Fehlverhalten"
  - **robots.txt**: Detail-Seiten vom Crawling ausschliessen

---

### SEC-09: Kein Backup- und Recovery-Konzept

- **Severity**: MEDIUM
- **Risiko**: Supabase Pro bietet taegliche automatische Backups mit 7-Tage-Retention. Aber:
  1. **Kein Point-in-Time-Recovery (PITR)**: Nur im Enterprise-Plan. Wenn um 14:00 ein fehlerhaftes Scoring laeuft und um 15:00 bemerkt wird, kann man nicht auf 13:59 zurueck.
  2. **Kein Offsite-Backup**: Supabase-Backups liegen bei Supabase. Provider-Ausfall = Datenverlust.
  3. **Kein Recovery-Test**: Backup ohne getesteten Recovery-Prozess ist wertlos.
  4. **Rohdaten nur lokal**: `data/raw/` ist nicht gesichert (zu gross fuer Git, kein Cloud-Backup).
- **Mitigation**: Mehrstufige Backup-Strategie: Supabase-Backups + pg_dump Offsite + Rohdaten-Archivierung.
- **Implementation**:
  ```bash
  #!/bin/bash
  # scripts/ops/backup.sh
  # Woechentlicher DB-Dump via Supabase CLI (oder pg_dump direkt)

  BACKUP_DIR="backups/$(date +%Y-%m-%d)"
  mkdir -p "$BACKUP_DIR"

  # Supabase DB-Dump (nutzt die Connection-String aus .env)
  pg_dump "$DATABASE_URL" \
    --format=custom \
    --compress=9 \
    --file="$BACKUP_DIR/osint_vergabe_$(date +%Y%m%d).dump"

  # SHA-256 des Backups
  sha256sum "$BACKUP_DIR"/*.dump > "$BACKUP_DIR/checksums.sha256"

  # Upload zu S3-kompatiblem Storage (z.B. Hetzner Object Storage, ~3 EUR/Mo)
  # aws s3 cp "$BACKUP_DIR" s3://osint-vergabe-backups/"$BACKUP_DIR" --recursive

  echo "Backup abgeschlossen: $BACKUP_DIR"
  ```
  - **Rohdaten**: OpenTender-CSVs einmalig in Hetzner Object Storage / Backblaze B2 archivieren (~0.005 EUR/GB/Mo = <0.02 EUR/Mo fuer 4 GB)
  - **Recovery-Test**: Einmal im Monat Restore auf lokale PostgreSQL-Instanz testen
  - **Supabase PITR**: Erst bei Produktivbetrieb erwaegen (Enterprise-Plan oder Managed PostgreSQL bei Hetzner/Neon als Alternative)

---

### SEC-10: Dependency Supply-Chain-Risiko

- **Severity**: CRITICAL
- **Risiko**: Die `requirements.txt` nutzt ausschliesslich Minimum-Versionen (`>=`), kein Lock-File. Zwei konkrete Gefahren:
  1. **Non-Deterministic Builds**: `pip install -r requirements.txt` installiert heute Version X, morgen Version Y. Builds sind nicht reproduzierbar.
  2. **Supply-Chain-Angriff**: Ein kompromittiertes Package-Update (z.B. `requests`, `tqdm`) wuerde bei der naechsten Installation automatisch eingezogen. Der Supabase-Client und OpenAI-Client haben Zugriff auf Datenbank-Credentials und API-Keys — ein kompromittiertes Dependency koennte diese exfiltrieren.
  3. **Kein Vulnerability-Scanning**: Bekannte CVEs in Abhaengigkeiten werden nicht erkannt.
  Besonders kritisch, weil dieses Projekt sensible Korruptionsdaten verarbeitet. Ein Supply-Chain-Angriff koennte Scores manipulieren oder Daten leaken.
- **Mitigation**: Lock-File (pip-compile), regelmaessiges Vulnerability-Scanning, minimale Dependencies.
- **Implementation**:
  ```bash
  # 1. pip-tools installieren
  pip install pip-tools

  # 2. requirements.in = aktuelle requirements.txt (nur direkte Dependencies)
  # 3. Lock-File generieren (alle transitiven Dependencies mit exakten Versionen + Hashes)
  pip-compile requirements.in \
    --generate-hashes \
    --output-file requirements.txt

  # Ergebnis: requirements.txt mit pinned versions + SHA-256 Hashes
  # pandas==2.2.3 \
  #     --hash=sha256:abc123... \
  #     --hash=sha256:def456...

  # 4. Installation NUR aus Lock-File
  pip install -r requirements.txt --require-hashes
  ```
  ```yaml
  # .github/workflows/security.yml (oder lokaler Pre-Commit)
  name: Dependency Security
  on:
    push:
      paths:
        - "requirements*.txt"
    schedule:
      - cron: "0 8 * * 1"  # Montags um 8:00

  jobs:
    audit:
      runs-on: ubuntu-latest
      steps:
        - uses: actions/checkout@v4
        - uses: actions/setup-python@v5
          with:
            python-version: "3.11"
        - run: pip install pip-audit
        - run: pip-audit -r requirements.txt
  ```
  - **Sofort umsetzen**: `requirements.txt` -> `requirements.in` umbenennen, `pip-compile --generate-hashes`
  - **Pre-Commit Hook**: `pip-audit` lokal ausfuehren vor jedem Commit
  - **Dashboard (Phase 4)**: `npm audit` in CI, `package-lock.json` committen (ist Standard bei npm)

---

## Priorisierte Umsetzungs-Reihenfolge

| Prio | Finding | Aufwand | Wann |
|------|---------|---------|------|
| 1 | SEC-10 Dependency Locks | 1h | **Sofort** (vor jeder Entwicklung) |
| 2 | SEC-03 Supabase RLS + Key-Trennung | 2h | **Phase 2** (bei DB-Setup) |
| 3 | SEC-01 Rohdaten-Hashing | 1h | **Phase 1** (beim Download) |
| 4 | SEC-07 Eingangsvalidierung | 4h | **Phase 1-2** (vor ETL) |
| 5 | SEC-02 Audit-Trail | 3h | **Phase 2** (beim ETL-Bau) |
| 6 | SEC-04 OpenAI DPA + Anonymisierung | 2h | **Phase 2** (vor Embedding-Gen) |
| 7 | SEC-06 Scoring-Versionierung | 2h | **Phase 3** (beim Scoring-Bau) |
| 8 | SEC-05 Reproduzierbarkeit | 2h | **Phase 3** (beim Scoring-Bau) |
| 9 | SEC-09 Backup-Konzept | 2h | **Phase 2** (nach DB-Setup) |
| 10 | SEC-08 Dashboard Security | 4h | **Phase 4** (beim Dashboard-Bau) |

**Gesamtaufwand Security-Massnahmen: ~23h** (verteilt ueber alle Phasen)

---

## Zusaetzliche Empfehlungen (kein eigenes Finding)

### Git-Hygiene
- `.env`-Dateien sind bereits in `.gitignore` — gut.
- **Ergaenzen**: `detect-secrets` als Pre-Commit Hook, um versehentlich committete Keys zu erkennen.
- `data/checksums.sha256` explizit in `.gitignore` NICHT aufnehmen (soll versioniert werden).

### DSGVO-Dokumentation
- Verarbeitungsverzeichnis (Art. 30) anlegen unter `docs/legal/verarbeitungsverzeichnis.md`
- Dokumentieren: Welche Daten, wohin, Rechtsgrundlage, Aufbewahrungsfrist
- Besonders relevant: OpenAI-Datenuebertragung (Art. 49 DSGVO — Drittlandtransfer)

### Disclaimer-Template
- Fuer JEDE Ausgabe (Dashboard, Reports, Exports):
  > "Die dargestellten Red-Flag-Scores sind statistische Indikatoren basierend auf oeffentlich verfuegbaren Vergabedaten. Ein erhoehter Score ist KEIN Beweis fuer Fehlverhalten. Die Indikatoren dienen ausschliesslich der journalistischen und wissenschaftlichen Recherche."

### Monitoring (ab Phase 2)
- Supabase Dashboard-Metriken ueberwachen (DB-Groesse, Queries/Sekunde, Auth-Events)
- Alerting bei: Pipeline-Fehler, ungewoehnlich viele Failed-Inserts, API-Rate-Limit-Hits
