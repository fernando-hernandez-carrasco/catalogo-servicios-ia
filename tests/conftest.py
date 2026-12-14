import pytest
from fastapi.testclient import TestClient
from sqlalchemy import event
from sqlalchemy.pool import StaticPool
from sqlmodel import Session, SQLModel, create_engine

from app.database import get_session
from app.main import app
from app.models import Service, Team


class ClienteConCsrf(TestClient):
    """Las pruebas de negocio envían el token que la página pondría en el formulario."""

    def post(self, url, **kwargs):
        data = kwargs.get("data")
        token_explicito = isinstance(data, dict) and "csrf_token" in data
        if "csrf_token" not in self.cookies:
            self.get("/")
        if isinstance(data, dict):
            if not token_explicito:
                kwargs["data"] = {**data, "csrf_token": self.cookies.get("csrf_token")}
        elif data is None:
            kwargs["data"] = {"csrf_token": self.cookies.get("csrf_token")}
        return super().post(url, **kwargs)


def _enable_foreign_keys(dbapi_connection, _connection_record) -> None:
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.close()


def pytest_collection_modifyitems(items):
    for item in items:
        partes = item.path.parts
        if "unit" in partes:
            item.add_marker(pytest.mark.unit)
        elif "integration" in partes:
            item.add_marker(pytest.mark.integration)
        elif "e2e" in partes:
            item.add_marker(pytest.mark.e2e)


@pytest.fixture
def engine():
    test_engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    event.listen(test_engine, "connect", _enable_foreign_keys)
    SQLModel.metadata.create_all(
        test_engine,
        tables=[Team.__table__, Service.__table__],
    )
    yield test_engine
    SQLModel.metadata.drop_all(test_engine)
    test_engine.dispose()


@pytest.fixture
def client(engine, monkeypatch):
    monkeypatch.setattr("app.main.create_db_and_tables", lambda: None)

    def override_session():
        with Session(engine) as session:
            yield session

    app.dependency_overrides[get_session] = override_session
    with ClienteConCsrf(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
