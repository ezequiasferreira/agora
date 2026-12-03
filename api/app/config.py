from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    db_host: str = "localhost"
    db_port: int = 5432
    db_name: str = "agora"
    db_user: str = "postgres"
    db_password: str = ""
    query_timeout_ms: int = Field(default=3000, gt=0)
    max_rows: int = Field(default=1000, gt=0)
    pool_max: int = 5

    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore",
    )


settings = Settings()