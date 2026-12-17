# PsyGest

## 1. Descripción del proyecto

PsyGest es una API REST para profesionales de psicología. Permite gestionar pacientes, historias clínicas, sesiones, turnos y etiquetas, con acceso según el rol de cada cuenta. Es el proyecto integrador del Bootcamp de Backend con Python de Silicon Misiones.

## 2. Tecnologías utilizadas

- Python 3.12, FastAPI, Uvicorn y Pydantic.
- PostgreSQL 17, SQLAlchemy y Alembic.
- Docker, Docker Compose y Ruff.

## 3. Requisitos previos

Docker en ejecución, Docker Compose y el puerto `8000` libre. No hace falta instalar Python ni PostgreSQL en el equipo para usar Compose.

## 4. Configuración del entorno

Desde la raíz del repositorio, si todavía no tenés un `.env`, copiá `.env.example` a `.env`. Si ya tenés uno, no lo sobrescribas: agregá solo las variables que falten.

- Configurá `POSTGRES_DB`, `POSTGRES_USER` y `POSTGRES_PASSWORD`, y usá esos mismos datos en `DATABASE_URL`, con el driver `postgresql+psycopg` y el host `db:5432`. Si la contraseña contiene `$`, usá comillas simples en `POSTGRES_PASSWORD` para evitar que Compose la interpole. Codificá los caracteres reservados de la contraseña en `DATABASE_URL`.
- Configurá `JWT_SECRET_KEY` con una clave aleatoria propia de al menos 32 caracteres. Las demás opciones de JWT y rate limiting tienen valores por defecto en `.env.example`.

No subas `.env` a Git ni compartas sus secretos. Si ya existe una base inicializada, cambiar `POSTGRES_*` en `.env` no modifica las credenciales de PostgreSQL.

## 5. Comandos obligatorios de la consigna

**RNF-08 — Levantar el proyecto:**

```bash
docker compose up -d --build
```

Inicia PostgreSQL, espera a que esté listo y ejecuta las migraciones de Alembic antes de levantar la API. Si la migración falla, la API no arranca.

**RNF-07 — Verificación de código:**

```bash
ruff check .
```

Si no tenés Ruff instalado localmente, el equivalente con el proyecto en marcha es:

```bash
docker compose exec api ruff check .
```

## 6. Comandos adicionales de utilidad

Estos comandos no fueron exigidos expresamente por el profesor. Sirven para administrar y verificar el proyecto desde la raíz del repositorio.

| Tarea | Comando |
| --- | --- |
| Crear un administrador de forma interactiva | `docker compose exec api python -m scripts.crear_admin` |
| Consultar el estado de los contenedores | `docker compose ps` |
| Consultar los logs de la API | `docker compose logs -f api` |
| Verificar las migraciones | `docker compose exec api alembic check` |
| Verificar las dependencias | `docker compose exec api pip check` |
| Detener el proyecto conservando los datos de PostgreSQL | `docker compose down` |

## 7. Documentación de la API

- Swagger: <http://localhost:8000/docs>
- ReDoc: <http://localhost:8000/redoc>
