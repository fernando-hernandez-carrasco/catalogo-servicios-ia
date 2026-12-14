"""Pruebas de servicios según el diseño.

RF-03: crear, listar, editar y eliminar servicios.
RF-04: todo servicio pertenece a un único equipo.
RF-05: buscar por texto en nombre, descripción o tecnología.
RF-06: filtrar por equipo, criticidad y estado, de forma combinable.
RF-08: el nombre del servicio es obligatorio; la URL del repositorio es válida o vacía.
RF-02: no se puede borrar un equipo que tiene servicios.
El esquema exige criticidad y estado dentro de sus valores, y created_at.

URL válida: http o https, con servidor y sin espacios. Vacía se guarda como NULL.
La búsqueda trata % y _ como texto, y no distingue acentos ni mayúsculas.
Badges: ALTA rojo (text-bg-danger), MEDIA amarillo (text-bg-warning), BAJA verde (text-bg-success).
"""

from datetime import date

from sqlmodel import Session, select

from app.models import Criticality, Service, Status, Team


def _crear_equipo(client, name="Plataforma"):
    client.post(
        "/equipos",
        data={"name": name, "lead": "Ana López", "email": "ana@empresa.com"},
    )


def _id_equipo(engine, name="Plataforma") -> int:
    with Session(engine) as session:
        team = session.exec(select(Team).where(Team.name == name)).one()
        return team.id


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


def _crear_servicio(client, team_id, **overrides):
    return client.post("/servicios", data=_datos(team_id, **overrides))


def _servicios(engine) -> list[Service]:
    with Session(engine) as session:
        return list(session.exec(select(Service)).all())


def test_crear_servicio_lo_muestra_con_equipo_y_badge(client, engine):
    _crear_equipo(client)
    team_id = _id_equipo(engine)

    response = _crear_servicio(client, team_id)

    assert "API de pagos" in response.text
    assert "Plataforma" in response.text
    assert "text-bg-danger" in response.text
    assert "ALTA" in response.text
    assert "ACTIVO" in response.text
    guardados = _servicios(engine)
    assert len(guardados) == 1
    servicio = guardados[0]
    assert servicio.name == "API de pagos"
    assert servicio.description == "Cobra tarjetas"
    assert servicio.team_id == team_id
    assert servicio.criticality == Criticality.ALTA
    assert servicio.status == Status.ACTIVO
    assert servicio.technology == "Python"
    assert servicio.repo_url == "https://github.com/org/api-pagos"
    assert servicio.created_at is not None


def test_listado_badges_de_criticidad(client, engine):
    _crear_equipo(client)
    team_id = _id_equipo(engine)
    _crear_servicio(client, team_id, name="Uno", criticality="ALTA")
    _crear_servicio(client, team_id, name="Dos", criticality="MEDIA")
    response = _crear_servicio(client, team_id, name="Tres", criticality="BAJA")

    assert "text-bg-danger" in response.text
    assert "text-bg-warning" in response.text
    assert "text-bg-success" in response.text
    assert "Plataforma" in response.text
    guardados = _servicios(engine)
    assert len(guardados) == 3
    assert {servicio.team_id for servicio in guardados} == {team_id}


def test_formulario_de_edicion_muestra_los_datos(client, engine):
    _crear_equipo(client)
    team_id = _id_equipo(engine)
    _crear_servicio(client, team_id)
    service_id = _servicios(engine)[0].id

    response = client.get(f"/servicios/{service_id}/editar")

    assert "API de pagos" in response.text
    assert "Plataforma" in response.text
    assert "https://github.com/org/api-pagos" in response.text


def test_editar_servicio_cambia_de_equipo_y_conserva_la_fecha(client, engine):
    _crear_equipo(client, name="Plataforma")
    _crear_equipo(client, name="Datos")
    plataforma_id = _id_equipo(engine, "Plataforma")
    datos_id = _id_equipo(engine, "Datos")
    _crear_servicio(client, plataforma_id)
    service_id = _servicios(engine)[0].id
    with Session(engine) as session:
        servicio = session.get(Service, service_id)
        servicio.created_at = date(2020, 1, 1)
        session.add(servicio)
        session.commit()

    response = client.post(
        f"/servicios/{service_id}/editar",
        data=_datos(
            datos_id,
            name="API de clientes",
            description="Clientes",
            criticality="BAJA",
            status="EN_DESARROLLO",
            technology="Go",
            repo_url="",
        ),
    )

    assert "API de clientes" in response.text
    assert "Datos" in response.text
    assert "text-bg-success" in response.text
    assert "BAJA" in response.text
    assert "EN_DESARROLLO" in response.text
    guardados = _servicios(engine)
    assert len(guardados) == 1
    servicio = guardados[0]
    assert servicio.name == "API de clientes"
    assert servicio.team_id == datos_id
    assert servicio.criticality == Criticality.BAJA
    assert servicio.status == Status.EN_DESARROLLO
    assert servicio.technology == "Go"
    assert servicio.repo_url is None
    assert servicio.created_at == date(2020, 1, 1)


def test_confirmacion_no_elimina_el_servicio(client, engine):
    _crear_equipo(client)
    _crear_servicio(client, _id_equipo(engine))
    service_id = _servicios(engine)[0].id

    response = client.get(f"/servicios/{service_id}/eliminar")

    assert "¿Confirmar la eliminación del servicio?" in response.text
    assert "API de pagos" in response.text
    assert len(_servicios(engine)) == 1


def test_eliminar_servicio_tras_confirmar(client, engine):
    _crear_equipo(client)
    _crear_servicio(client, _id_equipo(engine))
    service_id = _servicios(engine)[0].id

    response = client.post(f"/servicios/{service_id}/eliminar")

    assert "API de pagos" not in response.text
    assert _servicios(engine) == []


def test_nombre_en_blanco_no_se_guarda(client, engine):
    _crear_equipo(client)

    response = _crear_servicio(client, _id_equipo(engine), name="   ")

    assert "El nombre del servicio es obligatorio." in response.text
    assert _servicios(engine) == []


def test_sin_equipo_no_se_guarda(client, engine):
    response = client.get("/servicios/nuevo")
    alta = _crear_servicio(client, "")

    assert "Para crear un servicio primero registra un equipo." in response.text
    assert "El servicio debe pertenecer a un equipo." in alta.text
    assert _servicios(engine) == []


def test_equipo_inexistente_no_se_guarda(client, engine):
    response = _crear_servicio(client, 999)

    assert "El servicio debe pertenecer a un equipo." in response.text
    assert _servicios(engine) == []


def test_criticidad_invalida_no_se_guarda(client, engine):
    _crear_equipo(client)

    response = _crear_servicio(client, _id_equipo(engine), criticality="URGENTE")

    assert "La criticidad no es válida." in response.text
    assert _servicios(engine) == []


def test_estado_invalido_no_se_guarda(client, engine):
    _crear_equipo(client)

    response = _crear_servicio(client, _id_equipo(engine), status="PAUSADO")

    assert "El estado no es válido." in response.text
    assert _servicios(engine) == []


def test_url_invalida_no_se_guarda(client, engine):
    _crear_equipo(client)
    team_id = _id_equipo(engine)

    sin_esquema = _crear_servicio(client, team_id, repo_url="github.com/org/repo")
    otro_esquema = _crear_servicio(client, team_id, repo_url="ftp://github.com/org/repo")
    sin_servidor = _crear_servicio(client, team_id, repo_url="https://")

    assert "La URL del repositorio no es válida." in sin_esquema.text
    assert "La URL del repositorio no es válida." in otro_esquema.text
    assert "La URL del repositorio no es válida." in sin_servidor.text
    assert _servicios(engine) == []


def test_url_vacia_y_http_se_guardan(client, engine):
    _crear_equipo(client)
    team_id = _id_equipo(engine)

    _crear_servicio(
        client,
        team_id,
        name="Sin repositorio",
        description="  ",
        technology="  ",
        repo_url="   ",
    )
    _crear_servicio(
        client,
        team_id,
        name="Con http",
        repo_url="http://ejemplo.com/repo",
    )

    por_nombre = {servicio.name: servicio for servicio in _servicios(engine)}
    assert por_nombre["Sin repositorio"].repo_url is None
    assert por_nombre["Sin repositorio"].description is None
    assert por_nombre["Sin repositorio"].technology is None
    assert por_nombre["Sin repositorio"].team_id == team_id
    assert por_nombre["Con http"].repo_url == "http://ejemplo.com/repo"


def test_no_se_puede_borrar_equipo_con_servicios(client, engine):
    _crear_equipo(client)
    team_id = _id_equipo(engine)
    _crear_servicio(client, team_id)

    response = client.post(f"/equipos/{team_id}/eliminar")

    assert "No se puede eliminar el equipo porque tiene servicios asociados." in response.text
    assert "Plataforma" in response.text
    with Session(engine) as session:
        assert session.get(Team, team_id) is not None
    assert len(_servicios(engine)) == 1


def _catalogo_busqueda(client, engine):
    _crear_equipo(client, name="Plataforma")
    _crear_equipo(client, name="Datos")
    plataforma_id = _id_equipo(engine, "Plataforma")
    datos_id = _id_equipo(engine, "Datos")
    _crear_servicio(
        client,
        plataforma_id,
        name="API de pagos",
        description="Cobra tarjetas",
        technology="Python",
        criticality="ALTA",
        status="ACTIVO",
    )
    _crear_servicio(
        client,
        datos_id,
        name="Motor de fraude",
        description="Evalúa transacciones",
        technology="Python",
        criticality="ALTA",
        status="ACTIVO",
    )
    _crear_servicio(
        client,
        plataforma_id,
        name="Billetera virtual",
        description="Pagos con QR",
        technology="Go",
        criticality="MEDIA",
        status="EN_DESARROLLO",
    )
    _crear_servicio(
        client,
        datos_id,
        name="Estado de cuenta",
        description="Extracto mensual",
        technology="PHP",
        criticality="BAJA",
        status="DEPRECADO",
    )
    return plataforma_id, datos_id


def _visibles(response, presentes, ausentes):
    for nombre in presentes:
        assert nombre in response.text
    for nombre in ausentes:
        assert nombre not in response.text


TODOS = ["API de pagos", "Motor de fraude", "Billetera virtual", "Estado de cuenta"]


def test_buscar_en_nombre_descripcion_o_tecnologia(client, engine):
    _catalogo_busqueda(client, engine)

    por_nombre = client.get("/servicios", params={"q": "fraude"})
    por_descripcion = client.get("/servicios", params={"q": "tarjetas"})
    por_descripcion_sin_mayusculas = client.get("/servicios", params={"q": "pagos"})
    por_tecnologia = client.get("/servicios", params={"q": "python"})

    _visibles(por_nombre, ["Motor de fraude"], ["API de pagos", "Billetera virtual", "Estado de cuenta"])
    _visibles(por_descripcion, ["API de pagos"], ["Motor de fraude", "Billetera virtual", "Estado de cuenta"])
    _visibles(
        por_descripcion_sin_mayusculas,
        ["API de pagos", "Billetera virtual"],
        ["Motor de fraude", "Estado de cuenta"],
    )
    _visibles(por_tecnologia, ["API de pagos", "Motor de fraude"], ["Billetera virtual", "Estado de cuenta"])
    por_acento = client.get("/servicios", params={"q": "evalua"})
    _visibles(por_acento, ["Motor de fraude"], ["API de pagos", "Billetera virtual", "Estado de cuenta"])


def test_la_busqueda_trata_comodines_como_texto(client, engine):
    _crear_equipo(client)
    team_id = _id_equipo(engine)
    _crear_servicio(client, team_id, name="Cobertura 100%", description="Informe", technology="SQL")
    _crear_servicio(
        client,
        team_id,
        name="Job diario",
        description="Tarea",
        technology="core_batch",
        criticality="BAJA",
        status="ACTIVO",
    )

    por_porcentaje = client.get("/servicios", params={"q": "%"})
    por_guion = client.get("/servicios", params={"q": "_"})
    por_frase = client.get("/servicios", params={"q": "100%"})

    _visibles(por_porcentaje, ["Cobertura 100%"], ["Job diario"])
    _visibles(por_guion, ["Job diario"], ["Cobertura 100%"])
    _visibles(por_frase, ["Cobertura 100%"], ["Job diario"])


def test_filtro_invalido_avisa_y_no_se_aplica(client, engine):
    _catalogo_busqueda(client, engine)

    criticidad = client.get("/servicios", params={"criticality": "URGENTE"})
    estado = client.get("/servicios", params={"status": "ROTO"})
    equipo = client.get("/servicios", params={"team_id": "abc"})

    assert criticidad.status_code == 400
    assert "La criticidad no es válida." in criticidad.text
    assert estado.status_code == 400
    assert "El estado no es válido." in estado.text
    assert equipo.status_code == 400
    assert "El equipo no es válido." in equipo.text
    _visibles(criticidad, TODOS, [])


def test_filtrar_por_equipo_criticidad_y_estado(client, engine):
    plataforma_id, _datos_id = _catalogo_busqueda(client, engine)

    por_equipo = client.get("/servicios", params={"team_id": plataforma_id})
    por_criticidad = client.get("/servicios", params={"criticality": "BAJA"})
    por_estado = client.get("/servicios", params={"status": "EN_DESARROLLO"})

    _visibles(por_equipo, ["API de pagos", "Billetera virtual"], ["Motor de fraude", "Estado de cuenta"])
    _visibles(por_criticidad, ["Estado de cuenta"], ["API de pagos", "Motor de fraude", "Billetera virtual"])
    _visibles(por_estado, ["Billetera virtual"], ["API de pagos", "Motor de fraude", "Estado de cuenta"])


def test_filtros_combinados(client, engine):
    plataforma_id, datos_id = _catalogo_busqueda(client, engine)

    respuesta = client.get(
        "/servicios",
        params={"team_id": plataforma_id, "criticality": "ALTA", "status": "ACTIVO"},
    )
    con_texto = client.get("/servicios", params={"q": "python", "team_id": datos_id})

    _visibles(respuesta, ["API de pagos"], ["Motor de fraude", "Billetera virtual", "Estado de cuenta"])
    _visibles(con_texto, ["Motor de fraude"], ["API de pagos", "Billetera virtual", "Estado de cuenta"])


def test_limpiar_filtros_muestra_el_listado_completo(client, engine):
    _catalogo_busqueda(client, engine)

    filtrado = client.get("/servicios", params={"q": "fraude"})
    limpio = client.get("/servicios")

    assert 'href="/servicios"' in filtrado.text
    assert "Limpiar filtros" in filtrado.text
    _visibles(filtrado, ["Motor de fraude"], ["API de pagos", "Billetera virtual", "Estado de cuenta"])
    _visibles(limpio, TODOS, [])
