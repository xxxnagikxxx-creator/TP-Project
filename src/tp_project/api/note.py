from typing import Annotated

from fastapi import APIRouter, HTTPException, Path, Query

from tp_project.dependencies import NotesDep
from tp_project.models.note import Note
from tp_project.schemas.note import (
    NoteCreate,
    NoteFilters,
    NotePage,
    NoteResponse,
    NoteUpdate,
)

router = APIRouter(prefix="/notes", tags=["Заметки"])
NoteId = Annotated[int, Path(ge=1, le=2_147_483_647)]
NOT_FOUND = "Заметка не найдена"
RESPONSES = {404: {"description": NOT_FOUND}}


@router.post("", response_model=NoteResponse, status_code=201, summary="Создать заметку")
async def create_note(data: NoteCreate, notes: NotesDep):
    return await notes.create(Note(**data.model_dump()))


@router.get("", summary="Получить список заметок")
async def list_notes(filters: Annotated[NoteFilters, Query()], notes: NotesDep) -> NotePage:
    items, total = await notes.list_notes(filters)
    return NotePage(items=items, total=total, limit=filters.limit, offset=filters.offset)


@router.get(
    "/{note_id}",
    response_model=NoteResponse,
    responses=RESPONSES,
    summary="Получить заметку",
)
async def get_note(note_id: NoteId, notes: NotesDep):
    note = await notes.get(note_id)
    if note is None:
        raise HTTPException(404, NOT_FOUND)
    return note


@router.patch(
    "/{note_id}",
    response_model=NoteResponse,
    responses=RESPONSES,
    summary="Изменить заметку",
)
async def update_note(note_id: NoteId, data: NoteUpdate, notes: NotesDep):
    changes = data.model_dump(exclude_unset=True)
    note = await notes.update(note_id, changes)
    if note is None:
        raise HTTPException(404, NOT_FOUND)
    return note


@router.delete(
    "/{note_id}",
    status_code=204,
    responses=RESPONSES,
    summary="Удалить заметку",
)
async def delete_note(note_id: NoteId, notes: NotesDep) -> None:
    if not await notes.delete(note_id):
        raise HTTPException(404, NOT_FOUND)
