-- =============================================================================
-- 01_schema.sql — Esquema inicial del proyecto Nadie Invisible
-- -----------------------------------------------------------------------------
-- Se ejecuta automáticamente la primera vez que arranca el contenedor postgres
-- (la imagen oficial ejecuta los .sql de /docker-entrypoint-initdb.d solo si el
-- volumen de datos está vacío). Es idempotente: CREATE ... IF NOT EXISTS.
--
-- Requisitos que cubre (guía técnica, sección "Bases de datos"):
--   countries, admin_areas, wealth_cells, organizations, projects,
--   building_checks, crisis_indicators, risk_scores y dossiers.
--   Geometrías en WGS84 (SRID 4326) e índices espaciales GIST.
--
-- Convenio de códigos de país:
--   countries.code  = ISO 3166-1 alpha-2 (IATI usa KE, CO, SD, MM)
--   countries.iso3  = ISO 3166-1 alpha-3 (HAPI / UCDP usan KEN, COL, SDN, MMR)
--   Las tablas hijas guardan alpha-2; los colectores traducen al insertar.
-- =============================================================================

CREATE EXTENSION IF NOT EXISTS postgis;

-- -----------------------------------------------------------------------------
-- 1. countries — catálogo de países de la demo y su contexto
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS countries (
    code          CHAR(2) PRIMARY KEY,
    iso3          CHAR(3) NOT NULL UNIQUE,
    name          TEXT NOT NULL,
    context       TEXT NOT NULL CHECK (context IN ('paz', 'crisis')),
    poverty_rate  NUMERIC(5,2) CHECK (poverty_rate BETWEEN 0 AND 100),
    created_at    TIMESTAMPTZ NOT NULL DEFAULT now()
);

COMMENT ON TABLE  countries IS 'Países de la demo. context = paz | crisis; poverty_rate = tasa nacional (Banco Mundial / HAPI).';
COMMENT ON COLUMN countries.code IS 'ISO 3166-1 alpha-2 (IATI).';
COMMENT ON COLUMN countries.iso3 IS 'ISO 3166-1 alpha-3 (HAPI/UCDP).';

-- -----------------------------------------------------------------------------
-- 2. admin_areas — regiones (ADM1) y distritos (ADM2) con polígonos
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS admin_areas (
    id            BIGSERIAL PRIMARY KEY,
    country_code  CHAR(2) NOT NULL REFERENCES countries(code) ON DELETE CASCADE,
    level         SMALLINT NOT NULL CHECK (level BETWEEN 1 AND 2),
    name          TEXT NOT NULL,
    pcode         TEXT,
    geom          geometry(MultiPolygon, 4326) NOT NULL,
    source        TEXT,
    created_at    TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE (country_code, level, name)
);

COMMENT ON TABLE  admin_areas IS 'Límites administrativos (geoBoundaries). Cargar con ST_Multi(geom) porque la columna es MultiPolygon.';
COMMENT ON COLUMN admin_areas.level IS '1 = región, 2 = distrito.';
COMMENT ON COLUMN admin_areas.pcode IS 'P-code de OCHA (p. ej. SD01, SD01001). HAPI filtra por P-code, no por nombre: sin este campo no se puede cruzar con crisis_indicators.';

-- -----------------------------------------------------------------------------
-- 3. wealth_cells — rejilla RWI de Meta (2,4 km)
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS wealth_cells (
    id              BIGSERIAL PRIMARY KEY,
    country_code    CHAR(2) NOT NULL REFERENCES countries(code) ON DELETE CASCADE,
    geom            geometry(Point, 4326) NOT NULL,
    rwi             NUMERIC(10,4) NOT NULL,
    rwi_error       NUMERIC(10,4),
    rwi_percentile  NUMERIC(5,2) CHECK (rwi_percentile BETWEEN 0 AND 100),
    source          TEXT NOT NULL DEFAULT 'Meta RWI',
    created_at      TIMESTAMPTZ NOT NULL DEFAULT now()
);

COMMENT ON TABLE  wealth_cells IS 'Relative Wealth Index de Meta. rwi_percentile = percentil dentro del país (el índice es relativo, no comparable entre países).';

-- -----------------------------------------------------------------------------
-- 4. organizations — ONG y donantes
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS organizations (
    id            BIGSERIAL PRIMARY KEY,
    external_ref  TEXT UNIQUE,
    name          TEXT NOT NULL,
    type          TEXT,
    founded_at    DATE,
    created_at    TIMESTAMPTZ NOT NULL DEFAULT now()
);

COMMENT ON TABLE  organizations IS 'Organizaciones que ejecutan o financian proyectos. external_ref = identificador en IATI / Banco Mundial.';
COMMENT ON COLUMN organizations.founded_at IS 'Fecha de creación de la organización (señal de antigüedad para org_features).';

-- -----------------------------------------------------------------------------
-- 5. projects — proyectos IATI y Banco Mundial
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS projects (
    id                 BIGSERIAL PRIMARY KEY,
    external_id        TEXT NOT NULL UNIQUE,
    org_id             BIGINT REFERENCES organizations(id) ON DELETE SET NULL,
    country_code       CHAR(2) REFERENCES countries(code) ON DELETE SET NULL,
    title              TEXT,
    description        TEXT,
    sector             TEXT,
    budget             NUMERIC(18,2) CHECK (budget >= 0),
    currency           CHAR(3),
    start_date         DATE,
    end_date           DATE,
    status             TEXT,
    geom               geometry(Point, 4326),
    location_precision TEXT CHECK (location_precision IN ('exacta', 'aproximada', 'capital', 'sin_ubicacion')),
    location_source    TEXT,
    created_at         TIMESTAMPTZ NOT NULL DEFAULT now(),
    CHECK (end_date IS NULL OR start_date IS NULL OR end_date >= start_date)
);

COMMENT ON TABLE  projects IS 'Proyectos de ayuda. location_precision marca la calidad de la coordenada (las coordenadas de capital son una señal de transparencia).';
COMMENT ON COLUMN projects.external_id IS 'iati_identifier / id del proyecto del Banco Mundial.';
COMMENT ON COLUMN projects.description IS 'Texto de la actividad; lo usa org_features para detectar descripciones duplicadas (TF-IDF + MinHashLSH).';
COMMENT ON COLUMN projects.country_code IS 'País receptor (IATI recipient_country_code / Banco Mundial). Permite filtrar aunque el proyecto no tenga coordenada.';

-- -----------------------------------------------------------------------------
-- 6. building_checks — verificación de proyectos con Open Buildings
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS building_checks (
    id               BIGSERIAL PRIMARY KEY,
    project_id       BIGINT NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
    year_before      SMALLINT NOT NULL,
    year_after       SMALLINT NOT NULL,
    buildings_before INTEGER CHECK (buildings_before >= 0),
    buildings_after  INTEGER CHECK (buildings_after >= 0),
    result           TEXT NOT NULL CHECK (result IN ('sin_cambio', 'construccion', 'posible_fantasma', 'no_verificable')),
    checked_at       TIMESTAMPTZ NOT NULL DEFAULT now(),
    notes            TEXT,
    UNIQUE (project_id, year_before, year_after)
);

COMMENT ON TABLE  building_checks IS 'Comparación de edificios (Open Buildings) antes/después del proyecto. posible_fantasma = se declaró infraestructura y no aparece construcción.';

-- -----------------------------------------------------------------------------
-- 7. crisis_indicators — conflicto, necesidades y financiación por región
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS crisis_indicators (
    id                 BIGSERIAL PRIMARY KEY,
    country_code       CHAR(2) NOT NULL REFERENCES countries(code) ON DELETE CASCADE,
    admin_area_id      BIGINT REFERENCES admin_areas(id) ON DELETE CASCADE,
    metric_date        DATE NOT NULL,
    conflict_events    INTEGER CHECK (conflict_events >= 0),
    fatalities         INTEGER CHECK (fatalities >= 0),
    people_in_need     INTEGER CHECK (people_in_need >= 0),
    displaced          INTEGER CHECK (displaced >= 0),
    funding_requested  NUMERIC(18,2) CHECK (funding_requested >= 0),
    funding_received   NUMERIC(18,2) CHECK (funding_received >= 0),
    orgs_present       INTEGER CHECK (orgs_present >= 0),
    source             TEXT NOT NULL DEFAULT 'HDX HAPI',
    created_at         TIMESTAMPTZ NOT NULL DEFAULT now()
);

COMMENT ON TABLE  crisis_indicators IS 'Indicadores humanitarios (HAPI/ACLED/FTS) por región y fecha. admin_area_id NULL = dato a nivel de país.';

-- -----------------------------------------------------------------------------
-- 8. risk_scores — puntuación de anomalía por organización y por región
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS risk_scores (
    id             BIGSERIAL PRIMARY KEY,
    org_id         BIGINT REFERENCES organizations(id) ON DELETE CASCADE,
    admin_area_id  BIGINT REFERENCES admin_areas(id) ON DELETE CASCADE,
    score          NUMERIC(6,5) NOT NULL CHECK (score BETWEEN 0 AND 1),
    method         TEXT NOT NULL,
    model_version  TEXT NOT NULL,
    features       JSONB,
    created_at     TIMESTAMPTZ NOT NULL DEFAULT now(),
    CHECK (org_id IS NOT NULL OR admin_area_id IS NOT NULL)
);

COMMENT ON TABLE  risk_scores IS 'Salida del modelo de anomalías. features guarda los valores usados para poder explicar el score.';
COMMENT ON COLUMN risk_scores.method IS 'p. ej. isolation_forest, kmeans_distancia, reglas.';

-- -----------------------------------------------------------------------------
-- 9. dossiers — informes generados por el LLM
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS dossiers (
    id             BIGSERIAL PRIMARY KEY,
    org_id         BIGINT REFERENCES organizations(id) ON DELETE CASCADE,
    admin_area_id  BIGINT REFERENCES admin_areas(id) ON DELETE CASCADE,
    llm_model      TEXT,
    prompt_version TEXT,
    content        TEXT NOT NULL,
    evidence       JSONB,
    generated_at   TIMESTAMPTZ NOT NULL DEFAULT now(),
    CHECK (org_id IS NOT NULL OR admin_area_id IS NOT NULL)
);

COMMENT ON TABLE  dossiers IS 'Informes del LLM. evidence = hechos estructurados y fuentes citadas; content no debe afirmar fraude.';

-- -----------------------------------------------------------------------------
-- Índices espaciales (GIST) — obligatorios para consultas espaciales
-- -----------------------------------------------------------------------------
CREATE INDEX IF NOT EXISTS idx_admin_areas_geom   ON admin_areas   USING GIST (geom);
CREATE INDEX IF NOT EXISTS idx_wealth_cells_geom  ON wealth_cells  USING GIST (geom);
CREATE INDEX IF NOT EXISTS idx_projects_geom      ON projects      USING GIST (geom);

-- -----------------------------------------------------------------------------
-- Índices de apoyo (joins y filtros habituales)
-- -----------------------------------------------------------------------------
CREATE INDEX IF NOT EXISTS idx_admin_areas_country  ON admin_areas (country_code);
CREATE UNIQUE INDEX IF NOT EXISTS uq_admin_areas_pcode ON admin_areas (country_code, pcode) WHERE pcode IS NOT NULL;
CREATE INDEX IF NOT EXISTS idx_wealth_cells_country ON wealth_cells (country_code);
CREATE INDEX IF NOT EXISTS idx_projects_org         ON projects (org_id);
CREATE INDEX IF NOT EXISTS idx_projects_country     ON projects (country_code);
CREATE INDEX IF NOT EXISTS idx_projects_dates       ON projects (start_date, end_date);
CREATE INDEX IF NOT EXISTS idx_crisis_area_date     ON crisis_indicators (admin_area_id, metric_date);
CREATE INDEX IF NOT EXISTS idx_crisis_country_date  ON crisis_indicators (country_code, metric_date);
CREATE INDEX IF NOT EXISTS idx_risk_scores_org      ON risk_scores (org_id);
CREATE INDEX IF NOT EXISTS idx_risk_scores_area     ON risk_scores (admin_area_id);
CREATE INDEX IF NOT EXISTS idx_risk_scores_score    ON risk_scores (score DESC);
CREATE INDEX IF NOT EXISTS idx_dossiers_org         ON dossiers (org_id);
CREATE INDEX IF NOT EXISTS idx_dossiers_area        ON dossiers (admin_area_id);
