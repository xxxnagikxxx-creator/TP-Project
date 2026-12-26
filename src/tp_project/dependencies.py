from collections.abc import AsyncIterator
from typing import Annotated

from fastapi import Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession

from tp_project.repositories.note import NoteRepository


async def get_session(request: Request) -> AsyncIterator[AsyncSession]:
    async with request.app.state.sessions.begin() as session:
        yield session


SessionDep = Annotated[AsyncSession, Depends(get_session, scope="function")]


def get_notes(session: SessionDep) -> NoteRepository:
    return NoteRepository(session)


NotesDep = Annotated[NoteRepository, Depends(get_notes)]
