from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.db.database import SessionLocal
from app.models.users import User
from app.schemas.auth_schema import RegisterSchema, LoginSchema
from app.auth.auth_service import hash_password, verify_password, create_access_token

router = APIRouter(prefix="/auth", tags=["Auth"])


# =====================
# DB Dependency
# =====================
async def get_db():
    async with SessionLocal() as session:
        yield session


# =====================
# REGISTER
# =====================
@router.post("/register")
async def register(
    user: RegisterSchema,
    db: AsyncSession = Depends(get_db)
):

    # check email exists
    result = await db.execute(
        select(User).where(User.email == user.email)
    )
    existing_user = result.scalar_one_or_none()

    if existing_user:
        raise HTTPException(status_code=400, detail="Email already exists")

    # create user
    new_user = User(
        username=user.username,
        email=user.email,
        password=hash_password(user.password),
        gender=user.gender.value if user.gender else None,
        birthdate=user.birthdate
    )

    db.add(new_user)
    await db.commit()
    await db.refresh(new_user)

    return {
        "message": "User registered successfully",
        "user_id": new_user.id
    }


# =====================
# LOGIN
# =====================
@router.post("/login")
async def login(
    user: LoginSchema,
    db: AsyncSession = Depends(get_db)
):

    # find user
    result = await db.execute(
        select(User).where(User.email == user.email)
    )
    db_user = result.scalar_one_or_none()

    if not db_user:
        raise HTTPException(status_code=401, detail="Invalid email or password")

    # verify password
    if not verify_password(user.password, db_user.password):
        raise HTTPException(status_code=401, detail="Invalid email or password")

    # create token
    access_token = create_access_token(
        data={"sub": str(db_user.id)}
    )

    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user_id": db_user.id,
        "username": db_user.username
    }