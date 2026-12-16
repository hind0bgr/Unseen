"""Colector de HDX HAPI: descarga datos de un país y los guarda tal cual en Mongo (raw_hapi).

Uso:
    python collectors/hapi.py SDN
    python collectors/hapi.py SDN --endpoints conflictos financiacion necesidades
    python collectors/hapi.py SDN --endpoints todos

Cada registro se guarda como un documento con:
    endpoint      nombre corto del endpoint (p. ej. "conflictos")
    ruta          ruta de la API (p. ej. "coordination-context/conflict-events")
    pais          código ISO3 pedido
    descargado    fecha de descarga (UTC)
    data          el registro tal cual lo devuelve HAPI

El _id es un hash del endpoint y del registro, así que volver a ejecutar el
colector no duplica documentos.

Necesita HAPI_APP_IDENTIFIER y MONGO_PASSWORD en el .env de la raíz del repo.
"""

import argparse
import hashlib
import json
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import requests
from pymongo import MongoClient, ReplaceOne

URL_BASE = "https://hapi.humdata.org/api/v2"
LIMITE = 10000  # máximo que permite HAPI por página
COLECCION = "raw_hapi"

# nombre corto -> (ruta, parámetro con el que se filtra el país)
ENDPOINTS = {
    "conflictos": ("coordination-context/conflict-events", "location_code"),
    "financiacion": ("coordination-context/funding", "location_code"),
    "necesidades": ("affected-people/humanitarian-needs", "location_code"),
    "desplazados": ("affected-people/idps", "location_code"),
    "presencia": ("coordination-context/operational-presence", "location_code"),
    "ipc": ("food-security-nutrition-poverty/food-security", "location_code"),
    "pobreza": ("food-security-nutrition-poverty/poverty-rate", "location_code"),
    "poblacion": ("geography-infrastructure/baseline-population", "location_code"),
    "riesgo": ("coordination-context/national-risk", "location_code"),
    "refugiados": ("affected-people/refugees-persons-of-concern", "origin_location_code"),
}
POR_DEFECTO = ["conflictos", "financiacion"]


class ErrorDeDatos(Exception):
    """HAPI devuelve 500 porque algún registro de la página no cumple su propio esquema."""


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


def pedir_pagina(sesion, ruta, params, offset, limit, intentos=4):
    """Devuelve la lista de registros de una página. Reintenta si hay errores de red o 502/503/504."""
    params = dict(params, offset=offset, limit=limit, output_format="json")
    for intento in range(1, intentos + 1):
        try:
            r = sesion.get(f"{URL_BASE}/{ruta}", params=params, timeout=120)
        except requests.RequestException as e:
            error = str(e)
        else:
            if r.status_code == 200:
                return r.json()["data"]
            if r.status_code == 500 and "error_sample_list" in r.text:
                raise ErrorDeDatos(r.text[:300])
            if r.status_code not in (429, 502, 503, 504):
                r.raise_for_status()
            error = f"HTTP {r.status_code}"
        espera = 5 * intento
        print(f"    {error}; reintento {intento}/{intentos} en {espera}s", file=sys.stderr)
        time.sleep(espera)
    raise RuntimeError(f"No se pudo descargar {ruta} (offset {offset})")


def pedir_tramo(sesion, ruta, params, offset, limit, saltados):
    """Pide un tramo; si HAPI falla por un registro inválido, parte el tramo en dos
    hasta aislar los registros rotos, que se saltan y se apuntan en `saltados`.
    Devuelve (registros, se_acabaron_los_datos)."""
    try:
        datos = pedir_pagina(sesion, ruta, params, offset, limit)
        return datos, len(datos) < limit
    except ErrorDeDatos:
        if limit == 1:
            saltados.append(offset)
            return [], False
        mitad = limit // 2
        primera, fin = pedir_tramo(sesion, ruta, params, offset, mitad, saltados)
        if fin:
            return primera, True
        segunda, fin = pedir_tramo(sesion, ruta, params, offset + mitad, limit - mitad, saltados)
        return primera + segunda, fin


def descargar(sesion, ruta, params):
    """Recorre todas las páginas de un endpoint y va devolviendo cada página."""
    offset = 0
    saltados = []
    while True:
        datos, fin = pedir_tramo(sesion, ruta, params, offset, LIMITE, saltados)
        yield datos
        if fin:
            break
        offset += LIMITE
    if saltados:
        print(f"    AVISO: HAPI no deja leer {len(saltados)} registros (offsets {saltados}); se han saltado")


def id_documento(endpoint, registro):
    texto = endpoint + json.dumps(registro, sort_keys=True, ensure_ascii=False)
    return hashlib.sha1(texto.encode("utf-8")).hexdigest()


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


def main():
    parser = argparse.ArgumentParser(description="Descarga datos de HDX HAPI a Mongo (raw_hapi)")
    parser.add_argument("pais", help="código ISO3 del país, p. ej. SDN")
    parser.add_argument(
        "--endpoints",
        nargs="+",
        default=POR_DEFECTO,
        help=f"endpoints a descargar: {', '.join(ENDPOINTS)} o 'todos' (por defecto: {' '.join(POR_DEFECTO)})",
    )
    parser.add_argument("--db", default=os.getenv("MONGO_DB", "unseen"), help="base de datos de Mongo")
    args = parser.parse_args()

    cargar_env()
    app_id = os.getenv("HAPI_APP_IDENTIFIER")
    if not app_id:
        sys.exit("Falta HAPI_APP_IDENTIFIER en el .env")

    pais = args.pais.upper()
    if len(pais) != 3:
        sys.exit("El país tiene que ser un código ISO3, p. ej. SDN")
    nombres = list(ENDPOINTS) if "todos" in args.endpoints else args.endpoints
    desconocidos = [n for n in nombres if n not in ENDPOINTS]
    if desconocidos:
        sys.exit(f"Endpoints desconocidos: {desconocidos}. Opciones: {', '.join(ENDPOINTS)}")

    cliente = conectar_mongo()
    coleccion = cliente[args.db][COLECCION]
    coleccion.create_index([("endpoint", 1), ("pais", 1)])

    sesion = requests.Session()
    sesion.headers["Accept"] = "application/json"

    for nombre in nombres:
        ruta, campo_pais = ENDPOINTS[nombre]
        params = {"app_identifier": app_id, campo_pais: pais}
        ahora = datetime.now(timezone.utc)
        total = 0
        print(f"[{nombre}] {ruta} ({pais})")
        for pagina in descargar(sesion, ruta, params):
            if not pagina:
                continue
            operaciones = [
                ReplaceOne(
                    {"_id": id_documento(nombre, r)},
                    {"endpoint": nombre, "ruta": ruta, "pais": pais, "descargado": ahora, "data": r},
                    upsert=True,
                )
                for r in pagina
            ]
            coleccion.bulk_write(operaciones, ordered=False)
            total += len(pagina)
            print(f"    {total} registros")
        print(f"    hecho: {total} registros guardados en {args.db}.{COLECCION}")

    cliente.close()


if __name__ == "__main__":
    main()
