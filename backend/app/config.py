from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    SECRET_KEY: str = ''
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    SQLALCHEMY_DATABASE_URL: str = ''

    GOOGLE_CLIENT_ID : str = ''
    GOOGLE_CLIENT_SECRET : str = ''
    GOOGLE_DISCOVERY_URL : str = ''

    BASE_BACKEND_URL : str = ''
    BASE_FRONTEND_URL : str = ''


    model_config = SettingsConfigDict(env_file=".env")

settings = Settings()
