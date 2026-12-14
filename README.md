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

## Pruebas

```bash
python -m pytest
```

Cobertura del paquete `app` (herramienta aparte, no forma parte de la aplicación):

```bash
python -m pip install pytest-cov
python -m pytest --cov=app --cov-report=term-missing
```

Las pruebas usan una base en memoria y no modifican `catalogo.db`.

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
├── tests/                   # pytest
├── docs/01-diseno.md        # Requisitos
├── requirements.txt
└── catalogo.db              # Se crea al ejecutar; no se versiona
```
