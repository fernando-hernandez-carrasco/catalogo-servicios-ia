import pytest
from sqlmodel import Session

from app.csrf import coincide
from app.models import Criticality, Status, Team
from app.routers.services import _url_repositorio_valida
from app.routers.teams import _correo_valido, _nombre_en_uso


@pytest.mark.parametrize(
    "email",
    [
        "ana@empresa.com",
        "Ana+tag@Empresa.COM",
        "a@b.co",
        "nombre.apellido@sub.empresa.co",
    ],
)
def test_correo_valido_acepta_limites(email):
    assert _correo_valido(email) is True


@pytest.mark.parametrize(
    "email",
    [
        "",
        "ana",
        "ana@@empresa.com",
        "@empresa.com",
        "ana@",
        "a@b.c",
        "ana@empresa",
        ".ana@empresa.com",
        "ana.@empresa.com",
        "ana..lopez@empresa.com",
        "ana@empresa..com",
        "ana @empresa.com",
        "-ana@empresa.com",
        "ana@-empresa.com",
        "ana@empresa-.com",
        "a@b.c.",
    ],
)
def test_correo_valido_rechaza_limites(email):
    assert _correo_valido(email) is False


@pytest.mark.parametrize(
    "url",
    [
        "",
        "https://github.com/org/repo",
        "http://ejemplo.com/repo",
        "HTTPS://Ejemplo.com/a",
    ],
)
def test_url_de_repositorio_acepta_vacia_y_http(url):
    assert _url_repositorio_valida(url) is True


@pytest.mark.parametrize(
    "url",
    [
        "github.com/org/repo",
        "ftp://github.com/org/repo",
        "https://",
        "http://",
        "https://ejemplo.com/mi repo",
        " https://ejemplo.com",
        "javascript:alert(1)",
    ],
)
def test_url_de_repositorio_rechaza_esquema_espacio_y_sin_servidor(url):
    assert _url_repositorio_valida(url) is False


def test_nombre_en_uso_en_catalogo_vacio(engine):
    with Session(engine) as session:
        assert _nombre_en_uso(session, "Plataforma", None) is False


def test_nombre_en_uso_no_distingue_caja_y_excluye_al_propio(engine):
    with Session(engine) as session:
        equipo = Team(name="Plataforma", lead="Ana López", email="ana@empresa.com")
        session.add(equipo)
        session.commit()
        session.refresh(equipo)

        assert _nombre_en_uso(session, "plataforma", None) is True
        assert _nombre_en_uso(session, "PLATAFORMA", equipo.id) is False
        assert _nombre_en_uso(session, "Datos", None) is False
        assert _nombre_en_uso(session, "  plataforma", None) is False


@pytest.mark.parametrize(
    "enumeracion, valor",
    [
        (Criticality, "ALTA"),
        (Criticality, "MEDIA"),
        (Criticality, "BAJA"),
        (Status, "ACTIVO"),
        (Status, "DEPRECADO"),
        (Status, "EN_DESARROLLO"),
    ],
)
def test_enum_acepta_su_valor(enumeracion, valor):
    assert enumeracion(valor) == valor
    assert enumeracion(valor).value == valor


@pytest.mark.parametrize(
    "enumeracion, valor",
    [
        (Criticality, "alta"),
        (Criticality, ""),
        (Criticality, "URGENTE"),
        (Status, "activo"),
        (Status, ""),
        (Status, "PAUSADO"),
    ],
)
def test_enum_rechaza_vacio_y_valores_fuera_de_rango(enumeracion, valor):
    with pytest.raises(ValueError):
        enumeracion(valor)


def test_los_enums_tienen_los_valores_del_diseno():
    assert {item.value for item in Criticality} == {"ALTA", "MEDIA", "BAJA"}
    assert {item.value for item in Status} == {"ACTIVO", "DEPRECADO", "EN_DESARROLLO"}


@pytest.mark.parametrize(
    "cookie, enviado",
    [
        (None, None),
        ("", "token"),
        ("token", None),
        ("token", ""),
        ("abc", "ab"),
        ("abc", "abd"),
        ("abc", "ABC"),
    ],
)
def test_csrf_no_coincide_si_falta_o_cambia(cookie, enviado):
    assert coincide(cookie, enviado) is False


def test_csrf_coincide_con_el_mismo_token():
    assert coincide("abc", "abc") is True
