"""Cuenta cuántas actividades de IATI tienen ubicación en KE, CO, SD y MM.

Resultados en docs/cobertura_iati.md. No guarda nada en Mongo.

Uso:
    python collectors/iati_cobertura.py
"""

import os
import time
import requests
from pathlib import Path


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


cargar_env()

API_KEY = os.getenv("IATI_API_KEY")

if not API_KEY:
    raise ValueError("No se encuentra IATI_API_KEY en el archivo .env")

URL = "https://api.iatistandard.org/datastore/activity/select"
HEADERS = {"Ocp-Apim-Subscription-Key": API_KEY}

PAISES = {
    "Kenia": "KE",
    "Colombia": "CO",
    "Sudán": "SD",
    "Myanmar": "MM"
}

def consultar_pais(nombre, codigo):
    print(f"\nConsultando {nombre} ({codigo})...")

    inicio = 0
    total = None
    con_ubicacion = 0
    tamano_pagina = 500

    while total is None or inicio < total:
        params = {
            "q": f"recipient_country_code:{codigo}",
            "rows": tamano_pagina,
            "start": inicio,
            "wt": "json"
        }

        for intento in range(5):
            try:
                response = requests.get(
                    URL,
                    headers=HEADERS,
                    params=params,
                    timeout=60
                )

                if response.status_code == 429:
                    espera = int(response.headers.get("Retry-After", 60))
                    print(f"Límite de consultas. Esperando {espera} segundos...")
                    time.sleep(espera)
                    continue

                response.raise_for_status()
                data = response.json()
                break

            except requests.exceptions.RequestException:
                if intento == 4:
                    raise
                time.sleep(30)
        else:
            raise RuntimeError("No se pudo completar la consulta.")

        respuesta = data["response"]
        total = respuesta["numFound"]
        actividades = respuesta["docs"]

        for actividad in actividades:
            tiene_ubicacion = any(
                clave.startswith("location_") and valor not in (None, "", [])
                for clave, valor in actividad.items()
            )
            if tiene_ubicacion:
                con_ubicacion += 1

        inicio += len(actividades)

        print(f"Procesadas {min(inicio, total)} de {total} actividades")

        if not actividades:
            break

        time.sleep(2)

    print(f"Total de actividades: {total}")
    print(f"Actividades con ubicación: {con_ubicacion}")

    return total, con_ubicacion


resultados = {}

for nombre, codigo in PAISES.items():
    resultados[nombre] = consultar_pais(nombre, codigo)

print("\n========== RESULTADOS FINALES ==========")

for nombre, (total, ubicacion) in resultados.items():
    porcentaje = (ubicacion / total * 100) if total else 0
    print(
        f"{nombre}: {ubicacion} de {total} actividades "
        f"tienen ubicación ({porcentaje:.2f} %)"
    )
