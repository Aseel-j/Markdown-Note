from sqlalchemy import Column, Integer, Text, ForeignKey, DateTime, func
from sqlalchemy.orm import relationship
from app.db.database import Base


class GrammarIssue(Base):
    __tablename__ = "grammar_issues"

    id = Column(Integer, primary_key=True, index=True)

    note_id = Column(Integer, ForeignKey("notes.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    message = Column(Text, nullable=False)
    suggestion = Column(Text, nullable=True)

    # 🔥 مهم للتصحيح الحقيقي
    offset = Column(Integer, nullable=True)
    length = Column(Integer, nullable=True)

    created_at = Column(DateTime, default=func.now())

    note = relationship("Note", back_populates="grammar_issues")
    user = relationship("User", back_populates="grammar_issues")