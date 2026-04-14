from pydantic_settings import BaseSettings
import os


class Settings(BaseSettings):
    """Application settings"""
    
    # Database
    DATABASE_URL: str = "sqlite:///./words.db"
    
    # API
    API_TITLE: str = "Words Level API"
    API_VERSION: str = "1.0.0"
    
    # Pagination
    DEFAULT_PAGE: int = 1
    DEFAULT_SIZE: int = 20
    MAX_SIZE: int = 100
    
    class Config:
        env_file = ".env"


settings = Settings()
