"""Carga los ficheros de data/seed en Postgres.

Uso:
    docker compose run --rm --build collectors python cargar_semillas.py

Carga para Kenia:
    - los 47 condados (ADM1 de geoBoundaries) en admin_areas
    - los puntos del Relative Wealth Index de Meta en wealth_cells

Se puede volver a ejecutar sin crear duplicados: los condados se actualizan
y los puntos del país se borran y se vuelven a cargar.
"""

import json
import os
from pathlib import Path

import pandas as pd
import psycopg2
from sqlalchemy import URL, create_engine, text

CARPETA_SEED = Path(os.getenv("SEED_DIR", "/data/seed"))


def conectar_postgres():
    return psycopg2.connect(
        host=os.getenv("POSTGRES_HOST", "localhost"),
        port=5432,
        user=os.getenv("POSTGRES_USER", "postgres"),
        password=os.getenv("POSTGRES_PASSWORD"),
        dbname=os.getenv("POSTGRES_DB", "Unseen"),
    )


def cargar_regiones(cursor, pais, fichero, nivel):
    datos = json.loads((CARPETA_SEED / fichero).read_text(encoding="utf-8"))
    for feature in datos["features"]:
        # ST_Multi: la columna geom es MultiPolygon y muchos condados son Polygon
        cursor.execute(
            """
            INSERT INTO admin_areas (country_code, level, name, geom, source)
            VALUES (%s, %s, %s, ST_Multi(ST_SetSRID(ST_GeomFromGeoJSON(%s), 4326)), 'geoBoundaries')
            ON CONFLICT (country_code, level, name)
            DO UPDATE SET geom = EXCLUDED.geom, source = EXCLUDED.source
            """,
            (pais, nivel, feature["properties"]["shapeName"], json.dumps(feature["geometry"])),
        )
    print(f"{len(datos['features'])} regiones de nivel {nivel} cargadas para {pais}")


def crear_engine():
    # URL.create evita problemas si la contraseña tiene caracteres como @ o /
    url = URL.create(
        "postgresql+psycopg2",
        username=os.getenv("POSTGRES_USER", "postgres"),
        password=os.getenv("POSTGRES_PASSWORD"),
        host=os.getenv("POSTGRES_HOST", "localhost"),
        port=5432,
        database=os.getenv("POSTGRES_DB", "Unseen"),
    )
    return create_engine(url)


def cargar_riqueza(engine, pais, fichero):
    df = pd.read_csv(CARPETA_SEED / fichero)
    # engine.begin(): todo en una transacción (commit al final o nada)
    with engine.begin() as conexion:
        # Tabla de paso: aquí "replace" no es peligroso porque la borramos al final
        df.to_sql("stg_rwi", conexion, if_exists="replace", index=False)

        # wealth_cells no tiene restricción única: borramos el país y lo cargamos de nuevo
        conexion.execute(text("DELETE FROM wealth_cells WHERE country_code = :pais"), {"pais": pais})

        # ST_MakePoint pide primero la longitud y después la latitud
        conexion.execute(text("""
            INSERT INTO wealth_cells (country_code, geom, rwi, rwi_error)
            SELECT :pais, ST_SetSRID(ST_MakePoint(longitude, latitude), 4326), rwi, error
            FROM stg_rwi
        """), {"pais": pais})

        # Percentil dentro del país: 0 = punto más pobre, 100 = punto más rico
        conexion.execute(text("""
            UPDATE wealth_cells w
            SET rwi_percentile = p.percentil
            FROM (
                SELECT id, ROUND((PERCENT_RANK() OVER (ORDER BY rwi) * 100)::numeric, 2) AS percentil
                FROM wealth_cells
                WHERE country_code = :pais
            ) p
            WHERE w.id = p.id
        """), {"pais": pais})

        conexion.execute(text("DROP TABLE stg_rwi"))
    print(f"{len(df)} puntos RWI cargados para {pais}")


def main():
    conexion = conectar_postgres()
    # with conexion: hace commit al final, o deshace todo si hay un error
    with conexion, conexion.cursor() as cursor:
        cargar_regiones(cursor, "KE", "geoBoundaries-KEN-ADM1.geojson", 1)
    conexion.close()

    engine = crear_engine()
    cargar_riqueza(engine, "KE", "ken_relative_wealth_index.csv")


if __name__ == "__main__":
    main()
