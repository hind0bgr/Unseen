-- 02_ajustes.sql — Ajustes al esquema inicial (01_schema.sql)
-- Se ejecuta después de 01_schema.sql (Postgres ejecuta los ficheros de
-- /docker-entrypoint-initdb.d por orden alfabético). No tocamos 01_schema.sql:
-- todos los cambios de esquema van en ficheros nuevos.


-- 1. countries.context: aceptar también 'posconflicto' y 'guerra'
-- En 01 el CHECK no tiene nombre, así que Postgres lo llamó
-- countries_context_check (tabla_columna_check). Lo borramos y lo creamos de nuevo.
ALTER TABLE countries DROP CONSTRAINT IF EXISTS countries_context_check;
ALTER TABLE countries ADD CONSTRAINT countries_context_check
    CHECK (context IN ('paz', 'crisis', 'posconflicto', 'guerra'));

COMMENT ON TABLE countries IS 'Países de la demo. context = paz | crisis | posconflicto | guerra; poverty_rate = tasa nacional (Banco Mundial / HAPI).';


-- 2. crisis_indicators.population: población de la zona para calcular tasas
-- Ejemplo: personas desplazadas por cada 1.000 habitantes = displaced * 1000 / population
ALTER TABLE crisis_indicators
    ADD COLUMN IF NOT EXISTS population INTEGER CHECK (population >= 0);

COMMENT ON COLUMN crisis_indicators.population IS 'Población de la zona (o del país si admin_area_id es NULL). Sirve para calcular tasas.';


-- 3. crisis_indicators: una sola fila por país + zona + fecha
-- NULLS NOT DISTINCT (Postgres 15+): dos filas con admin_area_id NULL
-- (datos a nivel de país) también cuentan como repetidas.
CREATE UNIQUE INDEX IF NOT EXISTS uq_crisis_pais_area_fecha
    ON crisis_indicators (country_code, admin_area_id, metric_date)
    NULLS NOT DISTINCT;
