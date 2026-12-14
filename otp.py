"""One-time passwords and appointment emails (Gmail SMTP)."""
import logging
import os
import secrets
import smtplib
import time
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

from dotenv import load_dotenv

load_dotenv()
logger = logging.getLogger("medicare")

EMAIL_ADDRESS = os.getenv("EMAIL_ADDRESS")
EMAIL_PASSWORD = os.getenv("EMAIL_PASSWORD")

OTP_TTL_SECONDS = 10 * 60   # an OTP is valid for 10 minutes
OTP_MAX_ATTEMPTS = 5        # then the user must request a new one

# email -> {"code": str, "expires": float, "attempts": int}
# In-memory for the demo; use Redis or a database in production.
otp_store = {}


def generate_otp(email: str) -> str:
    otp = f"{secrets.randbelow(1_000_000):06d}"
    otp_store[email] = {"code": otp, "expires": time.time() + OTP_TTL_SECONDS, "attempts": 0}
    return otp


def verify_otp(email: str, otp_input: str) -> bool:
    entry = otp_store.get(email)
    if not entry:
        return False
    if time.time() > entry["expires"] or entry["attempts"] >= OTP_MAX_ATTEMPTS:
        otp_store.pop(email, None)
        return False
    entry["attempts"] += 1
    if secrets.compare_digest(entry["code"], otp_input.strip()):
        otp_store.pop(email, None)
        return True
    return False


def _send_email(to: str, subject: str, body: str) -> bool:
    try:
        msg = MIMEMultipart()
        msg["From"] = EMAIL_ADDRESS
        msg["To"] = to
        msg["Subject"] = subject
        msg.attach(MIMEText(body, "plain"))
        with smtplib.SMTP("smtp.gmail.com", 587) as server:
            server.starttls()
            server.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
            server.sendmail(EMAIL_ADDRESS, to, msg.as_string())
        return True
    except Exception:
        logger.exception("Email to %s failed", to)
        return False


def send_otp_email(email: str, otp: str) -> bool:
    body = f"""
Dear Patient,

Your OTP for appointment verification at MediCare Plus Hospital is:

{otp}

This OTP is valid for {OTP_TTL_SECONDS // 60} minutes.
Please do not share it with anyone.

Regards,
MediCare Plus Hospital
"""
    return _send_email(email, "MediCare Plus — Appointment OTP Verification", body)


def send_confirmation_email(email: str, name: str, doctor: str, date: str, time_slot: str) -> bool:
    body = f"""
Dear {name},

Your appointment has been successfully confirmed at MediCare Plus Hospital.

Appointment Details:
──────────────────────────────
Patient Name  : {name}
Doctor        : {doctor}
Date          : {date}
Time          : {time_slot}
──────────────────────────────

Please arrive 10-15 minutes before your scheduled appointment.
Bring your ID and any previous medical reports.

For cancellations, please contact us at least 2 hours in advance.

Regards,
MediCare Plus Hospital
"""
    return _send_email(email, "MediCare Plus — Appointment Confirmation", body)
