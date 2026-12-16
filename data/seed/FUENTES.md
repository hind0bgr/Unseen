GEOJSONS:   
    https://www.geoboundaries.org
        - geoBoundaries-KEN-ADM1.geojson
        - geoBoundaries-KEN-ADM2.geojson
        - geoBoundaries-NIC-ADM1.geojson
        - geoBoundaries-NIC-ADM2.geojson
        - sdn_admin1.geojson 
        - sdn_admin2.geojson 

    accessed: 09.12.26

RWIS:
    https://data.humdata.org/dataset/relative-wealth-index
        - ken_relative_wealth_index.csv
        - nic_relative_wealth_index.csv

    accesses: 09.12.26

# Fuentes de los datos de `data/seed/`

## Polígonos administrativos (geoBoundaries, gbOpen)

Web: https://www.geoboundaries.org
Cada fichero tiene **su propia licencia**, que viene de la fuente original.
Licencias consultadas en la API de geoBoundaries (`https://www.geoboundaries.org/api/current/gbOpen/<ISO3>/<ADM>/`).

| Fichero | Fuente original | URL de metadatos | Licencia |
|---|---|---|---|
| `geoBoundaries-KEN-ADM1.geojson` | RCMRD GeoPortal, Africa GeoPortal (año 2020) | https://www.geoboundaries.org/api/current/gbOpen/KEN/ADM1/ | Dominio público |
| `geoBoundaries-KEN-ADM2.geojson` | IEBC, OCHA ROSEA (año 2020) | https://www.geoboundaries.org/api/current/gbOpen/KEN/ADM2/ | CC BY 3.0 IGO |
| `geoBoundaries-NIC-ADM1.geojson` | OpenStreetMap, Wambacher (año 2017) | https://www.geoboundaries.org/api/current/gbOpen/NIC/ADM1/ | ODbL 1.0 |
| `geoBoundaries-NIC-ADM2.geojson` | OpenStreetMap, Wambacher (año 2017) | https://www.geoboundaries.org/api/current/gbOpen/NIC/ADM2/ | ODbL 1.0 |


Obligaciones:
- **CC BY 3.0 IGO** (Kenia ADM2): citar a IEBC / OCHA ROSEA.
- **ODbL 1.0** (Nicaragua): citar "© OpenStreetMap contributors". Si se publica una base de datos derivada, tiene que tener la misma licencia.
- Citar también geoBoundaries: Runfola et al. (2020), *geoBoundaries: A global database of political administrative boundaries*, PLoS ONE 15(4): e0231866.

## Relative Wealth Index (Meta)

Dataset en HDX: https://data.humdata.org/dataset/relative-wealth-index
Publicado por: AI for Good at Meta.
Licencia: **CC BY-NC 4.0** (atribución, sin uso comercial).

| Fichero | URL de descarga |
|---|---|
| `ken_relative_wealth_index.csv` | https://data.humdata.org/dataset/76f2a2ea-ba50-40f5-b79c-db95d668b843/resource/15d09fc4-8d0e-46f4-8a6b-c7580f9387b8/download/ken_relative_wealth_index.csv |
| `nic_relative_wealth_index.csv` | https://data.humdata.org/dataset/76f2a2ea-ba50-40f5-b79c-db95d668b843/resource/9bc60bc7-d45c-4a4c-8f26-02e3f3f0f837/download/nic_relative_wealth_index.csv |

Cita obligatoria:
Chi, G., Fang, H., Chatterjee, S., Blumenstock, J. E. (2022). *Microestimates of wealth for all low- and middle-income countries*. PNAS 119(3): e2113658119. DOI: 10.1073/pnas.2113658119
