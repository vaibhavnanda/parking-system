from contextlib import asynccontextmanager
from typing import AsyncGenerator

from loguru import logger
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from core.config import get_settings

settings = get_settings()

async_engine = create_async_engine(
    str(settings.DATABASE_URL),
    pool_size=settings.DATABASE_POOL_SIZE,
    max_overflow=settings.DATABASE_MAX_OVERFLOW,
    echo=False,
    pool_pre_ping=True,
)

async_session = async_sessionmaker(
    bind=async_engine,
    expire_on_commit=False,
    class_=AsyncSession,
)


class AsyncPostgresTransactionSessionManager:
    def __init__(self):
        self._session_factory = async_sessionmaker(
            bind=async_engine, class_=AsyncSession, expire_on_commit=False
        )

    async def get_session(self) -> AsyncGenerator[AsyncSession, None]:
        session: AsyncSession = self._session_factory()
        try:
            yield session
            await session.commit()
        except Exception as exc:
            logger.exception(
                'Exception during DB session. Rolling back. Exception type: {}, Message: {}',
                type(exc).__name__,
                str(exc),
            )
            await session.rollback()
            raise
        finally:
            await session.close()

    __call__ = asynccontextmanager(get_session)


get_session = AsyncPostgresTransactionSessionManager().get_session
