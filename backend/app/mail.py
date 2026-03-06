from app.config import settings
from fastapi_mail import FastMail, ConnectionConfig, MessageSchema, MessageType
from pydantic import BaseModel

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

class EmailModel(BaseModel):
    addresses: list[str]

async def send_email_new_reservation(emails: EmailModel, details_html: str):
    emails_list = emails.addresses
    html = f"""
    <div>
        <h2>CS-Room Notification</h2>
        <p>You got new reservation request(s).</p>
        <hr>
        <p><strong>Reservation Details:</strong></p>
        <ul>{details_html}</ul>
        <p>Click the link below to review the request(s) and take action:</p>
        <a href='{settings.BASE_FRONTEND_URL}/approval_request'>Review Requests</a
    </div>
    """
    message = create_msg(recipients=emails_list, subject="CS-Room New Reservation Request", body=html)
    await mailService.send_message(message)

async def send_email_reject(emails: EmailModel, comment: str, details_html: str):
    emails_list = emails.addresses
    html = f"""
    <div>
        <h2>CS-Room Notification</h2>
        <p>Your request(s) were <strong>rejected</strong> by Admin.</p>
        <p><strong>Reason:</strong> {comment}</p>
        <hr>
        <p><strong>Affected Reservations:</strong></p>
        <ul>{details_html}</ul>
    </div>
    """
    message = create_msg(recipients=emails_list, subject="CS-Room Reservation Rejected", body=html)
    await mailService.send_message(message)

async def send_email_unapproved(emails: EmailModel, details_html: str):
    emails_list = emails.addresses
    html = f"""
    <div>
        <h2>CS-Room Notification</h2>
        <p>Your approved request(s) were <strong>Canceled</strong> by Admin!</p>
        <hr>
        <p><strong>Reservation Details:</strong></p>
        <ul>{details_html}</ul>
    </div>
    """
    message = create_msg(recipients=emails_list, subject="CS-Room Reservation Canceled Approval", body=html)
    await mailService.send_message(message)

async def send_email_approved(emails: EmailModel, details_html: str):
    emails_list = emails.addresses
    html = f"""
    <div>
        <h2>CS-Room Notification</h2>
        <p>Your request(s) were <strong>approved</strong> by Admin!</p>
        <p>You can now check your reservation in the system or Google Calendar.</p>
        <hr>
        <p><strong>Reservation Details:</strong></p>
        <ul>{details_html}</ul>
    </div>
    """
    message = create_msg(recipients=emails_list, subject="CS-Room Reservation Approved", body=html)
    await mailService.send_message(message)
