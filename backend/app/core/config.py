from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
  appName: str = Field(default="paper-generate-backend", alias="APP_NAME")
  appEnv: str = Field(default="development", alias="APP_ENV")
  appHost: str = Field(default="127.0.0.1", alias="APP_HOST")
  appPort: int = Field(default=8000, alias="APP_PORT")
  uploadDir: str = Field(default="uploads", alias="UPLOAD_DIR")
  dbHost: str = Field(default="127.0.0.1", alias="DB_HOST")
  dbPort: int = Field(default=3306, alias="DB_PORT")
  dbUser: str = Field(default="root", alias="DB_USER")
  dbPassword: str = Field(default="", alias="DB_PASSWORD")
  dbName: str = Field(default="paper_generate", alias="DB_NAME")

  model_config = SettingsConfigDict(
    env_file=".env",
    env_file_encoding="utf-8",
    case_sensitive=False,
  )

  @property
  def baseDir(self) -> Path:
    return Path(__file__).resolve().parents[2]

  @property
  def paperUploadDir(self) -> Path:
    return self.baseDir / self.uploadDir / "papers"


settings = Settings()
