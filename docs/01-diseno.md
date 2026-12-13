# Catálogo de Servicios TI – Diseño

## Descripción
Aplicación web para inventariar los servicios de software de una organización:
quién es el equipo dueño, su criticidad, su estado y dónde está su repositorio.

## Requisitos funcionales
- RF-01: Crear, listar, editar y eliminar equipos.
- RF-02: No se puede eliminar un equipo que tenga servicios asociados.
- RF-03: Crear, listar, editar y eliminar servicios.
- RF-04: Todo servicio pertenece a un único equipo.
- RF-05: Buscar servicios por texto en nombre, descripción o tecnología.
- RF-06: Filtrar servicios por equipo, criticidad y estado (combinables).
- RF-07: Dashboard con total de servicios, total de equipos, servicios críticos activos y gráfico por criticidad.
- RF-08: Validaciones: nombre de equipo obligatorio y único; email válido; nombre de servicio obligatorio; URL de repositorio válida o vacía.

## Requisitos no funcionales
- RNF-01: Python 3.11, FastAPI, SQLModel, SQLite, Jinja2, Bootstrap 5 (CDN), Chart.js (CDN).
- RNF-02: Sin dependencias adicionales a las indicadas, más pytest y httpx para pruebas.
- RNF-03: Textos de la interfaz en español.
- RNF-04: Pruebas automáticas con pytest para RF-01 a RF-06 y RF-08.

## Diagrama de clases
```mermaid
classDiagram
  class Team {
    +int id
    +str name
    +str lead
    +str email
  }
  class Service {
    +int id
    +str name
    +str description
    +Criticality criticality
    +Status status
    +str technology
    +str repo_url
    +date created_at
    +int team_id
  }
  class Criticality {
    <<enumeration>>
    ALTA
    MEDIA
    BAJA
  }
  class Status {
    <<enumeration>>
    ACTIVO
    DEPRECADO
    EN_DESARROLLO
  }
  Team "1" --> "0..*" Service : posee
  Service --> Criticality
  Service --> Status
```

## Esquema de base de datos
```sql
CREATE TABLE team (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  name TEXT NOT NULL UNIQUE,
  lead TEXT NOT NULL,
  email TEXT NOT NULL
);

CREATE TABLE service (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  name TEXT NOT NULL,
  description TEXT,
  criticality TEXT NOT NULL CHECK (criticality IN ('ALTA','MEDIA','BAJA')),
  status TEXT NOT NULL CHECK (status IN ('ACTIVO','DEPRECADO','EN_DESARROLLO')),
  technology TEXT,
  repo_url TEXT,
  created_at DATE NOT NULL,
  team_id INTEGER NOT NULL REFERENCES team(id)
);
```

## Fuera de alcance
Autenticación, despliegue en la nube, paginación, exportación.