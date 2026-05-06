from sqlalchemy import Column, Integer, String, Date, Enum
from sqlalchemy.dialects.postgresql import ENUM
from sqlalchemy.orm import relationship

from app.db.database import Base
import enum

class GenderEnum(enum.Enum):
    male = "male"
    female = "female"

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(100), nullable=False)
    email = Column(String(100), unique=True, index=True, nullable=False)
    password = Column(String(255), nullable=False)
    gender = Column(ENUM(GenderEnum, name="genderenum"),nullable=False)
    birthdate = Column(Date, nullable=True)

    folders = relationship("Folder", back_populates="user")
    notes = relationship("Note", back_populates="user")
    revisions = relationship("NoteRevision", back_populates="user")
    grammar_issues = relationship("GrammarIssue", back_populates="user")
    def __repr__(self):
        return f"id: {self.id}, username: {self.username}, email: {self.email}"