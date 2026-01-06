import os
from flask import (
    Blueprint, render_template, request, redirect,
    url_for, flash, jsonify, current_app, send_from_directory
)
from flask_login import login_required
from werkzeug.utils import secure_filename

from extensions import db
from models import Order, OrderHistory
from datetime import datetime


# ✅ Ambil helper dari utils.py
from utils import admin_required, ORDER_STATUSES, allowed_file

admin_bp = Blueprint("admin_bp", __name__, url_prefix="/admin")


# ==========================
# ✅ ADMIN PAGE: LIST ORDERS
# ==========================
@admin_bp.route("/orders")
@login_required
@admin_required
def admin_orders_page():
    """
    Optional filter query:
      - q: search (work name / customer / email etc)
      - status: filter order status
      - page: pagination
    """
    q = request.args.get("q", "").strip()
    status = request.args.get("status", "").strip()
    page = request.args.get("page", 1, type=int)

    query = Order.query

    if status:
        query = query.filter(Order.status == status)

    # kalau kamu mau search di JSON order.data, itu butuh trik sendiri.
    # untuk aman, kita search di id dulu:
    if q:
        if q.isdigit():
            query = query.filter(Order.id == int(q))

    pagination = query.order_by(Order.created_at.desc()).paginate(page=page, per_page=10, error_out=False)
    orders = pagination.items

    # count status untuk tabs
    status_counts = {}
    for s in ORDER_STATUSES:
        status_counts[s] = Order.query.filter(Order.status == s).count()

    return render_template(
        "admin_orders.html",
        orders=orders,
        pagination=pagination,
        q=q,
        status=status,
        statuses=ORDER_STATUSES,
        status_counts=status_counts,
        export_enabled=False,  # ubah True kalau kamu bikin export
    )


# ==========================
# ✅ ADMIN API: LIST ORDERS JSON
# ==========================
@admin_bp.route("/api/orders")
@login_required
@admin_required
def admin_orders_api():
    orders = Order.query.order_by(Order.created_at.desc()).all()

    data = []
    for o in orders:
        data.append({
            "id": o.id,
            "user_id": o.user_id,
            "variant_id": o.variant_id,
            "status": o.status,
            "payment_proof": o.payment_proof,
            "created_at": o.created_at.isoformat() if o.created_at else None,
            "updated_at": o.updated_at.isoformat() if o.updated_at else None,
            "data": o.data,
        })

    return jsonify({"ok": True, "items": data})


# ==========================
# ✅ UPDATE STATUS ORDER
# ==========================
@admin_bp.route("/orders/<int:order_id>/update-status", methods=["POST"])
@login_required
@admin_required
def update_order_status(order_id):
    order = Order.query.get_or_404(order_id)

    # support form & json
    new_status = request.form.get("status")
    if not new_status and request.is_json:
        payload = request.get_json(silent=True) or {}
        new_status = payload.get("status")

    if not new_status:
        return jsonify({"ok": False, "message": "Status tidak boleh kosong"}), 400

    if new_status not in ORDER_STATUSES:
        return jsonify({"ok": False, "message": f"Status tidak valid: {new_status}"}), 400

    # ✅ Jika status jadi DONE → pindahkan ke order_history
    if new_status == "DONE":
        history = OrderHistory(
            original_order_id=order.id,
            user_id=order.user_id,
            variant_id=order.variant_id,
            status="DONE",
            data=order.data,
            payment_proof=order.payment_proof,
            created_at=order.created_at,
            done_at=datetime.utcnow(),
        )

        db.session.add(history)
        db.session.delete(order)
        db.session.commit()

        return jsonify({"ok": True, "message": "Order selesai & dipindahkan ke riwayat"})

    # ✅ kalau bukan DONE, update normal
    order.status = new_status
    db.session.commit()

    return jsonify({"ok": True, "message": "Status updated"})


# ==========================
# ✅ CANCEL ORDER
# ==========================
@admin_bp.route("/orders/<int:order_id>/cancel", methods=["POST"])
@login_required
@admin_required
def cancel_order(order_id):
    order = Order.query.get_or_404(order_id)

    # ✅ konsisten dengan template dan utils.py
    order.status = "CANCELLED"
    db.session.commit()

    return jsonify({"ok": True, "message": "Order cancelled"})


# ==========================
# ✅ UPLOAD PAYMENT PROOF (ADMIN)
# ==========================
@admin_bp.route("/orders/<int:order_id>/upload-payment", methods=["POST"])
@login_required
@admin_required
def upload_payment_proof(order_id):
    order = Order.query.get_or_404(order_id)

    if "payment_proof" not in request.files:
        flash("File bukti pembayaran tidak ditemukan.", "error")
        return redirect(url_for("admin_bp.admin_orders_page"))

    file = request.files["payment_proof"]
    if file.filename == "":
        flash("Nama file kosong.", "error")
        return redirect(url_for("admin_bp.admin_orders_page"))

    # ✅ validasi file pakai helper utils.py
    if not allowed_file(file.filename):
        flash("File harus png/jpg/jpeg/pdf.", "error")
        return redirect(url_for("admin_bp.admin_orders_page"))

    filename = secure_filename(file.filename)

    # folder upload: static/uploads/payments
    upload_folder = os.path.join(current_app.root_path, "static", "uploads", "payments")
    os.makedirs(upload_folder, exist_ok=True)

    # buat nama unik supaya gak overwrite
    ext = filename.rsplit(".", 1)[1].lower()
    new_name = f"order_{order.id}_payment.{ext}"
    save_path = os.path.join(upload_folder, new_name)

    file.save(save_path)

    # simpan path relatif ke static
    order.payment_proof = f"uploads/payments/{new_name}"
    db.session.commit()

    flash("Bukti pembayaran berhasil diupload.", "success")
    return redirect(url_for("admin_bp.admin_orders_page"))


# ==========================
# ✅ VIEW PAYMENT PROOF
# ==========================
@admin_bp.route("/orders/<int:order_id>/payment-proof")
@login_required
@admin_required
def view_payment_proof(order_id):
    order = Order.query.get_or_404(order_id)

    if not order.payment_proof:
        flash("Order ini belum memiliki bukti pembayaran.", "error")
        return redirect(url_for("admin_bp.admin_orders_page"))

    file_path = order.payment_proof.replace("uploads/payments/", "")
    upload_folder = os.path.join(current_app.root_path, "static", "uploads", "payments")

    return send_from_directory(upload_folder, file_path)


# ==========================
# ✅ DELETE ORDER (OPTIONAL)
# ==========================
@admin_bp.route("/orders/<int:order_id>/delete", methods=["POST"])
@login_required
@admin_required
def delete_order(order_id):
    order = Order.query.get_or_404(order_id)
    db.session.delete(order)
    db.session.commit()

    flash("Order berhasil dihapus.", "success")
    return redirect(url_for("admin_bp.admin_orders_page"))
