-- OSINT Vergabe — Row Level Security Policies
-- RLS von Anfang an aktiviert (Adversarial Review Anforderung)

-- RLS aktivieren auf allen Tabellen
ALTER TABLE buyers ENABLE ROW LEVEL SECURITY;
ALTER TABLE suppliers ENABLE ROW LEVEL SECURITY;
ALTER TABLE tenders ENABLE ROW LEVEL SECURITY;
ALTER TABLE indicator_scores ENABLE ROW LEVEL SECURITY;
ALTER TABLE composite_scores ENABLE ROW LEVEL SECURITY;
ALTER TABLE pipeline_runs ENABLE ROW LEVEL SECURITY;
ALTER TABLE quarantine_records ENABLE ROW LEVEL SECURITY;

-- Leserechte fuer authentifizierte User (Dashboard)
CREATE POLICY "Authentifizierte User koennen Tenders lesen"
    ON tenders FOR SELECT
    USING (auth.role() = 'authenticated');

CREATE POLICY "Authentifizierte User koennen Buyers lesen"
    ON buyers FOR SELECT
    USING (auth.role() = 'authenticated');

CREATE POLICY "Authentifizierte User koennen Suppliers lesen"
    ON suppliers FOR SELECT
    USING (auth.role() = 'authenticated');

CREATE POLICY "Authentifizierte User koennen Scores lesen"
    ON indicator_scores FOR SELECT
    USING (auth.role() = 'authenticated');

CREATE POLICY "Authentifizierte User koennen Composite Scores lesen"
    ON composite_scores FOR SELECT
    USING (auth.role() = 'authenticated');

CREATE POLICY "Authentifizierte User koennen Pipeline Runs lesen"
    ON pipeline_runs FOR SELECT
    USING (auth.role() = 'authenticated');

CREATE POLICY "Authentifizierte User koennen Quarantine lesen"
    ON quarantine_records FOR SELECT
    USING (auth.role() = 'authenticated');

-- HINWEIS: Service Key (service_role) umgeht RLS automatisch.
-- Service Key NUR in Backend-Scripts verwenden, NIEMALS im Frontend!
