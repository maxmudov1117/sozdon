"""
Excel import utility for Words Level API
"""

from openpyxl import load_workbook
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from app.models import Word
from app.database import SessionLocal


def import_words_from_excel(file_path: str, sheet_name: str = "Sheet1") -> dict:
    """
    Import words from Excel file
    
    Args:
        file_path: Path to Excel file
        sheet_name: Name of the sheet to import from
    
    Returns:
        Dictionary with import statistics
    """
    
    stats = {
        "total_rows": 0,
        "imported": 0,
        "duplicates": 0,
        "errors": 0,
        "error_details": []
    }
    
    try:
        # Load workbook
        workbook = load_workbook(file_path)
        
        # Get worksheet
        if sheet_name not in workbook.sheetnames:
            stats["errors"] += 1
            stats["error_details"].append(f"Sheet '{sheet_name}' not found")
            return stats
        
        worksheet = workbook[sheet_name]
        
        # Get database session
        db = SessionLocal()
        
        try:
            # Skip header row and iterate through data rows
            for row_num, row in enumerate(worksheet.iter_rows(min_row=2, values_only=True), start=2):
                stats["total_rows"] += 1
                
                # Skip empty rows
                if not row or not row[0]:
                    continue
                
                try:
                    # Extract word and level
                    word = str(row[0]).strip().lower()
                    level = str(row[1]).strip().upper() if len(row) > 1 else None
                    
                    # Validate
                    if not word:
                        stats["errors"] += 1
                        stats["error_details"].append(f"Row {row_num}: Empty word")
                        continue
                    
                    if not level:
                        stats["errors"] += 1
                        stats["error_details"].append(f"Row {row_num}: Empty level")
                        continue
                    
                    # Validate CEFR level
                    valid_levels = ["A1", "A2", "B1", "B2", "C1", "C2"]
                    if level not in valid_levels:
                        stats["errors"] += 1
                        stats["error_details"].append(f"Row {row_num}: Invalid level '{level}'")
                        continue
                    
                    # Check if word with this level already exists
                    existing = db.query(Word).filter(
                        Word.word == word,
                        Word.level == level
                    ).first()
                    
                    if existing:
                        stats["duplicates"] += 1
                        continue
                    
                    # Create new word
                    new_word = Word(word=word, level=level)
                    db.add(new_word)
                    stats["imported"] += 1
                    
                except (ValueError, IndexError) as e:
                    stats["errors"] += 1
                    stats["error_details"].append(f"Row {row_num}: {str(e)}")
            
            # Commit changes
            db.commit()
            
        except Exception as e:
            db.rollback()
            stats["errors"] += 1
            stats["error_details"].append(f"Database error: {str(e)}")
        finally:
            db.close()
    
    except Exception as e:
        stats["errors"] += 1
        stats["error_details"].append(f"File error: {str(e)}")
    
    return stats


if __name__ == "__main__":
    # Test import
    result = import_words_from_excel("data/words.xlsx")
    print(result)
