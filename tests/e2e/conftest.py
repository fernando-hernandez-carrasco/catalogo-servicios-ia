import os
import socket
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from pathlib import Path

import pytest


def _puerto_libre() -> int:
    with socket.socket() as conexion:
        conexion.bind(("127.0.0.1", 0))
        return conexion.getsockname()[1]


def _esperar(url: str, proceso: subprocess.Popen, registro: Path) -> None:
    limite = time.time() + 15
    while time.time() < limite:
        if proceso.poll() is not None:
            raise RuntimeError(registro.read_text(encoding="utf-8"))
        try:
            with urllib.request.urlopen(url, timeout=0.5) as respuesta:
                if respuesta.status == 200:
                    return
        except (urllib.error.URLError, TimeoutError):
            time.sleep(0.1)
    raise RuntimeError(registro.read_text(encoding="utf-8"))


@pytest.fixture(scope="session")
def browser_context_args():
    return {"viewport": {"width": 1280, "height": 720}}


@pytest.fixture(scope="session")
def app_en_vivo():
    temporal = tempfile.TemporaryDirectory()
    base = Path(temporal.name)
    base_datos = base / "catalogo.db"
    registro = base / "uvicorn.log"
    puerto = _puerto_libre()
    url = f"http://127.0.0.1:{puerto}"
    log = registro.open("w", encoding="utf-8")
    proceso = subprocess.Popen(
        [
            sys.executable,
            "-m",
            "uvicorn",
            "app.main:app",
            "--host",
            "127.0.0.1",
            "--port",
            str(puerto),
        ],
        cwd=Path(__file__).resolve().parents[2],
        env={**os.environ, "CATALOGO_DB": str(base_datos)},
        stdout=log,
        stderr=subprocess.STDOUT,
    )
    try:
        _esperar(f"{url}/", proceso, registro)
        yield url
    finally:
        proceso.terminate()
        try:
            proceso.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proceso.kill()
            proceso.wait(timeout=5)
        log.close()
        temporal.cleanup()
