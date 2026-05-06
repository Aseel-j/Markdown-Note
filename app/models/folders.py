from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship
from app.db.database import Base


class Folder(Base):
    __tablename__ = "folders"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)  # العلاقة

    user = relationship("User", back_populates="folders")
    notes = relationship("Note", back_populates="folder")

    def __repr__(self):
        return f"id: {self.id}, name: {self.name}, user_id: {self.user_id}"