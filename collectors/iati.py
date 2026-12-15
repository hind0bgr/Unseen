"""Colector de IATI Datastore: descarga las actividades de un país y las guarda tal cual en Mongo (raw_iati).

Uso:
    python collectors/iati.py KE
    python collectors/iati.py KE CO SD MM

El país va en ISO2 (IATI usa recipient_country_code = KE, CO, SD, MM...).

Cada actividad se guarda como un documento con:
    _id           "<pais>:<id del Datastore>"
    pais          código ISO2 pedido
    descargado    fecha de descarga (UTC)
    data          la actividad tal cual la devuelve el Datastore

Se usa el id interno del Datastore y no iati_identifier porque este se repite
(en Kenia hay uno que sale 264 veces). Volver a ejecutar el colector no duplica
documentos. Una actividad con varios países receptores se guarda una vez por país.

Necesita IATI_API_KEY y MONGO_PASSWORD en el .env de la raíz del repo.
"""

import argparse
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import requests
from pymongo import MongoClient, ReplaceOne

URL = "https://api.iatistandard.org/datastore/activity/select"
FILAS = 1000  # actividades por página (máximo del Datastore)
PAUSA = 1  # segundos entre páginas: la API corta a ~1 petición por segundo
COLECCION = "raw_iati"


def cargar_env():
    """Lee el .env de la raíz del repo sin pisar variables ya definidas."""
    fichero = Path(__file__).resolve().parent.parent / ".env"
    if not fichero.exists():
        return
    for linea in fichero.read_text(encoding="utf-8").splitlines():
        linea = linea.strip()
        if not linea or linea.startswith("#") or "=" not in linea:
            continue
        clave, valor = linea.split("=", 1)
        os.environ.setdefault(clave.strip(), valor.strip())


def pedir_pagina(sesion, pais, inicio, intentos=5):
    """Devuelve (total, actividades) de una página. Espera y reintenta si hay 429 o errores de red."""
    params = {
        "q": f"recipient_country_code:{pais}",
        "fl": "*,id",  # sin "id" el Datastore no lo devuelve
        "sort": "id asc",  # orden fijo para que las páginas no se solapen
        "start": inicio,
        "rows": FILAS,
        "wt": "json",
    }
    for intento in range(1, intentos + 1):
        try:
            r = sesion.get(URL, params=params, timeout=120)
        except requests.RequestException as e:
            error, espera = str(e), 10 * intento
        else:
            if r.status_code == 200:
                respuesta = r.json()["response"]
                return respuesta["numFound"], respuesta["docs"]
            if r.status_code not in (429, 500, 502, 503, 504):
                r.raise_for_status()
            error = f"HTTP {r.status_code}"
            espera = int(r.headers.get("Retry-After", 0)) + 2 * intento
        print(f"    {error}; reintento {intento}/{intentos} en {espera}s", file=sys.stderr)
        time.sleep(espera)
    raise RuntimeError(f"No se pudo descargar {pais} (start {inicio})")


def conectar_mongo():
    cliente = MongoClient(
        host=os.getenv("MONGO_HOST", "localhost"),
        port=int(os.getenv("MONGO_PORT", "27017")),
        username=os.getenv("MONGO_USER", "admin"),
        password=os.getenv("MONGO_PASSWORD"),
        serverSelectionTimeoutMS=5000,
    )
    cliente.admin.command("ping")
    return cliente


def descargar_pais(sesion, coleccion, pais):
    ahora = datetime.now(timezone.utc)
    inicio, total, guardadas = 0, None, 0
    print(f"[{pais}] {URL}")
    while total is None or inicio < total:
        total, actividades = pedir_pagina(sesion, pais, inicio)
        if not actividades:
            break
        operaciones = [
            ReplaceOne(
                {"_id": f"{pais}:{a['id']}"},
                {"pais": pais, "descargado": ahora, "data": a},
                upsert=True,
            )
            for a in actividades
        ]
        coleccion.bulk_write(operaciones, ordered=False)
        guardadas += len(actividades)
        inicio += len(actividades)
        print(f"    {guardadas} de {total}")
        time.sleep(PAUSA)
    return guardadas


def main():
    cargar_env()
    parser = argparse.ArgumentParser(description="Descarga actividades de IATI Datastore a Mongo (raw_iati)")
    parser.add_argument("paises", nargs="+", help="códigos ISO2, p. ej. KE")
    parser.add_argument("--db", default=os.getenv("MONGO_DB", "unseen"), help="base de datos de Mongo")
    args = parser.parse_args()

    api_key = os.getenv("IATI_API_KEY")
    if not api_key:
        sys.exit("Falta IATI_API_KEY en el .env")

    paises = [p.upper() for p in args.paises]
    malos = [p for p in paises if len(p) != 2]
    if malos:
        sys.exit(f"Los países van en ISO2 (KE, CO, SD, MM...), no {malos}")

    cliente = conectar_mongo()
    coleccion = cliente[args.db][COLECCION]
    coleccion.create_index("pais")

    sesion = requests.Session()
    sesion.headers["Ocp-Apim-Subscription-Key"] = api_key

    for pais in paises:
        guardadas = descargar_pais(sesion, coleccion, pais)
        print(f"    hecho: {guardadas} actividades guardadas en {args.db}.{COLECCION}")

    cliente.close()


if __name__ == "__main__":
    main()
