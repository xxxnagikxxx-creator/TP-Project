from sqlalchemy.ext.asyncio import AsyncEngine, create_async_engine

from tp_project.config import Settings
from tp_project.models.note import Note


def create_engine(settings: Settings) -> AsyncEngine:
    return create_async_engine(settings.db_url, pool_pre_ping=True)


async def init_db(engine: AsyncEngine) -> None:
    async with engine.begin() as connection:
        await connection.run_sync(Note.__table__.create, checkfirst=True)
