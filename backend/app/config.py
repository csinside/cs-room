import uuid
from pydantic import BaseModel
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    TESTING : bool = False
    SECRET_KEY: str = 'dummy-secret-key'
    SECRET_KEY_CSRF: str = 'dummy-secret-key'
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440
    OTP_EXPIRE_MINUTES: int = 3
    SUPABASE_KEY: str = 'dummy-key' 
    SUPABASE_URL: str = 'https://dummy.supabase.co'
    SQLALCHEMY_DATABASE_URL: str = ''

    GOOGLE_CLIENT_ID : str = ''
    GOOGLE_CLIENT_SECRET : str = ''

    GITHUB_CLIENT_ID : str = ''
    GITHUB_CLIENT_SECRET : str = ''

    BASE_BACKEND_URL : str = ''
    BASE_FRONTEND_URL : str = ''
    VITE_API_BASE_URL : str = ''

    MAIL_USERNAME : str
    MAIL_PASSWORD : str
    MAIL_FROM : str
    MAIL_PORT : int
    MAIL_SERVER : str
    MAIL_STARTTLS : bool = False
    MAIL_SSL_TLS : bool = True
    USE_CREDENTIALS : bool = True
    VALIDATE_CERTS : bool = True
    
    UID_MASK: uuid.UUID = uuid.UUID('00000000-0000-0000-0000-000000000000')
    
    MASTER_CALENDAR_ID: str = ""
    GOOGLE_CREDENTIAL:str = ""
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
settings = Settings()

class CsrfSettings(BaseModel):
    secret_key: str = settings.SECRET_KEY_CSRF
    
    # Optional: configure the cookie settings (ensure secure=True in production)
    cookie_samesite: str = "none" if not settings.TESTING else "lax" # "none" mean cross domain, "lax" same domain
    cookie_secure: bool = not settings.TESTING # Set to True in production (HTTPS)
