# Catálogo de Servicios TI

Inventario de los servicios de software de la organización: equipo dueño, criticidad, estado y repositorio.

## Requisitos

- macOS
- Python 3.11

## Ejecución

Desde la raíz del proyecto:

```bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --reload