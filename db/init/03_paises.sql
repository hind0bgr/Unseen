-- 03_paises.sql — Países piloto del proyecto
-- Kenia y Nicaragua: son los países de los que tenemos datos en data/seed
-- (RWI de Meta y polígonos ADM1/ADM2 de geoBoundaries).
-- ON CONFLICT DO NOTHING: si el país ya existe no da error, así se puede
-- volver a ejecutar sin problemas.

INSERT INTO countries (code, iso3, name, context) VALUES
    ('KE', 'KEN', 'Kenia',     'paz'),
    ('NI', 'NIC', 'Nicaragua', 'crisis')
ON CONFLICT DO NOTHING;
