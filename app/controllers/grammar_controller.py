from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete, desc

from app.db.database import SessionLocal
from app.auth.auth_service import get_current_user_id
from app.models.notes import Note
from app.models.grammar import GrammarIssue
from app.models.NoteRevision import NoteRevision
from app.utils.grammarIssue import check_grammar

router = APIRouter(prefix="/grammar", tags=["Grammar"])


# DB
async def get_db():
    async with SessionLocal() as session:
        yield session


# Helper
async def get_active_note(db: AsyncSession, note_id: int, user_id: int):
    result = await db.execute(
        select(Note).where(
            Note.id == note_id,
            Note.user_id == user_id,
            Note.is_deleted.is_(False)
        )
    )
    return result.scalar_one_or_none()


# =====================
# CHECK GRAMMAR
# =====================
@router.post("/notes/{note_id}")
async def grammar_check(
    note_id: int,
    db: AsyncSession = Depends(get_db),
    user_id: str = Depends(get_current_user_id)
):

    user_id = int(user_id)

    note = await get_active_note(db, note_id, user_id)

    if not note:
        raise HTTPException(status_code=404, detail="Note not found")

    if not note.description or not note.description.strip():
        return {
            "message": "No text to check",
            "note_id": note.id,
            "issues_count": 0,
            "issues": []
        }

    issues = await check_grammar(note.description)

    await db.execute(
        delete(GrammarIssue).where(
            GrammarIssue.note_id == note.id,
            GrammarIssue.user_id == user_id
        )
    )

    for issue in issues:
        db.add(GrammarIssue(
            note_id=note.id,
            user_id=user_id,
            message=issue.get("message"),
            suggestion=issue.get("suggestion"),
            offset=issue.get("offset"),
            length=issue.get("length")
        ))

    await db.commit()

    return {
        "message": "Grammar check completed successfully",
        "note_id": note.id,
        "issues_count": len(issues),
        "issues": issues
    }


# =====================
# GET ISSUES
# =====================
@router.get("/notes/{note_id}")
async def get_grammar_issues(
    note_id: int,
    db: AsyncSession = Depends(get_db),
    user_id: str = Depends(get_current_user_id)
):

    user_id = int(user_id)

    note = await get_active_note(db, note_id, user_id)

    if not note:
        raise HTTPException(status_code=404, detail="Note not found")

    result = await db.execute(
        select(GrammarIssue).where(
            GrammarIssue.note_id == note_id,
            GrammarIssue.user_id == user_id
        )
    )

    issues = result.scalars().all()

    return {
        "note_id": note_id,
        "count": len(issues),
        "issues": issues
    }


# =====================
# APPLY FIXES
# =====================
@router.put("/notes/{note_id}/apply-fixes")
async def apply_fixes(
    note_id: int,
    db: AsyncSession = Depends(get_db),
    user_id: str = Depends(get_current_user_id)
):

    user_id = int(user_id)

    note = await get_active_note(db, note_id, user_id)

    if not note:
        raise HTTPException(status_code=404, detail="Note not found")

    result = await db.execute(
        select(GrammarIssue).where(
            GrammarIssue.note_id == note.id,
            GrammarIssue.user_id == user_id
        )
    )

    issues = result.scalars().all()

    if not issues:
        return {"message": "No grammar issues to fix"}

    # save revision
    result = await db.execute(
        select(NoteRevision)
        .where(NoteRevision.note_id == note.id)
        .order_by(desc(NoteRevision.version))
    )

    last_revision = result.scalars().first()
    next_version = (last_revision.version + 1) if last_revision else 1

    db.add(NoteRevision(
        note_id=note.id,
        user_id=user_id,
        title=note.title,
        description=note.description,
        version=next_version
    ))

    #  FIX TEXT PROPERLY
    text = note.description

    # reverse order important
    for issue in sorted(issues, key=lambda x: x.offset or 0, reverse=True):

        if issue.offset is not None and issue.length is not None and issue.suggestion:

            start = issue.offset
            end = issue.offset + issue.length

            text = text[:start] + issue.suggestion + text[end:]

    note.description = text

    await db.commit()
    await db.refresh(note)

    return {
        "message": "Grammar fixes applied successfully",
        "note_id": note.id,
        "updated_text": note.description
    }