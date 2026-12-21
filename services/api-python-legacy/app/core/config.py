from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    # Require explicit DATABASE_URL from environment or local .env (no embedded default secret)
    database_url: SecretStr
    app_env: str = "development"
    app_log_level: str = "INFO"
    db_connect_timeout: int = 5


settings = Settings()
