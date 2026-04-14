from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app import crud
from app.schemas import HealthResponse, Word, PaginatedResponse
from app.config import settings
from app.utils import import_excel_words, create_sample_excel
from app.validators import validate_cefr_level, validate_word, validate_pagination
from pathlib import Path

router = APIRouter()


@router.get("/health", response_model=HealthResponse)
def health_check():
    """Health check endpoint"""
    return {"status": "ok"}


@router.get("/words", response_model=PaginatedResponse)
def get_words(
    page: int = Query(settings.DEFAULT_PAGE, ge=1),
    size: int = Query(settings.DEFAULT_SIZE, ge=1, le=settings.MAX_SIZE),
    db: Session = Depends(get_db)
):
    """Get all words with pagination"""
    words, total = crud.get_words(db, page=page, size=size)
    return {
        "total": total,
        "page": page,
        "size": size,
        "data": words
    }


@router.get("/words/search", response_model=PaginatedResponse)
def search_words(
    q: str = Query(..., min_length=1, description="Search query"),
    page: int = Query(settings.DEFAULT_PAGE, ge=1),
    size: int = Query(settings.DEFAULT_SIZE, ge=1, le=settings.MAX_SIZE),
    db: Session = Depends(get_db)
):
    """Search words"""
    words, total = crud.search_words(db, q=q, page=page, size=size)
    return {
        "total": total,
        "page": page,
        "size": size,
        "data": words
    }


@router.get("/words/filter", response_model=PaginatedResponse)
def filter_by_level(
    level: str = Query(..., description="CEFR level (A1-C2)"),
    page: int = Query(settings.DEFAULT_PAGE, ge=1),
    size: int = Query(settings.DEFAULT_SIZE, ge=1, le=settings.MAX_SIZE),
    db: Session = Depends(get_db)
):
    """Filter words by CEFR level"""
    
    # Validate inputs
    level = validate_cefr_level(level)
    page, size = validate_pagination(page, size)
    
    words, total = crud.filter_by_level(db, level=level, page=page, size=size)
    return {
        "total": total,
        "page": page,
        "size": size,
        "data": words
    }


@router.post("/words/import")
def import_words(
    file_path: str = Query(default="data/words.xlsx", description="Path to Excel file"),
    db: Session = Depends(get_db)
):
    """Import words from Excel file"""
    
    # Create sample file if it doesn't exist
    if file_path == "data/words.xlsx":
        file_path_obj = Path(file_path)
        if not file_path_obj.exists():
            create_sample_excel(file_path)
    
    result = import_excel_words(file_path, db)
    
    if "error" in result:
        raise HTTPException(status_code=400, detail=result["error"])
    
    return result
