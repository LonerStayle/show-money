from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    database_url: str = "postgresql+asyncpg://show:show@db:5432/showmoney"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
