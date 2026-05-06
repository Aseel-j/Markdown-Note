from pydantic import BaseModel, EmailStr
from datetime import date
from app.models.users import GenderEnum


class RegisterSchema(BaseModel):
    username: str
    email: EmailStr
    password: str
    gender: GenderEnum
    birthdate: date | None = None


class LoginSchema(BaseModel):
    email: EmailStr
    password: str