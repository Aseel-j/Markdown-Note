from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc

from app.db.database import SessionLocal
from app.models.notes import Note
from app.models.NoteRevision import NoteRevision
from app.schemas.notes_schema import NoteCreateSchema, NoteUpdateSchema
from app.auth.auth_service import get_current_user_id
from app.utils.pagination import paginate

router = APIRouter(prefix="/notes", tags=["Notes"])


# ======================
# DB Dependency (ASYNC)
# ======================
async def get_db():
    async with SessionLocal() as session:
        yield session


# ======================
# CREATE NOTE
# ======================
@router.post("/")
async def create_note(
    note: NoteCreateSchema,
    db: AsyncSession = Depends(get_db),
    user_id: str = Depends(get_current_user_id)
):

    new_note = Note(
        title=note.title,
        description=note.description,
        folder_id=note.folder_id,
        user_id=int(user_id)
    )

    db.add(new_note)
    await db.commit()
    await db.refresh(new_note)

    return {
        "message": "Note created successfully",
        "note": new_note
    }


# ======================
# GET ALL NOTES (PAGINATION FIXED)
# ======================
@router.get("/")
async def get_notes(
    page: int = 1,
    limit: int = 10,
    db: AsyncSession = Depends(get_db),
    user_id: str = Depends(get_current_user_id)
):

    return await paginate(
        db,
        Note,
        page,
        limit,
        filters=[
            Note.user_id == int(user_id),
            Note.is_deleted == False
        ]
    )


# ======================
# SEARCH NOTES (FIXED)
# ======================
@router.get("/search")
async def search_notes(
    q: str,
    page: int = 1,
    limit: int = 10,
    db: AsyncSession = Depends(get_db),
    user_id: str = Depends(get_current_user_id)
):

    return await paginate(
        db,
        Note,
        page,
        limit,
        filters=[
            Note.user_id == int(user_id),
            Note.is_deleted == False,
            (Note.title.ilike(f"%{q}%") | Note.description.ilike(f"%{q}%"))
        ]
    )


# ======================
# GET SINGLE NOTE
# ======================
@router.get("/{note_id}")
async def get_note(
    note_id: int,
    db: AsyncSession = Depends(get_db),
    user_id: str = Depends(get_current_user_id)
):

    result = await db.execute(
        select(Note).where(
            Note.id == note_id,
            Note.user_id == int(user_id),
            Note.is_deleted == False
        )
    )

    note = result.scalar_one_or_none()

    if not note:
        raise HTTPException(status_code=404, detail="Note not found")

    return note


# ======================
# UPDATE NOTE + SAVE REVISION
# ======================
@router.put("/{note_id}")
async def update_note(
    note_id: int,
    note_data: NoteUpdateSchema,
    db: AsyncSession = Depends(get_db),
    user_id: str = Depends(get_current_user_id)
):

    result = await db.execute(
        select(Note).where(
            Note.id == note_id,
            Note.user_id == int(user_id),
            Note.is_deleted == False
        )
    )

    note = result.scalar_one_or_none()

    if not note:
        raise HTTPException(status_code=404, detail="Note not found")

    # last revision
    result = await db.execute(
        select(NoteRevision)
        .where(NoteRevision.note_id == note.id)
        .order_by(desc(NoteRevision.version))
    )

    last_revision = result.scalars().first()
    next_version = (last_revision.version + 1) if last_revision else 1

    # save revision
    db.add(NoteRevision(
        note_id=note.id,
        user_id=int(user_id),
        title=note.title,
        description=note.description,
        version=next_version
    ))

    # update note
    if note_data.title:
        note.title = note_data.title

    if note_data.description:
        note.description = note_data.description

    if note_data.folder_id is not None:
        note.folder_id = note_data.folder_id

    await db.commit()
    await db.refresh(note)

    return {
        "message": "Note updated successfully",
        "version_saved": next_version,
        "note": note
    }


# ======================
# SOFT DELETE
# ======================
@router.delete("/{note_id}")
async def delete_note(
    note_id: int,
    db: AsyncSession = Depends(get_db),
    user_id: str = Depends(get_current_user_id)
):

    result = await db.execute(
        select(Note).where(
            Note.id == note_id,
            Note.user_id == int(user_id),
            Note.is_deleted == False
        )
    )

    note = result.scalar_one_or_none()

    if not note:
        raise HTTPException(status_code=404, detail="Note not found")

    note.is_deleted = True

    await db.commit()

    return {
        "message": "Note deleted successfully"
    }