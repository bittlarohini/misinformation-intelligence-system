import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    PROJECT_NAME = "Misinformation Intelligence System"
    VERSION = "1.0.0"
    API_V1_STR = "/api/v1"
    
    # Models
    FAKE_NEWS_MODEL = "bert-base-uncased"
    DEEPFAKE_THRESHOLD = 0.75
    COORDINATION_THRESHOLD = 0.6
    
    # Database
    DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./misinformation.db")
    REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379")
    
    # Security
    SECRET_KEY = os.getenv("SECRET_KEY", "your-secret-key-here")
    ALGORITHM = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES = 30

settings = Settings()