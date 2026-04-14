from fastapi import HTTPException, status


class ValidationError(HTTPException):
    """Custom validation error"""
    def __init__(self, detail: str):
        super().__init__(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=detail
        )


def validate_cefr_level(level: str) -> str:
    """Validate and normalize CEFR level"""
    valid_levels = ["A1", "A2", "B1", "B2", "C1", "C2"]
    level_upper = level.upper()
    
    if level_upper not in valid_levels:
        raise ValidationError(
            detail=f"Invalid CEFR level: '{level}'. Must be one of: {', '.join(valid_levels)}"
        )
    
    return level_upper


def validate_word(word: str) -> str:
    """Validate word"""
    if not word or len(word.strip()) == 0:
        raise ValidationError(detail="Word must not be empty")
    
    if len(word) < 1:
        raise ValidationError(detail="Word must be at least 1 character")
    
    return word.strip().lower()


def validate_pagination(page: int, size: int) -> tuple[int, int]:
    """Validate pagination parameters"""
    if page < 1:
        raise ValidationError(detail="Page must be >= 1")
    
    if size < 1 or size > 100:
        raise ValidationError(detail="Size must be between 1 and 100")
    
    return page, size
