# Bitácora de prompts

PROMPTS - ACTIVIDAD 2: ENTORNO DE PRUEBAS
Asistente: Cursor, modos Ask y Agent
=====================================================================

Cada prompt de trabajo va seguido, cuando aplica, del mensaje con el que se pidió aplicarlo.

---------------------------------------------------------------------
PROMPT 1 - COBERTURA INICIAL
---------------------------------------------------------------------
pip install pytest-cov pytest-html
pytest --cov=app --cov-report=term-missing

Seguimiento: «Ejecuta estos comandos».

---------------------------------------------------------------------
PROMPT 2 - PLAN DE PRUEBAS
---------------------------------------------------------------------
Eres un ingeniero de QA. No ejecutes nada; dame el contenido de cada archivo y yo lo aplico.
Analiza mi app: @app @tests
Cobertura actual: [pega la salida]
Crea docs/act2-plan-pruebas.md con: funcionalidades críticas priorizadas por riesgo (Alta/Media/Baja) con justificación, alcance y objetivos de las pruebas (unitarias, integración, interfaz), qué falta cubrir y la meta de cobertura (>= 90 %). Breve, sin código.

Seguimiento: «ejecuta lo revisando anteriormente».

---------------------------------------------------------------------
PROMPT 3 - ESTRUCTURA DE PRUEBAS
---------------------------------------------------------------------
Según el plan, genera:
- requirements-dev.txt con versiones fijadas (pytest, pytest-cov, pytest-html, httpx).
- pytest.ini con markers unit e integration y cobertura de app con informe term-missing y html.
- Reorganiza tests/ en tests/unit y tests/integration sin perder ninguna prueba existente.
- tests/conftest.py con base SQLite en memoria aislada por test y TestClient.
Ruta de cada archivo antes de su contenido.

Seguimiento: «ejecuta lo anterior revisado».

---------------------------------------------------------------------
PROMPT 4 - PRUEBAS UNITARIAS Y DE INTEGRACIÓN
---------------------------------------------------------------------
Genera las pruebas que faltan según el plan:
- Unitarias (marker unit): validaciones y enums con parametrize y casos límite.
- Integración (marker integration): casos negativos (404, formularios inválidos, nombre duplicado), no borrar un equipo con servicios, filtros combinados y totales del dashboard.
No dupliques las existentes.

Seguimiento: «ejecuta todo lo anterior realizado».

---------------------------------------------------------------------
PROMPT 5 - PRUEBAS E2E
---------------------------------------------------------------------
Genera pruebas E2E en tests/e2e (marker e2e) con pytest-playwright:
- Fixture de sesión que levante la app con uvicorn en un puerto libre y una base SQLite temporal, y la detenga al final.
- Flujos: crear un equipo desde el formulario, crear un servicio asignado a ese equipo, verlo en el listado con el badge de criticidad correcto, filtrar por criticidad, eliminar con el diálogo de confirmación, y abrir el dashboard comprobando que el gráfico se renderiza.
- Usa selectores estables (data-testid). Si las plantillas no los tienen, dime exactamente qué atributos agregar en cada plantilla.
- Toma una captura de pantalla en reports/e2e/ al final de cada flujo.

Seguimiento: «ejecuta lo antes realizado».

---------------------------------------------------------------------
PROMPT 6 - SCRIPT DE EJECUCIÓN
---------------------------------------------------------------------
crea el script y ejecutalo

El primer archivo fue scripts/run_tests.ps1. En esta Mac no está PowerShell.

Seguimiento: «puedes pasarlo a bash en vez de ps1».
Quedó scripts/run_tests.sh, que corre pytest -m unit, pytest -m integration y pytest -m e2e --headed --browser-channel chrome.

---------------------------------------------------------------------
PROMPT 7 - GITHUB ACTIONS
---------------------------------------------------------------------
Crea .github/workflows/tests.yml que en cada push y pull request instale dependencias, instale Chromium de Playwright, ejecute pytest con cobertura y publique report.html y coverage como artefactos.

Seguimiento: «ejecuta en github action».

---------------------------------------------------------------------
PROMPT 8 - README
---------------------------------------------------------------------
Actualiza README.md con una sección "Entorno de pruebas": requisitos, cómo instalar, cómo ejecutar cada tipo de prueba, dónde ver los informes y cómo correr el CI.

---------------------------------------------------------------------
PROMPT 9 - BITÁCORA
---------------------------------------------------------------------
Actualiza docs/02-bitacora-prompts.md con las entradas de esta actividad.

=====================================================================
PROMPTS DE EJECUCIÓN Y DE BLOQUEO
=====================================================================
pytest -m unit
pytest -m integration
pytest -m e2e --headed
ejecuta lo de chromium
abre el navegador y playwright
creo que levantas primero la aplicación antes
ya termino?
que hago para que responda el puerto 8000
listo ya esta ejecuta las pruebas
ejecuta scripts\run_tests.ps1
ejecuta el script
ejecutalo ya la parte final

La instalación de Chromium de Playwright se interrumpió. Las E2E se corrieron con Google Chrome (--browser-channel chrome) y el servidor de la aplicación en http://127.0.0.1:8000.
