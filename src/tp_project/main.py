from contextlib import asynccontextmanager

import uvicorn
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.exc import OperationalError
from sqlalchemy.ext.asyncio import AsyncEngine, async_sessionmaker

from tp_project.api.note import router
from tp_project.config import Settings
from tp_project.db.database import create_engine, init_db
from tp_project.dependencies import SessionDep


def create_app(engine: AsyncEngine | None = None) -> FastAPI:
    @asynccontextmanager
    async def lifespan(app: FastAPI):
        db = engine if engine is not None else create_engine(Settings())
        try:
            await init_db(db)
            app.state.sessions = async_sessionmaker(db, expire_on_commit=False)
            yield
        finally:
            if engine is None:
                await db.dispose()

    app = FastAPI(title="Заметки", version="0.1.0", lifespan=lifespan)
    app.include_router(router)

    @app.exception_handler(OperationalError)
    @app.exception_handler(ConnectionError)
    async def db_unavailable(request: Request, exc: Exception):
        return JSONResponse(status_code=503, content={"detail": "База данных недоступна"})

    @app.get("/health", tags=["Состояние"], summary="Проверить API и базу данных")
    async def health(session: SessionDep):
        await session.execute(text("SELECT 1"))
        return {"status": "ok"}

    return app


app = create_app()


def main() -> None:
    settings = Settings()
    uvicorn.run(app, host=settings.app_host, port=settings.app_port)
