import pytest
from sqlmodel import Session, select

from app.models import Service, Team


def _crear_equipo(client, name="Plataforma"):
    client.post(
        "/equipos",
        data={"name": name, "lead": "Ana López", "email": "ana@empresa.com"},
    )


def _id_equipo(engine, name="Plataforma") -> int:
    with Session(engine) as session:
        return session.exec(select(Team).where(Team.name == name)).one().id


def _datos(team_id, **overrides):
    data = {
        "name": "API de pagos",
        "description": "Cobra tarjetas",
        "team_id": str(team_id),
        "criticality": "ALTA",
        "status": "ACTIVO",
        "technology": "Python",
        "repo_url": "https://github.com/org/api-pagos",
    }
    data.update(overrides)
    return data


def _crear_servicio(client, team_id):
    client.post("/servicios", data=_datos(team_id))


def _servicio(engine) -> Service:
    with Session(engine) as session:
        return session.exec(select(Service)).one()


@pytest.mark.parametrize(
    "metodo, ruta",
    [
        ("get", "/servicios/999/editar"),
        ("post", "/servicios/999/editar"),
        ("get", "/servicios/999/eliminar"),
        ("post", "/servicios/999/eliminar"),
    ],
)
def test_servicio_inexistente_responde_404(client, metodo, ruta):
    response = getattr(client, metodo)(ruta)

    assert response.status_code == 404
    assert "Servicio no encontrado." in response.text


@pytest.mark.parametrize(
    "metodo, ruta",
    [
        ("get", "/equipos/999/editar"),
        ("post", "/equipos/999/editar"),
        ("post", "/equipos/999/eliminar"),
    ],
)
def test_equipo_inexistente_responde_404(client, metodo, ruta):
    response = getattr(client, metodo)(ruta)

    assert response.status_code == 404
    assert "Equipo no encontrado." in response.text


@pytest.mark.parametrize(
    "overrides, mensaje",
    [
        ({"criticality": "   "}, "La criticidad no es válida."),
        ({"status": ""}, "El estado no es válido."),
        ({"repo_url": "https://ejemplo.com/mi repo"}, "La URL del repositorio no es válida."),
    ],
)
def test_alta_de_servicio_con_limite_invalido_no_se_guarda(client, engine, overrides, mensaje):
    _crear_equipo(client)

    response = client.post("/servicios", data=_datos(_id_equipo(engine), **overrides))

    assert response.status_code == 400
    assert mensaje in response.text
    with Session(engine) as session:
        assert list(session.exec(select(Service)).all()) == []


def test_editar_servicio_invalido_conserva_lo_guardado(client, engine):
    _crear_equipo(client)
    team_id = _id_equipo(engine)
    _crear_servicio(client, team_id)
    servicio = _servicio(engine)

    response = client.post(
        f"/servicios/{servicio.id}/editar",
        data=_datos(team_id, name="   ", repo_url="https://ejemplo.com/mi repo"),
    )

    assert response.status_code == 400
    assert "El nombre del servicio es obligatorio." in response.text
    assert "La URL del repositorio no es válida." in response.text
    guardado = _servicio(engine)
    assert guardado.name == "API de pagos"
    assert guardado.repo_url == "https://github.com/org/api-pagos"


def test_editar_servicio_con_equipo_inexistente_no_cambia_el_dueno(client, engine):
    _crear_equipo(client)
    team_id = _id_equipo(engine)
    _crear_servicio(client, team_id)

    response = client.post(
        f"/servicios/{_servicio(engine).id}/editar",
        data=_datos(999),
    )

    assert response.status_code == 400
    assert "El servicio debe pertenecer a un equipo." in response.text
    assert _servicio(engine).team_id == team_id


def test_el_indice_rechaza_nombre_duplicado_si_la_validacion_lo_deja_pasar(client, engine, monkeypatch):
    _crear_equipo(client, name="Plataforma")
    monkeypatch.setattr("app.routers.teams._nombre_en_uso", lambda *args, **kwargs: False)

    response = client.post(
        "/equipos",
        data={"name": "plataforma", "lead": "Luis Pérez", "email": "luis@empresa.com"},
    )

    assert response.status_code == 400
    assert "Ya existe un equipo con ese nombre." in response.text
    with Session(engine) as session:
        assert [team.name for team in session.exec(select(Team)).all()] == ["Plataforma"]


def test_el_indice_rechaza_renombrar_a_un_nombre_existente(client, engine, monkeypatch):
    _crear_equipo(client, name="Plataforma")
    _crear_equipo(client, name="Datos")
    datos_id = _id_equipo(engine, "Datos")
    monkeypatch.setattr("app.routers.teams._nombre_en_uso", lambda *args, **kwargs: False)

    response = client.post(
        f"/equipos/{datos_id}/editar",
        data={"name": "Plataforma", "lead": "Luis Pérez", "email": "luis@empresa.com"},
    )

    assert response.status_code == 400
    assert "Ya existe un equipo con ese nombre." in response.text
    with Session(engine) as session:
        assert {team.name for team in session.exec(select(Team)).all()} == {"Plataforma", "Datos"}


def test_api_stats_en_catalogo_vacio_devuelve_ceros(client):
    datos = client.get("/api/stats").json()

    assert datos["total_servicios"] == 0
    assert datos["total_equipos"] == 0
    assert datos["servicios_criticos_activos"] == 0
    assert datos["por_criticidad"] == {"ALTA": 0, "MEDIA": 0, "BAJA": 0}
