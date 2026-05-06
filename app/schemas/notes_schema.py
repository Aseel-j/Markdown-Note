from pydantic import BaseModel
from typing import Optional


class NoteCreateSchema(BaseModel):
    title: str
    description: str
    folder_id: int | None = None


class NoteUpdateSchema(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    folder_id: Optional[int] = None