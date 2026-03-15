from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    DATABASE_URL: str = "sqlite:///./shortener.db"
    REDIS_URL: str = "redis://localhost:6379/1"
    BASE_URL: str = "http://short.ly"
    CACHE_EXPIRATION_SECONDS: int = 86400

settings = Settings()
