"""Carga los ficheros de data/seed en Postgres.

Uso:
    docker compose run --rm --build collectors python cargar_semillas.py

Por ahora carga los 47 condados de Kenia (ADM1 de geoBoundaries) en admin_areas.
Se puede volver a ejecutar: si una región ya existe, se actualiza su contorno.
"""

import json
import os
from pathlib import Path

import psycopg2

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


def main():
    conexion = conectar_postgres()
    # with conexion: hace commit al final, o deshace todo si hay un error
    with conexion, conexion.cursor() as cursor:
        cargar_regiones(cursor, "KE", "geoBoundaries-KEN-ADM1.geojson", 1)
    conexion.close()


if __name__ == "__main__":
    main()
