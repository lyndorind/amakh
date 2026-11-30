import os
from contextlib import closing
from pathlib import Path

import pg8000.dbapi
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

router = APIRouter(prefix="/notes")

class NoteCreate(BaseModel):
    text: str = Field(min_length=1, max_length=500)

def connect_db():
    password_file = os.getenv("DB_PASSWORD_FILE")
    if password_file:
        password = Path(password_file).read_text(encoding="utf-8").strip()
    else:
        password = os.environ["DB_PASSWORD"]

    return pg8000.dbapi.connect(
        host=os.getenv("DB_HOST", "localhost"),
        database="amakh",
        user="amakh",
        password=password,
    )

@router.post("", status_code=201)
def create_note(note: NoteCreate):
    with closing(connect_db()) as connection:
        with closing(connection.cursor()) as cursor:
            cursor.execute(
                "INSERT INTO notes (body) VALUES (%s) RETURNING id",
                (note.text,),
            )
            note_id = cursor.fetchone()[0]
        connection.commit()

    return {"id": note_id, "text": note.text}


@router.get("/{note_id}")
def read_note(note_id: int):
    with closing(connect_db()) as connection:
        with closing(connection.cursor()) as cursor:
            cursor.execute(
                "SELECT id, body FROM notes WHERE id = %s",
                (note_id,),
            )
            row = cursor.fetchone()

    if row is None:
        raise HTTPException(status_code=404, detail="Note not found")

    return {"id": row[0], "text": row[1]}
