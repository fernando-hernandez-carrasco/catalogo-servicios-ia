from pathlib import Path

from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from sqlmodel import Session, select

from app.database import get_session
from app.models import Criticality, Service, Status, Team

router = APIRouter(tags=["dashboard"])
templates = Jinja2Templates(directory=Path(__file__).resolve().parent.parent / "templates")


def _valor(item: Criticality | Status | str) -> str:
    return item.value if hasattr(item, "value") else str(item)


@router.get("/api/stats")
def stats(session: Session = Depends(get_session)):
    servicios = list(session.exec(select(Service)).all())
    equipos = list(session.exec(select(Team)).all())
    por_criticidad = {item.value: 0 for item in Criticality}
    criticos_activos = 0
    for servicio in servicios:
        por_criticidad[_valor(servicio.criticality)] += 1
        if (
            _valor(servicio.criticality) == Criticality.ALTA.value
            and _valor(servicio.status) == Status.ACTIVO.value
        ):
            criticos_activos += 1
    return {
        "total_servicios": len(servicios),
        "total_equipos": len(equipos),
        "servicios_criticos_activos": criticos_activos,
        "por_criticidad": por_criticidad,
    }


@router.get("/dashboard", response_class=HTMLResponse)
def pagina(request: Request):
    return templates.TemplateResponse(request, "dashboard.html")
