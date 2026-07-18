import smtplib
from email.message import EmailMessage
from pathlib import Path
from typing import Optional

from config import settings


def _load_html_template() -> str:
    template_path = Path(__file__).parent / "otp_template.html"
    if not template_path.exists():
        raise FileNotFoundError(f"OTP template not found: {template_path}")
    return template_path.read_text(encoding="utf-8")


def send_email(
    to_address: str,
    subject: str,
    body: str,
    html_body: Optional[str] = None,
    from_address: Optional[str] = None
):
    if not settings.SMTP_SERVER or not settings.SMTP_USERNAME or not settings.SMTP_PASSWORD:
        raise ValueError("SMTP settings are not configured.")

    message = EmailMessage()
    message["Subject"] = subject
    message["From"] = from_address or settings.SMTP_USERNAME
    message["To"] = to_address
    message.set_content(body)

    if html_body:
        message.add_alternative(html_body, subtype="html")

    with smtplib.SMTP(settings.SMTP_SERVER, settings.SMTP_PORT) as server:
        if settings.SMTP_TLS:
            server.starttls()
        server.login(settings.SMTP_USERNAME, settings.SMTP_PASSWORD)
        server.send_message(message)


def send_otp_email(to_address: str, code: str, expires_minutes: int = 5):
    subject = "Your OTP Code"
    text_body = f"Your OTP code is: {code}. It expires in {expires_minutes} minutes."
    html_template = _load_html_template()
    html_body = html_template.replace("{{OTP_CODE}}", code).replace("{{EXPIRY_MINUTES}}", str(expires_minutes))
    send_email(to_address, subject, text_body, html_body=html_body)
