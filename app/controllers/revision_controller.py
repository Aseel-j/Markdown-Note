from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc

from app.db.database import SessionLocal
from app.models.notes import Note
from app.models.NoteRevision import NoteRevision
from app.auth.auth_service import get_current_user_id
from app.utils.pagination import paginate

router = APIRouter(prefix="/revisions", tags=["Revisions"])


# =====================
# DB Dependency
# =====================
async def get_db():
    async with SessionLocal() as session:
        yield session


# =====================
# GET ALL REVISIONS
# =====================
@router.get("/notes/{note_id}")
async def get_revisions(
    note_id: int,
    page: int = 1,
    limit: int = 10,
    db: AsyncSession = Depends(get_db),
    user_id: str = Depends(get_current_user_id)
):

    # 1. check note ownership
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

    # 2. return paginated revisions (ASYNC SAFE)
    return await paginate(
        db,
        NoteRevision,
        page,
        limit,
        filters=[
            NoteRevision.note_id == note_id,
            NoteRevision.user_id == int(user_id)
        ]
    )


# =====================
# RESTORE REVISION
# =====================
@router.post("/notes/{note_id}/restore/{revision_id}")
async def restore_revision(
    note_id: int,
    revision_id: int,
    db: AsyncSession = Depends(get_db),
    user_id: str = Depends(get_current_user_id)
):

    # 1. check note ownership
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

    # 2. get revision safely
    result = await db.execute(
        select(NoteRevision).where(
            NoteRevision.id == revision_id,
            NoteRevision.note_id == note_id,
            NoteRevision.user_id == int(user_id)
        )
    )

    revision = result.scalar_one_or_none()

    if not revision:
        raise HTTPException(status_code=404, detail="Revision not found")

    # 3. get last revision (for versioning)
    result = await db.execute(
        select(NoteRevision)
        .where(
            NoteRevision.note_id == note_id,
            NoteRevision.user_id == int(user_id)
        )
        .order_by(desc(NoteRevision.version))
    )

    last_revision = result.scalars().first()
    next_version = (last_revision.version + 1) if last_revision else 1

    # 4. save current state
    db.add(NoteRevision(
        note_id=note.id,
        user_id=int(user_id),
        title=note.title,
        description=note.description,
        version=next_version
    ))

    # 5. restore old revision
    note.title = revision.title
    note.description = revision.description

    await db.commit()

    return {
        "message": "Revision restored successfully",
        "saved_current_version": next_version,
        "restored_version": revision.version
    }