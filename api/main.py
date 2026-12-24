import json
import os

import psycopg2
from fastapi import FastAPI, HTTPException
from pymongo import MongoClient

app = FastAPI(title="Unseen API")

# Datos de conexion (vienen del docker-compose)
POSTGRES_HOST = os.getenv("POSTGRES_HOST", "localhost")
POSTGRES_USER = os.getenv("POSTGRES_USER", "postgres")
POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD")  # sin valor por defecto: viene del .env
POSTGRES_DB = os.getenv("POSTGRES_DB", "Unseen")

MONGO_HOST = os.getenv("MONGO_HOST", "localhost")
MONGO_USER = os.getenv("MONGO_USER", "admin")
MONGO_PASSWORD = os.getenv("MONGO_PASSWORD")  # sin valor por defecto: viene del .env


def comprobar_postgres():
    # Si falta la contraseña no intentamos conectar: lo decimos claramente
    if not POSTGRES_PASSWORD:
        return "error: falta la variable de entorno POSTGRES_PASSWORD (revisa el .env)"
    try:
        conexion = psycopg2.connect(
            host=POSTGRES_HOST,
            port=5432,
            user=POSTGRES_USER,
            password=POSTGRES_PASSWORD,
            dbname=POSTGRES_DB,
            connect_timeout=3,
        )
        conexion.close()
        return "ok"
    except Exception as e:
        return "error: " + str(e)


def comprobar_mongo():
    # Si falta la contraseña no intentamos conectar: lo decimos claramente
    if not MONGO_PASSWORD:
        return "error: falta la variable de entorno MONGO_PASSWORD (revisa el .env)"
    try:
        cliente = MongoClient(
            host=MONGO_HOST,
            port=27017,
            username=MONGO_USER,
            password=MONGO_PASSWORD,
            serverSelectionTimeoutMS=3000,
        )
        cliente.admin.command("ping")
        cliente.close()
        return "ok"
    except Exception as e:
        return "error: " + str(e)


@app.get("/api/health")
def health():
    postgres = comprobar_postgres()
    mongo = comprobar_mongo()

    if postgres == "ok" and mongo == "ok":
        status = "ok"
    else:
        status = "error"

    return {"status": status, "postgres": postgres, "mongo": mongo}


# Pobreza por región: media del RWI de los puntos que caen dentro y rango 0-100
# (100 = la región más pobre del país). Solo se ordenan las regiones con datos.
# El contorno se simplifica (~500 m) para que el GeoJSON pese ~100 KB y no 7 MB.
CONSULTA_GAP = """
WITH media AS (
    SELECT a.id, a.name, a.geom, COUNT(w.id) AS puntos, AVG(w.rwi) AS rwi_medio
    FROM admin_areas a
    LEFT JOIN wealth_cells w
        ON w.country_code = a.country_code AND ST_Intersects(a.geom, w.geom)
    WHERE a.country_code = %s AND a.level = 1
    GROUP BY a.id, a.name, a.geom
),
rango AS (
    SELECT id, ROUND((PERCENT_RANK() OVER (ORDER BY rwi_medio DESC) * 100)::numeric, 1) AS pobreza
    FROM media
    WHERE rwi_medio IS NOT NULL
)
SELECT m.name, m.puntos, r.pobreza,
       ST_AsGeoJSON(ST_SimplifyPreserveTopology(m.geom, 0.005), 4) AS geometria
FROM media m
LEFT JOIN rango r ON r.id = m.id
ORDER BY m.name
"""


def conectar_postgres():
    return psycopg2.connect(
        host=POSTGRES_HOST,
        port=5432,
        user=POSTGRES_USER,
        password=POSTGRES_PASSWORD,
        dbname=POSTGRES_DB,
        connect_timeout=3,
    )


def buscar_codigo_pais(cursor, iso3):
    # El front usa ISO3 (KEN) y la base guarda ISO2 (KE)
    cursor.execute("SELECT code FROM countries WHERE iso3 = %s", (iso3,))
    fila = cursor.fetchone()
    return fila[0] if fila else None


def crear_feature(nombre, puntos, pobreza, geometria):
    if puntos > 0:
        notas = f"Pobreza: rango 0-100 (100 = más pobre) según el RWI medio de {puntos} puntos (Meta). Ayuda: pendiente (IATI)."
    else:
        notas = "Sin puntos RWI en esta región. Ayuda: pendiente (IATI)."
    return {
        "type": "Feature",
        "properties": {
            "name": nombre,
            "pobreza": float(pobreza) if pobreza is not None else None,
            # Todavía sin datos: null, nunca 0 ni un valor inventado
            "ayuda": None,
            "brecha": None,
            "population": None,
            "ngos": None,
            "notes": notas,
        },
        "geometry": json.loads(geometria),
    }


@app.get("/api/gap")
def gap(country: str):
    conexion = conectar_postgres()
    with conexion.cursor() as cursor:
        codigo = buscar_codigo_pais(cursor, country.upper())
        cursor.execute(CONSULTA_GAP, (codigo,))
        filas = cursor.fetchall()
    conexion.close()

    if codigo is None:
        raise HTTPException(status_code=404, detail=f"País desconocido: {country}")
    if not filas:
        raise HTTPException(status_code=404, detail=f"Todavía no hay regiones cargadas para {country}")

    features = [crear_feature(nombre, puntos, pobreza, geometria) for nombre, puntos, pobreza, geometria in filas]
    return {"type": "FeatureCollection", "features": features}