import pytest
import os
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Set test database
os.environ["DATABASE_URL"] = "sqlite:///./test_temp.db"

from app.main import app
from app.database import Base, get_db, SessionLocal
from app.models import Word


# Create test database
TEST_SQLALCHEMY_DATABASE_URL = "sqlite:///./test_temp.db"
engine = create_engine(
    TEST_SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False}
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()


Base.metadata.create_all(bind=engine)
app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)


@pytest.fixture
def setup_test_data():
    """Setup test data"""
    db = TestingSessionLocal()
    
    # Clear existing data
    db.query(Word).delete()
    db.commit()
    
    # Add test words
    test_words = [
        Word(word="hello", level="A1"),
        Word(word="world", level="A1"),
        Word(word="computer", level="A2"),
        Word(word="programming", level="B2"),
        Word(word="algorithm", level="C1"),
    ]
    
    for word in test_words:
        db.add(word)
    
    db.commit()
    db.close()
    
    yield
    
    # Cleanup
    db = TestingSessionLocal()
    db.query(Word).delete()
    db.commit()
    db.close()


class TestHealthEndpoint:
    """Test health check"""
    
    def test_health_check(self):
        """Test health endpoint"""
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json() == {"status": "ok"}


class TestWordsEndpoint:
    """Test words endpoint"""
    
    def test_get_words_empty(self):
        """Test getting words when empty"""
        response = client.get("/words")
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 0
        assert data["data"] == []
    
    def test_get_words_with_pagination(self, setup_test_data):
        """Test pagination"""
        response = client.get("/words?page=1&size=2")
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 5
        assert len(data["data"]) == 2
        assert data["page"] == 1
        assert data["size"] == 2
    
    def test_invalid_pagination_page(self):
        """Test invalid page parameter"""
        response = client.get("/words?page=0")
        assert response.status_code == 422
    
    def test_invalid_pagination_size(self):
        """Test invalid size parameter"""
        response = client.get("/words?size=101")
        assert response.status_code == 422


class TestSearchEndpoint:
    """Test search endpoint"""
    
    def test_search_words(self, setup_test_data):
        """Test search functionality"""
        response = client.get("/words/search?q=hello")
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 1
        assert data["data"][0]["word"] == "hello"
    
    def test_search_partial_word(self, setup_test_data):
        """Test partial word search"""
        response = client.get("/words/search?q=comp")
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 1
        assert "computer" in data["data"][0]["word"]
    
    def test_search_no_results(self, setup_test_data):
        """Test search with no results"""
        response = client.get("/words/search?q=xyz")
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 0
        assert data["data"] == []
    
    def test_search_empty_query(self):
        """Test search with empty query"""
        response = client.get("/words/search?q=")
        assert response.status_code == 422


class TestFilterEndpoint:
    """Test filter endpoint"""
    
    def test_filter_by_level(self, setup_test_data):
        """Test filtering by CEFR level"""
        response = client.get("/words/filter?level=A1")
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 2
        for word in data["data"]:
            assert word["level"] == "A1"
    
    def test_filter_all_levels(self, setup_test_data):
        """Test all valid CEFR levels"""
        valid_levels = ["A1", "A2", "B1", "B2", "C1", "C2"]
        
        for level in valid_levels:
            response = client.get(f"/words/filter?level={level}")
            assert response.status_code == 200
            data = response.json()
            assert "total" in data
            assert "data" in data
    
    def test_filter_invalid_level(self):
        """Test filter with invalid level"""
        response = client.get("/words/filter?level=X1")
        assert response.status_code == 422
    
    def test_filter_case_insensitive(self, setup_test_data):
        """Test that level filtering is case insensitive"""
        response1 = client.get("/words/filter?level=a1")
        response2 = client.get("/words/filter?level=A1")
        assert response1.status_code == 200
        assert response2.status_code == 200
        assert response1.json()["total"] == response2.json()["total"]


class TestImportEndpoint:
    """Test import endpoint"""
    
    def test_import_creates_sample_file(self):
        """Test import endpoint creates sample file"""
        response = client.post("/words/import")
        assert response.status_code == 200
        data = response.json()
        assert "success" in data
        assert "imported" in data


class TestErrorHandling:
    """Test error handling"""
    
    def test_invalid_endpoint(self):
        """Test invalid endpoint"""
        response = client.get("/invalid")
        assert response.status_code == 404
    
    def test_method_not_allowed(self):
        """Test method not allowed"""
        response = client.delete("/words")
        assert response.status_code == 405


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
