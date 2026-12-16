# Imagen para ejecutar los colectores sin instalar Python en el ordenador
FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Sin comando fijo: se indica al lanzar, p. ej.
# docker compose run --rm collectors python hapi.py NIC
CMD ["python", "hapi.py", "--help"]
