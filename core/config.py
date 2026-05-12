import os
from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import List

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    PROJECT_NAME: str = "Konsert Ticket System"
    DEBUG: bool = False

    # Database
    DATABASE_URL: str

    # Bot
    BOT_TOKEN: str
    ADMIN_IDS: str

    @property
    def admin_list(self) -> List[int]:
        return [int(id.strip()) for id in self.ADMIN_IDS.split(",") if id.strip()]

    # Security
    SECRET_KEY: str
    ALGORITHM: str = "HS256"

    # API
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8000
    FRONTEND_URL: str = "http://localhost:3000"
    BACKEND_URL: str = "http://localhost:8000"

settings = Settings()
