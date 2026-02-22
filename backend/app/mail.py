from app.config import settings
from fastapi_mail import FastMail, ConnectionConfig, MessageSchema, MessageType

emailConfig = ConnectionConfig(
    MAIL_USERNAME = settings.MAIL_USERNAME,
    MAIL_PASSWORD = settings.MAIL_PASSWORD,
    MAIL_FROM = settings.MAIL_FROM,
    MAIL_PORT = settings.MAIL_PORT,
    MAIL_SERVER = settings.MAIL_SERVER,
    MAIL_STARTTLS = settings.MAIL_STARTTLS,
    MAIL_SSL_TLS = settings.MAIL_SSL_TLS,
    USE_CREDENTIALS = settings.USE_CREDENTIALS,
    VALIDATE_CERTS = settings.VALIDATE_CERTS)

mailService = FastMail(config=emailConfig)

def create_msg(recipients:list[str], subject:str, body:str):
    message = MessageSchema(recipients=recipients, subject=subject, body=body, subtype=MessageType.html)
    return message
