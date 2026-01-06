from flask import Blueprint, request, redirect, url_for, flash, jsonify
from flask_login import login_user, logout_user, login_required
from models import User
from extensions import db

auth_bp = Blueprint("auth_bp", __name__)


def is_api_request():
    """
    Deteksi request dari Postman / REST client:
    - jika header Accept berisi application/json
    - atau Content-Type JSON
    """
    accept = request.headers.get("Accept", "")
    content_type = request.headers.get("Content-Type", "")
    return "application/json" in accept or "application/json" in content_type


# ======================================================
# ✅ REGISTER
# ======================================================
@auth_bp.route("/register", methods=["POST"])
def register():
    # Support form dan JSON
    if request.is_json:
        body = request.get_json() or {}
        full_name = body.get("full_name", "").strip()
        company_name = body.get("company_name", "").strip()
        phone_number = body.get("phone_number", "").strip()
        email = body.get("email", "").strip().lower()
        password = body.get("password", "")
        confirm = body.get("confirm_password", "")
    else:
        full_name = request.form.get("full_name", "").strip()
        company_name = request.form.get("company_name", "").strip()
        phone_number = request.form.get("phone_number", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm = request.form.get("confirm_password", "")

    # ✅ Validasi wajib
    if not full_name or not company_name or not phone_number or not email or not password:
        msg = "Semua field wajib diisi."
        if is_api_request():
            return jsonify({"success": False, "message": msg}), 400
        flash(msg, "error")
        return redirect(url_for("pages_bp.login_page"))

    # ✅ Validasi confirm password
    if password != confirm:
        msg = "Konfirmasi password tidak cocok."
        if is_api_request():
            return jsonify({"success": False, "message": msg}), 400
        flash(msg, "error")
        return redirect(url_for("pages_bp.login_page"))

    # ✅ Cek email sudah terdaftar
    if User.query.filter_by(email=email).first():
        msg = "Email sudah terdaftar. Silakan login."
        if is_api_request():
            return jsonify({"success": False, "message": msg}), 409
        flash(msg, "error")
        return redirect(url_for("pages_bp.login_page"))

    # ✅ Buat user baru
    user = User(
        full_name=full_name,
        company_name=company_name,
        phone_number=phone_number,
        email=email,
        role="USER"
    )
    user.set_password(password)

    db.session.add(user)
    db.session.commit()

    login_user(user)

    msg = "Register berhasil! Selamat datang."
    if is_api_request():
        return jsonify({
            "success": True,
            "message": msg,
            "user": {
                "id": user.id,
                "full_name": user.full_name,
                "email": user.email,
                "role": user.role
            }
        }), 201

    flash(msg, "success")
    return redirect(url_for("pages_bp.home"))


# ======================================================
# ✅ LOGIN
# ======================================================
@auth_bp.route("/login", methods=["POST"])
def login():
    # Support form dan JSON
    if request.is_json:
        body = request.get_json() or {}
        email = body.get("email", "").strip().lower()
        password = body.get("password", "")
    else:
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

    if not email or not password:
        msg = "Email dan password wajib diisi."
        if is_api_request():
            return jsonify({"success": False, "message": msg}), 400
        flash(msg, "error")
        return redirect(url_for("pages_bp.login_page"))

    user = User.query.filter_by(email=email).first()
    if not user or not user.check_password(password):
        msg = "Email atau password salah."
        if is_api_request():
            return jsonify({"success": False, "message": msg}), 401
        flash(msg, "error")
        return redirect(url_for("pages_bp.login_page"))

    login_user(user)

    msg = "Login berhasil."
    next_url = request.args.get("next")

    # Admin redirect
    if user.role == "ADMIN":
        redirect_target = url_for("admin_bp.admin_orders_page")
    else:
        redirect_target = next_url if next_url else url_for("pages_bp.home")

    if is_api_request():
        return jsonify({
            "success": True,
            "message": msg,
            "redirect_to": redirect_target,
            "user": {
                "id": user.id,
                "full_name": user.full_name,
                "email": user.email,
                "role": user.role
            }
        }), 200

    flash(msg, "success")
    return redirect(redirect_target)


# ======================================================
# ✅ LOGOUT
# ======================================================
@auth_bp.route("/logout", methods=["GET"])
@login_required
def logout():
    logout_user()
    msg = "Berhasil logout."

    if is_api_request():
        return jsonify({"success": True, "message": msg}), 200

    flash(msg, "success")
    return redirect(url_for("pages_bp.home"))
