# NYT Food & Diet API (6 endpoints + PWA)

Aplicacion web que consume New York Times Books API desde un backend en Python.

Incluye:
- 6 endpoints funcionales en `/api/...`
- interfaz web para consultar cada endpoint
- PWA instalable desde navegador
- script de verificacion de endpoints
- configuracion de despliegue en Render

## Endpoints implementados

1. `GET /api/books`
   - Trae libros totales (overview).
   - Query opcional: `published_date`, `limit`.

2. `GET /api/books/author`
   - Busca libros por autor.
   - Query requerida: `author`.
   - Query opcional: `offset`, `limit`.

3. `GET /api/books/category`
   - Busca libros por categoria.
   - Query requerida: `list` (ej: `hardcover-advice`).
   - Query opcional: `limit`.

4. `GET /api/books/release-date`
   - Busca libros por fecha de lanzamiento.
   - Query requerida: `date` (`YYYY-MM-DD`).
   - Query opcional: `list`, `limit`.

5. `GET /api/books/title`
   - Busca libros por titulo.
   - Query requerida: `title`.
   - Query opcional: `offset`, `limit`.

6. `GET /api/books/isbn`
   - Busca libros por ISBN.
   - Query requerida: `isbn`.
   - Query opcional: `offset`, `limit`.

## Requisitos

- Python 3.10+
- API key de NYT: <https://developer.nytimes.com>

## Variables de entorno

`.gitignore` ya incluye:
- `.env`
- `.env.*`
- `config.js`

Configura en tu entorno:

PowerShell:

```powershell
$env:NYT_API_KEY="TU_API_KEY"
python serve.py
```

CMD:

```bat
set NYT_API_KEY=TU_API_KEY
python serve.py
```

Bash:

```bash
export NYT_API_KEY="TU_API_KEY"
python serve.py
```

Abrir: `http://127.0.0.1:8000`

## Verificacion de endpoints

Con el servidor corriendo y `NYT_API_KEY` definida:

```bash
python verify_endpoints.py
```

El script valida que los 6 endpoints respondan correctamente.

## PWA

La app incluye:
- `manifest.webmanifest`
- `service-worker.js`
- boton `Instalar PWA` (cuando el navegador lo permita)

Para instalar:
1. abre la app en navegador compatible
2. pulsa `Instalar PWA` o usa la opcion de instalar del navegador

## Despliegue (Render)

Archivos incluidos:
- `Procfile`
- `render.yaml`

Pasos:
1. sube este proyecto a GitHub.
2. crea un Web Service en Render desde el repositorio.
3. define variable de entorno `NYT_API_KEY` en Render.
4. deploy.

Render ejecuta:

```bash
python serve.py
```

## Estructura

- `serve.py`: servidor + API `/api/...` + proxy NYT
- `app.js`: frontend consumidor de endpoints internos
- `index.html`: UI principal
- `styles.css`: estilos responsive
- `manifest.webmanifest`: manifiesto PWA
- `service-worker.js`: cache offline/PWA
- `verify_endpoints.py`: smoke test de 6 endpoints
