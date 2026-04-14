from sqlalchemy.orm import Session
from sqlalchemy import func
from app.models import Word
from app.schemas import WordCreate


def create_word(db: Session, word: WordCreate) -> Word:
    """Create a new word"""
    db_word = Word(word=word.word.lower(), level=word.level.upper())
    db.add(db_word)
    db.commit()
    db.refresh(db_word)
    return db_word


def get_words(
    db: Session,
    page: int = 1,
    size: int = 20,
    level: str = None,
    search: str = None
) -> tuple[list[Word], int]:
    """Get words with pagination and filters"""
    
    query = db.query(Word)
    
    # Apply filters
    if level:
        query = query.filter(Word.level == level.upper())
    
    if search:
        query = query.filter(Word.word.contains(search.lower()))
    
    # Get total count
    total = query.count()
    
    # Apply pagination
    offset = (page - 1) * size
    words = query.offset(offset).limit(size).all()
    
    return words, total


def search_words(db: Session, q: str, page: int = 1, size: int = 20) -> tuple[list[Word], int]:
    """Search words by query"""
    return get_words(db, page=page, size=size, search=q)


def filter_by_level(db: Session, level: str, page: int = 1, size: int = 20) -> tuple[list[Word], int]:
    """Filter words by CEFR level"""
    return get_words(db, page=page, size=size, level=level)


def get_word_by_id(db: Session, word_id: int) -> Word:
    """Get word by ID"""
    return db.query(Word).filter(Word.id == word_id).first()


def count_words(db: Session) -> int:
    """Count total words"""
    return db.query(func.count(Word.id)).scalar()
