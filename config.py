from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    APP_NAME: str = "API de Vendas"
    DATABASE_URL: str = "postgresql+psycopg://postgres:postgres@localhost:5432/vendas_db"
    SECRET_KEY: str = "TROQUE-ESTA-CHAVE-POR-UMA-CHAVE-LONGA-E-ALEATORIA"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    AUTO_CREATE_TABLES: bool = True
    CORS_ORIGINS: list[str] = ["http://localhost:3000", "http://localhost:5173"]

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

settings = Settings()
