# Borrador de IA — Nadie Invisible

- **Autor:** Yiao (Persona 5 — IA)
- **Fecha:** 9 de diciembre de 2026
- **Estado:** borrador de trabajo. El esquema se probó el 9/12 con PostgreSQL 16 + PostGIS 3.4.3 (9 tablas, tipos geométricos e índices GIST correctos); pendiente confirmar los campos reales de IATI con la Persona 2.
- **Referencia:** `docs/` de la guía técnica (secciones «Bases de datos» e «Inteligencia artificial»)

---

## 1. Qué es «IA» en este proyecto

En la guía se mezclan tres capas distintas. Conviene separarlas porque solo una es
nuestra y solo una es machine learning en sentido estricto.

| Capa | Quién la entrena | Uso en el proyecto | ¿Es ML? |
| --- | --- | --- | --- |
| Modelos de satélite: Meta RWI y Google Open Buildings | Meta y Google | Se consumen como **datos de entrada** (pobreza y edificios) | Sí, pero de terceros |
| Detección de anomalías sobre proyectos y organizaciones | **Nosotros** | Puntúa incoherencias y crisis olvidadas | **Sí: ML no supervisado** |
| LLM | Tercero (API o modelo abierto) | Redacta informes a partir de hechos estructurados | IA generativa, no la entrenamos |

**Conclusión que hay que defender en la memoria:** no entrenamos modelos de visión; nuestra
aportación de IA es un *pipeline* de features + detección de anomalías + un LLM anclado a la
base de datos. El valor no está en el modelo, sino en la integración con los datos de ayuda.

---

## 2. Dónde se ejecuta cada cosa

| Trabajo | Algoritmo | Dónde | Estado |
| --- | --- | --- | --- |
| `org_features` | Agregaciones y ratios (Spark SQL) | Spark | pendiente |
| Detección de descripciones duplicadas | TF-IDF + MinHashLSH (Jaccard) | **Spark MLlib** | pendiente |
| Perfilado de organizaciones / regiones | KMeans o BisectingKMeans; distancia al centroide como señal | **Spark MLlib** | pendiente |
| Reducción de dimensionalidad (opcional) | PCA | **Spark MLlib** | pendiente |
| Score final por organización | Isolation Forest | **scikit-learn** | pendiente |
| Índice de crisis olvidada | Fórmula sobre indicadores (no ML) | Spark SQL | pendiente |
| Redacción del informe | LLM con hechos estructurados | servicio `llm` | pendiente |

### Nota importante sobre MLlib

Spark MLlib **no incluye Isolation Forest** (ni One-Class SVM). Por eso el reparto es:

- Spark calcula las features pesadas y los modelos que sí existen en MLlib (TF-IDF/LSH,
  KMeans, PCA) sobre millones de registros;
- `org_features` es una tabla pequeña (del orden de miles de organizaciones), así que el
  Isolation Forest se ajusta con scikit-learn en el contenedor de Spark y se escribe en
  `risk_scores`.

Esto se documenta en la memoria para que no parezca que «falta MLlib»: MLlib se usa donde
aporta (datos grandes) y sklearn donde el modelo no existe en Spark. Las features de cada
organización se guardan en `risk_scores.features` (JSONB) junto al score, para poder
explicar el resultado sin duplicar tablas.

---

## 3. Variables de `org_features`

Cada fila = una organización. Todas las variables se calculan con ventana temporal (por
defecto, todo el histórico disponible).

| Variable | Definición | Fuente |
| --- | --- | --- |
| `n_projects` | Número de proyectos de la organización | `projects` |
| `budget_total` | Suma de presupuestos (EUR/USD normalizados) | `projects` |
| `budget_avg` | Presupuesto medio por proyecto | `projects` |
| `budget_std` | Desviación típica del presupuesto (outliers) | `projects` |
| `pct_with_location` | % de proyectos con coordenada | `projects.location_precision` |
| `pct_capital_coords` | % de proyectos con coordenada de capital | `projects.location_precision` |
| `pct_duplicate_desc` | % de descripciones duplicadas o casi duplicadas | `projects.description` + TF-IDF/MinHashLSH |
| `org_age_years` | Años desde la creación de la organización | `organizations.founded_at` |
| `pct_money_poor_areas` | % de presupuesto en celdas con percentil RWI ≤ 20 | `projects` × `wealth_cells` |
| `n_sectors` | Número de sectores distintos | `projects.sector` |
| `pct_missing_status` | % de proyectos sin estado declarado | `projects.status` |

Pendiente de confirmar con la Persona 2 (Datos de ayuda): nombre exacto de los campos de
una actividad IATI y cuáles llegan vacíos en la práctica. El esquema ya reserva
`projects.description` (necesario para `pct_duplicate_desc`) y `projects.country_code`
(permite filtrar proyectos sin coordenada).

---

## 4. Protocolo de evaluación

Un score sin evaluación no es un resultado. Plan mínimo:

1. **Muestra etiquetada a mano:** 30 organizaciones con score alto + 30 aleatorias.
   Etiqueta: `legítimo`, `incoherente`, `dudoso` (con una frase de justificación).
2. **Métricas:** `precision@10`, `precision@20` y recall sobre la muestra.
3. **Baseline de reglas:** comparar contra un ranking simple (sin coordenada + presupuesto
   alto + descripción duplicada). El modelo debe aportar algo sobre el baseline.
4. **Estabilidad:** repetir con 5 semillas distintas y con bootstrap; reportar media y rango.
5. **Ablación:** quitar grupos de features y ver cuánto cae la precisión; sirve para explicar
   qué señal pesa.

Los resultados se guardan en `docs/ia_evaluacion.md` y en `risk_scores` (`method`,
`model_version`, `features`).

---

## 5. LLM: opción y contrato

### Opción recomendada para la demo

**API externa** (por ejemplo un modelo de bajo coste) detrás del servicio `llm`:

- no requiere GPU ni descargas;
- coste controlado (solo se generan informes de casos marcados);
- hay que gestionar `LLM_API_KEY` en `.env` y no subirla.

**Alternativa:** modelo abierto servido en local (Ollama / vLLM) si el aula no permite salir a
Internet o si se quiere evitar enviar datos. Más lento y necesita recursos.

### Contrato de generación

- Entrada: **solo** hechos estructurados de la base de datos (proyectos, organización, score,
  features, fuentes). Nunca texto libre del usuario sin filtrar.
- Debe **citar** los identificadores de proyecto y la fuente de cada dato.
- Idioma: español.
- Prohibido usar la palabra «fraude»; se escribe «incoherencia detectada».
- Estructura fija: *qué se declara* / *qué no cuadra* / *qué habría que verificar*.
- Longitud: 150–250 palabras.
- Toda salida se guarda en `dossiers` con `prompt_version` y `evidence` para auditoría.
- Revisión humana obligatoria antes de publicar un caso.

---

## 6. Decisiones abiertas

| Decisión | Opciones | Cuándo se cierra |
| --- | --- | --- |
| LLM | API externa vs modelo local | antes del 18/12 |
| ¿Añadir un clasificador supervisado? | Solo si hay etiquetas fiables; si no, quedarse en no supervisado | enero |
| Umbral de «marcado» | percentil 95 / score fijo | cuando haya resultados |
| Normalización de monedas | tipos de cambio fijos del Banco Mundial | con los datos de IATI |

---

## 7. Plan inmediato

- **9–10 dic:** este borrador; pedir a la Persona 2 una muestra de actividades IATI.
- **11 dic:** `db/init/01_schema.sql` probado con el compose de la Persona 1.
- **16 dic:** endpoints de solo lectura sobre las tablas (los define la Persona 1).
- **enero:** `org_features`, modelo de anomalías, evaluación y servicio LLM.

### Criterio de aceptación (viernes 11)

- `docker compose up` crea las 9 tablas sin intervención manual (objetivo: Windows/x86_64).
- `docs/ia_borrador.md` está en `docs/` con variables y opción de LLM.
- El esquema no rompe el arranque del resto de servicios (Mongo y API).

Verificado el 9/12: PostgreSQL 16 + PostGIS 3.4.3, 9 tablas, `MULTIPOLYGON`/`POINT` en SRID
4326, índices GIST, inserción de una fila en cada tabla y consultas `ST_DWithin`/`ST_Contains`
correctas; `/api/health` devuelve `ok` con Mongo y Postgres.
