"""
Admin routes for Words Level API
"""

from fastapi import APIRouter, UploadFile, File, HTTPException
from sqlalchemy.orm import Session
from app.database import SessionLocal
from app.models import Word
from app.utils import import_excel_words
from pathlib import Path
import shutil
from datetime import datetime

router = APIRouter(prefix="/admin", tags=["admin"])


@router.post("/upload")
async def upload_excel(file: UploadFile = File(...)):
    """
    Upload Excel file and import words to database
    
    Expected Excel format:
    | word | level |
    |------|-------|
    | hello | A1 |
    | world | A1 |
    """
    
    # Validate file type
    if not file.filename:
        raise HTTPException(status_code=400, detail="File must have a name")
    
    if not file.filename.lower().endswith(('.xlsx', '.xls')):
        raise HTTPException(
            status_code=400,
            detail="Only Excel files (.xlsx, .xls) are supported"
        )
    
    try:
        # Create data directory if not exists
        data_dir = Path("data/uploads")
        data_dir.mkdir(parents=True, exist_ok=True)
        
        # Save uploaded file with timestamp
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        file_name = f"upload_{timestamp}_{file.filename}"
        file_path = data_dir / file_name
        
        # Save file
        with open(file_path, "wb") as buffer:
            content = await file.read()
            buffer.write(content)
        
        # Get database session
        db = SessionLocal()
        
        try:
            # Import words
            result = import_excel_words(str(file_path), db)
            
            return {
                "success": True,
                "filename": file.filename,
                "saved_as": file_name,
                "timestamp": datetime.now().isoformat(),
                **result
            }
        
        finally:
            db.close()
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Upload error: {str(e)}"
        )


@router.get("/stats")
def get_admin_stats():
    """Get database statistics"""
    
    db = SessionLocal()
    
    try:
        # Total words
        total_words = db.query(Word).count()
        
        # Words by level
        from sqlalchemy import func, text
        
        level_stats = db.query(
            Word.level,
            func.count(Word.id).label('count')
        ).group_by(Word.level).order_by(Word.level).all()
        
        level_distribution = {level: count for level, count in level_stats}
        
        # All valid levels
        valid_levels = ["A1", "A2", "B1", "B2", "C1", "C2"]
        for level in valid_levels:
            if level not in level_distribution:
                level_distribution[level] = 0
        
        return {
            "total_words": total_words,
            "level_distribution": level_distribution,
            "valid_levels": valid_levels
        }
    
    finally:
        db.close()


@router.get("/recent-uploads")
def get_recent_uploads():
    """Get list of recent uploads"""
    
    data_dir = Path("data/uploads")
    
    if not data_dir.exists():
        return {"uploads": []}
    
    files = sorted(data_dir.iterdir(), key=lambda x: x.stat().st_mtime, reverse=True)[:10]
    
    uploads = []
    for file in files:
        stat = file.stat()
        uploads.append({
            "filename": file.name,
            "size_bytes": stat.st_size,
            "uploaded_at": datetime.fromtimestamp(stat.st_mtime).isoformat()
        })
    
    return {"uploads": uploads}


@router.delete("/clear-all")
def clear_all_words(confirm: bool = False):
    """
    ⚠️ WARNING: Delete all words from database
    
    This action cannot be undone!
    """
    
    if not confirm:
        raise HTTPException(
            status_code=400,
            detail="Pass confirm=true to confirm deletion"
        )
    
    db = SessionLocal()
    
    try:
        # Count before deletion
        count_before = db.query(Word).count()
        
        # Delete all
        db.query(Word).delete()
        db.commit()
        
        return {
            "success": True,
            "deleted": count_before,
            "remaining": 0,
            "warning": "All words have been deleted from the database"
        }
    
    finally:
        db.close()


@router.get("/backup")
def backup_database():
    """Backup current database"""
    
    import shutil
    from datetime import datetime
    
    db_file = Path("words.db")
    
    if not db_file.exists():
        raise HTTPException(status_code=400, detail="Database file not found")
    
    try:
        backup_dir = Path("backups")
        backup_dir.mkdir(exist_ok=True)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_file = backup_dir / f"words_backup_{timestamp}.db"
        
        shutil.copy2(str(db_file), str(backup_file))
        
        return {
            "success": True,
            "backup_file": str(backup_file),
            "timestamp": datetime.now().isoformat()
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
