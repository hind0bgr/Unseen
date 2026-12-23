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