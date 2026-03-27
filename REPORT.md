# Reporte de cumplimiento

## Objetivo solicitado

Se solicito:
- consumir NYT API
- tener 6 endpoints funcionales
- incluir busqueda por autor, categoria, fecha de lanzamiento y libros totales
- convertir la app en PWA descargable desde navegador
- preparar despliegue
- asegurar que variables de entorno no suban a git

## Estado final

Cumplido.

## Endpoints funcionales implementados

1. `GET /api/books` (libros totales)
2. `GET /api/books/author` (por autor)
3. `GET /api/books/category` (por categoria)
4. `GET /api/books/release-date` (por fecha)
5. `GET /api/books/title` (por titulo)
6. `GET /api/books/isbn` (por ISBN)

## PWA

Implementado con:
- `manifest.webmanifest`
- `service-worker.js`
- iconos en `assets/`
- boton de instalacion en UI

## Variables de entorno y gitignore

`.gitignore` incluye:
- `.env`
- `.env.*`
- `config.js`

La variable `NYT_API_KEY` se usa solo en backend (`serve.py`).

## Verificacion

Se agrego script `verify_endpoints.py` para validar los 6 endpoints contra el servidor.
Requiere `NYT_API_KEY` configurada.

## Despliegue

Listo para Render con:
- `Procfile`
- `render.yaml`
