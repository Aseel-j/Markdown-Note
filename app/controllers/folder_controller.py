from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload, with_loader_criteria

from app.db.database import SessionLocal
from app.models.folders import Folder
from app.models.notes import Note
from app.schemas.folder_schema import FolderCreateSchema
from app.auth.auth_service import get_current_user_id
from app.utils.pagination import paginate

router = APIRouter(prefix="/folders", tags=["Folders"])


# =====================
# DB
# =====================
async def get_db():
    async with SessionLocal() as session:
        yield session


# =====================
# CREATE FOLDER
# =====================
@router.post("/")
async def create_folder(
    folder: FolderCreateSchema,
    db: AsyncSession = Depends(get_db),
    user_id: str = Depends(get_current_user_id)
):
    new_folder = Folder(
        name=folder.name,
        user_id=int(user_id)
    )

    db.add(new_folder)
    await db.commit()
    await db.refresh(new_folder)

    return {
        "message": "Folder created successfully",
        "folder": {
            "id": new_folder.id,
            "name": new_folder.name
        }
    }


# =====================
# GET ALL FOLDERS
# =====================
@router.get("/")
async def get_folders(
    page: int = 1,
    limit: int = 10,
    db: AsyncSession = Depends(get_db),
    user_id: str = Depends(get_current_user_id)
):

    return await paginate(
        db=db,
        model=Folder,
        page=page,
        limit=limit,
        filters=[Folder.user_id == int(user_id)]
    )


# =====================
# GET SINGLE FOLDER + NOTES
# =====================
@router.get("/{folder_id}")
async def get_folder(
    folder_id: int,
    db: AsyncSession = Depends(get_db),
    user_id: str = Depends(get_current_user_id)
):

    result = await db.execute(
        select(Folder)
        .options(
            selectinload(Folder.notes),

            with_loader_criteria(Note, Note.is_deleted == False)
        )
        .where(
            Folder.id == folder_id,
            Folder.user_id == int(user_id)
        )
    )

    folder = result.scalar_one_or_none()

    if not folder:
        raise HTTPException(status_code=404, detail="Folder not found")

    return {
        "id": folder.id,
        "name": folder.name,
        "notes": [
            {
                "id": note.id,
                "title": note.title,
                "description": note.description
            }
            for note in folder.notes
        ]
    }


# =====================
# DELETE FOLDER
# =====================
@router.delete("/{folder_id}")
async def delete_folder(
    folder_id: int,
    db: AsyncSession = Depends(get_db),
    user_id: str = Depends(get_current_user_id)
):

    result = await db.execute(
        select(Folder).where(
            Folder.id == folder_id,
            Folder.user_id == int(user_id)
        )
    )

    folder = result.scalar_one_or_none()

    if not folder:
        raise HTTPException(status_code=404, detail="Folder not found")

    await db.delete(folder)
    await db.commit()

    return {
        "message": "Folder deleted successfully"
    }