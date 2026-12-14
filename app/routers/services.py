from datetime import date
from pathlib import Path
from urllib.parse import urlparse

from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy import or_
from sqlalchemy.orm import selectinload
from sqlmodel import Session, col, select

from app.database import get_session
from app.models import Criticality, Service, Status, Team

router = APIRouter(prefix="/servicios", tags=["servicios"])
templates = Jinja2Templates(directory=Path(__file__).resolve().parent.parent / "templates")


def _codigo(valor: Criticality | Status | str) -> str:
    return valor.value if hasattr(valor, "value") else str(valor)


def _url_repositorio_valida(url: str) -> bool:
    if url == "":
        return True
    if any(caracter.isspace() for caracter in url):
        return False
    partes = urlparse(url)
    return partes.scheme in {"http", "https"} and partes.netloc != ""


def _vacio() -> dict:
    return {
        "name": "",
        "description": "",
        "team_id": None,
        "criticality": "",
        "status": "",
        "technology": "",
        "repo_url": "",
    }


def _datos_formulario(service: Service) -> dict:
    return {
        "name": service.name,
        "description": service.description or "",
        "team_id": service.team_id,
        "criticality": _codigo(service.criticality),
        "status": _codigo(service.status),
        "technology": service.technology or "",
        "repo_url": service.repo_url or "",
    }


def _validar(
    session: Session,
    name: str,
    description: str,
    team_id: str,
    criticality: str,
    status: str,
    technology: str,
    repo_url: str,
) -> tuple[dict[str, str], dict, dict]:
    datos = {
        "name": name.strip(),
        "description": description.strip(),
        "team_id": None,
        "criticality": criticality.strip(),
        "status": status.strip(),
        "technology": technology.strip(),
        "repo_url": repo_url.strip(),
    }
    errors: dict[str, str] = {}
    team = None
    criticidad = None
    estado = None

    if datos["name"] == "":
        errors["name"] = "El nombre del servicio es obligatorio."

    team_raw = team_id.strip()
    if team_raw.isdigit():
        team = session.get(Team, int(team_raw))
    if team is None:
        errors["team_id"] = "El servicio debe pertenecer a un equipo."
    else:
        datos["team_id"] = team.id

    if datos["criticality"] == "":
        errors["criticality"] = "La criticidad no es válida."
    else:
        try:
            criticidad = Criticality(datos["criticality"])
        except ValueError:
            errors["criticality"] = "La criticidad no es válida."

    if datos["status"] == "":
        errors["status"] = "El estado no es válido."
    else:
        try:
            estado = Status(datos["status"])
        except ValueError:
            errors["status"] = "El estado no es válido."

    if not _url_repositorio_valida(datos["repo_url"]):
        errors["repo_url"] = "La URL del repositorio no es válida."

    parsed = {}
    if not errors and team is not None and criticidad is not None and estado is not None:
        parsed = {
            "name": datos["name"],
            "description": datos["description"] or None,
            "team_id": team.id,
            "criticality": criticidad,
            "status": estado,
            "technology": datos["technology"] or None,
            "repo_url": datos["repo_url"] or None,
        }
    return errors, datos, parsed


def _filtros_vacios() -> dict:
    return {"q": "", "team_id": None, "criticality": "", "status": ""}


def _servicios(
    session: Session,
    q: str = "",
    team_id: int | None = None,
    criticality: Criticality | None = None,
    status: Status | None = None,
) -> list[Service]:
    statement = select(Service).options(selectinload(Service.team))
    texto = q.strip()
    if texto:
        patron = f"%{texto}%"
        statement = statement.where(
            or_(
                col(Service.name).ilike(patron),
                col(Service.description).ilike(patron),
                col(Service.technology).ilike(patron),
            )
        )
    if team_id is not None:
        statement = statement.where(Service.team_id == team_id)
    if criticality is not None:
        statement = statement.where(Service.criticality == criticality)
    if status is not None:
        statement = statement.where(Service.status == status)
    return list(session.exec(statement.order_by(Service.name)).all())


def _contexto_listado(
    session: Session,
    services: list[Service],
    error: str | None,
    filtros: dict,
):
    teams = list(session.exec(select(Team).order_by(Team.name)).all())
    return {
        "services": services,
        "error": error,
        "filtros": filtros,
        "teams": teams,
        "criticidades": list(Criticality),
        "estados": list(Status),
    }


def _formulario(
    request: Request,
    session: Session,
    titulo: str,
    accion: str,
    datos: dict,
    errors: dict[str, str],
    status_code: int = 200,
):
    teams = list(session.exec(select(Team).order_by(Team.name)).all())
    return templates.TemplateResponse(
        request,
        "services/form.html",
        {
            "titulo": titulo,
            "accion": accion,
            "service": datos,
            "teams": teams,
            "criticidades": list(Criticality),
            "estados": list(Status),
            "errors": errors,
        },
        status_code=status_code,
    )


def _no_encontrado(request: Request, session: Session):
    return templates.TemplateResponse(
        request,
        "services/list.html",
        _contexto_listado(
            session,
            _servicios(session),
            "Servicio no encontrado.",
            _filtros_vacios(),
        ),
        status_code=404,
    )


@router.get("", response_class=HTMLResponse)
def listar(
    request: Request,
    q: str = "",
    team_id: str = "",
    criticality: str = "",
    status: str = "",
    session: Session = Depends(get_session),
):
    equipo_id = int(team_id) if team_id.strip().isdigit() else None
    try:
        criticidad = Criticality(criticality) if criticality.strip() else None
    except ValueError:
        criticidad = None
    try:
        estado = Status(status) if status.strip() else None
    except ValueError:
        estado = None
    filtros = {
        "q": q.strip(),
        "team_id": equipo_id,
        "criticality": criticidad.value if criticidad else "",
        "status": estado.value if estado else "",
    }
    return templates.TemplateResponse(
        request,
        "services/list.html",
        _contexto_listado(
            session,
            _servicios(session, filtros["q"], equipo_id, criticidad, estado),
            None,
            filtros,
        ),
    )


@router.get("/nuevo", response_class=HTMLResponse)
def nuevo(request: Request, session: Session = Depends(get_session)):
    return _formulario(request, session, "Nuevo servicio", "/servicios", _vacio(), {})


@router.post("")
def crear(
    request: Request,
    name: str = Form(""),
    description: str = Form(""),
    team_id: str = Form(""),
    criticality: str = Form(""),
    status: str = Form(""),
    technology: str = Form(""),
    repo_url: str = Form(""),
    session: Session = Depends(get_session),
):
    errors, datos, parsed = _validar(
        session, name, description, team_id, criticality, status, technology, repo_url
    )
    if errors:
        return _formulario(
            request, session, "Nuevo servicio", "/servicios", datos, errors, status_code=400
        )

    session.add(Service(**parsed, created_at=date.today()))
    session.commit()
    return RedirectResponse(url="/servicios", status_code=303)


@router.get("/{service_id}/editar", response_class=HTMLResponse)
def formulario_editar(
    request: Request,
    service_id: int,
    session: Session = Depends(get_session),
):
    service = session.get(Service, service_id)
    if service is None:
        return _no_encontrado(request, session)
    return _formulario(
        request,
        session,
        "Editar servicio",
        f"/servicios/{service.id}/editar",
        _datos_formulario(service),
        {},
    )


@router.post("/{service_id}/editar")
def editar(
    request: Request,
    service_id: int,
    name: str = Form(""),
    description: str = Form(""),
    team_id: str = Form(""),
    criticality: str = Form(""),
    status: str = Form(""),
    technology: str = Form(""),
    repo_url: str = Form(""),
    session: Session = Depends(get_session),
):
    service = session.get(Service, service_id)
    if service is None:
        return _no_encontrado(request, session)

    errors, datos, parsed = _validar(
        session, name, description, team_id, criticality, status, technology, repo_url
    )
    accion = f"/servicios/{service.id}/editar"
    if errors:
        return _formulario(
            request, session, "Editar servicio", accion, datos, errors, status_code=400
        )

    service.name = parsed["name"]
    service.description = parsed["description"]
    service.team_id = parsed["team_id"]
    service.criticality = parsed["criticality"]
    service.status = parsed["status"]
    service.technology = parsed["technology"]
    service.repo_url = parsed["repo_url"]
    session.add(service)
    session.commit()
    return RedirectResponse(url="/servicios", status_code=303)


@router.get("/{service_id}/eliminar", response_class=HTMLResponse)
def confirmar_eliminar(
    request: Request,
    service_id: int,
    session: Session = Depends(get_session),
):
    service = session.get(Service, service_id)
    if service is None:
        return _no_encontrado(request, session)
    return templates.TemplateResponse(
        request,
        "services/confirm_delete.html",
        {"service": service},
    )


@router.post("/{service_id}/eliminar")
def eliminar(
    request: Request,
    service_id: int,
    session: Session = Depends(get_session),
):
    service = session.get(Service, service_id)
    if service is None:
        return _no_encontrado(request, session)
    session.delete(service)
    session.commit()
    return RedirectResponse(url="/servicios", status_code=303)
