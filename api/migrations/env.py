import asyncio
from logging.config import fileConfig

from alembic import context
from sqlalchemy import Connection
from sqlalchemy.ext.asyncio import AsyncEngine, create_async_engine

from api.core.config import get_settings
from api.core.mixins import Base
from api.core.models import User  # noqa: F401 - Import models for Alembic autogenerate

settings = get_settings()

config = context.config
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

config.set_main_option('sqlalchemy.url', str(settings.DATABASE_URL))

target_metadata = Base.metadata


def run_migrations_offline() -> None:
    print('Never run migrations offline')


def do_run_migrations(connection: Connection):
    """Synchronously configure migrations."""
    context.configure(
        connection=connection,
        target_metadata=target_metadata,
        version_table='migrations',
    )
    with context.begin_transaction():
        context.run_migrations()


async def run_migrations_online() -> None:
    """Run migrations in 'online' mode.

    In this scenario we need to create an Engine
    and associate a connection with the context.
    """
    connectable: AsyncEngine = create_async_engine(
        str(settings.DATABASE_URL),
        poolclass=None,
    )

    async with connectable.connect() as connection:
        await connection.run_sync(do_run_migrations)


if context.is_offline_mode():
    run_migrations_offline()
else:
    asyncio.run(run_migrations_online())
