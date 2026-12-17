# PsyGest — Proyecto integrador

PsyGest es el proyecto integrador del Bootcamp de Backend con Python de Silicon Misiones. Ya cuenta con los modelos de datos y su migración inicial. La API ofrece un endpoint de comprobación (`GET /`), registro, login, consulta del perfil, gestión administrativa de cuentas profesionales y gestión de turnos.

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

Completá `JWT_SECRET_KEY` con una clave aleatoria propia antes de arrancar. Podés generarla con `python -c "import secrets; print(secrets.token_urlsafe(32))"` en cualquier equipo con Python, o ejecutar `docker run --rm python:3.12-slim python -c "import secrets; print(secrets.token_urlsafe(32))"` si solo tenés Docker. Guardá el resultado en `.env`. Si ya tenías un `.env` de la etapa anterior, agregá esta variable sin cambiar las credenciales de PostgreSQL.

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

## Roles iniciales y creación del administrador

Alembic inserta `profesional` y `administrador` en una migración de datos posterior a la inicial. Compose aplica ambas al arrancar; fuera de Docker, ejecutá `alembic upgrade head`. No se crean usuarios automáticamente. Si alguno de esos roles tiene usuarios asociados, PostgreSQL impide revertir la migración de datos sin borrar ni cambiar esos usuarios.

Para crear una cuenta administradora activa, con Compose en marcha:

```bash
docker compose exec api python -m scripts.crear_admin
```

Con el entorno virtual activo, PostgreSQL configurado y las migraciones aplicadas, ejecutá `python -m scripts.crear_admin`. Como `createsuperuser` en Django, este comando pide el email y la contraseña (dos veces y sin mostrarla). No convierte en administrador a un usuario existente.

- `scripts/crear_admin.py` lee la entrada y abre y cierra la sesión de base de datos.
- `services/usuario.py` normaliza el email a minúsculas, verifica que no exista, busca el rol y controla el commit o rollback. Como en `transaction.atomic()` de Django, la escritura se confirma como una unidad. SQLAlchemy inicia la transacción al consultar, incluso desde una dependencia; el service que escribe cierra esa transacción al terminar, sin abrir una segunda.
- `repositories/rol.py` y `repositories/usuario.py` consultan o agregan objetos mediante SQLAlchemy; no hacen commits ni toman decisiones de negocio.
- `security.py` genera y verifica hashes con `bcrypt`. Rechaza contraseñas vacías o de más de 72 bytes en UTF-8, sin truncarlas. `email-validator`, que ya se instalaba con `fastapi[standard]`, se declara como dependencia directa porque el service lo usa para validar el formato sin consultas DNS.

## Registro, login y permisos

1. En [Swagger](http://localhost:8000/docs), probá `POST /registro` enviando solo `email` y `password`. Devuelve `201` con el rol `profesional` y `activo: false`. Un email duplicado devuelve `409`; no se pueden enviar `rol`, `activo`, `id` ni `password_hash`.
2. Para probar el login, primero creá un administrador con el comando anterior. En Swagger, pulsá **Authorize**, ingresá su email en `username` y su contraseña en `password`. Swagger usa el formulario de `POST /login` y agrega `Authorization: Bearer …` al probar `GET /usuarios/me`. Las cuentas inactivas no pueden iniciar sesión hasta que un administrador las active.
3. `GET /usuarios/me` devuelve `id`, `email`, `activo` y `rol`. Los tokens incorrectos, vencidos o de cuentas desactivadas se rechazan con `401`.

El token contiene `sub` (ID del usuario) y `exp` (vencimiento). PyJWT verifica la firma y la expiración; el estado activo y el rol se consultan en PostgreSQL en cada solicitud autenticada. No hay refresh tokens.

| Variable | Valor por defecto / uso |
| --- | --- |
| `JWT_SECRET_KEY` | Obligatoria, sin valor por defecto. Generá una clave aleatoria de al menos 32 caracteres; cambiarla invalida los tokens emitidos. |
| `JWT_ALGORITHM` | `HS256`, el único algoritmo admitido en esta etapa. |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `30` minutos. |
| `LOGIN_REQUESTS_PER_MINUTE` | `5` por IP. |
| `REGISTRO_REQUESTS_PER_MINUTE` | `3` por IP. |

SlowAPI aplica los límites por IP y ruta, y devuelve `429` al excederlos. Los contadores viven en memoria: se reinician con el proceso, no se comparten entre réplicas y pueden agrupar a usuarios detrás del mismo proxy. FastAPI valida el cuerpo o formulario antes del decorador: las solicitudes rechazadas en esa validación no consumen cuota. Para el despliegue actual se usa un solo proceso; si se agrega un proxy, hay que configurar explícitamente de qué proxy se confía la IP de origen.

### Dependencias compartidas para proteger rutas

Importá desde `routers.dependencias`: `get_current_user(token, db) -> Usuario` admite cualquier usuario activo; `require_admin(cuenta) -> Usuario` y `require_professional(cuenta) -> Usuario` exigen el rol correspondiente. FastAPI resuelve los argumentos: si falta autenticación se devuelve `401`; si el usuario está autenticado pero no tiene el rol requerido se devuelve `403`.

```python
from typing import Annotated

from fastapi import Depends

from models.usuario import Usuario
from routers.dependencias import require_professional

# Usar como parámetro en el endpoint que necesite al profesional autenticado.
ProfesionalActual = Annotated[Usuario, Depends(require_professional)]
```

Si la ruta también usa `Depends(get_db)`, reutiliza la sesión de la solicitud. Para una escritura, el service es quien confirma o revierte la operación; una dependencia de lectura no debe hacer commits.

## Gestión administrativa de usuarios

Desde Swagger, usá **Authorize** con una cuenta administradora activa. Las dos rutas devuelven solo `id`, `email`, `activo` y `rol`:

- `GET /usuarios`: lista únicamente profesionales activos e inactivos. Usá `?activo=true` o `?activo=false` para filtrar.
- `PATCH /usuarios/{usuario_id}/estado`: enviá `{"activo": true}` para activar o `{"activo": false}` para desactivar. Solo acepta ese campo y un booleano JSON. Si repetís el mismo estado, responde `200` sin volver a escribir. Devuelve `404` si el usuario no existe y `403` si se intenta modificar una cuenta administradora.

Sin autenticación se devuelve `401`; un profesional autenticado recibe `403`. Desactivar una cuenta no elimina sus datos ni modifica sus registros asociados: impide iniciar sesión y rechaza sus JWT existentes mientras esté inactiva.

## Turnos

Solo un profesional activo puede usar estas rutas. Cada turno pertenece al profesional responsable de su paciente; un turno o paciente ajeno responde `404`, igual que uno inexistente. Los administradores reciben `403`.

| Método | Ruta | Operación |
| --- | --- | --- |
| `POST` | `/turnos` | Programa un turno para un paciente propio y activo (`201`). |
| `GET` | `/turnos` | Lista los turnos propios de todos los estados, ordenados por fecha y hora. |
| `GET` | `/turnos/{turno_id}` | Consulta un turno propio. |
| `PATCH` | `/turnos/{turno_id}` | Cambia la fecha y/o duración de un turno programado; no cambia el paciente ni el estado. |
| `PATCH` | `/turnos/{turno_id}/cancelar` | Cancela sin borrar el turno y sin pedir un cuerpo. Repetir la cancelación devuelve `200`. |

En [Swagger](http://localhost:8000/docs), usá **Authorize** con un profesional activo y elegí el ID de un paciente activo que le pertenezca. Ejemplo ficticio de cuerpo para `POST /turnos`:

```json
{"paciente_id": 1, "fecha_hora": "2027-05-10T09:00:00", "duracion": 60}
```

El estado inicial es `programado`. Después podés probar `GET /turnos` y usar el ID devuelto para editarlo con, por ejemplo, `{"duracion": 45}`, o cancelarlo. Las fechas se envían en ISO 8601 con hora, sin `Z` ni desplazamientos horarios; PostgreSQL guarda la fecha y hora tal como se suministran, sin zona horaria. La duración se expresa en minutos.

La disponibilidad se verifica sobre toda la agenda del profesional, incluso si un paciente fue desactivado después de programar su turno. Solo los turnos cancelados liberan el horario; terminar a las 10:00 y empezar otro a las 10:00 es válido. Si hay superposición se devuelve `409` sin guardar cambios. Los turnos realizados no se pueden modificar ni cancelar.

Cada programación, modificación y cancelación bloquea la fila del profesional en PostgreSQL (`SELECT FOR UPDATE`). La comprobación y la escritura usan la misma transacción, de modo que otra escritura de esa agenda espera y luego ve el estado confirmado. Las escrituras directas en la base fuera de este flujo no pasan por esa validación.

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
