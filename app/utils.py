import openpyxl
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from app.models import Word
from pathlib import Path


def import_excel_words(file_path: str, db: Session) -> dict:
    """
    Import words from Excel file
    
    Expected columns: word, level
    """
    
    file_path = Path(file_path)
    if not file_path.exists():
        return {"error": f"File not found: {file_path}"}
    
    try:
        # Load workbook
        wb = openpyxl.load_workbook(file_path)
        ws = wb.active
        
        imported = 0
        skipped = 0
        errors = []
        
        # Valid CEFR levels
        valid_levels = ["A1", "A2", "B1", "B2", "C1", "C2"]
        
        # Process rows (skip header row)
        for idx, row in enumerate(ws.iter_rows(min_row=2, values_only=True), start=2):
            if not row or not row[0]:  # Skip empty rows
                continue
            
            try:
                word = str(row[0]).strip().lower() if row[0] else None
                level = str(row[1]).strip().upper() if row[1] else None
                
                if not word or not level:
                    errors.append(f"Row {idx}: Missing word or level")
                    skipped += 1
                    continue
                
                if level not in valid_levels:
                    errors.append(f"Row {idx}: Invalid level '{level}'")
                    skipped += 1
                    continue
                
                # Try to create word
                db_word = Word(word=word, level=level)
                db.add(db_word)
                db.commit()
                imported += 1
                
            except IntegrityError:
                # Skip duplicates
                db.rollback()
                skipped += 1
            except Exception as e:
                db.rollback()
                errors.append(f"Row {idx}: {str(e)}")
                skipped += 1
        
        wb.close()
        
        return {
            "success": True,
            "imported": imported,
            "skipped": skipped,
            "errors": errors if errors else None
        }
    
    except Exception as e:
        return {
            "error": str(e)
        }


def create_sample_excel(file_path: str = "data/words.xlsx") -> str:
    """Create a sample Excel file with words"""
    
    # Sample words data
    words_data = [
        ("hello", "A1"),
        ("world", "A1"),
        ("computer", "A2"),
        ("programming", "B2"),
        ("algorithm", "C1"),
        ("infrastructure", "C2"),
        ("book", "A1"),
        ("library", "A2"),
        ("education", "B1"),
        ("university", "B2"),
        ("extraordinary", "C1"),
        ("catastrophic", "C2"),
        ("cat", "A1"),
        ("dog", "A1"),
        ("elephant", "A2"),
        ("butterfly", "B1"),
        ("enthusiastic", "C1"),
        ("melancholic", "C2"),
    ]
    
    # Create workbook
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Words"
    
    # Add header
    ws.append(["word", "level"])
    
    # Add data
    for word, level in words_data:
        ws.append([word, level])
    
    # Save
    file_path = Path(file_path)
    file_path.parent.mkdir(parents=True, exist_ok=True)
    wb.save(str(file_path))
    wb.close()
    
    return str(file_path)
