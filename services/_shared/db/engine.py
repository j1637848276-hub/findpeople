from __future__ import annotations

import os
from collections.abc import Mapping
from typing import Any

from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)


def normalize_database_dsn(dsn: str) -> str:
    if dsn.startswith("postgresql+asyncpg://"):
        return dsn
    if dsn.startswith("postgresql://"):
        return dsn.replace("postgresql://", "postgresql+asyncpg://", 1)
    if dsn.startswith("postgres://"):
        return dsn.replace("postgres://", "postgresql+asyncpg://", 1)
    return dsn


def database_dsn_from_env(
    env: Mapping[str, str] | None = None,
    env_var: str = "DATABASE_URL",
) -> str:
    source = os.environ if env is None else env
    dsn = source.get(env_var)
    if not dsn:
        raise RuntimeError(f"{env_var} must be set before creating a database engine")
    return normalize_database_dsn(dsn)


def create_async_engine_from_env(**kwargs: Any) -> AsyncEngine:
    return create_async_engine(
        database_dsn_from_env(),
        pool_pre_ping=True,
        **kwargs,
    )


def async_sessionmaker_from_env(**engine_kwargs: Any) -> async_sessionmaker[AsyncSession]:
    engine = create_async_engine_from_env(**engine_kwargs)
    return async_sessionmaker(engine, expire_on_commit=False)
