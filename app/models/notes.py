from sqlalchemy import Column, Integer, String, Text, ForeignKey, Boolean, true
from sqlalchemy.orm import relationship
from app.db.database import Base


class Note(Base):
    __tablename__ = "notes"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(150), nullable=False)
    description = Column(Text, nullable=False)  # الشرح (بدل content)
    is_deleted = Column(Boolean, default=False)  # soft delete
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    folder_id = Column(Integer, ForeignKey("folders.id"), nullable=True)

    user = relationship("User", back_populates="notes")
    folder = relationship("Folder", back_populates="notes")
    revisions = relationship("NoteRevision", back_populates="note")
    grammar_issues = relationship("GrammarIssue", back_populates="note")
    def __repr__(self):
        return f"id: {self.id}, title: {self.title}"