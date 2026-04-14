# Words Level API - Quick Reference

## 🚀 Qo'llanma

### **Server Ishga Tushirish**

```bash
cd /home/bekmurod/sozdon/backend
source .venv/bin/activate
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

Server URL: **http://localhost:8000**

---

## 📡 API Endpoints

### **1. Health Check**

```bash
GET /health
```

**Response:**

```json
{
  "status": "ok"
}
```

---

### **2. Barcha So'zlarni Olish**

```bash
GET /words?page=1&size=20
```

**Parameters:**

- `page` (default: 1) - Sahifa raqami
- `size` (default: 20, max: 100) - Nechta element

**Response:**

```json
{
  "total": 18,
  "page": 1,
  "size": 20,
  "data": [
    { "id": 1, "word": "hello", "level": "A1" },
    { "id": 2, "word": "world", "level": "A1" }
  ]
}
```

---

### **3. So'z Qidirish**

```bash
GET /words/search?q=hello&page=1&size=20
```

**Parameters:**

- `q` (required) - Qidirilayotgan so'z
- `page`, `size` - Paginatsiya

**Example:**

```bash
curl "http://localhost:8000/words/search?q=comp"
```

---

### **4. CEFR Darajasi Bo'yicha Filterlash**

```bash
GET /words/filter?level=A1&page=1&size=20
```

**Valid Levels:**

- `A1` - Boshlang'ich
- `A2` - Boshlang'ich (Yuqori)
- `B1` - O'rta
- `B2` - O'rta (Yuqori)
- `C1` - Yuqori
- `C2` - Yuqori (Oliy)

**Example:**

```bash
curl "http://localhost:8000/words/filter?level=B1"
```

---

### **5. Excel dan Import Qilish**

```bash
POST /words/import
```

**File:** Excel (.xlsx, .xls)

**Expected Format:**

```
| word        | level |
|-------------|-------|
| hello       | A1    |
| computer    | A2    |
| programming | B2    |
```

---

## 🧪 Testing

### **Barcha Testlarni Ishga Tushirish**

```bash
cd /home/bekmurod/sozdon/backend
source .venv/bin/activate
pytest tests/test_api.py -v
```

### **Bir xil Test Faylini Tekshirish**

```bash
pytest tests/test_api.py::TestHealthEndpoint -v
```

---

## 📚 API Documentation

### **Swagger UI**

```
http://localhost:8000/docs
```

### **ReDoc**

```
http://localhost:8000/redoc
```

---

## 🗂️ Proyekt Struktura

```
backend/
├── app/
│   ├── main.py          ← FastAPI app
│   ├── config.py        ← Settings
│   ├── database.py      ← DB setup
│   ├── models.py        ← Word modeli
│   ├── schemas.py       ← Pydantic schemas
│   ├── crud.py          ← Database CRUD
│   ├── validators.py    ← Validation
│   ├── utils.py         ← Utilities
│   ├── import_excel.py  ← Excel import
│   └── api/
│       └── routes.py    ← API endpoints
├── tests/
│   └── test_api.py      ← Tests
├── data/
│   └── words.xlsx       ← Sample Excel
├── main.py              ← Entry point
├── requirements.txt     ← Dependencies
├── .env                 ← Config
└── words.db             ← SQLite database
```

---

## 💾 Database

### **Word Jadvali**

```sql
CREATE TABLE words (
    id INTEGER PRIMARY KEY,
    word TEXT NOT NULL,
    level TEXT NOT NULL,
    UNIQUE(word, level)
);

CREATE INDEX idx_word ON words(word);
CREATE INDEX idx_level ON words(level);
```

---

## ⚙️ Configuration

### **.env File**

```
DATABASE_TYPE=sqlite
DATABASE_URL=sqlite:///./words.db
API_TITLE=Words Level API
API_VERSION=1.0.0
```

---

## 📊 Sample cURL Requests

### **Health Check**

```bash
curl http://localhost:8000/health
```

### **Barcha So'zlar**

```bash
curl "http://localhost:8000/words?page=1&size=10"
```

### **So'z Qidirish**

```bash
curl "http://localhost:8000/words/search?q=hello"
```

### **Darajali Filterlash**

```bash
curl "http://localhost:8000/words/filter?level=A1"
```

### **Excel Import**

```bash
curl -X POST -F "file=@data/words.xlsx" http://localhost:8000/words/import
```

---

## 🐛 Debug Mode

### **SQL Queries Ko'rish**

`app/database.py` da `echo=True` o'rnating:

```python
engine = create_engine(
    settings.DATABASE_URL,
    connect_args={"check_same_thread": False},
    echo=True  # Enable SQL logging
)
```

---

## 📝 Notes

- Database automatik sozlanadi app startup da
- Sample Excel fayl `app/utils.py` da yaratiladi
- Duplicatlar import qilishda e'tiborga olinmaydi
- Pagination har doim ishlaydi (default 20, max 100)

---

## 🎯 Acceptance Criteria - ✅ COMPLETE

- ✅ Excel data successfully imported
- ✅ /search endpoint works
- ✅ /words endpoint works
- ✅ pagination works
- ✅ Swagger accessible (/docs)
- ✅ frontend can consume API (CORS enabled)
