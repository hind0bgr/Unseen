# Cobertura geográfica de IATI Datastore

## Objetivo

Analizar la cobertura de actividades de cooperación internacional registradas en IATI Datastore para cuatro países: Kenia, Colombia, Sudán y Myanmar.

Se ha consultado la API de IATI Datastore utilizando el campo `recipient_country_code` para filtrar las actividades de cada país.

## Metodología

Para cada país se han obtenido todas las actividades disponibles en IATI Datastore mediante consultas paginadas.

Se ha considerado que una actividad tiene información de ubicación cuando contiene al menos un campo `location_` con un valor no vacío.

Se ha calculado el porcentaje de cobertura geográfica mediante la fórmula:

**Cobertura geográfica (%) = (Actividades con ubicación / Total de actividades) × 100**

## Resultados

| País | Código | Total de actividades | Actividades con ubicación | Cobertura |
|---|---|---:|---:|---:|
| Kenia | KE | 19.342 | 7.140 | 36,91 % |
| Colombia | CO | 9.515 | 4.907 | 51,57 % |
| Sudán | SD | 8.386 | 3.088 | 36,82 % |
| Myanmar | MM | 7.665 | 2.885 | 37,64 % |

## Análisis de resultados

Colombia presenta la mayor cobertura geográfica, con un 51,57 % de sus actividades incluyendo información de ubicación.

Kenia alcanza una cobertura del 36,91 %, mientras que Myanmar presenta un 37,64 %.

Sudán registra la menor cobertura, con un 36,82 %.

Los resultados muestran que una parte importante de las actividades registradas en IATI no contiene información de ubicación, lo que puede limitar su análisis geográfico.

## Conclusión

IATI Datastore proporciona información de ubicación para una proporción variable de las actividades de cooperación internacional analizadas.

Colombia destaca por tener la mayor proporción de actividades geolocalizadas. En los cuatro países existe margen de mejora en la disponibilidad de información geográfica.

*Nota: los totales pueden variar entre consultas debido a las actualizaciones de los registros de IATI Datastore. Se utilizan los resultados de la última ejecución del análisis.*
## Cómo se ha calculado

Script: `collectors/iati_cobertura.py` (no guarda nada, solo cuenta). Necesita `IATI_API_KEY` en el `.env`.

```
python collectors/iati_cobertura.py
```

La clave se saca en developer.iatistandard.org (suscripción a la API del Datastore) y va en la
cabecera `Ocp-Apim-Subscription-Key`. La API corta a ~1 petición por segundo (HTTP 429).

## Colector (`collectors/iati.py`)

Con el compose levantado e `IATI_API_KEY` y `MONGO_PASSWORD` en el `.env`:

```
pip install -r collectors/requirements.txt
python collectors/iati.py KE
python collectors/iati.py KE CO SD MM
```

o con Docker: `docker compose run --rm collectors python iati.py KE`.

El país va en ISO2 (como `countries.code`). Guarda en la base `unseen` (se cambia con `--db` o
`MONGO_DB`), colección `raw_iati`, un documento por actividad: `{_id, pais, descargado, data}`,
con la actividad tal cual en `data`. El `_id` es `<pais>:<id del Datastore>`: no se usa
`iati_identifier` porque se repite (en Kenia uno aparece 264 veces). Volver a ejecutarlo no
duplica datos.

Carga del 15/12/2026 para Kenia: 19.344 actividades en `raw_iati` (unos 55 s).

## Extra: Banco Mundial (`collectors/worldbank.py`)

API de proyectos del Banco Mundial (`https://search.worldbank.org/api/v2/projects`), no necesita clave.

```
python collectors/worldbank.py KE
```

Guarda en `raw_worldbank` con el mismo formato (`_id` = `KE:P501648`). Se piden todos los
campos (`fl=*`), así que cada proyecto ocupa ~150 KB.

Carga del 15/12/2026 para Kenia: 282 proyectos. Ninguno trae `locations`: para situarlos en el
mapa habrá que usar IATI o los documentos del proyecto.
