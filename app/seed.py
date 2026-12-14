from datetime import date

from sqlmodel import Session, select

from app.database import create_db_and_tables, engine
from app.models import Criticality, Service, Status, Team

EQUIPOS = [
    ("Banca Digital", "Ana López", "ana.lopez@bancoandino.com"),
    ("Medios de Pago", "Luis Pérez", "luis.perez@bancoandino.com"),
    ("Riesgo y Cumplimiento", "Edith Tayopanta", "edith.tayopanta@bancoandino.com"),
    ("Core Bancario", "Carlos Ruiz", "carlos.ruiz@bancoandino.com"),
    ("Datos y Analítica", "Elena Vargas", "elena.vargas@bancoandino.com"),
]

SERVICIOS = [
    (
        "App móvil personas",
        "Consulta de saldos, transferencias y pagos desde el celular.",
        Criticality.ALTA,
        Status.ACTIVO,
        "Kotlin",
        "https://github.com/banco-andino/app-movil-personas",
        date(2023, 4, 12),
        "Banca Digital",
    ),
    (
        "Banca en línea",
        "Portal web para clientes personas y empresas.",
        Criticality.ALTA,
        Status.ACTIVO,
        "Java",
        "https://github.com/banco-andino/banca-en-linea",
        date(2022, 11, 3),
        "Banca Digital",
    ),
    (
        "Onboarding digital",
        "Apertura de cuenta con validación de identidad en línea.",
        Criticality.MEDIA,
        Status.EN_DESARROLLO,
        "Python",
        "https://github.com/banco-andino/onboarding-digital",
        date(2026, 2, 18),
        "Banca Digital",
    ),
    (
        "Notificaciones al cliente",
        "Avisos de movimientos, vencimientos y campañas.",
        Criticality.BAJA,
        Status.ACTIVO,
        "Node.js",
        "https://github.com/banco-andino/notificaciones",
        date(2024, 6, 9),
        "Banca Digital",
    ),
    (
        "Switch de pagos",
        "Autorización de compras con tarjeta en comercios.",
        Criticality.ALTA,
        Status.ACTIVO,
        "Java",
        "https://github.com/banco-andino/switch-pagos",
        date(2021, 8, 20),
        "Medios de Pago",
    ),
    (
        "Transferencias interbancarias",
        "Envío y recepción de transferencias ACH.",
        Criticality.ALTA,
        Status.ACTIVO,
        "Java",
        "https://github.com/banco-andino/transferencias-ach",
        date(2022, 1, 14),
        "Medios de Pago",
    ),
    (
        "Billetera virtual",
        "Pagos con código QR entre personas y comercios.",
        Criticality.MEDIA,
        Status.EN_DESARROLLO,
        "Go",
        "https://github.com/banco-andino/billetera-virtual",
        date(2026, 5, 7),
        "Medios de Pago",
    ),
    (
        "Conciliación de comercios",
        "Cruce diario de ventas, comisiones y abonos a comercios.",
        Criticality.MEDIA,
        Status.ACTIVO,
        "Python",
        "https://github.com/banco-andino/conciliacion-comercios",
        date(2023, 9, 1),
        "Medios de Pago",
    ),
    (
        "Motor de fraude",
        "Evalúa transacciones en línea y bloquea patrones sospechosos.",
        Criticality.ALTA,
        Status.ACTIVO,
        "Python",
        "https://github.com/banco-andino/motor-fraude",
        date(2024, 3, 22),
        "Riesgo y Cumplimiento",
    ),
    (
        "Listas restrictivas",
        "Consulta de listas de control antes de vincular un cliente.",
        Criticality.ALTA,
        Status.ACTIVO,
        "Java",
        "https://github.com/banco-andino/listas-restrictivas",
        date(2023, 1, 30),
        "Riesgo y Cumplimiento",
    ),
    (
        "Monitoreo AML",
        "Alertas de lavado de activos sobre el comportamiento transaccional.",
        Criticality.ALTA,
        Status.ACTIVO,
        "Python",
        "https://github.com/banco-andino/monitoreo-aml",
        date(2024, 10, 11),
        "Riesgo y Cumplimiento",
    ),
    (
        "Scoring de crédito",
        "Calificación de solicitudes de crédito de consumo.",
        Criticality.MEDIA,
        Status.EN_DESARROLLO,
        "Python",
        "https://github.com/banco-andino/scoring-credito",
        date(2026, 8, 4),
        "Riesgo y Cumplimiento",
    ),
    (
        "Core de cuentas",
        "Saldos, movimientos y bloqueos de cuentas de depósito.",
        Criticality.ALTA,
        Status.ACTIVO,
        "COBOL",
        "https://github.com/banco-andino/core-cuentas",
        date(2019, 5, 16),
        "Core Bancario",
    ),
    (
        "Caja y tesorería",
        "Posición de caja, cupos y operaciones del día.",
        Criticality.ALTA,
        Status.ACTIVO,
        "Java",
        "https://github.com/banco-andino/caja-tesoreria",
        date(2020, 7, 8),
        "Core Bancario",
    ),
    (
        "Préstamos comerciales",
        "Desembolso, cuotas y garantías de crédito empresarial.",
        Criticality.MEDIA,
        Status.ACTIVO,
        "Java",
        "https://github.com/banco-andino/prestamos-comerciales",
        date(2021, 12, 2),
        "Core Bancario",
    ),
    (
        "Estado de cuenta PDF",
        "Generación del extracto mensual. Sustituido por el extracto digital.",
        Criticality.BAJA,
        Status.DEPRECADO,
        "PHP",
        "https://github.com/banco-andino/estado-cuenta-pdf",
        date(2018, 3, 27),
        "Core Bancario",
    ),
    (
        "Lago de datos",
        "Depósito de eventos de canales, pagos y core para consulta analítica.",
        Criticality.MEDIA,
        Status.ACTIVO,
        "Spark",
        "https://github.com/banco-andino/lago-de-datos",
        date(2024, 1, 19),
        "Datos y Analítica",
    ),
    (
        "Tablero de morosidad",
        "Cartera vencida por producto, sucursal y segmento.",
        Criticality.MEDIA,
        Status.ACTIVO,
        "Python",
        "https://github.com/banco-andino/tablero-morosidad",
        date(2025, 2, 6),
        "Datos y Analítica",
    ),
    (
        "Vista única del cliente",
        "Consolida productos, alertas y contactos de cada cliente.",
        Criticality.ALTA,
        Status.EN_DESARROLLO,
        "Java",
        "https://github.com/banco-andino/vista-cliente",
        date(2026, 9, 15),
        "Datos y Analítica",
    ),
    (
        "Reportería regulatoria",
        "Archivos periódicos para el supervisor bancario.",
        Criticality.ALTA,
        Status.ACTIVO,
        "Python",
        "https://github.com/banco-andino/reporteria-regulatoria",
        date(2023, 7, 25),
        "Datos y Analítica",
    ),
]


def _equipo(session: Session, name: str, lead: str, email: str) -> tuple[Team, bool]:
    existente = session.exec(select(Team).where(Team.name == name)).first()
    if existente is not None:
        return existente, False
    team = Team(name=name, lead=lead, email=email)
    session.add(team)
    session.flush()
    return team, True


def main() -> None:
    create_db_and_tables()
    equipos_nuevos = 0
    servicios_nuevos = 0
    with Session(engine) as session:
        equipos: dict[str, Team] = {}
        for name, lead, email in EQUIPOS:
            team, creado = _equipo(session, name, lead, email)
            equipos[name] = team
            if creado:
                equipos_nuevos += 1

        for (
            name,
            description,
            criticality,
            status,
            technology,
            repo_url,
            created_at,
            equipo,
        ) in SERVICIOS:
            ya_existe = session.exec(select(Service).where(Service.name == name)).first()
            if ya_existe is not None:
                continue
            session.add(
                Service(
                    name=name,
                    description=description,
                    criticality=criticality,
                    status=status,
                    technology=technology,
                    repo_url=repo_url,
                    created_at=created_at,
                    team_id=equipos[equipo].id,
                )
            )
            servicios_nuevos += 1

        session.commit()

    print(f"Equipos insertados: {equipos_nuevos} de {len(EQUIPOS)}")
    print(f"Servicios insertados: {servicios_nuevos} de {len(SERVICIOS)}")


if __name__ == "__main__":
    main()