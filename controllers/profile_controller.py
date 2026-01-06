import os
from werkzeug.utils import secure_filename
from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app, jsonify
from flask_login import login_required, current_user
from extensions import db

# ✅ ambil allowed_file dari utils.py (biar gak duplikat)
from utils import allowed_file

profile_bp = Blueprint("profile_bp", __name__)


# ======================================================
# ✅ PROFILE SETTINGS PAGE
# ======================================================
@profile_bp.route("/profile/settings", methods=["GET", "POST"])
@login_required
def profile_settings():
    if request.method == "POST":
        full_name = request.form.get("full_name", "").strip()
        company_name = request.form.get("company_name", "").strip()
        phone_number = request.form.get("phone_number", "").strip()

        if not full_name or not company_name or not phone_number:
            flash("Full Name, Company Name, dan Phone Number wajib diisi.", "error")
            return redirect(url_for("profile_bp.profile_settings"))

        current_user.full_name = full_name
        current_user.company_name = company_name
        current_user.phone_number = phone_number

        db.session.commit()

        flash("Profil berhasil diperbarui.", "success")
        return redirect(url_for("profile_bp.profile_settings"))

    return render_template("profile_settings.html", user=current_user)


# ======================================================
# ✅ UPLOAD AVATAR
# ======================================================
@profile_bp.route("/profile/upload-avatar", methods=["POST"])
@login_required
def upload_avatar():
    if "avatar" not in request.files:
        flash("File avatar tidak ditemukan.", "error")
        return redirect(url_for("profile_bp.profile_settings"))

    file = request.files["avatar"]
    if file.filename == "":
        flash("Nama file kosong.", "error")
        return redirect(url_for("profile_bp.profile_settings"))

    # ✅ cek extension pakai helper utils.py
    if not allowed_file(file.filename):
        flash("Format file harus png/jpg/jpeg/webp/pdf (sesuai allowed_file).", "error")
        return redirect(url_for("profile_bp.profile_settings"))

    filename = secure_filename(file.filename)

    # folder avatar
    avatar_folder = os.path.join(current_app.root_path, "static", "uploads", "avatars")
    os.makedirs(avatar_folder, exist_ok=True)

    ext = filename.rsplit(".", 1)[1].lower()
    unique_name = f"user_{current_user.id}_avatar.{ext}"
    save_path = os.path.join(avatar_folder, unique_name)

    # ✅ optional: hapus avatar lama (biar gak numpuk)
    try:
        if current_user.profile_image:
            old_path = os.path.join(current_app.root_path, "static", current_user.profile_image)
            if os.path.exists(old_path) and old_path != save_path:
                os.remove(old_path)
    except Exception:
        pass

    file.save(save_path)

    # simpan path relatif ke static
    current_user.profile_image = f"uploads/avatars/{unique_name}"
    db.session.commit()

    flash("Avatar berhasil diupload.", "success")
    return redirect(url_for("profile_bp.profile_settings"))


# ======================================================
# ✅ OPTIONAL API: GET MY PROFILE
# ======================================================
@profile_bp.route("/api/me")
@login_required
def api_me():
    return jsonify({
        "ok": True,
        "user": {
            "id": current_user.id,
            "full_name": current_user.full_name,
            "company_name": current_user.company_name,
            "phone_number": current_user.phone_number,
            "email": current_user.email,
            "role": current_user.role,
            "profile_image": current_user.profile_image
        }
    })
