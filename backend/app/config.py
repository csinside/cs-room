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

def getProfList():
    return {
    "ratsameetip.w@cmu.ac.th": "Assistant Professor Dr. Ratsameetip Wita",
    "jakramate.b@cmu.ac.th": "Associate Professor Dr. Jakramate Bootkrajang",
    "prakarn.u@cmu.ac.th": "Assistant Professor Dr. Prakarn Unachak",
    "sutasinee.th@cmu.ac.th": "Dr. Sutasinee Thovuttikul",
    "thapanapong.r@cmu.ac.th": "Assistant Professor Dr. Thapanapong Rukkanchanunt",
    "rattasit.s@cmu.ac.th": "Associate Professor Dr. Rattasit Sukhahuta",
    "ekkarat.boonchieng@cmu.ac.th": "Associate Professor Dr. Ekkarat Boonchieng",
    "dussadee.p@cmu.ac.th": "Assistant Professor Dr. Dussadee Praserttitipong",
    "suphakit.a@cmu.ac.th": "Assistant Professor Dr. Suphakit Awiphan",
    "kornprom.pikul@cmu.ac.th": "Assistant Professor Dr. Kornprom Pikulkaew",
    "jakarin.c@cmu.ac.th": "Assistant Professor Dr. Jakarin Chawachat",
    "worawut.s@cmu.ac.th": "Dr. Worawut Srisukkham",
    "papangkorn.i@cmu.ac.th": "Assistant Professor Dr. Papangkorn Inkeaw",
    "jeerayut.c@cmu.ac.th": "Associate Professor Dr. Jeerayut Chaijaruwanich",
    "chumphol.b@cmu.ac.th": "Associate Professor Dr. Chumphol Bunkhumpornpat",
    "varin.ch@cmu.ac.th": "Associate Professor Dr. Varin Chouvatut",
    "wattana.jinda@cmu.ac.th": "Associate Professor Dr. Wattana Jindaluang",
    "wijak.s@cmu.ac.th": "Assistant Professor Dr. Wijak Srisujjalertwaja",
    "samerkae.s@cmu.ac.th": "Assistant Professor Dr. Samerkae Somhom",
    "areerat.t@cmu.ac.th": "Assistant Professor Dr. Areerat Trongratsameethong",
    "matinee.k@cmu.ac.th": "Assistant Professor Dr. Matinee Kiewkanya",
    "prapaporn.techaang@cmu.ac.th": "Assistant Professor Dr. Prapaporn Techa-Angkoon",
    "khukrit.o@cmu.ac.th": "Assistant Professor Dr. Khukrit Osathanunkul",
    "wassana.n@cmu.ac.th": "Assistant Professor Wassana Naiyapo",
    "benjamas.p@cmu.ac.th": "Assistant Professor Benjamas Panyangam",
    "noparut.v@cmu.ac.th": "Dr. Noparut Vanitchanant",
    "kamonphop.s@cmu.ac.th": "Dr. Kamonphop Srisopha",
    "kittipitch.k@cmu.ac.th": "Dr. Kittipitch Kuptavanich",
    "sitthichoke.s@cmu.ac.th": "Dr. Sitthichoke Subpaiboonkit",
    # "proftest@cmu.ac.th": "Dr. TEST PROFESSOR",
    }

def getAdminList():
    return ["ratsameetip.w@cmu.ac.th", "waraporn.insom@cmu.ac.th"]
    #return ["atithep_thepkit@cmu.ac.th", "patcharin_mek@cmu.ac.th"]
