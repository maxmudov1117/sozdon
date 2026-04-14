from pydantic import BaseModel, Field, field_validator
from typing import Optional, List


class WordBase(BaseModel):
    """Base Word schema"""
    word: str = Field(..., min_length=1, description="English word")
    level: str = Field(..., description="CEFR level (A1-C2)")
    
    @field_validator('word')
    @classmethod
    def validate_word(cls, v):
        if not v.strip():
            raise ValueError('Word must not be empty')
        return v.strip().lower()
    
    @field_validator('level')
    @classmethod
    def validate_level(cls, v):
        valid_levels = ["A1", "A2", "B1", "B2", "C1", "C2"]
        v_upper = v.upper()
        if v_upper not in valid_levels:
            raise ValueError(f'Invalid CEFR level. Must be one of: {", ".join(valid_levels)}')
        return v_upper


class WordCreate(WordBase):
    """Word creation schema"""
    pass


class Word(WordBase):
    """Word response schema"""
    id: int
    
    class Config:
        from_attributes = True


class PaginatedResponse(BaseModel):
    """Paginated response schema"""
    total: int
    page: int
    size: int
    data: List[Word]


class HealthResponse(BaseModel):
    """Health check response"""
    status: str


class ImportResponse(BaseModel):
    """Import response schema"""
    success: bool = False
    imported: int = 0
    skipped: int = 0
    errors: Optional[List[str]] = None


class ErrorResponse(BaseModel):
    """Error response schema"""
    detail: str
    status_code: int = 400

