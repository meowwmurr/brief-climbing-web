from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    DATABASE_URL: str = "postgresql://postgres:postgres@127.0.0.1:5432/climbing_db"
    SECRET_KEY: str = "dev-only-change-in-env"
    APP_ENV: str = "dev"
    
    # Лимит времени отмены бронирования в минутах (по умолчанию 120 минут = 2 часа)
    CANCELLATION_WINDOW_MINUTES: int = 120

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

settings = Settings()
