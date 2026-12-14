import os
from collections.abc import Generator
from pathlib import Path

from sqlalchemy import event
from sqlmodel import Session, SQLModel, create_engine

DATABASE_PATH = Path(
    os.environ.get(
        "CATALOGO_DB",
        Path(__file__).resolve().parent.parent / "catalogo.db",
    )
)
DATABASE_URL = f"sqlite:///{DATABASE_PATH}"

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},
)


def _enable_foreign_keys(dbapi_connection, _connection_record) -> None:
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.close()


event.listen(engine, "connect", _enable_foreign_keys)


def create_db_and_tables() -> None:
    from app.models import Service, Team

    SQLModel.metadata.create_all(
        engine,
        tables=[Team.__table__, Service.__table__],
    )
    with engine.begin() as connection:
        connection.exec_driver_sql(
            "CREATE UNIQUE INDEX IF NOT EXISTS ux_team_name_lower ON team (lower(name))"
        )


def get_session() -> Generator[Session, None, None]:
    with Session(engine) as session:
        yield session