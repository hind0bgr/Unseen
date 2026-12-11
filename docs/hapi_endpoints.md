# Endpoints de HDX HAPI para Sudán (SDN)

Exploración hecha el 11/12/2026 contra `https://hapi.humdata.org/api/v2` (API 0.9.6).

## Cómo se llama

- Todas las peticiones llevan el parámetro `app_identifier` (base64 de `nombre_app:email`).
  Va en `.env` como `HAPI_APP_IDENTIFIER`.
- Filtro por país: `location_code=SDN` (ISO3). En refugiados se usa `origin_location_code`
  o `asylum_location_code`.
- Paginación con `limit` (máximo 10.000) y `offset`. La respuesta es `{"data": [...]}`.
- Niveles administrativos: `admin_level` 0 = país, 1 = estado (18 en Sudán, `SD01`...),
  2 = localidad (~190, `SD01001`...). Los códigos son P-codes de OCHA, no los de geoBoundaries:
  habrá que cruzarlos por nombre o con la tabla de P-codes.
- Especificación completa: `https://hapi.humdata.org/openapi.json`.

## Los cuatro que pide el plan

### Eventos de conflicto: `/coordination-context/conflict-events`

- **Fuente:** ACLED, agregado por HDX.
- **Nivel:** solo **admin 2**.
- **Periodo:** mensual, de 1997-01 a 2026-11.
- **Campos:** `admin1_code/name`, `admin2_code/name`, `event_type`, `events`, `fatalities`,
  `reference_period_start/end`.
- **`event_type`:** `political_violence`, `civilian_targeting`, `demonstration`.
- **Volumen:** 211.092 filas (una por localidad × tipo × mes), de las que solo 16.482 tienen
  `events > 0`; hay que paginar.
- **Filtros útiles:** `event_type`, `start_date`, `end_date`.

### Necesidades humanitarias: `/affected-people/humanitarian-needs`

- **Fuente:** HNO (Humanitarian Needs Overview) de OCHA.
- **Nivel:** **admin 0 y admin 2**.
- **Periodo:** anual, 2024 y 2025.
- **Campos:** `sector_code/name`, `category`, `population_status`, `population`.
- **`population_status`:** `INN` (en necesidad), `TGT` (objetivo del plan), `AFF` (afectados),
  `all`.
- **`sector_name`:** Intersectoral, WASH, Protection, Food Security, Health, Nutrition...
- **`category`:** desglose (`total`, `Female`, `Children`, `IDP`...). Ojo: no está normalizado
  (`IDP` / `IDPs`, `Hostcommunities` / `Host Communities`).
- **Volumen:** más de 10.000 filas; hay que paginar.

### Desplazados internos: `/affected-people/idps`

- **Fuente:** DTM de la OIM.
- **Nivel:** admin 1 y admin 2, pero **en Sudán casi no hay datos**: solo 2 filas, de Abyei, de
  julio de 2021.
- **Campos:** `reporting_round`, `assessment_type`, `operation`, `population`.
- **Conclusión:** para desplazados en Sudán habrá que buscar otra fuente (DTM Sudan directamente
  en HDX).

### Financiación: `/coordination-context/funding`

- **Fuente:** FTS de OCHA.
- **Nivel:** solo **admin 0** (país).
- **Periodo:** anual, del 2000 en adelante (un registro por plan o llamamiento).
- **Campos:** `appeal_code`, `appeal_name`, `appeal_type`, `requirements_usd`, `funding_usd`,
  `funding_pct`.
- **Bug de la API:** pidiendo todo junto, el servidor devuelve un error 500 porque 3 registros
  (posiciones 24 a 26) tienen `appeal_type = "Humanitarian needs and response plan"`, que supera
  los 32 caracteres del esquema. Paginando se pueden leer el resto (24 + 32 filas), pero esos 3
  se pierden. El colector los salta y avisa.
- **Duplicados:** de los 56 registros legibles, hay 2 pares idénticos (`appeal_code =
  "Not specified"`). En Mongo quedan 54, porque el `_id` es un hash del registro.

## Otros endpoints útiles para el proyecto

| Endpoint | Niveles en SDN | Qué trae |
|---|---|---|
| `/coordination-context/operational-presence` | admin 2 | Qué organizaciones (y de qué tipo) trabajan en cada localidad y sector (3W). ~4.700 filas, 2026. Útil para cruzar con IATI. |
| `/food-security-nutrition-poverty/food-security` | 0, 1, 2 | Población por fase IPC (1–5, 3+), 2021–2027 (incluye proyecciones). |
| `/food-security-nutrition-poverty/poverty-rate` | 0, 1 | MPI de OPHI por estado, 2010 y 2014 (antiguo). |
| `/food-security-nutrition-poverty/food-prices-market-monitor` | 2 | Precios de mercado del WFP. |
| `/geography-infrastructure/baseline-population` | 0, 1, 2 | Población por sexo y edad, 2024. Sirve de denominador. |
| `/coordination-context/national-risk` | 0 | Índice INFORM. Sudán: clase 5, puesto 7 mundial, riesgo 7,8. |
| `/affected-people/refugees-persons-of-concern` | 0 | ACNUR por país de origen y de asilo, 2001–2025. |
| `/affected-people/returnees` | 0 | Retornados (ACNUR). |
| `/metadata/data-availability` | — | Qué subcategorías hay para cada país y nivel. Útil para comprobar cobertura antes de descargar. |
| `/metadata/admin1`, `/metadata/admin2` | — | Lista de P-codes y nombres. |

## Colector (`collectors/hapi.py`)

Con el compose levantado y `HAPI_APP_IDENTIFIER` y `MONGO_PASSWORD` en el `.env`:

```
pip install -r collectors/requirements.txt
python collectors/hapi.py SDN                          # conflictos y financiación
python collectors/hapi.py SDN --endpoints necesidades ipc presencia
python collectors/hapi.py SDN --endpoints todos
```

Guarda en la base `unseen` (se cambia con `--db` o `MONGO_DB`), colección `raw_hapi`, un
documento por registro: `{endpoint, ruta, pais, descargado, data}`. Volver a ejecutarlo no
duplica datos.

Carga del 11/12/2026 para Sudán: 211.092 documentos de `conflictos` y 54 de `financiacion`
(1 min 15 s aproximadamente).

## Resumen para el diseño

- El detalle subnacional (admin 2) lo tienen conflictos, necesidades, presencia operativa,
  seguridad alimentaria y población. Son la base de `crisis_indicators`.
- La financiación solo está a nivel país: sirve de contexto, no para comparar zonas.
- Desplazados en HAPI no sirve para Sudán.
