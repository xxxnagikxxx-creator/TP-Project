from sqlalchemy import delete, func, or_, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from tp_project.models.note import Note
from tp_project.schemas.note import NoteFilters


class NoteRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(self, note: Note) -> Note:
        self.session.add(note)
        await self.session.flush()
        return note

    async def get(self, note_id: int) -> Note | None:
        return await self.session.get(Note, note_id)

    async def list_notes(self, filters: NoteFilters) -> tuple[list[Note], int]:
        conditions = []
        if filters.q:
            conditions.append(
                or_(
                    Note.title.icontains(filters.q, autoescape=True),
                    Note.content.icontains(filters.q, autoescape=True),
                )
            )
        if filters.tag:
            conditions.append(Note.tags.contains([filters.tag]))
        if filters.is_completed is not None:
            conditions.append(Note.is_completed == filters.is_completed)
        if filters.is_pinned is not None:
            conditions.append(Note.is_pinned == filters.is_pinned)

        column = getattr(Note, filters.sort_by)
        order = column.asc() if filters.order == "asc" else column.desc()
        query = (
            select(Note)
            .where(*conditions)
            .order_by(Note.is_pinned.desc(), order.nulls_last(), Note.note_id.desc())
            .limit(filters.limit)
            .offset(filters.offset)
        )
        notes = list(await self.session.scalars(query))
        total = await self.session.scalar(
            select(func.count()).select_from(Note).where(*conditions)
        )
        return notes, total

    async def update(self, note_id: int, changes: dict) -> Note | None:
        query = (
            update(Note)
            .where(Note.note_id == note_id)
            .values(**changes)
            .returning(Note)
        )
        return await self.session.scalar(query)

    async def delete(self, note_id: int) -> bool:
        query = delete(Note).where(Note.note_id == note_id).returning(Note.note_id)
        return await self.session.scalar(query) is not None
