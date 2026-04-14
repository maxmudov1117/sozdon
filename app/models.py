from sqlalchemy import Column, Integer, String, Index, UniqueConstraint
from app.database import Base


class Word(Base):
    """Word model for database"""
    
    __tablename__ = "words"
    
    id = Column(Integer, primary_key=True, index=True)
    word = Column(String, nullable=False, index=True)
    level = Column(String, nullable=False, index=True)
    
    __table_args__ = (
        UniqueConstraint('word', 'level', name='uq_word_level'),
    )
    
    def __repr__(self):
        return f"<Word(id={self.id}, word={self.word}, level={self.level})>"
