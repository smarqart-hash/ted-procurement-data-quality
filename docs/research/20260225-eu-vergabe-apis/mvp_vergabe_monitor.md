# MVP-Aufwandsschätzung: Vergabe-Monitor / Alert-Service

> Erstellt: 2026-02-25 | Status: Entwurf | Autor: Stefan Marquart + Claude

---

## 1. Executive Summary

Ein Vergabe-Monitor, der EU-/DE-Ausschreibungen nach CPV-Code, NUTS-Region und Keywords filtert und Nutzer per E-Mail/Push benachrichtigt. MVP-Scope: 3 Datenquellen, E-Mail-Alerts, einfaches Web-UI für Filterverwaltung.

**Geschätzer Gesamtaufwand MVP: 28–38 Personentage (Solo-Dev)**
**Geschätzte monatliche Kosten MVP: 45–75 EUR/Monat** (bis ~500 Nutzer)

---

## 2. Tech-Stack Empfehlung (Minimal-MVP)

| Komponente | Empfehlung | Begründung |
|---|---|---|
| **Backend/API** | Next.js 15 API Routes oder Hono auf Cloudflare Workers | SSR + API in einem Projekt, kein separater Server nötig |
| **Datenbank** | Supabase (PostgreSQL) | Auth + DB + Realtime in einem, Free Tier für Prototyp, EU-Region (Frankfurt) |
| **Scheduler/Cron** | Vercel Cron Jobs oder Cloudflare Workers Cron Triggers | Managed, kein eigener Server, Intervall 15–60 Min |
| **E-Mail** | Resend | Modernes DX, React Email Templates, Free Tier 3.000/Monat |
| **Push (optional)** | Web Push API (VAPID) | Kostenlos, kein externer Service nötig |
| **Auth** | Supabase Auth | Integriert, Magic Link + OAuth, kostenlos bis 50K MAU |
| **Hosting** | Vercel (Hobby/Pro) | Next.js-nativ, Preview Deployments, Pro $20/Monat |
| **Queue (optional)** | Inngest oder Trigger.dev | Falls Matching-Engine asynchron laufen muss |

### Alternativer Minimal-Stack (Self-hosted)

Für maximale Kostenkontrolle: **Node.js + PostgreSQL + node-cron + Nodemailer** auf einem Hetzner VPS (CX22, ~5 EUR/Monat). Weniger DX-Komfort, aber volle Kontrolle.

---

## 3. Architektur — Datenfluss

```
┌─────────────────────────────────────────────────────────┐
│                    CRON (alle 15-60 Min)                 │
│                                                         │
│  ┌──────────────┐  ┌─────────────────┐  ┌───────────┐  │
│  │ TED API v3   │  │oeffentliche-    │  │ OpenTender│  │
│  │ (EU-weit)    │  │vergabe.de (DE)  │  │ .eu       │  │
│  └──────┬───────┘  └───────┬─────────┘  └─────┬─────┘  │
│         │                  │                   │        │
│         └──────────┬───────┘───────────────────┘        │
│                    ▼                                    │
│         ┌──────────────────┐                            │
│         │  Data Ingestion  │                            │
│         │  (Normalize +    │                            │
│         │   Deduplicate)   │                            │
│         └────────┬─────────┘                            │
│                  ▼                                      │
│         ┌──────────────────┐                            │
│         │   PostgreSQL     │                            │
│         │   (notices +     │                            │
│         │    user_filters) │                            │
│         └────────┬─────────┘                            │
│                  ▼                                      │
│         ┌──────────────────┐                            │
│         │  Matching Engine │                            │
│         │  (Filter x neue  │                            │
│         │   Notices)       │                            │
│         └────────┬─────────┘                            │
│                  ▼                                      │
│         ┌──────────────────┐                            │
│         │  Notification    │                            │
│         │  Service         │                            │
│         │  (E-Mail/Push)   │                            │
│         └──────────────────┘                            │
└─────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────┐
│                    WEB-UI (Next.js)                      │
│                                                         │
│  ┌──────────┐  ┌──────────────┐  ┌──────────────────┐  │
│  │ Login /  │  │ Filter       │  │ Ergebnisse /     │  │
│  │ Register │  │ verwalten    │  │ Alert-Historie   │  │
│  └──────────┘  └──────────────┘  └──────────────────┘  │
└─────────────────────────────────────────────────────────┘
```

### Datenfluss im Detail

1. **Polling**: Cron-Job ruft alle 15–60 Min die 3 APIs ab (jeweils letzte X Stunden, paginiert)
2. **Normalisierung**: Verschiedene Formate (eForms, OCDS, TED XML) → einheitliches `Notice`-Schema
3. **Deduplication**: Hash aus `source + noticeId` verhindert Duplikate
4. **Persistierung**: Neue Notices werden in PostgreSQL gespeichert
5. **Matching**: Für jede neue Notice: alle aktiven Filter prüfen (CPV-Prefix, NUTS-Prefix, Keyword-Volltextsuche)
6. **Notification**: Treffer werden gebündelt (Digest alle 1–4 Stunden oder sofort) per E-Mail/Push versandt
7. **UI**: Nutzer verwalten Filter und sehen vergangene Treffer

---

## 4. Datenmodell (PostgreSQL)

```sql
-- Ausschreibungen (normalisiert)
CREATE TABLE notices (
  id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  source          TEXT NOT NULL,          -- 'ted' | 'oevergabe' | 'opentender'
  source_id       TEXT NOT NULL,          -- Original-ID der Quelle
  title           TEXT NOT NULL,
  description     TEXT,
  cpv_codes       TEXT[] NOT NULL,        -- ['72000000', '72200000']
  nuts_codes      TEXT[] NOT NULL,        -- ['DE21', 'DE212']
  buyer_name      TEXT,
  buyer_country   TEXT,
  publication_date TIMESTAMPTZ NOT NULL,
  deadline_date   TIMESTAMPTZ,
  estimated_value NUMERIC,
  currency        TEXT,
  notice_type     TEXT,                   -- 'contract' | 'award' | 'prior_info'
  url             TEXT NOT NULL,          -- Link zur Original-Ausschreibung
  raw_data        JSONB,                  -- Rohdaten für spätere Erweiterung
  created_at      TIMESTAMPTZ DEFAULT NOW(),
  UNIQUE(source, source_id)
);

-- GIN-Index für Array-Suche und Volltext
CREATE INDEX idx_notices_cpv ON notices USING GIN(cpv_codes);
CREATE INDEX idx_notices_nuts ON notices USING GIN(nuts_codes);
CREATE INDEX idx_notices_fulltext ON notices USING GIN(
  to_tsvector('german', coalesce(title, '') || ' ' || coalesce(description, ''))
);
CREATE INDEX idx_notices_created ON notices(created_at DESC);

-- Nutzerprofile
CREATE TABLE user_profiles (
  id              UUID PRIMARY KEY REFERENCES auth.users(id),
  display_name    TEXT,
  notification_email TEXT NOT NULL,
  digest_frequency TEXT DEFAULT 'daily',  -- 'instant' | 'hourly' | 'daily'
  push_enabled    BOOLEAN DEFAULT FALSE,
  push_subscription JSONB,               -- Web Push Subscription
  created_at      TIMESTAMPTZ DEFAULT NOW()
);

-- Suchfilter (N pro Nutzer)
CREATE TABLE search_filters (
  id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id         UUID NOT NULL REFERENCES user_profiles(id) ON DELETE CASCADE,
  name            TEXT NOT NULL,          -- "IT-Dienstleistungen Bayern"
  cpv_prefixes    TEXT[],                 -- ['72'] matcht alle 72xxxxxx
  nuts_prefixes   TEXT[],                 -- ['DE21'] matcht DE21, DE211, DE212...
  keywords        TEXT[],                 -- Volltextsuche im Titel/Beschreibung
  min_value       NUMERIC,               -- Optional: Mindestauftragswert
  notice_types    TEXT[],                 -- Optional: nur bestimmte Typen
  is_active       BOOLEAN DEFAULT TRUE,
  created_at      TIMESTAMPTZ DEFAULT NOW()
);

-- Zugestellte Benachrichtigungen (Audit + Dedup)
CREATE TABLE notifications (
  id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id         UUID NOT NULL REFERENCES user_profiles(id),
  filter_id       UUID REFERENCES search_filters(id),
  notice_id       UUID NOT NULL REFERENCES notices(id),
  channel         TEXT NOT NULL,          -- 'email' | 'push'
  sent_at         TIMESTAMPTZ DEFAULT NOW(),
  UNIQUE(user_id, notice_id, channel)    -- Keine Duplikat-Benachrichtigungen
);

-- Ingestion-Log (Tracking der API-Abfragen)
CREATE TABLE ingestion_log (
  id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  source          TEXT NOT NULL,
  fetched_at      TIMESTAMPTZ DEFAULT NOW(),
  notices_fetched INTEGER DEFAULT 0,
  notices_new     INTEGER DEFAULT 0,
  error           TEXT,
  duration_ms     INTEGER
);
```

---

## 5. Aufwand in Personentagen (PT)

Annahmen: 1 PT = 8h, erfahrener Fullstack-Entwickler (Next.js + PostgreSQL).

### 5.1 Data Ingestion (API-Anbindung, Polling/Cron)

| Task | PT (min) | PT (max) | Anmerkung |
|---|---|---|---|
| TED API v3 Anbindung | 2 | 3 | JSON-basiert, gut dokumentiert, Pagination |
| oeffentlichevergabe.de Anbindung | 2 | 3 | eForms/OCDS, ggf. XML-Parsing |
| OpenTender.eu Anbindung | 1.5 | 2 | REST API, einfacher |
| Normalisierungs-Layer (→ einheitliches Schema) | 2 | 3 | 3 verschiedene Formate → 1 Schema |
| Deduplication + Upsert-Logik | 0.5 | 1 | Hash-basiert, ON CONFLICT |
| Cron-Setup + Error Handling + Retry | 1 | 1.5 | Vercel Cron oder Workers |
| Ingestion-Logging + Monitoring | 0.5 | 1 | ingestion_log Tabelle |
| **Subtotal** | **9.5** | **14.5** | |

### 5.2 Datenmodell / DB

| Task | PT (min) | PT (max) | Anmerkung |
|---|---|---|---|
| Schema-Design + Migrationen | 1 | 1.5 | Supabase Migrations |
| GIN-Indizes + Volltext-Config | 0.5 | 1 | PostgreSQL tsvector |
| Seed-Daten + Test-Fixtures | 0.5 | 1 | Für Entwicklung |
| **Subtotal** | **2** | **3.5** | |

### 5.3 Matching-Engine

| Task | PT (min) | PT (max) | Anmerkung |
|---|---|---|---|
| Filter-Matching-Logik (CPV-Prefix, NUTS-Prefix) | 1.5 | 2 | Array-Overlap-Queries |
| Keyword-Volltextsuche (tsvector) | 1 | 1.5 | `plainto_tsquery` + Ranking |
| Batch-Matching (neue Notices × alle aktive Filter) | 1 | 2 | Performance-kritisch |
| Dedup gegen notifications-Tabelle | 0.5 | 0.5 | Keine doppelten Alerts |
| **Subtotal** | **4** | **6** | |

### 5.4 Notification Service

| Task | PT (min) | PT (max) | Anmerkung |
|---|---|---|---|
| E-Mail-Integration (Resend SDK) | 1 | 1.5 | API-Call + Error Handling |
| E-Mail-Templates (React Email) | 1.5 | 2 | Digest + Einzel-Alert |
| Digest-Logik (instant/hourly/daily) | 1 | 2 | Cron-basiert, Batching |
| Web Push (optional, VAPID) | 1.5 | 2 | Service Worker, Subscription |
| Unsubscribe / Preferences | 0.5 | 1 | One-Click-Unsubscribe (CAN-SPAM) |
| **Subtotal** | **5.5** | **8.5** | (3.5–5.5 ohne Push) |

### 5.5 Frontend / UI

| Task | PT (min) | PT (max) | Anmerkung |
|---|---|---|---|
| Layout + Navigation | 0.5 | 1 | Dashboard-Shell |
| Login / Register (Supabase Auth UI) | 0.5 | 1 | Pre-built Components |
| Filter erstellen/bearbeiten | 2 | 3 | CPV-Picker, NUTS-Picker, Keywords |
| CPV-Code-Browser/Autocomplete | 1.5 | 2.5 | Hierarchische Codes, ~9.000 Einträge |
| NUTS-Region-Picker | 1 | 2 | Hierarchisch, ~1.800 Einträge DE |
| Ergebnis-/Alert-Übersicht | 1.5 | 2 | Tabelle + Filter + Pagination |
| Einzelansicht Ausschreibung | 0.5 | 1 | Detail-View mit Link zur Quelle |
| Benachrichtigungs-Einstellungen | 0.5 | 1 | Frequenz, Kanäle |
| **Subtotal** | **8** | **13.5** | |

### 5.6 Auth + User Management

| Task | PT (min) | PT (max) | Anmerkung |
|---|---|---|---|
| Supabase Auth Setup (Magic Link + Google) | 0.5 | 1 | Config + Callback-Routes |
| RLS Policies (Row Level Security) | 1 | 1.5 | Filter + Notifications absichern |
| Profil-Management | 0.5 | 1 | E-Mail, Name, Preferences |
| **Subtotal** | **2** | **3.5** | |

### Gesamtübersicht

| Komponente | PT (min) | PT (max) |
|---|---|---|
| Data Ingestion | 9.5 | 14.5 |
| Datenmodell / DB | 2 | 3.5 |
| Matching-Engine | 4 | 6 |
| Notification Service | 5.5 | 8.5 |
| Frontend / UI | 8 | 13.5 |
| Auth + User Management | 2 | 3.5 |
| **Gesamt (brutto)** | **31** | **49.5** |
| Puffer (Testing, Bugfixes, Deployment) | +20% | +20% |
| **Gesamt inkl. Puffer** | **~37** | **~60** |

**Realistischer MVP (ohne Push, ohne CPV-Browser mit Autocomplete):** **28–38 PT**

---

## 6. Monatliche Kosten (MVP, bis ~500 Nutzer)

### Szenario A: Managed Stack (Supabase + Vercel + Resend)

| Service | Plan | Kosten/Monat | Quelle |
|---|---|---|---|
| **Supabase** | Pro | **25 EUR** | 8 GB DB, 100K MAU, Auth, RLS |
| **Vercel** | Pro | **20 EUR** | Hosting + Cron Jobs, 1 TB Bandwidth |
| **Resend** | Free → Pro | **0–20 EUR** | Free: 3.000 E-Mails/Mo; Pro $20: 50.000/Mo |
| **Domain** | .de | **~1 EUR** | Amortisiert |
| **Summe** | | **46–66 EUR** | |

### Szenario B: Self-hosted (Hetzner VPS)

| Service | Plan | Kosten/Monat | Quelle |
|---|---|---|---|
| **Hetzner VPS** | CX22 (2 vCPU, 4 GB RAM) | **5 EUR** | Docker: Node + PostgreSQL |
| **Resend** | Free → Pro | **0–20 EUR** | Wie oben |
| **Domain** | .de | **~1 EUR** | |
| **Backups** | Hetzner Storage Box | **3 EUR** | DB-Dumps |
| **Summe** | | **9–29 EUR** | |

### Skalierungskosten (Prognose)

| Nutzer | E-Mails/Monat (geschätzt) | E-Mail-Kosten | DB-Größe (geschätzt) |
|---|---|---|---|
| 50 | ~5.000 | 0 EUR (Free Tier) | < 500 MB |
| 500 | ~50.000 | 20 EUR (Resend Pro) | ~2 GB |
| 2.000 | ~200.000 | 40 EUR (Resend Scale) | ~8 GB |
| 10.000 | ~1.000.000 | ~200 EUR | ~30 GB (+Supabase Overage) |

---

## 7. Risiken und offene Fragen

### Technische Risiken

| Risiko | Schwere | Mitigation |
|---|---|---|
| **API-Änderungen/Downtime** bei TED, oeffentlichevergabe.de | Hoch | Multi-Source-Redundanz, Retry-Logik, Monitoring |
| **Rate Limiting** bei intensivem Polling | Mittel | TED erlaubt 700 req/min, aber Bulk-Endpoints bevorzugen; oeffentlichevergabe.de Limits unbekannt |
| **Datenvolumen** (TED: ~500K Notices/Jahr EU-weit) | Mittel | Nur DE/DACH filtern bei Ingestion, Archivierung nach 12 Monaten |
| **Format-Heterogenität** (eForms vs. TED XML vs. OCDS) | Hoch | Normalisierungslayer ist aufwändigster Teil |
| **Matching-Performance** bei vielen Filtern × vielen Notices | Niedrig | PostgreSQL GIN-Indizes skalieren gut bis ~100K Filter |
| **E-Mail-Deliverability** (Spam-Folder) | Mittel | DKIM/SPF/DMARC korrekt konfigurieren, Resend hat gute Defaults |

### Offene Fragen

1. **Datenaktualität**: Wie oft aktualisieren die Quellen? TED hat ~15 Min Delay, oeffentlichevergabe.de unklar.
2. **CPV-Datenbank**: Woher die CPV-Code-Hierarchie laden? EU bietet CSV-Download, muss einmalig importiert werden.
3. **NUTS-Datenbank**: Eurostat NUTS-2024 Klassifikation importieren (CSV/JSON verfügbar).
4. **Sprache**: TED liefert Notices in Originalsprache + ggf. Englisch. Soll Matching nur auf Deutsch laufen?
5. **Historische Daten**: Soll der MVP auch rückwirkend Daten laden (Backfill) oder nur ab Go-Live?
6. **DSGVO**: Nutzer-E-Mails + Filterpräferenzen = personenbezogene Daten → Verarbeitungsverzeichnis, Löschkonzept.
7. **Geschäftsmodell**: Freemium (begrenzte Filter kostenlos) oder Paid-only? Beeinflusst Auth-Komplexität.
8. **Benachrichtigungs-Frequenz**: "Sofort" erfordert Event-basierte Architektur (teurer); "Daily Digest" reicht Cron.
9. **oeffentlichevergabe.de API-Stabilität**: API ist relativ neu (2024), Dokumentation teilweise dünn.
10. **Duplikate zwischen Quellen**: DE-Ausschreibungen erscheinen sowohl auf TED als auch oeffentlichevergabe.de. Cross-Source-Dedup nötig.

---

## 8. Vergleich: Solo-Dev vs. kleines Team

### Solo-Dev (1 Fullstack-Entwickler)

| Aspekt | Bewertung |
|---|---|
| **Dauer bis MVP** | 6–10 Wochen (bei ~4 PT/Woche neben anderem) |
| **Stärke** | Konsistenter Code, keine Koordination, schnelle Entscheidungen |
| **Schwäche** | Bus-Faktor 1, kein Review, Tunnelblick-Risiko |
| **Kosten** (bei 100 EUR/h Opportunitätskosten) | ~3.000–4.000 EUR |
| **Empfohlen wenn** | Budget knapp, Produkt-Hypothese noch unvalidiert |

### Kleines Team (2–3 Devs)

| Aspekt | Bewertung |
|---|---|
| **Dauer bis MVP** | 3–5 Wochen |
| **Aufteilung** | Dev 1: Ingestion + Matching (Backend), Dev 2: Frontend + Auth, Dev 3 (optional): Notifications + DevOps |
| **Stärke** | Parallele Arbeit, Code Review, Wissensteilung |
| **Schwäche** | Koordinationsoverhead (~15–20%), Interface-Abstimmung |
| **Kosten** (bei 80–120 EUR/h Freelancer) | ~8.000–15.000 EUR |
| **Empfohlen wenn** | Produkt validiert, Time-to-Market kritisch |

### Empfehlung

**Phase 1 (Solo, 4–6 Wochen):** MVP mit 1 Datenquelle (TED API) + E-Mail-Alerts + minimales UI. Hypothese validieren: Gibt es zahlende Nutzer?

**Phase 2 (Team, nach Validierung):** Weitere Quellen anbinden, CPV/NUTS-Browser ausbauen, Push-Notifications, Freemium-Modell.

---

## 9. MVP-Phasenplan (Solo-Dev, empfohlen)

| Woche | Fokus | Deliverable |
|---|---|---|
| **1** | Setup + DB + TED Ingestion | Cron läuft, Notices in DB |
| **2** | Normalisierung + Matching-Engine | Filter matchen auf neue Notices |
| **3** | Auth + Filter-UI | Nutzer kann sich registrieren und Filter anlegen |
| **4** | E-Mail Notifications + Templates | Alerts werden zugestellt |
| **5** | Polish + Testing + Deploy | MVP live, Monitoring aktiv |
| **6** | 2. Quelle (oeffentlichevergabe.de) | Deutsche Ausschreibungen direkt |

---

## 10. Quellen

- [Supabase Pricing](https://supabase.com/pricing) — Free: 500 MB, Pro: $25/Mo
- [Supabase Pricing Breakdown 2026](https://www.metacto.com/blogs/the-true-cost-of-supabase-a-comprehensive-guide-to-pricing-integration-and-maintenance)
- [Resend vs Postmark Vergleich](https://www.sequenzy.com/versus/resend-vs-postmark) — Free 3K/Mo, Pro $20/Mo
- [Email API Pricing Comparison 2026](https://www.buildmvpfast.com/api-costs/email)
- [TED API Dokumentation](https://docs.ted.europa.eu/api/latest/index.html) — v3, JSON, 700 req/min
- [TED Search API](https://docs.ted.europa.eu/api/latest/search.html) — CPV + NUTS Filter
- [oeffentlichevergabe.de](https://oeffentlichevergabe.de) — DE-Vergabeplattform, REST API
- [OpenTender.eu](https://opentender.eu) — EU-weite Vergabedaten, REST + Bulk
