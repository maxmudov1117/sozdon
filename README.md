Project: Words Level API (MVP)
1. General Information
1.1 Project Name

Words Level API

1.2 Project Type

Backend REST API (FastAPI-based)

1.3 Goal

Develop a minimal backend service that allows:

searching English words
filtering words by CEFR level (A1–C2)
retrieving data imported from an Excel file

The API must be ready in 2 days and usable for frontend integration and testing.

2. Scope
2.1 Included (MVP Scope)
Excel data import
Database storage
Word search functionality
Filtering by CEFR level
Optional pagination
Swagger API documentation
Basic validation
2.2 Excluded (Out of Scope)
Authentication (login/register)
Authorization
duplicates should be ignored
5. Database Design
5.1 Table: words
Field	Type	Description
id	integer	primary key
word	string	English word
level	string	CEFR level
5.2 Constraints
Primary Key: id
Required fields: word, level

Unique constraint:

(word, level)
5.3 Indexing
index on word
index on level
6. API Specification
Base URL
http://localhost:8000
6.1 Health Check
Endpoint
GET /health
Response
{
  "status": "ok"

}
7. Pagination
Parameters
page (default: 1)
size (default: 20, max: 100)
Logic
offset = (page - 1) * size
limit = size
8. Validation Rules
Input Validation
Field	Rule
word	min length = 1
level	must be A1–C2
page	>= 1
size	1–100
Error Response Example
/redoc
15. Deployment (Optional MVP)
Run locally
uvicorn app.main:app --reload
Environment
Python 3.10+
pip dependencies
16. Testing Requirements
Must test:
search endpoint
level filtering
pagination
empty results
invalid level
large dataset behavior
17. Timeline
Day 1
project setup
database + models
Excel import
basic endpoints
Day 2
pagination
validation
testing
Swagger check
frontend integration
18. Acceptance Criteria

Project is considered complete when:

Excel data successfully imported
/search endpoint works
/words endpoint works
pagination works
Swagger accessible
frontend can consume API
19.bu ham qilinishi kerak
PostgreSQL migration
admin upload API
translation support
synonyms
caching (Redis)
authentication
recommendation system