from flask import (
    Blueprint, render_template, request, redirect,
    url_for, flash, jsonify, current_app
)
from flask_login import login_required
from extensions import db
from models import ContactMessage

# ✅ ambil helper dari utils.py (bukan dari admin_controller lagi)
from utils import admin_required, verify_recaptcha, send_contact_email, send_whatsapp_notification

contact_bp = Blueprint("contact_bp", __name__)


# ======================================
# ✅ CONTACT PAGE (GET)
# ======================================
@contact_bp.route("/contact", methods=["GET"])
def contact_page():
    return render_template(
        "contact.html",
        recaptcha_enabled=current_app.config.get("RECAPTCHA_ENABLED", False),
        recaptcha_site_key=current_app.config.get("RECAPTCHA_SITE_KEY", "")
    )


# ======================================
# ✅ CONTACT SUBMIT (POST)
# ======================================
@contact_bp.route("/contact", methods=["POST"])
def send_contact():
    name = request.form.get("name", "").strip()
    company_name = request.form.get("company_name", "").strip()
    email = request.form.get("email", "").strip().lower()
    phone = request.form.get("phone", "").strip()
    message = request.form.get("message", "").strip()

    # ✅ Validasi field wajib
    if not name or not company_name or not email or not message:
        flash("Nama, Company Name, Email, dan Message wajib diisi.", "error")
        return redirect(url_for("contact_bp.contact_page"))

    # ✅ reCAPTCHA check (kalau enabled)
    if current_app.config.get("RECAPTCHA_ENABLED"):
        token = request.form.get("g-recaptcha-response", "")
        if not verify_recaptcha(token):
            flash("Verifikasi reCAPTCHA gagal. Silakan coba lagi.", "error")
            return redirect(url_for("contact_bp.contact_page"))

    # ✅ Simpan ke database
    new_msg = ContactMessage(
        name=name,
        company_name=company_name,
        email=email,
        phone=phone,
        message=message
    )

    db.session.add(new_msg)
    db.session.commit()

    # ✅ OPTIONAL: kirim email admin
    # pastikan config SMTP sudah ada, kalau tidak fungsi ini aman (tidak crash)
    subject = f"[AuraLab] Contact Message from {name}"
    body = (
        f"Nama: {name}\n"
        f"Perusahaan: {company_name}\n"
        f"Email: {email}\n"
        f"Phone: {phone}\n\n"
        f"Message:\n{message}\n"
    )
    send_contact_email(subject, body)

    # ✅ OPTIONAL: kirim WA notifikasi admin (kalau enabled)
    wa_text = f"📩 Contact baru dari {name} ({company_name})\nEmail: {email}\nPhone: {phone}\nPesan: {message[:120]}..."
    send_whatsapp_notification(wa_text)

    flash("Pesan kamu berhasil dikirim. Tim kami akan segera menghubungi.", "success")
    return redirect(url_for("contact_bp.contact_page"))


# ======================================
# ✅ ADMIN: LIST CONTACT MESSAGES
# ======================================
@contact_bp.route("/admin/contact-messages")
@login_required
@admin_required
def admin_contact_messages():
    messages = ContactMessage.query.order_by(ContactMessage.created_at.desc()).all()
    return render_template("components/contact_messages.html", messages=messages)


# ======================================
# ✅ ADMIN: DELETE CONTACT MESSAGE
# ======================================
@contact_bp.route("/admin/contact-messages/<int:msg_id>/delete", methods=["POST"])
@login_required
@admin_required
def delete_contact_message(msg_id):
    msg = ContactMessage.query.get_or_404(msg_id)
    db.session.delete(msg)
    db.session.commit()

    flash("Pesan berhasil dihapus.", "success")
    return redirect(url_for("contact_bp.admin_contact_messages"))


# ======================================
# ✅ OPTIONAL: ADMIN API CONTACT JSON
# ======================================
@contact_bp.route("/admin/api/contact-messages")
@login_required
@admin_required
def admin_contact_messages_api():
    messages = ContactMessage.query.order_by(ContactMessage.created_at.desc()).all()

    data = []
    for m in messages:
        data.append({
            "id": m.id,
            "name": m.name,
            "company_name": m.company_name,
            "email": m.email,
            "phone": m.phone,
            "message": m.message,
            "created_at": m.created_at.isoformat() if m.created_at else None,
        })

    return jsonify({"ok": True, "items": data})
