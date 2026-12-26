import pytest
from pydantic import ValidationError

from tp_project.schemas.note import NoteCreate, NoteUpdate


async def test_note_lifecycle(client):
    response = await client.post("/notes", json={"content": "Сдать отчёт"})
    assert response.status_code == 201
    url = f"/notes/{response.json()['note_id']}"

    response = await client.patch(url, json={"is_completed": True})
    assert response.status_code == 200
    note = (await client.get(url)).json()
    assert note["content"] == "Сдать отчёт"
    assert note["is_completed"]

    assert (await client.delete(url)).status_code == 204
    assert (await client.get(url)).status_code == 404


async def test_filter_by_tag(client):
    await client.post("/notes", json={"content": "Отчёт", "tags": ["Вуз", "вуз"]})
    await client.post("/notes", json={"content": "Покупки"})

    response = await client.get("/notes", params={"tag": "вуз"})
    page = response.json()
    assert page["total"] == 1
    assert page["items"][0]["content"] == "Отчёт"
    assert page["items"][0]["tags"] == ["вуз"]


def test_invalid_note():
    with pytest.raises(ValidationError):
        NoteCreate(content="   ")
    with pytest.raises(ValidationError):
        NoteUpdate()
