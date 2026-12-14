from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

from app.database import create_db_and_tables

from app.routers import dashboard, services, teams


BASE_DIR = Path(__file__).resolve().parent


@asynccontextmanager
async def lifespan(_app: FastAPI):
    create_db_and_tables()
    yield


app = FastAPI(title="Catálogo de Servicios TI", lifespan=lifespan)
templates = Jinja2Templates(directory=BASE_DIR / "templates")

app.include_router(teams.router)
app.include_router(services.router)
app.include_router(dashboard.router)


@app.get("/", response_class=HTMLResponse)
def inicio(request: Request):
    return templates.TemplateResponse(request, "index.html")