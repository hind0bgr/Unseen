# we need a name

Plataforma que cruza datos de ayuda internacional, crisis humanitarias y pobreza para ver qué zonas reciben ayuda y cuáles se quedan olvidadas

## Estructura del repositorio

- `collectors/` - scripts que descargan datos de las APIs (IATI, HAPI, Banco Mundial...)
- `spark/jobs/` - trabajos de Spark para procesar los datos
- `db/init/` - scripts SQL que se ejecutan al crear Postgres
- `api/` - API en FastAPI
- `llm/` - parte de IA / modelo de lenguaje
- `front/` - interfaz web
- `data/seed/` - datos iniciales (RWI, polígonos...)
- `docs/` - documentación del proyecto

## Cómo arrancar
1. Copiar el fichero de ejemplo de variables de entorno:
   ```
   cp .env.example .env
   ```
   (y rellenar las claves)
2. Levantar los servicios:
   ```
   docker compose up --build
   ```
3. Comprobar que funciona:
   - API: http://localhost:8000/api/health
   - Frontend: http://localhost:3000

Nota: los scripts de `db/init/` solo se ejecutan la primera vez. Para volver a crear la base desde cero:
```
docker compose down -v
```

## Datos de Kenia (pobreza real)

Cargar los condados y el Relative Wealth Index (RWI) de Meta en Postgres (con los servicios ya levantados):
```
docker compose run --rm --build collectors python cargar_semillas.py
```
El script se puede volver a ejecutar sin crear duplicados.

`GET /api/gap?country=KEN` devuelve un GeoJSON con los 47 condados:
- `pobreza`: rango 0-100 entre condados (100 = el más pobre), calculado con la media del RWI de los puntos que caen dentro. No es un % de personas pobres.
- `ayuda`, `brecha`, `population`, `ngos`: `null` hasta la parte 2 (IATI).
- Otro país: 404, y el front muestra los datos de ejemplo ("Datos de ejemplo").

Limitaciones: 205 de los 29 483 puntos RWI no caen en ningún condado (costa, lagos, fronteras). La media pesa igual cada punto (~2,4 km): es la pobreza del territorio, no de los habitantes.

Si la base se creó antes de que existieran los scripts de `db/init/`, las tablas no existen: borrar solo el volumen de Postgres (Mongo no se toca) y volver a levantar:
```
docker compose down
docker volume rm proyecto-big-data-1_postgres_data
docker compose up -d
```