from datetime import datetime
from typing import Annotated, Literal, Self

from pydantic import (
    MISSING,
    AfterValidator,
    AwareDatetime,
    BaseModel,
    ConfigDict,
    Field,
    StringConstraints,
    model_validator,
)


def valid_text(value: str) -> str:
    if "\x00" in value or not value.strip():
        raise ValueError("Text cannot be blank or contain a null character")
    return value


def unique_tags(tags: list[str]) -> list[str]:
    result = []
    for tag in tags:
        if tag not in result:
            result.append(tag)
    return result


type Text = Annotated[str, AfterValidator(valid_text)]
type Title = Annotated[Text, StringConstraints(strip_whitespace=True, max_length=255)]
type Tag = Annotated[
    str,
    StringConstraints(strip_whitespace=True, to_lower=True, max_length=40),
    AfterValidator(valid_text),
]
type Tags = Annotated[
    list[Tag],
    Field(max_length=20),
    AfterValidator(unique_tags),
]


class NoteCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: Title | None = None
    content: Text
    due_at: AwareDatetime | None = None
    is_completed: bool = False
    is_pinned: bool = False
    tags: Tags = Field(default_factory=list)


class NoteUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: Title | None | MISSING = MISSING
    content: Text | MISSING = MISSING
    due_at: AwareDatetime | None | MISSING = MISSING
    is_completed: bool | MISSING = MISSING
    is_pinned: bool | MISSING = MISSING
    tags: Tags | MISSING = MISSING

    @model_validator(mode="after")
    def require_changes(self) -> Self:
        if not self.model_fields_set:
            raise ValueError("Provide at least one field to update")
        return self


class NoteResponse(NoteCreate):
    model_config = ConfigDict(from_attributes=True)

    note_id: int
    created_at: datetime
    updated_at: datetime


class NoteFilters(BaseModel):
    model_config = ConfigDict(extra="forbid")

    q: Title | None = None
    tag: Tag | None = None
    is_completed: bool | None = None
    is_pinned: bool | None = None
    sort_by: Literal["created_at", "updated_at", "due_at"] = "created_at"
    order: Literal["asc", "desc"] = "desc"
    limit: int = Field(default=20)
    offset: int = Field(default=0)


class NotePage(BaseModel):
    items: list[NoteResponse]
    total: int
    limit: int
    offset: int
