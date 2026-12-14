# Notas del proceso

PROMPTS - ACTIVIDAD 1: CATÁLOGO DE SERVICIOS TI
Asistente: Cursor en modo Ask (sin modo agente)
=====================================================================

---------------------------------------------------------------------
PROMPT 1 - ESTRUCTURA BASE
---------------------------------------------------------------------
Eres mi asistente de programación. No vas a ejecutar nada: me darás el código archivo por archivo y yo lo aplicaré.

Este es el diseño de mi aplicación, que debes respetar estrictamente: @docs/01-diseno.md

Reglas:
- No agregues funcionalidades ni dependencias que no estén en el diseño. Si crees que falta algo, pregúntame antes.
- Estructura: app/main.py, app/database.py, app/models.py, app/routers/, app/templates/, app/static/, tests/.
- Indica la ruta completa de cada archivo antes de su código.

Primer paso, solo esto:
1. requirements.txt con versiones fijadas.
2. app/database.py (SQLite con SQLModel, creación de tablas al arrancar).
3. app/models.py con Team, Service y los enums exactamente según el diagrama y el esquema.
4. app/main.py con FastAPI y una página de inicio en Bootstrap con navbar (Equipos, Servicios, Dashboard).
5. app/templates/base.html y app/templates/index.html.
6. .gitignore y README.md con instrucciones de ejecución en macOS.
Al final, dame los comandos para crear el venv, instalar y arrancar.

---------------------------------------------------------------------
PROMPT 2 - CRUD DE EQUIPOS
---------------------------------------------------------------------
Siguiendo @docs/01-diseno.md, implementa RF-01, RF-02 y RF-08 para equipos:
- app/routers/teams.py con listar, crear, editar y eliminar usando formularios HTML, en la ruta /equipos.
- Plantillas Jinja2 en Bootstrap con los errores de validación visibles en el formulario, en español.
- RF-02: si el equipo tiene servicios, no se elimina y se muestra un mensaje.
- Indica solo las líneas que cambian en main.py para registrar el router.
- tests/conftest.py con una base SQLite en memoria y tests/test_teams.py.
  Los resultados esperados de las pruebas deben salir de los requisitos del diseño, no del código que generes.
Si necesitas una dependencia nueva (por ejemplo, para formularios o validar email), dímelo y explícame por qué antes de agregarla.

---------------------------------------------------------------------
PROMPT 3 - CRUD DE SERVICIOS
---------------------------------------------------------------------
Ahora implementa RF-03, RF-04 y RF-08 para servicios, con el mismo estilo que equipos:
- app/routers/services.py con CRUD completo en la ruta /servicios; en el formulario, select de equipo, criticidad y estado.
- Listado en tabla con el nombre del equipo y badges por criticidad (ALTA rojo, MEDIA amarillo, BAJA verde).
- Confirmación antes de eliminar.
- Indica solo las líneas que cambian en main.py.
- tests/test_services.py, incluida una prueba de RF-02 (no se puede borrar un equipo con servicios).

---------------------------------------------------------------------
PROMPT 4 - DATOS DE EJEMPLO
---------------------------------------------------------------------
Dame un script app/seed.py ejecutable con "python -m app.seed" que inserte 5 equipos y 20 servicios realistas de una entidad financiera, sin duplicar datos si se ejecuta dos veces.

---------------------------------------------------------------------
PROMPT 5 - BÚSQUEDA Y FILTROS
---------------------------------------------------------------------
Implementa RF-05 y RF-06 en el listado de servicios (/servicios): una caja de búsqueda por texto (nombre, descripción o tecnología) y filtros combinables por equipo, criticidad y estado, enviados como query params en un formulario GET encima de la tabla, con un botón "Limpiar filtros". Agrega a tests/test_services.py pruebas que verifiquen combinaciones de filtros con los resultados esperados según el requisito. Dame solo los archivos que cambian.

---------------------------------------------------------------------
PROMPT 6 - DASHBOARD
---------------------------------------------------------------------
Implementa RF-07: página /dashboard con tarjetas (total de servicios, total de equipos y servicios con criticidad ALTA y estado ACTIVO) y un gráfico de dona por criticidad con Chart.js desde CDN. Los datos deben venir de un endpoint /api/stats que devuelva JSON. Agrega tests/test_dashboard.py con una prueba para /api/stats. Dame solo los archivos que cambian o se crean.

---------------------------------------------------------------------
PROMPT 7 - REVISIÓN CONTRA EL DISEÑO
---------------------------------------------------------------------
Revisa todo el código del proyecto contra @docs/01-diseno.md. Dime:
1. Qué requisitos no se cumplen o se cumplen parcialmente.
2. Qué agregaste que no estaba en el diseño.
3. Problemas de validación, seguridad o manejo de errores.
No corrijas nada; lista los hallazgos con prioridad.

---------------------------------------------------------------------
PROMPT 8 - CORRECCIÓN DE HALLAZGOS (solo si hubo prioridad alta)
---------------------------------------------------------------------
Corrige solo los hallazgos de prioridad alta. Para cada uno, una línea explicando el cambio. No modifiques pruebas existentes salvo que el requisito lo justifique; si lo haces, explícame por qué.

---------------------------------------------------------------------
PROMPT 9 - README
---------------------------------------------------------------------
Actualiza README.md con: descripción, requisitos previos, instalación y ejecución en macOS, Linux y Windows, carga de datos de ejemplo con app.seed, ejecución de pruebas con cobertura y estructura del proyecto.

---------------------------------------------------------------------
PROMPT DE CORRECCIÓN DE ERRORES (usado cada vez que algo falló)
---------------------------------------------------------------------
Al ejecutar obtengo este error: [pega el error completo]. Explícame la causa y dame solo los archivos que hay que cambiar.

=====================================================================
COMANDOS PARA PUBLICAR EL REPOSITORIO
=====================================================================
git add .
git commit -m "Paso 7: README"
gh repo create catalogo-servicios-ia --public --source=. --push