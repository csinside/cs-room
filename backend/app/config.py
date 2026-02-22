from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    TESTING : str = ''
    SECRET_KEY: str = ''
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    SQLALCHEMY_DATABASE_URL: str = ''

    GOOGLE_CLIENT_ID : str = ''
    GOOGLE_CLIENT_SECRET : str = ''

    GITHUB_CLIENT_ID : str = ''
    GITHUB_CLIENT_SECRET : str = ''

    BASE_BACKEND_URL : str = ''
    BASE_FRONTEND_URL : str = ''


    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

settings = Settings()
