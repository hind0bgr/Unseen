import os

import psycopg2
from fastapi import FastAPI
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