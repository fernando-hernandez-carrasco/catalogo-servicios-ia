# Catálogo de Servicios TI

Aplicación web para inventariar los servicios de software de una organización: el equipo dueño, la criticidad, el estado y el repositorio.

La interfaz está en español. Al arrancar se crea `catalogo.db` (SQLite) en la raíz del proyecto.

## Requisitos previos

- Python 3.11
- pip

Comprueba la versión con `python3.11 --version` (en Windows, `py -3.11 --version`).

## Instalación

Desde la raíz del proyecto.

### macOS y Linux

```bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

En macOS, si `python3` es el de sistema (3.9), usa el `python3.11` de Homebrew.

### Windows

```bat
py -3.11 -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
```

## Ejecución

Con el entorno virtual activado:

```bash
python -m uvicorn app.main:app --reload
```

Abre http://127.0.0.1:8000. Para detener el servidor, pulsa Ctrl+C.

| Ruta | Contenido |
| --- | --- |
| `/` | Inicio |
| `/equipos` | Equipos |
| `/servicios` | Servicios, búsqueda y filtros |
| `/dashboard` | Totales y gráfico por criticidad |

## Datos de ejemplo

Carga 5 equipos y 20 servicios de una entidad financiera. Si un nombre ya existe, no lo vuelve a insertar.

```bash
python -m app.seed
```

La salida indica cuántos equipos y servicios se insertaron de 5 y de 20. Reinicia uvicorn si ya estaba en marcha y no ves los datos.

## Entorno de pruebas

Hace falta el mismo Python 3.11 de la aplicación, con el entorno virtual activado. Las dependencias de prueba están en `requirements-dev.txt`: pytest, pytest-cov, pytest-html, pytest-playwright y httpx.

Las pruebas unitarias y de integración usan SQLite en memoria y no modifican `catalogo.db`. Las E2E levantan su propio servidor con una base temporal.

### Instalación

```bash
python -m pip install -r requirements.txt -r requirements-dev.txt
python -m playwright install chromium
```

En Windows, con el entorno activado, los mismos comandos valen desde `python`. El navegador de Playwright solo hace falta para las pruebas E2E. `scripts/run_tests.sh` abre Google Chrome, así que ese script pide Chrome instalado.

### Ejecución

`python -m pytest` corre las pruebas unitarias y las de integración. Las E2E quedan fuera por el marcador de `pytest.ini`, que también mide la cobertura de `app`.

| Tipo | Comando |
| --- | --- |
| Unitarias | `python -m pytest -m unit` |
| Integración | `python -m pytest -m integration` |
| E2E | `python -m pytest -m e2e` |
| Las tres | `./scripts/run_tests.sh` |

El script ejecuta unitarias, integración y, al final, las E2E con el navegador visible.

### Informes

Al terminar pytest, la cobertura sale en la terminal y en `htmlcov/index.html`.

El informe de la sesión de pytest se genera aparte:

```bash
python -m pytest --html=report.html --self-contained-html
```

Abre `report.html` en el navegador. Las capturas de cada flujo E2E quedan en `reports/e2e/`. `htmlcov/`, `report.html` y `reports/` no se versionan.

### CI

El workflow `.github/workflows/tests.yml` se llama **Pruebas**. Corre solo en GitHub, en cada push y en cada pull request, con Ubuntu y Python 3.11. Instala las dependencias, instala Chromium de Playwright y ejecuta `pytest` con cobertura y con `report.html`. Por el `pytest.ini`, esa corrida incluye unitarias e integración.

Para lanzarlo, sube la rama o abre un pull request. El resultado está en la pestaña **Actions** del repositorio. Al terminar el job se descargan dos artefactos: `report.html` y `coverage` (el HTML de `htmlcov/`), también si alguna prueba falla.

## Estructura del proyecto

```text
catalogo-servicios-ia/
├── app/
│   ├── main.py              # Aplicación y páginas de error
│   ├── database.py          # Conexión SQLite
│   ├── models.py            # Equipo y servicio
│   ├── seed.py              # Datos de ejemplo
│   ├── csrf.py              # Token de los formularios
│   ├── templating.py        # Plantillas Jinja2
│   ├── routers/
│   │   ├── teams.py         # /equipos
│   │   ├── services.py      # /servicios
│   │   └── dashboard.py     # /dashboard y /api/stats
│   └── templates/           # HTML (Bootstrap 5)
├── tests/
│   ├── unit/                # pytest -m unit
│   ├── integration/         # pytest -m integration
│   └── e2e/                 # pytest -m e2e
├── scripts/run_tests.sh     # Unitarias, integración y E2E
├── .github/workflows/tests.yml
├── docs/01-diseno.md        # Requisitos
├── requirements.txt
├── requirements-dev.txt     # pytest, cobertura, Playwright
└── catalogo.db              # Se crea al ejecutar; no se versiona
```
