from __future__ import annotations

from datetime import datetime
from uuid import UUID

import pytest
from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column

from services._shared.db.base import Base, TenantTimestampMixin
from services._shared.db.engine import database_dsn_from_env
from services._shared.db.pgvector_types import Vector


class ExampleModel(TenantTimestampMixin, Base):
    __tablename__ = "example_models"
    __table_args__ = {"schema": "candidate"}

    name: Mapped[str] = mapped_column(String(64), nullable=False)


def test_database_dsn_from_env_requires_database_url(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("DATABASE_URL", raising=False)

    with pytest.raises(RuntimeError, match="DATABASE_URL"):
        database_dsn_from_env()


def test_database_dsn_from_env_uses_asyncpg_driver(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("DATABASE_URL", "postgresql://recruit:secret@localhost:5432/recruit")

    assert database_dsn_from_env() == "postgresql+asyncpg://recruit:secret@localhost:5432/recruit"


def test_common_model_fields_are_declared() -> None:
    columns = ExampleModel.__table__.columns

    assert columns["id"].type.python_type is UUID
    assert columns["tenant_id"].nullable is False
    assert columns["created_at"].type.python_type is datetime
    assert columns["updated_at"].type.python_type is datetime
    assert columns["deleted_at"].nullable is True


def test_vector_type_renders_dimension() -> None:
    assert Vector(1536).get_col_spec() == "vector(1536)"


def test_vector_type_rejects_invalid_dimension() -> None:
    with pytest.raises(ValueError, match="dimension"):
        Vector(0)
