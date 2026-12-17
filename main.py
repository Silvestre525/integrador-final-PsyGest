from fastapi import FastAPI, Request, status
from fastapi.exception_handlers import request_validation_exception_handler
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded

from routers.auth import limiter, router as auth_router
from routers.etiquetas import router as etiquetas_router
from routers.historias_clinicas import router as historias_clinicas_router
from routers.pacientes import router as pacientes_router
from routers.sesiones import router as sesiones_router
from routers.turno import router as turno_router
from routers.usuario import router as usuario_router

app = FastAPI(title="PsyGest2")
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
app.include_router(auth_router)
app.include_router(usuario_router)
app.include_router(turno_router)
app.include_router(etiquetas_router)
app.include_router(pacientes_router)
app.include_router(historias_clinicas_router)
app.include_router(sesiones_router)


@app.exception_handler(RequestValidationError)
async def manejar_error_validacion(request: Request, error: RequestValidationError) -> JSONResponse:
    ruta = request.scope.get("route")
    if getattr(ruta, "path", None) in ("/registro", "/login", "/usuarios/{usuario_id}/estado"):
        # La respuesta por defecto puede incluir la entrada original, incluso contraseñas.
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            content={"detail": "Revisá los campos enviados."},
        )
    return await request_validation_exception_handler(request, error)


@app.get("/")
def read_root() -> dict[str, str]:
    return {"mensaje": "La API de PsyGest2 está funcionando"}
