from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy import URL, make_url


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", extra="ignore"
    )

    database_url: SecretStr | None = None
    postgres_host: str = "127.0.0.1"
    postgres_port: int = Field(default=5432)
    postgres_db: str = "notes"
    postgres_user: str = "notes"
    postgres_password: SecretStr = SecretStr("notes_local")
    app_host: str = "127.0.0.1"
    app_port: int = Field(default=8000)

    @property
    def db_url(self) -> URL:
        if self.database_url:
            url = make_url(self.database_url.get_secret_value())
            return url.set(drivername="postgresql+asyncpg")
        return URL.create(
            "postgresql+asyncpg",
            username=self.postgres_user,
            password=self.postgres_password.get_secret_value(),
            host=self.postgres_host,
            port=self.postgres_port,
            database=self.postgres_db,
        )
