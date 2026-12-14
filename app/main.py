import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import HTMLResponse, JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.csrf import CsrfInvalido, CsrfMiddleware
from app.database import create_db_and_tables
from app.routers import dashboard, services, teams
from app.templating import templates

logger = logging.getLogger("app")


@asynccontextmanager
async def lifespan(_app: FastAPI):
    create_db_and_tables()
    yield


app = FastAPI(
    title="Catálogo de Servicios TI",
    lifespan=lifespan,
    docs_url=None,
    redoc_url=None,
    openapi_url=None,
)
app.add_middleware(CsrfMiddleware)

app.include_router(teams.router)
app.include_router(services.router)
app.include_router(dashboard.router)


def _error(request: Request, status_code: int, titulo: str, mensaje: str):
    if request.url.path.startswith("/api/"):
        return JSONResponse(status_code=status_code, content={"detail": mensaje})
    return templates.TemplateResponse(
        request,
        "error.html",
        {"titulo": titulo, "mensaje": mensaje},
        status_code=status_code,
    )


@app.exception_handler(CsrfInvalido)
async def csrf_invalido(request: Request, _exc: CsrfInvalido):
    return _error(
        request,
        403,
        "Solicitud no válida",
        "La solicitud no es válida. Vuelve a cargar la página e inténtalo de nuevo.",
    )


@app.exception_handler(RequestValidationError)
async def solicitud_invalida(request: Request, _exc: RequestValidationError):
    return _error(request, 422, "Solicitud no válida", "La solicitud no es válida.")


@app.exception_handler(StarletteHTTPException)
async def error_http(request: Request, exc: StarletteHTTPException):
    if exc.status_code == 404:
        return _error(request, 404, "Página no encontrada", "Página no encontrada.")
    if exc.status_code == 405:
        return _error(request, 405, "Acción no permitida", "Esa acción no está permitida.")
    return _error(request, exc.status_code, "Error", "No se pudo completar la solicitud.")


@app.exception_handler(Exception)
async def error_inesperado(request: Request, exc: Exception):
    logger.exception("Error no controlado en %s", request.url.path)
    return _error(
        request,
        500,
        "Error",
        "Ocurrió un error al procesar la solicitud.",
    )


@app.get("/", response_class=HTMLResponse)
def inicio(request: Request):
    return templates.TemplateResponse(request, "index.html")
