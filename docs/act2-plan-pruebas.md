# Plan de pruebas — Actividad 2

## Situación
39 pruebas en verde. Cobertura de `app`: 83 % (81 sentencias sin cubrir). Meta: 90 % o más, sin bajar las pruebas ya verdes de RF-01 a RF-08.

## Funcionalidades críticas

### Riesgo alto
Un fallo aquí corrompe el inventario o permite una escritura no deseada.

- **No eliminar un equipo con servicios (RF-02).** Borrar el dueño dejaría servicios sin equipo. La comprobación previa ya está probada. Falta el rechazo cuando la base impide el commit.
- **Todo servicio pertenece a un equipo existente (RF-04).** Alta sin equipo o con un id inexistente ya se rechaza. Falta el mismo rechazo al editar y cuando el equipo desaparece entre la validación y el guardado.
- **Nombre de equipo obligatorio y único, sin distinguir mayúsculas (RF-08).** Duplicar el dueño parte el catálogo. La validación en la aplicación ya está probada. Falta el rechazo del índice único de la base al crear y al editar.
- **Datos de entrada del servicio (RF-08).** Nombre obligatorio, URL vacía o `http`/`https`. Ya cubierto en el alta. Faltan criticidad vacía, estado vacío, URL con espacios y las mismas reglas al editar.
- **CSRF en todas las escrituras.** Una petición externa podría crear, editar o borrar. El control está cubierto y hay una prueba de token inválido al crear un equipo.

### Riesgo medio
Un fallo aquí oculta servicios o muestra un error inútil, sin borrar datos.

- **Búsqueda y filtros combinables (RF-05, RF-06).** Texto en nombre, descripción y tecnología, acentos, comodines literales, filtros inválidos, combinación y limpieza. Cubierto.
- **Alta, edición y baja de equipos y servicios (RF-01, RF-03).** Los caminos felices y la confirmación de borrado de un servicio están cubiertos. Faltan el formulario vacío de equipo nuevo y las pantallas de recurso inexistente al editar o borrar.
- **Dashboard (RF-07).** Totales, servicios críticos activos y conteo por criticidad. Cubierto en la página y en `/api/stats`.
- **Errores en español.** 404 y un id que no es número (422) están cubiertos. Faltan método no permitido, error inesperado y la respuesta JSON cuando la ruta empieza por `/api/`.

### Riesgo bajo
No cambia las reglas del catálogo.

- **Carga de demostración.** Hoy al 0 %. Solo importa para repetir el demo sin duplicar filas.
- **Arranque de la base real.** Creación de tablas, índice de nombres y sesión de producción (55 %). Las pruebas usan SQLite en memoria y no pasan por ese arranque.
- **Página de inicio.**

## Alcance
Dentro: RF-01 a RF-08, CSRF, mensajes de error en español y, en la medida que haga falta para la meta, la semilla y el arranque de la base.

Fuera: autenticación, despliegue, paginación y exportación.

## Objetivos

**Unitarias.** Comprobar en aislamiento el correo, la URL del repositorio, el nombre de equipo duplicado, criticidad y estado, y la comparación del token CSRF.

**Integración.** Recorrer la aplicación con el cliente HTTP y una base en memoria: CRUD, borrado de equipo con y sin servicios, búsqueda y filtros, cifras del dashboard, recursos inexistentes, rechazos de la base y manejadores de error. La semilla se prueba contra una base de prueba, comprobando que la segunda ejecución no duplica.

**Interfaz.** Comprobar el HTML en español: listados, badges, formularios que vuelven a mostrarse con el error, confirmación que no borra hasta el envío, y el dashboard con las cifras y los datos del gráfico. Esta entrega lo verifica con el cliente de prueba, sin navegador.

## Qué falta cubrir
Ordenado por riesgo, no por tamaño del archivo.

1. Editar un servicio con datos inválidos y guardar cuando el equipo ya no existe.
2. Editar o borrar un servicio que no existe.
3. Editar o borrar un equipo que no existe, y el rechazo del índice único o de la clave foránea al guardar o borrar.
4. Criticidad vacía, estado vacío y URL con espacios.
5. Error 405, error 500 y respuesta JSON en `/api/`.
6. Semilla (0 %) y arranque de la base real (55 %), que concentran la mayor parte de las 81 sentencias descubiertas.

Cubrir solo la semilla roza el 90 % y deja sin prueba los fallos de integridad. Primero van los puntos 1 a 4.

## Meta
`pytest --cov=app --cov-report=term-missing` en 90 % o más, con la suite en verde. Hace falta cubrir al menos 34 sentencias de las 81 pendientes. Los puntos 1 a 4, más la semilla o el arranque de la base, superan esa cifra. Las pruebas ya verdes de RF-01 a RF-08 y de CSRF se mantienen.
