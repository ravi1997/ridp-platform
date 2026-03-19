from typing import List
from pydantic import Field
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    # Flask Settings
    SECRET_KEY: str = Field(default="fallback-secret-key-for-dev", alias="FLASK_SECRET_KEY")
    PROJECT_NAME: str = Field(default="my_project")
    APP_PORT: int = Field(default=5000)

    # Database URLs
    DATABASE_URL: str
    MONGO_URL: str

    # Redis Settings
    REDIS_URL: str = Field(default="redis://shared-redis:6379/0")
    CELERY_BROKER_URL: str = Field(default="redis://shared-redis:6379/1")

    # S3 Settings
    S3_ENDPOINT_URL: str = Field(default="http://shared-s3:3900")
    S3_BUCKETS: str = Field(default="")

    @property
    def get_s3_buckets(self) -> List[str]:
        return [b.strip() for b in self.S3_BUCKETS.split(",") if b.strip()]

settings = Settings()

