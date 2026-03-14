import os
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    GROQ_API_KEY: str = os.environ.get("GROQ_API_KEY")
    GROQ_MODEL: str = "llama-3.3-70b-versatile"

    CHUNK_SIZE: int = os.environ.get("CHUNK_SIZE")
    CHUNK_OVERLAP: int = os.environ.get("CHUNK_OVERLAP")
    TOP_K: int = os.environ.get("TOP_K")

    UPLOAD_DIR: str = "data/uploads"
    VECTOR_DIR: str = "data/vectordb"
    COLLECTION_NAME: str = "pdf_chunks"

    class Config:
        env_file = ".env"
        extra = "ignore"


settings = Settings()