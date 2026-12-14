"""Pruebas de equipos según el diseño.

RF-01: crear, listar, editar y eliminar equipos.
RF-02: un equipo con servicios asociados no se elimina y se muestra un mensaje.
RF-08: el nombre es obligatorio y único; el correo es válido.
El esquema exige además lead y email NOT NULL.

Correo válido: una sola @, sin puntos seguidos, dominio con etiquetas y una
terminación de al menos dos letras.
Nombre único: no distingue mayúsculas.
"""

from datetime import date

import pytest
from sqlalchemy.exc import IntegrityError
from sqlmodel import Session, select

from app.models import Criticality, Service, Status, Team


def _crear(client, name="Plataforma", lead="Ana López", email="ana@empresa.com"):
    return client.post(
        "/equipos",
        data={"name": name, "lead": lead, "email": email},
    )


def _equipos(engine) -> list[Team]:
    with Session(engine) as session:
        return list(session.exec(select(Team)).all())


def test_crear_equipo_lo_muestra_en_el_listado(client, engine):
    response = _crear(client)

    assert "Plataforma" in response.text
    assert "Ana López" in response.text
    assert "ana@empresa.com" in response.text
    guardados = _equipos(engine)
    assert len(guardados) == 1
    assert guardados[0].name == "Plataforma"
    assert guardados[0].lead == "Ana López"
    assert guardados[0].email == "ana@empresa.com"


def test_formulario_de_edicion_muestra_los_datos(client, engine):
    _crear(client)
    team = _equipos(engine)[0]

    response = client.get(f"/equipos/{team.id}/editar")

    assert "Plataforma" in response.text
    assert "Ana López" in response.text
    assert "ana@empresa.com" in response.text


def test_editar_equipo(client, engine):
    _crear(client)
    team = _equipos(engine)[0]

    response = client.post(
        f"/equipos/{team.id}/editar",
        data={"name": "Datos", "lead": "Luis Pérez", "email": "luis@empresa.com"},
    )

    assert "Datos" in response.text
    assert "Luis Pérez" in response.text
    assert "luis@empresa.com" in response.text
    guardados = _equipos(engine)
    assert len(guardados) == 1
    assert guardados[0].name == "Datos"
    assert guardados[0].lead == "Luis Pérez"
    assert guardados[0].email == "luis@empresa.com"


def test_editar_conservando_su_nombre(client, engine):
    _crear(client)
    team = _equipos(engine)[0]

    client.post(
        f"/equipos/{team.id}/editar",
        data={"name": "Plataforma", "lead": "Ana López", "email": "ana.lopez@empresa.com"},
    )

    guardados = _equipos(engine)
    assert len(guardados) == 1
    assert guardados[0].name == "Plataforma"
    assert guardados[0].email == "ana.lopez@empresa.com"


def test_eliminar_equipo_sin_servicios(client, engine):
    _crear(client)
    team_id = _equipos(engine)[0].id

    response = client.post(f"/equipos/{team_id}/eliminar")

    assert "Plataforma" not in response.text
    assert _equipos(engine) == []


def test_no_elimina_equipo_con_servicios(client, engine):
    _crear(client)
    team_id = _equipos(engine)[0].id
    with Session(engine) as session:
        session.add(
            Service(
                name="API de pagos",
                criticality=Criticality.ALTA,
                status=Status.ACTIVO,
                created_at=date(2026, 1, 15),
                team_id=team_id,
            )
        )
        session.commit()

    response = client.post(f"/equipos/{team_id}/eliminar")

    assert response.status_code == 409
    assert "No se puede eliminar el equipo porque tiene servicios asociados." in response.text
    assert "Plataforma" in response.text
    assert len(_equipos(engine)) == 1


def test_nombre_en_blanco_no_se_guarda(client, engine):
    response = _crear(client, name="   ")

    assert "El nombre del equipo es obligatorio." in response.text
    assert _equipos(engine) == []
    assert "Plataforma" not in client.get("/equipos").text


def test_nombre_unico(client, engine):
    _crear(client, name="Plataforma")

    response = _crear(client, name="Plataforma", lead="Luis Pérez", email="luis@empresa.com")

    assert "Ya existe un equipo con ese nombre." in response.text
    assert len(_equipos(engine)) == 1
    assert "luis@empresa.com" not in client.get("/equipos").text


def test_editar_al_nombre_de_otro_equipo_no_se_guarda(client, engine):
    _crear(client, name="Plataforma")
    _crear(client, name="Datos", lead="Luis Pérez", email="luis@empresa.com")
    datos = next(team for team in _equipos(engine) if team.name == "Datos")

    response = client.post(
        f"/equipos/{datos.id}/editar",
        data={"name": "Plataforma", "lead": "Luis Pérez", "email": "luis@empresa.com"},
    )

    assert "Ya existe un equipo con ese nombre." in response.text
    assert {team.name for team in _equipos(engine)} == {"Plataforma", "Datos"}


def test_correo_en_blanco_no_se_guarda(client, engine):
    response = _crear(client, email="  ")

    assert "El correo es obligatorio." in response.text
    assert _equipos(engine) == []


def test_nombre_unico_sin_distinguir_mayusculas(client, engine):
    _crear(client, name="Plataforma")

    response = _crear(client, name="plataforma", lead="Luis Pérez", email="luis@empresa.com")

    assert "Ya existe un equipo con ese nombre." in response.text
    assert len(_equipos(engine)) == 1


def test_la_base_rechaza_el_mismo_nombre_en_otra_caja(engine):
    with Session(engine) as session:
        session.add(Team(name="Plataforma", lead="Ana López", email="ana@empresa.com"))
        session.commit()
        session.add(Team(name="plataforma", lead="Luis Pérez", email="luis@empresa.com"))
        with pytest.raises(IntegrityError):
            session.commit()


def test_correo_invalido_no_se_guarda(client, engine):
    sin_arroba = _crear(client, email="no-es-correo")
    sin_punto = _crear(client, name="Datos", lead="Luis Pérez", email="ana@empresa")
    dominio_corto = _crear(client, name="Riesgo", lead="Marta Díaz", email="a@b.c")
    puntos_dobles = _crear(client, name="Core", lead="Marta Díaz", email="a@dominio..com")

    assert "El correo no es válido." in sin_arroba.text
    assert "El correo no es válido." in sin_punto.text
    assert "El correo no es válido." in dominio_corto.text
    assert "El correo no es válido." in puntos_dobles.text
    assert _equipos(engine) == []


def test_post_con_token_invalido_no_guarda(client, engine):
    response = client.post(
        "/equipos",
        data={
            "name": "Plataforma",
            "lead": "Ana López",
            "email": "ana@empresa.com",
            "csrf_token": "no-valido",
        },
    )

    assert response.status_code == 403
    assert "Vuelve a cargar la página e inténtalo de nuevo." in response.text
    assert _equipos(engine) == []


def test_id_que_no_es_numero_responde_en_espanol(client):
    response = client.get("/equipos/abc/editar")

    assert response.status_code == 422
    assert "La solicitud no es válida." in response.text


def test_pagina_desconocida_responde_en_espanol(client):
    response = client.get("/no-existe")

    assert response.status_code == 404
    assert "Página no encontrada." in response.text


def test_responsable_en_blanco_no_se_guarda(client, engine):
    response = _crear(client, lead="   ")

    assert "El responsable es obligatorio." in response.text
    assert _equipos(engine) == []