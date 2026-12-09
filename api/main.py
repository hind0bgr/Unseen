import os

import psycopg2
from fastapi import FastAPI
from pymongo import MongoClient

app = FastAPI(title="Unseen API")

# Datos de conexion (vienen del docker-compose)
POSTGRES_HOST = os.getenv("POSTGRES_HOST", "localhost")
POSTGRES_USER = os.getenv("POSTGRES_USER", "postgres")
POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD", "Unseen123")
POSTGRES_DB = os.getenv("POSTGRES_DB", "Unseen")

MONGO_HOST = os.getenv("MONGO_HOST", "localhost")
MONGO_USER = os.getenv("MONGO_USER", "admin")
MONGO_PASSWORD = os.getenv("MONGO_PASSWORD", "Unseen123")


def comprobar_postgres():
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