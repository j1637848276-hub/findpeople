from __future__ import annotations

import asyncio
import os
from logging.config import fileConfig
from types import ModuleType
from typing import cast

from alembic import context
from sqlalchemy import MetaData, pool
from sqlalchemy.engine import Connection
from sqlalchemy.ext.asyncio import async_engine_from_config

from services._shared.db.engine import database_dsn_from_env

config = context.config

if config.config_file_name is not None:
    fileConfig(config.config_file_name)


def _import_metadata() -> MetaData | list[MetaData] | None:
    metadata_ref = os.getenv("ALEMBIC_TARGET_METADATA")
    if not metadata_ref:
        return None
    module_name, _, attr_name = metadata_ref.partition(":")
    if not module_name or not attr_name:
        raise RuntimeError("ALEMBIC_TARGET_METADATA must use module:attribute format")

    module: ModuleType = __import__(module_name, fromlist=[attr_name])
    return cast(MetaData | list[MetaData], getattr(module, attr_name))


target_metadata = _import_metadata()


def run_migrations_offline() -> None:
    context.configure(
        url=database_dsn_from_env(),
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        include_schemas=True,
    )

    with context.begin_transaction():
        context.run_migrations()


def do_run_migrations(connection: Connection) -> None:
    context.configure(
        connection=connection,
        target_metadata=target_metadata,
        include_schemas=True,
        compare_type=True,
    )

    with context.begin_transaction():
        context.run_migrations()


async def run_async_migrations() -> None:
    config.set_main_option("sqlalchemy.url", database_dsn_from_env())
    connectable = async_engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    async with connectable.connect() as connection:
        await connection.run_sync(do_run_migrations)

    await connectable.dispose()


if context.is_offline_mode():
    run_migrations_offline()
else:
    asyncio.run(run_async_migrations())
