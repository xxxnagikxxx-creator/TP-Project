from uuid import uuid4

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy.schema import CreateSchema, DropSchema

from tp_project.config import Settings
from tp_project.db.database import create_engine
from tp_project.main import create_app


@pytest.fixture
async def client():
    schema = f"test_notes_{uuid4().hex}"
    engine = create_engine(Settings(database_url=None))
    try:
        async with engine.begin() as conn:
            await conn.execute(CreateSchema(schema))
        try:
            app = create_app(
                engine.execution_options(schema_translate_map={None: schema})
            )
            async with (
                app.router.lifespan_context(app),
                AsyncClient(
                    transport=ASGITransport(app=app), base_url="http://test"
                ) as client,
            ):
                yield client
        finally:
            async with engine.begin() as conn:
                await conn.execute(DropSchema(schema, cascade=True))
    finally:
        await engine.dispose()
