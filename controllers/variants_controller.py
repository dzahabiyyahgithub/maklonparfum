from flask import Blueprint, jsonify, request, render_template
from flask_login import login_required, current_user
from copy import deepcopy
from datetime import datetime

from models import Variant
from extensions import db

variants_bp = Blueprint("variants_bp", __name__)


# ======================================================
# ✅ SAVE VARIANT (CREATE) / OPTIONAL UPDATE
# ======================================================
from sqlalchemy.orm.attributes import flag_modified

@variants_bp.route("/api/save-variant", methods=["POST"])
@login_required
def save_variant():
    data = request.get_json(silent=True) or {}

    if not isinstance(data, dict) or not data:
        return jsonify({"ok": False, "message": "Data kosong / tidak valid"}), 400

    # ======================================================
    # ✅ CASE: CART PRODUCT (dari katalog / product detail)
    # ======================================================
    if data.get("type") == "cart_product":

        product_id = str(data.get("product_id"))
        qty_in = int(data.get("qty", 1))
        price = float(data.get("price", 0))

        if not product_id:
            return jsonify({"ok": False, "message": "product_id wajib"}), 400

        # ✅ ambil semua variant user
        variants = Variant.query.filter_by(user_id=current_user.id).all()

        for v in variants:
            if isinstance(v.data, dict) and v.data.get("type") == "cart_product":
                if str(v.data.get("product_id")) == product_id:

                    # ✅ qty lama + qty baru
                    old_qty = int(v.data.get("qty", 1))
                    new_qty = old_qty + qty_in

                    # ✅ update JSON dengan cara yang aman (SQLAlchemy detect)
                    v.data = {**v.data, "qty": new_qty}

                    # ✅ update total price (optional, biar gampang di tampilkan)
                    v.data["total_price"] = float(v.data.get("price", 0)) * new_qty

                    flag_modified(v, "data")   # ✅ WAJIB untuk JSON
                    db.session.commit()

                    return jsonify({
                        "ok": True,
                        "variant_id": v.id,
                        "updated": True,
                        "qty": new_qty,
                        "total_price": v.data["total_price"]
                    }), 200

        # ✅ kalau belum ada -> buat baru
        data["qty"] = qty_in
        data["price"] = price
        data["total_price"] = price * qty_in  # ✅ simpan total

        variant = Variant(user_id=current_user.id, data=data)
        db.session.add(variant)
        db.session.commit()

        return jsonify({
            "ok": True,
            "variant_id": variant.id,
            "created": True,
            "qty": qty_in,
            "total_price": data["total_price"]
        }), 201


    # ======================================================
    # ✅ CASE: STUDIO VARIANT (yang sudah ada)
    # ======================================================
    variant_id = data.get("variant_id")
    if variant_id:
        v = Variant.query.filter_by(id=variant_id, user_id=current_user.id).first()
        if not v:
            return jsonify({"ok": False, "message": "Variant tidak ditemukan"}), 404

        clean_data = deepcopy(data)
        clean_data.pop("variant_id", None)

        v.data = clean_data
        flag_modified(v, "data")  # ✅ penting
        db.session.commit()

        return jsonify({"ok": True, "variant_id": v.id, "updated": True}), 200

    # ✅ create baru untuk studio variant
    variant = Variant(user_id=current_user.id, data=data)
    db.session.add(variant)
    db.session.commit()
    return jsonify({"ok": True, "variant_id": variant.id, "created": True}), 201


# ======================================================
# ✅ MY VARIANTS PAGE (HTML) + PAGINATION
# ======================================================
@variants_bp.route("/my-variants")
@login_required
def my_variants_page():
    page = request.args.get("page", 1, type=int)

    pagination = (
        Variant.query
        .filter_by(user_id=current_user.id)
        .order_by(Variant.created_at.desc())
        .paginate(page=page, per_page=10, error_out=False)
    )

    return render_template(
        "my_variants.html",
        variants=pagination.items,
        pagination=pagination
    )


# ======================================================
# ✅ API MY VARIANTS + PAGINATION
# ======================================================
@variants_bp.route("/api/my-variants")
@login_required
def api_my_variants():
    page = request.args.get("page", 1, type=int)
    per_page = request.args.get("per_page", 10, type=int)

    pagination = (
        Variant.query
        .filter_by(user_id=current_user.id)
        .order_by(Variant.created_at.desc())
        .paginate(page=page, per_page=per_page, error_out=False)
    )

    return jsonify({
        "ok": True,
        "items": [
            {
                "id": v.id,
                "data": v.data,
                "created_at": v.created_at.isoformat() if v.created_at else None
            }
            for v in pagination.items
        ],
        "pagination": {
            "page": pagination.page,
            "per_page": pagination.per_page,
            "total": pagination.total,
            "pages": pagination.pages,
            "has_next": pagination.has_next,
            "has_prev": pagination.has_prev,
        }
    })


# ======================================================
# ✅ GET ONE VARIANT
# ======================================================
@variants_bp.route("/api/variant/<int:variant_id>")
@login_required
def get_variant(variant_id):
    v = Variant.query.filter_by(id=variant_id, user_id=current_user.id).first_or_404()
    return jsonify({"ok": True, "data": v.data})


# ======================================================
# ✅ DELETE VARIANT
# ======================================================
@variants_bp.route("/variants/<int:variant_id>/delete", methods=["POST"])
@login_required
def variant_delete(variant_id):
    v = Variant.query.filter_by(id=variant_id, user_id=current_user.id).first_or_404()
    db.session.delete(v)
    db.session.commit()
    return jsonify({"ok": True, "message": "Variant deleted"})


# ======================================================
# ✅ DUPLICATE VARIANT
# ======================================================
@variants_bp.route("/variants/<int:variant_id>/duplicate", methods=["POST"])
@login_required
def variant_duplicate(variant_id):
    v = Variant.query.filter_by(id=variant_id, user_id=current_user.id).first_or_404()

    data_copy = deepcopy(v.data)

    # tambahkan label copy ke nama variant jika ada
    if isinstance(data_copy, dict) and data_copy.get("variant"):
        data_copy["variant"] = f'{data_copy["variant"]} (Copy)'

    new_v = Variant(user_id=current_user.id, data=data_copy)
    db.session.add(new_v)
    db.session.commit()

    return jsonify({"ok": True, "new_id": new_v.id})



# ======================================================
# ✅ ADD FROM TRENDS -> CREATE NEW VARIANT
# ======================================================
@variants_bp.route("/api/trends/add-to-variant", methods=["POST"])
@login_required
def trends_add_to_variant():
    data = request.get_json(silent=True) or {}

    if not isinstance(data, dict):
        return jsonify({"ok": False, "message": "Payload tidak valid"}), 400

    required = ["brand", "product_name", "variant", "category", "type", "size_ml"]
    missing = [k for k in required if not data.get(k)]
    if missing:
        return jsonify({"ok": False, "message": f"Field kurang: {', '.join(missing)}"}), 400

    # ✅ ambil data trends
    trend_title = data.get("variant") or data.get("product_name") or "Trends Variant"
    brand = data.get("brand", "")
    qty = int(data.get("qty", 1))
    price = float(data.get("price", 0))
    notes = data.get("notes", "")

    # ✅ simpan ke Variant
    v = Variant(
        user_id=current_user.id,
        title=trend_title,
        data={
            "type": "trends",   # ✅ penting untuk filter tab
            "title": trend_title,
            "brand": brand,
            "qty": qty,
            "price": price,
            "notes": notes,

            # ✅ spesifikasi asli dari trends (biar bisa tampil di checkout)
            "spec": {
                "product_name": data.get("product_name"),
                "variant": data.get("variant"),
                "category": data.get("category"),
                "size_ml": data.get("size_ml"),
                "fragrance_type": data.get("type"),  # ✅ simpan type EDT/EDP di sini
                "created_from": "Trends Collection",
                "created_at": datetime.utcnow().isoformat()
            }
        }
    )

    db.session.add(v)
    db.session.commit()

    return jsonify({"ok": True, "variant_id": v.id}), 201
