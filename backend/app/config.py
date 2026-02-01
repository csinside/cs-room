from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    SECRET_KEY: str = ''
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    SQLALCHEMY_DATABASE_URL: str = 'postgresql://user:password@db:5432/reservation_db'
    model_config = SettingsConfigDict(env_file=".env")

settings = Settings()
