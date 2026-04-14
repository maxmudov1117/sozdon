# Admin Upload API - Quick Reference

## 🔐 Admin Endpoints

### **1. Upload Excel File**

```bash
POST /admin/upload
```

**Description:** Upload Excel file va database ga so'zlar add qilish

**Request:**

```bash
# Curl example
curl -X POST -F "file=@data/words.xlsx" http://localhost:8000/admin/upload

# Python example using requests
import requests
with open("data/words.xlsx", "rb") as f:
    files = {"file": f}
    response = requests.post("http://localhost:8000/admin/upload", files=files)
    print(response.json())
```

**Excel Format (Required):**

```
| word           | level |
|----------------|-------|
| hello          | A1    |
| world          | A1    |
| computer       | A2    |
| programming    | B2    |
| algorithm      | C1    |
| infrastructure | C2    |
```

**Success Response:**

```json
{
  "success": true,
  "filename": "words.xlsx",
  "saved_as": "upload_20260413_153045_words.xlsx",
  "timestamp": "2026-04-13T15:30:45.123456",
  "imported": 18,
  "skipped": 0,
  "errors": []
}
```

**Error Response:**

```json
{
  "detail": "Only Excel files (.xlsx, .xls) are supported"
}
```

---

### **2. Get Database Statistics**

```bash
GET /admin/stats
```

**Description:** Database ichidagi so'zlar haqida statistika

**Response:**

```json
{
  "total_words": 250,
  "level_distribution": {
    "A1": 45,
    "A2": 40,
    "B1": 50,
    "B2": 55,
    "C1": 35,
    "C2": 25
  },
  "valid_levels": ["A1", "A2", "B1", "B2", "C1", "C2"]
}
```

---

### **3. Get Recent Uploads**

```bash
GET /admin/recent-uploads
```

**Description:** So'ngi yuklangan Excel fayllarni ko'rish

**Response:**

```json
{
  "uploads": [
    {
      "filename": "upload_20260413_153045_words.xlsx",
      "size_bytes": 12345,
      "uploaded_at": "2026-04-13T15:30:45.123456"
    },
    {
      "filename": "upload_20260413_150000_vocabulary.xlsx",
      "size_bytes": 9876,
      "uploaded_at": "2026-04-13T15:00:00.123456"
    }
  ]
}
```

---

### **4. Backup Database**

```bash
GET /admin/backup
```

**Description:** Databaseni backup qilish

**Response:**

```json
{
  "success": true,
  "backup_file": "backups/words_backup_20260413_153045.db",
  "timestamp": "2026-04-13T15:30:45.123456"
}
```

---

### **5. Clear All Words (⚠️ Danger Zone)**

```bash
DELETE /admin/clear-all?confirm=true
```

**Description:** Barcha so'zlarni o'chirish (QAYTARISH MUMKIN EMAS!)

**Request:**

```bash
curl -X DELETE "http://localhost:8000/admin/clear-all?confirm=true"
```

**Response:**

```json
{
  "success": true,
  "deleted": 250,
  "remaining": 0,
  "warning": "All words have been deleted from the database"
}
```

---

## 📨 Python Implementation Examples

### **Example 1: Upload Excel File**

```python
import requests
from pathlib import Path

# Upload file
file_path = Path("data/words.xlsx")
with open(file_path, "rb") as f:
    files = {"file": f}
    response = requests.post(
        "http://localhost:8000/admin/upload",
        files=files
    )

result = response.json()
print(f"Imported: {result['imported']}")
print(f"Skipped: {result['skipped']}")
if result.get('errors'):
    print(f"Errors: {result['errors']}")
```

### **Example 2: Get Statistics**

```python
import requests

response = requests.get("http://localhost:8000/admin/stats")
stats = response.json()

print(f"Total words: {stats['total_words']}")
print("\nLevel distribution:")
for level, count in stats['level_distribution'].items():
    print(f"  {level}: {count}")
```

### **Example 3: Backup and Upload**

```python
import requests
import time

# Create backup first
backup_response = requests.get("http://localhost:8000/admin/backup")
backup_file = backup_response.json()['backup_file']
print(f"Backup created: {backup_file}")

# Then upload new words
time.sleep(1)
with open("data/new_words.xlsx", "rb") as f:
    upload_response = requests.post(
        "http://localhost:8000/admin/upload",
        files={"file": f}
    )

if upload_response.ok:
    print("Upload successful!")
else:
    print("Upload failed, rolling back...")
```

---

## 📁 File Structure

```
backend/
├── data/
│   ├── words.xlsx       ← Sample Excel
│   └── uploads/         ← Uploaded files
│       ├── upload_20260413_153045_words.xlsx
│       └── upload_20260413_140000_vocabulary.xlsx
├── backups/             ← Database backups
│   ├── words_backup_20260413_153045.db
│   └── words_backup_20260413_140000.db
└── words.db             ← Main database
```

---

## ✨ Features

- ✅ Excel file upload (xlsx, xls)
- ✅ Automatic file timestamp naming
- ✅ Duplicate detection and skipping
- ✅ Detailed import statistics
- ✅ Database statistics view
- ✅ Recent uploads tracking
- ✅ Database backup functionality
- ✅ Error reporting and logging
- ✅ Level distribution analytics
- ✅ File upload history

---

## 🔧 Excel Template

Create Excel file with these columns:

| A (word)      | B (level) |
| ------------- | --------- |
| hello         | A1        |
| good          | A1        |
| beautiful     | A2        |
| computer      | A2        |
| important     | B1        |
| different     | B1        |
| technology    | B2        |
| government    | B2        |
| extraordinary | C1        |
| catastrophic  | C2        |

**Valid CEFR Levels:**

- A1 - Elementary
- A2 - Elementary (Upper)
- B1 - Intermediate
- B2 - Intermediate (Upper)
- C1 - Advanced
- C2 - Advanced (Upper)

---

## 🚨 Error Handling

### **Invalid File Format**

```json
{
  "detail": "Only Excel files (.xlsx, .xls) are supported"
}
```

### **Row with Missing Level**

```json
{
  "errors": ["Row 5: Missing word or level"]
}
```

### **Invalid CEFR Level**

```json
{
  "errors": ["Row 7: Invalid level 'X1'"]
}
```

---

## 📊 Upload Statistics Example

```bash
curl -X POST -F "file=@input.xlsx" http://localhost:8000/admin/upload
```

Returns:

```json
{
  "success": true,
  "filename": "input.xlsx",
  "saved_as": "upload_20260413_153045_input.xlsx",
  "timestamp": "2026-04-13T15:30:45.123456",
  "imported": 45,
  "skipped": 5,
  "errors": ["Row 12: Invalid level 'Z9'", "Row 25: Missing word"]
}
```

---

## 💾 File Storage

- **Uploaded Files**: `data/uploads/upload_YYYYMMDD_HHMMSS_filename.xlsx`
- **Backups**: `backups/words_backup_YYYYMMDD_HHMMSS.db`
- **Size Limit**: No limit (depends on server)
- **Retention**: Indefinite (manual cleanup recommended)
