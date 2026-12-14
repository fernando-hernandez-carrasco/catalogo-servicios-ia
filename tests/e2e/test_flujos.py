import re
from pathlib import Path
from uuid import uuid4

from playwright.sync_api import Page, expect


def _captura(page: Page, nombre: str) -> None:
    destino = Path("reports/e2e")
    destino.mkdir(parents=True, exist_ok=True)
    page.screenshot(path=str(destino / f"{nombre}.png"), full_page=True)


def _nombre(prefijo: str) -> str:
    return f"{prefijo} {uuid4().hex[:8]}"


def _crear_equipo(page: Page, base: str, nombre: str) -> None:
    page.goto(base + "/")
    page.get_by_test_id("nav-equipos").click()
    page.get_by_test_id("nuevo-equipo").click()
    page.get_by_test_id("equipo-nombre").fill(nombre)
    page.get_by_test_id("equipo-responsable").fill("Ana López")
    page.get_by_test_id("equipo-correo").fill("ana@empresa.com")
    page.get_by_test_id("guardar-equipo").click()
    expect(page.get_by_test_id("fila-equipo").filter(has_text=nombre)).to_be_visible()


def _crear_servicio(page: Page, base: str, equipo: str, nombre: str, criticidad: str) -> None:
    page.get_by_test_id("nav-servicios").click()
    page.get_by_test_id("nuevo-servicio").click()
    page.get_by_test_id("servicio-nombre").fill(nombre)
    page.get_by_test_id("servicio-equipo").select_option(label=equipo)
    page.get_by_test_id("servicio-criticidad").select_option(criticidad)
    page.get_by_test_id("servicio-estado").select_option("ACTIVO")
    page.get_by_test_id("guardar-servicio").click()


def test_crear_equipo_desde_el_formulario(page: Page, app_en_vivo: str):
    nombre = _nombre("Plataforma")

    _crear_equipo(page, app_en_vivo, nombre)

    expect(page).to_have_url(re.compile(r"/equipos$"))
    _captura(page, "crear-equipo")


def test_crear_servicio_asignado_al_equipo(page: Page, app_en_vivo: str):
    equipo = _nombre("Datos")
    servicio = _nombre("API de pagos")
    _crear_equipo(page, app_en_vivo, equipo)

    _crear_servicio(page, app_en_vivo, equipo, servicio, "ALTA")

    fila = page.get_by_test_id("fila-servicio").filter(has_text=servicio)
    expect(fila).to_contain_text(equipo)
    _captura(page, "crear-servicio")


def test_el_listado_muestra_el_badge_de_criticidad(page: Page, app_en_vivo: str):
    equipo = _nombre("Riesgo")
    servicio = _nombre("Motor de fraude")
    _crear_equipo(page, app_en_vivo, equipo)
    _crear_servicio(page, app_en_vivo, equipo, servicio, "ALTA")

    badge = (
        page.get_by_test_id("fila-servicio")
        .filter(has_text=servicio)
        .get_by_test_id("badge-criticidad")
    )
    expect(badge).to_have_attribute("data-criticality", "ALTA")
    expect(badge).to_have_class(re.compile(r"\btext-bg-danger\b"))
    _captura(page, "badge-criticidad")


def test_filtrar_por_criticidad(page: Page, app_en_vivo: str):
    equipo = _nombre("Core")
    alta = _nombre("Pagos altos")
    baja = _nombre("Consulta baja")
    _crear_equipo(page, app_en_vivo, equipo)
    _crear_servicio(page, app_en_vivo, equipo, alta, "ALTA")
    _crear_servicio(page, app_en_vivo, equipo, baja, "BAJA")

    page.get_by_test_id("filtro-criticidad").select_option("ALTA")
    page.get_by_test_id("aplicar-filtros").click()

    expect(page.get_by_test_id("fila-servicio").filter(has_text=alta)).to_be_visible()
    expect(page.get_by_test_id("fila-servicio").filter(has_text=baja)).to_have_count(0)
    _captura(page, "filtrar-criticidad")


def test_eliminar_servicio_con_confirmacion(page: Page, app_en_vivo: str):
    equipo = _nombre("Canales")
    servicio = _nombre("Billetera")
    _crear_equipo(page, app_en_vivo, equipo)
    _crear_servicio(page, app_en_vivo, equipo, servicio, "MEDIA")

    page.get_by_test_id("fila-servicio").filter(has_text=servicio).get_by_test_id(
        "eliminar-servicio"
    ).click()
    expect(page.get_by_test_id("confirmacion-eliminar")).to_have_text(
        "¿Confirmar la eliminación del servicio?"
    )
    expect(page.get_by_text(servicio, exact=True)).to_be_visible()

    page.get_by_test_id("confirmar-eliminar").click()

    expect(page.get_by_test_id("fila-servicio").filter(has_text=servicio)).to_have_count(0)
    _captura(page, "eliminar-servicio")


def test_el_dashboard_renderiza_el_grafico(page: Page, app_en_vivo: str):
    equipo = _nombre("Analítica")
    servicio = _nombre("Reportería")
    _crear_equipo(page, app_en_vivo, equipo)
    _crear_servicio(page, app_en_vivo, equipo, servicio, "ALTA")

    page.get_by_test_id("nav-dashboard").click()
    expect(page.get_by_test_id("error-dashboard")).to_be_hidden()
    expect(page.get_by_test_id("total-servicios")).not_to_have_text("—")
    page.wait_for_function(
        """() => {
            const lienzo = document.querySelector('[data-testid="grafico-criticidad"]');
            return lienzo && window.Chart && Chart.getChart(lienzo);
        }"""
    )
    _captura(page, "dashboard")
