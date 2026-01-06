import os
import smtplib
import requests
from email.message import EmailMessage
from functools import wraps

from flask import current_app, abort
from flask_login import current_user

# =========================================================
# CONSTANTS
# =========================================================

# ✅ dari app.py kamu
ORDER_STATUSES = [
    "NEW",
    "PENDING_PAYMENT",
    "PAID",
    "IN_PRODUCTION",
    "SHIPPED",
    "DONE",
    "CANCELLED",
]

ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "pdf"}


# =========================================================
# ADMIN GUARD (DECORATOR)
# =========================================================
def admin_required(fn):
    """
    Protect admin routes.
    Sama seperti di app.py:
    - harus login
    - role harus ADMIN
    Kalau tidak, abort(403)
    """
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if (not current_user.is_authenticated) or (
            getattr(current_user, "role", "USER") != "ADMIN"
        ):
            abort(403)
        return fn(*args, **kwargs)
    return wrapper


# =========================================================
# FILE UPLOAD
# =========================================================
def allowed_file(filename: str) -> bool:
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


# =========================================================
# EMAIL (GMAIL – FINAL & STABLE)
# =========================================================
def send_contact_email(subject: str, body: str) -> bool:
    """
    Send email using Gmail SMTP (SSL 465 + App Password).
    Tidak akan crash walau email gagal.
    """

    admin_email = current_app.config.get("CONTACT_ADMIN_EMAIL")
    smtp_user = current_app.config.get("SMTP_USER")
    smtp_pass = current_app.config.get("SMTP_PASS")

    # Jika konfigurasi belum lengkap → skip aman
    if not admin_email or not smtp_user or not smtp_pass:
        current_app.logger.warning("SMTP config incomplete, email skipped")
        return False

    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = smtp_user
    msg["To"] = admin_email
    msg.set_content(body)

    try:
        # 🔐 Cara PALING STABIL untuk Gmail
        with smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=10) as server:
            server.login(smtp_user, smtp_pass)
            server.send_message(msg)

        return True

    except smtplib.SMTPAuthenticationError as e:
        current_app.logger.error(f"SMTP AUTH ERROR: {e}")
        return False

    except Exception as e:
        current_app.logger.error(f"SMTP ERROR: {e}")
        return False


# =========================================================
# WHATSAPP (OPTIONAL, NON-BLOCKING)
# =========================================================
def send_whatsapp_notification(text: str) -> bool:
    """WhatsApp Cloud API notification (optional)."""

    if not current_app.config.get("WA_ENABLED"):
        return False

    token = current_app.config.get("WA_TOKEN")
    phone_number_id = current_app.config.get("WA_PHONE_NUMBER_ID")
    to = current_app.config.get("WA_TO")

    if not token or not phone_number_id or not to:
        current_app.logger.warning("WA config incomplete, skipped")
        return False

    url = f"https://graph.facebook.com/v19.0/{phone_number_id}/messages"
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    }
    payload = {
        "messaging_product": "whatsapp",
        "to": to,
        "type": "text",
        "text": {"body": text},
    }

    try:
        requests.post(url, headers=headers, json=payload, timeout=8)
        return True
    except Exception as e:
        current_app.logger.error(f"WA ERROR: {e}")
        return False


# =========================================================
# reCAPTCHA
# =========================================================
def verify_recaptcha(token: str) -> bool:
    """reCAPTCHA v2 checkbox verification."""

    if not current_app.config.get("RECAPTCHA_ENABLED"):
        return True

    secret = current_app.config.get("RECAPTCHA_SECRET_KEY")
    if not secret:
        return False

    try:
        resp = requests.post(
            "https://www.google.com/recaptcha/api/siteverify",
            data={"secret": secret, "response": token},
            timeout=8,
        )
        data = resp.json()
        return bool(data.get("success"))
    except Exception:
        return False


# =========================================================
# AUTO CREATE ADMIN (DEV/SEED)
# =========================================================
def create_default_admin(db, User):
    """
    Dipindah dari app.py.
    Usage:
        from utils import create_default_admin
        create_default_admin(db, User)

    Ini butuh:
    - db (SQLAlchemy instance)
    - User model class
    """

    admin_email = os.getenv("ADMIN_EMAIL", "admin@auralab.id").strip().lower()
    admin_password = os.getenv("ADMIN_PASSWORD", "Admin@123")

    admin = User.query.filter_by(email=admin_email).first()
    if admin:
        if admin.role != "ADMIN":
            admin.role = "ADMIN"
            db.session.commit()
        return

    admin = User(
        full_name="Administrator",
        company_name="AuraLab",
        phone_number="0000000000",
        email=admin_email,
        role="ADMIN",
    )
    admin.set_password(admin_password)

    db.session.add(admin)
    db.session.commit()
    print(f"✅ Default admin created: {admin_email}")

# =========================================================
# PRODUCTS YANNG UDAH JADI
# =========================================================
from models import Product

import json

def seed_products(db):
    # Kalau sudah ada produk, jangan seed lagi
    if Product.query.first():
        return

    products = [
        Product(
            name="Amouage Interlude",
            brand="Amouage",
            price=300,
            image="images/p1.png",
            gallery=json.dumps([
                "images/p1.png",
                "images/p1_2.png",
                "images/p1_3.png",
                "images/p1_4.png"
            ]),
            rating=4.5,
            discount_percent=41
        ),

        Product(
            name="Fresh Citrus",
            brand="AuraLab",
            price=200,
            image="images/p2.png",
            gallery=json.dumps([
                "images/p2.png",
                "images/p2_2.png",
                "images/p2_3.png",
                "images/p2_4.png"
            ]),
            rating=4.2,
            discount_percent=61
        ),

        Product(
            name="J'adore Inspired",
            brand="Dior",
            price=400,
            image="images/p3.png",
            gallery=json.dumps([
                "images/p3.png",
                "images/p3_2.png",
                "images/p3_3.png",
                "images/p3_4.png"
            ]),
            rating=4.7,
            discount_percent=21
        ),

        Product(
            name="Coco Mademoiselle",
            brand="Chanel",
            price=800,
            image="images/p4.png",
            gallery=json.dumps([
                "images/p4.png",
                "images/p4_2.png",
                "images/p4_3.png",
                "images/p4_4.png"
            ]),
            rating=4.9,
            discount_percent=51
        ),

        Product(
            name="Floral Blend",
            brand="Mykonos",
            price=500,
            image="images/p5.png",
            gallery=json.dumps([
                "images/p5.png",
                "images/p5_2.png",
                "images/p5_3.png",
                "images/p5_4.png"
            ]),
            rating=4.0,
            discount_percent=31
        ),

        Product(
            name="Woody Musk",
            brand="AuraLab",
            price=350,
            image="images/p6.png",
            gallery=json.dumps([
                "images/p6.png",
                "images/p6_2.png",
                "images/p6_3.png",
                "images/p6_4.png"
            ]),
            rating=4.1,
            discount_percent=15
        ),

        Product(
            name="Vanilla Amber",
            brand="AuraLab",
            price=450,
            image="images/p7.png",
            gallery=json.dumps([
                "images/p7.png",
                "images/p7_2.png",
                "images/p7_3.png",
                "images/p7_4.png"
            ]),
            rating=4.3,
            discount_percent=25
        ),

        Product(
            name="Ocean Breeze",
            brand="AuraLab",
            price=250,
            image="images/p8.png",
            gallery=json.dumps([
                "images/p8.png",
                "images/p8_2.png",
                "images/p8_3.png",
                "images/p8_4.png"
            ]),
            rating=4.0,
            discount_percent=10
        ),

        Product(
            name="Arabian Oud",
            brand="AuraLab",
            price=900,
            image="images/p9.png",
            gallery=json.dumps([
                "images/p9.png",
                "images/p9_2.png",
                "images/p9_3.png",
                "images/p9_4.png"
            ]),
            rating=5.0,
            discount_percent=40
        ),

        Product(
            name="Rose Velvet",
            brand="AuraLab",
            price=600,
            image="images/p10.png",
            gallery=json.dumps([
                "images/p10.png",
                "images/p10_2.png",
                "images/p10_3.png",
                "images/p10_4.png"
            ]),
            rating=4.6,
            discount_percent=18
        ),
    ]

    db.session.add_all(products)
    db.session.commit()
