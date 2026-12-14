import re

from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.exc import IntegrityError
from sqlmodel import Session, select

from app.csrf import exigir_csrf
from app.database import get_session
from app.models import Service, Team
from app.templating import templates

router = APIRouter(prefix="/equipos", tags=["equipos"])

_LOCAL = re.compile(r"[A-Za-z0-9](?:[A-Za-z0-9._%+-]*[A-Za-z0-9])?")
_DOMINIO = re.compile(
    r"(?:[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?\.)+[A-Za-z]{2,}"
)
_MENSAJE_CON_SERVICIOS = "No se puede eliminar el equipo porque tiene servicios asociados."


def _correo_valido(email: str) -> bool:
    if email.count("@") != 1 or ".." in email:
        return False
    local, dominio = email.split("@")
    if _LOCAL.fullmatch(local) is None or _DOMINIO.fullmatch(dominio) is None:
        return False
    return True


def _nombre_en_uso(session: Session, name: str, team_id: int | None) -> bool:
    objetivo = name.casefold()
    for team in session.exec(select(Team)).all():
        if team.id == team_id:
            continue
        if team.name.casefold() == objetivo:
            return True
    return False


def _validar(
    session: Session,
    name: str,
    lead: str,
    email: str,
    team_id: int | None = None,
) -> tuple[dict[str, str], str, str, str]:
    name = name.strip()
    lead = lead.strip()
    email = email.strip()
    errors: dict[str, str] = {}

    if name == "":
        errors["name"] = "El nombre del equipo es obligatorio."
    elif _nombre_en_uso(session, name, team_id):
        errors["name"] = "Ya existe un equipo con ese nombre."

    if lead == "":
        errors["lead"] = "El responsable es obligatorio."

    if email == "":
        errors["email"] = "El correo es obligatorio."
    elif not _correo_valido(email):
        errors["email"] = "El correo no es válido."

    return errors, name, lead, email


def _formulario(
    request: Request,
    titulo: str,
    accion: str,
    name: str,
    lead: str,
    email: str,
    errors: dict[str, str],
    status_code: int = 200,
):
    return templates.TemplateResponse(
        request,
        "teams/form.html",
        {
            "titulo": titulo,
            "accion": accion,
            "team": {"name": name, "lead": lead, "email": email},
            "errors": errors,
        },
        status_code=status_code,
    )


def _equipos(session: Session) -> list[Team]:
    return list(session.exec(select(Team).order_by(Team.name)).all())


@router.get("", response_class=HTMLResponse)
def listar(request: Request, session: Session = Depends(get_session)):
    return templates.TemplateResponse(
        request,
        "teams/list.html",
        {"teams": _equipos(session), "error": None},
    )


@router.get("/nuevo", response_class=HTMLResponse)
def nuevo(request: Request):
    return _formulario(request, "Nuevo equipo", "/equipos", "", "", "", {})


@router.post("", dependencies=[Depends(exigir_csrf)])
def crear(
    request: Request,
    name: str = Form(""),
    lead: str = Form(""),
    email: str = Form(""),
    session: Session = Depends(get_session),
):
    errors, name, lead, email = _validar(session, name, lead, email)
    if errors:
        return _formulario(
            request, "Nuevo equipo", "/equipos", name, lead, email, errors, status_code=400
        )

    session.add(Team(name=name, lead=lead, email=email))
    try:
        session.commit()
    except IntegrityError:
        session.rollback()
        errors = {"name": "Ya existe un equipo con ese nombre."}
        return _formulario(
            request, "Nuevo equipo", "/equipos", name, lead, email, errors, status_code=400
        )
    return RedirectResponse(url="/equipos", status_code=303)


@router.get("/{team_id}/editar", response_class=HTMLResponse)
def formulario_editar(
    request: Request,
    team_id: int,
    session: Session = Depends(get_session),
):
    team = session.get(Team, team_id)
    if team is None:
        return templates.TemplateResponse(
            request,
            "teams/list.html",
            {"teams": _equipos(session), "error": "Equipo no encontrado."},
            status_code=404,
        )
    return _formulario(
        request,
        "Editar equipo",
        f"/equipos/{team.id}/editar",
        team.name,
        team.lead,
        team.email,
        {},
    )


@router.post("/{team_id}/editar", dependencies=[Depends(exigir_csrf)])
def editar(
    request: Request,
    team_id: int,
    name: str = Form(""),
    lead: str = Form(""),
    email: str = Form(""),
    session: Session = Depends(get_session),
):
    team = session.get(Team, team_id)
    if team is None:
        return templates.TemplateResponse(
            request,
            "teams/list.html",
            {"teams": _equipos(session), "error": "Equipo no encontrado."},
            status_code=404,
        )

    errors, name, lead, email = _validar(session, name, lead, email, team_id=team.id)
    accion = f"/equipos/{team.id}/editar"
    if errors:
        return _formulario(
            request, "Editar equipo", accion, name, lead, email, errors, status_code=400
        )

    team.name = name
    team.lead = lead
    team.email = email
    session.add(team)
    try:
        session.commit()
    except IntegrityError:
        session.rollback()
        errors = {"name": "Ya existe un equipo con ese nombre."}
        return _formulario(
            request, "Editar equipo", accion, name, lead, email, errors, status_code=400
        )
    return RedirectResponse(url="/equipos", status_code=303)


@router.post("/{team_id}/eliminar", dependencies=[Depends(exigir_csrf)])
def eliminar(
    request: Request,
    team_id: int,
    session: Session = Depends(get_session),
):
    team = session.get(Team, team_id)
    if team is None:
        return templates.TemplateResponse(
            request,
            "teams/list.html",
            {"teams": _equipos(session), "error": "Equipo no encontrado."},
            status_code=404,
        )

    tiene_servicios = session.exec(
        select(Service).where(Service.team_id == team.id)
    ).first()
    if tiene_servicios is not None:
        return _rechazar_borrado(request, session)

    session.delete(team)
    try:
        session.commit()
    except IntegrityError:
        session.rollback()
        return _rechazar_borrado(request, session)
    return RedirectResponse(url="/equipos", status_code=303)


def _rechazar_borrado(request: Request, session: Session):
    return templates.TemplateResponse(
        request,
        "teams/list.html",
        {"teams": _equipos(session), "error": _MENSAJE_CON_SERVICIOS},
        status_code=409,
    )