from sqlalchemy import Column, Integer, String, Text, ForeignKey, DateTime, func
from sqlalchemy.orm import relationship
from app.db.database import Base


class NoteRevision(Base):
    __tablename__ = "note_revisions"

    id = Column(Integer, primary_key=True, index=True)

    note_id = Column(Integer, ForeignKey("notes.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)  # 👈 مهم

    title = Column(String(150), nullable=False)
    description = Column(Text, nullable=False)

    version = Column(Integer, nullable=False, default=1)
    created_at = Column(DateTime, default=func.now())

    # العلاقات
    note = relationship("Note", back_populates="revisions")
    user = relationship("User")

    def __repr__(self):
        return f"id: {self.id}, note_id: {self.note_id}, user_id: {self.user_id}"