# PsyGest — Proyecto integrador

PsyGest es el proyecto integrador del Bootcamp de Backend con Python de Silicon Misiones. Ya cuenta con los modelos de datos y su migración inicial. La API solo expone `GET /` para comprobar el arranque; todavía no hay funcionalidades de negocio.

Usamos Python 3.12, FastAPI, Uvicorn, Pydantic 2 y Pydantic Settings, SQLAlchemy 2.0 con Psycopg 3, PostgreSQL 17, Alembic, Ruff, Docker y Docker Compose. Las versiones de las dependencias directas de Python están fijadas en `requirements.txt`.

## Estructura

```text
routers/            Endpoints HTTP con APIRouter
models/             Base declarativa y modelos SQLAlchemy
schemas/            Esquemas de validación y respuesta con Pydantic
services/           Reglas de negocio y coordinación de operaciones
repositories/       Consultas y persistencia con SQLAlchemy
alembic/versions/   Revisiones de la base de datos
docs/               Documentación del proyecto
main.py             Instancia FastAPI y futuro registro de routers
config.py           Configuración desde el entorno o .env
database.py         Engine y sesiones síncronas de SQLAlchemy
```

Cuando se incorporen funcionalidades, el flujo será `routers → services → repositories → PostgreSQL`. Los routers reciben las solicitudes HTTP, los servicios aplican las reglas de negocio y los repositorios consultan o guardan datos. Por ahora, `GET /` solo comprueba el arranque y no necesita pasar por esas capas.

## Levantar el proyecto

Requisitos: Docker en ejecución, Docker Compose v2 y el puerto `8000` libre. No hace falta instalar Python ni PostgreSQL en el equipo para usar Compose.

Desde la raíz del repositorio:

```bash
cp .env.example .env
```

Editá `.env`: reemplazá la contraseña de ejemplo y mantené `DATABASE_URL` en sincronía con `POSTGRES_USER`, `POSTGRES_PASSWORD` y `POSTGRES_DB`. Dentro de Compose, el host es `db` y el puerto es `5432`.

- En `POSTGRES_PASSWORD`, conservá la contraseña original y usá comillas simples si contiene caracteres que Compose podría interpolar, como `$`. Las comillas no forman parte de la contraseña.
- En `DATABASE_URL`, aplicá codificación porcentual a los caracteres reservados de la contraseña, no a la URL completa: por ejemplo, `$` se escribe `%24` y `@` se escribe `%40`.

Ejemplo con credenciales ficticias (no las uses como credenciales reales):

```dotenv
POSTGRES_DB=psygest_demo
POSTGRES_USER=psygest_demo
POSTGRES_PASSWORD='demo$clave@local'
DATABASE_URL=postgresql+psycopg://psygest_demo:demo%24clave%40local@db:5432/psygest_demo
```

No subas `.env` a Git.

```bash
docker compose config --quiet
docker compose up -d --build
docker compose ps
```

Compose espera a que PostgreSQL esté listo y ejecuta `alembic upgrade head` antes de iniciar Uvicorn. Si la migración falla, la API no arranca. Antes de abrir la API, buscá `Application startup complete` en `docker compose logs api`. `GET /` comprueba que la API responde, no que la base siga disponible.

- API: <http://localhost:8000/>
- Swagger: <http://localhost:8000/docs>
- ReDoc: <http://localhost:8000/redoc>

```bash
docker compose logs -f api db
docker compose down
```

`down` conserva el volumen `pgdata`. Cambiar las variables `POSTGRES_*` no actualiza las credenciales de una base ya inicializada.

## Calidad de código

```bash
docker compose run --rm --no-deps -T api ruff check .
```

Ese comando analiza el código de la imagen: volvé a construirla después de hacer cambios. Para analizar directamente tus cambios con Python 3.12 instalado:

```bash
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
ruff check .
```

## Migraciones al cambiar los modelos

La migración inicial se aplica automáticamente al levantar Compose. Las decisiones de tipos y nulabilidad están en [docs/modelos.md](docs/modelos.md). Para cambios futuros:

1. Creá los modelos a partir de `models.Base` e importá sus módulos en `models/__init__.py` para que Alembic los encuentre.
2. Con Compose en marcha, reconstruí la imagen con los modelos nuevos. Generá la revisión montando la carpeta `alembic/` para que el archivo quede en el repositorio:

   ```bash
   docker compose build api
   docker compose run --rm -T --user "$(id -u):$(id -g)" -v "./alembic:/app/alembic" api alembic revision --autogenerate -m "descripcion"
   ```

3. Revisá la revisión generada en `alembic/versions/` antes de aplicarla. Versionala en Git junto con los modelos. Para aplicarla manualmente o al reiniciar la API con la imagen actualizada:

   ```bash
   docker compose build api
   docker compose run --rm -T api alembic upgrade head
   # O reconstruí y levantá el proyecto para aplicarla durante el arranque:
   docker compose up -d --build
   ```


## Criterios de aceptación de la entrega final

- [ ] Cumplir el 100 % del checklist de la sección 3 del SRS: RNF-01 a RNF-08.
- [ ] Cumplir los requisitos funcionales de la sección 4 del SRS.
- [ ] Desde un clon limpio en una computadora ajena al equipo, crear `.env` a partir de `.env.example` y comprobar que `docker compose up -d --build` funciona. Verificar que `db` quede `healthy` y que `GET /` responda `200`. Una prueba en la computadora del equipo no reemplaza esta validación.
- [ ] Entregar el repositorio con el código y las instrucciones de arranque, público o con acceso concedido a quien evalúa.

Este checklist corresponde a la entrega final: el arranque de la infraestructura por sí solo no demuestra el cumplimiento de todos los requisitos.
