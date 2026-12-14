"""Prueba de /api/stats según RF-07.

Total de servicios, total de equipos, servicios con criticidad ALTA y estado
ACTIVO, y cantidad de servicios por criticidad. Un servicio ALTA que no está
ACTIVO cuenta en el gráfico y no en los críticos activos.
"""

from sqlmodel import Session, select

from app.models import Team


def _crear_equipo(client, name):
    client.post(
        "/equipos",
        data={"name": name, "lead": "Ana López", "email": "ana@empresa.com"},
    )


def _crear_servicio(client, team_id, name, criticality, status):
    client.post(
        "/servicios",
        data={
            "name": name,
            "description": "",
            "team_id": str(team_id),
            "criticality": criticality,
            "status": status,
            "technology": "",
            "repo_url": "",
        },
    )


def test_dashboard_muestra_las_cifras_y_el_grafico(client):
    pagina = client.get("/dashboard")

    assert pagina.status_code == 200
    assert "Total de servicios" in pagina.text
    assert "Total de equipos" in pagina.text
    assert "Servicios críticos activos" in pagina.text
    assert 'id="grafico-criticidad"' in pagina.text
    assert "/api/stats" in pagina.text
    assert "No se pudieron cargar las cifras del dashboard." in pagina.text


def test_api_stats_cuenta_totales_criticos_activos_y_criticidad(client, engine):
    _crear_equipo(client, "Plataforma")
    _crear_equipo(client, "Datos")
    with Session(engine) as session:
        plataforma_id = session.exec(select(Team).where(Team.name == "Plataforma")).one().id
        datos_id = session.exec(select(Team).where(Team.name == "Datos")).one().id

    _crear_servicio(client, plataforma_id, "API de pagos", "ALTA", "ACTIVO")
    _crear_servicio(client, plataforma_id, "Core legado", "ALTA", "DEPRECADO")
    _crear_servicio(client, datos_id, "Billetera virtual", "MEDIA", "ACTIVO")
    _crear_servicio(client, datos_id, "Estado de cuenta", "BAJA", "EN_DESARROLLO")

    datos = client.get("/api/stats").json()

    assert datos["total_servicios"] == 4
    assert datos["total_equipos"] == 2
    assert datos["servicios_criticos_activos"] == 1
    assert datos["por_criticidad"] == {"ALTA": 2, "MEDIA": 1, "BAJA": 1}
