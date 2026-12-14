from datetime import date
from enum import Enum

from sqlalchemy import CheckConstraint, Index, text
from sqlmodel import Field, Relationship, SQLModel


class Criticality(str, Enum):
    ALTA = "ALTA"
    MEDIA = "MEDIA"
    BAJA = "BAJA"


class Status(str, Enum):
    ACTIVO = "ACTIVO"
    DEPRECADO = "DEPRECADO"
    EN_DESARROLLO = "EN_DESARROLLO"


class Team(SQLModel, table=True):
    __tablename__ = "team"
    __table_args__ = (
        Index("ux_team_name_lower", text("lower(name)"), unique=True),
        {"sqlite_autoincrement": True},
    )

    id: int | None = Field(default=None, primary_key=True)
    name: str = Field(unique=True)
    lead: str
    email: str

    services: list["Service"] = Relationship(back_populates="team")


class Service(SQLModel, table=True):
    __tablename__ = "service"
    __table_args__ = (
        CheckConstraint(
            "criticality IN ('ALTA', 'MEDIA', 'BAJA')",
            name="ck_service_criticality",
        ),
        CheckConstraint(
            "status IN ('ACTIVO', 'DEPRECADO', 'EN_DESARROLLO')",
            name="ck_service_status",
        ),
        {"sqlite_autoincrement": True},
    )

    id: int | None = Field(default=None, primary_key=True)
    name: str
    description: str | None = Field(default=None)
    criticality: Criticality
    status: Status
    technology: str | None = Field(default=None)
    repo_url: str | None = Field(default=None)
    created_at: date
    team_id: int = Field(foreign_key="team.id")

    team: Team | None = Relationship(back_populates="services")