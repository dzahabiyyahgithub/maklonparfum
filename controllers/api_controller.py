from flask import Blueprint, request, jsonify
from extensions import db
import json
from models import Variant, Order
from flask import request, jsonify
from models import Variant
api_bp = Blueprint("api", __name__, url_prefix="/api")

# =========================
# VARIANTS
# =========================

@api_bp.route("/variants", methods=["GET"])
def get_variants():
    variants = Variant.query.all()
    result = []
    for v in variants:
        result.append({
            "id": v.id,
            "user_id": v.user_id,
            "data": v.data,
            "created_at": v.created_at.isoformat()
        })
    return jsonify(result), 200


@api_bp.route("/variants", methods=["POST"])
def create_variant():
    body = request.get_json()

    if not body or "user_id" not in body or "data" not in body:
        return jsonify({"error": "user_id dan data wajib diisi"}), 400

    new_variant = Variant(
        user_id=body["user_id"],
        data=body["data"]
    )
    db.session.add(new_variant)
    db.session.commit()

    return jsonify({
        "message": "Variant berhasil dibuat",
        "variant": {
            "id": new_variant.id,
            "user_id": new_variant.user_id,
            "data": new_variant.data
        }
    }), 201


@api_bp.route("/variants/<int:id>", methods=["GET"])
def get_variant_detail(id):
    variant = Variant.query.get(id)
    if not variant:
        return jsonify({"error": "Variant tidak ditemukan"}), 404

    return jsonify({
        "id": variant.id,
        "user_id": variant.user_id,
        "data": variant.data,
        "created_at": variant.created_at.isoformat()
    }), 200


@api_bp.route("/variants/<int:id>", methods=["PUT"])
def update_variant(id):
    variant = Variant.query.get(id)
    if not variant:
        return jsonify({"error": "Variant tidak ditemukan"}), 404

    body = request.get_json()
    if "data" in body:
        variant.data = body["data"]

    db.session.commit()

    return jsonify({
        "message": "Variant berhasil diupdate",
        "variant": {
            "id": variant.id,
            "data": variant.data
        }
    }), 200


@api_bp.route("/variants/<int:id>", methods=["DELETE"])
def delete_variant(id):
    variant = Variant.query.get(id)
    if not variant:
        return jsonify({"error": "Variant tidak ditemukan"}), 404

    db.session.delete(variant)
    db.session.commit()

    return jsonify({"message": "Variant berhasil dihapus"}), 200


# =========================
# ORDERS
# =========================

@api_bp.route("/orders", methods=["GET"])
def get_orders():
    orders = Order.query.all()
    result = []
    for o in orders:
        result.append({
            "id": o.id,
            "user_id": o.user_id,
            "variant_id": o.variant_id,
            "data": o.data,
            "status": o.status,
            "payment_proof": o.payment_proof,
            "created_at": o.created_at.isoformat(),
            "updated_at": o.updated_at.isoformat()
        })
    return jsonify(result), 200


@api_bp.route("/orders", methods=["POST"])
def create_order():
    body = request.get_json()

    if not body or "user_id" not in body or "data" not in body:
        return jsonify({"error": "user_id dan data wajib diisi"}), 400

    new_order = Order(
        user_id=body["user_id"],
        variant_id=body.get("variant_id"),
        data=body["data"],
        status=body.get("status", "PENDING_PAYMENT")
    )

    db.session.add(new_order)
    db.session.commit()

    return jsonify({
        "message": "Order berhasil dibuat",
        "order": {
            "id": new_order.id,
            "user_id": new_order.user_id,
            "variant_id": new_order.variant_id,
            "data": new_order.data,
            "status": new_order.status
        }
    }), 201


@api_bp.route("/orders/<int:id>", methods=["PATCH"])
def update_order_status(id):
    order = Order.query.get(id)
    if not order:
        return jsonify({"error": "Order tidak ditemukan"}), 404

    body = request.get_json()
    if "status" in body:
        order.status = body["status"]

    db.session.commit()
    return jsonify({
        "message": "Status order berhasil diupdate",
        "order": {
            "id": order.id,
            "status": order.status
        }
    }), 200
 #============================================
  # BUAT PRODUCT MASUK KE MYVARIANTS NAMBAH
#================================================*/


@api_bp.route("/save-variant", methods=["POST"])
def save_variant():
    body = request.get_json()
    if not body:
        return jsonify({"ok": False, "message": "Data kosong"}), 400

    user_id = body.get("user_id")
    if not user_id:
        return jsonify({"ok": False, "message": "user_id wajib"}), 400

    product_id = body.get("product_id")
    qty = int(body.get("qty", 1))

    # ✅ ambil semua variant user
    variants = Variant.query.filter_by(user_id=user_id).all()

    # ✅ cek apakah produk sudah ada di cart
    for v in variants:
        try:
            data = json.loads(v.data)
            if data.get("type") == "cart_product" and str(data.get("product_id")) == str(product_id):
                data["qty"] = int(data.get("qty", 1)) + qty   # ✅ update qty
                v.data = json.dumps(data)
                db.session.commit()
                return jsonify({"ok": True, "message": "Qty updated"})
        except:
            pass

    # ✅ kalau belum ada
    new_data = {
        "type": "cart_product",
        "product_id": product_id,
        "name": body.get("name"),
        "brand": body.get("brand"),
        "price": body.get("price"),
        "image": body.get("image"),
        "qty": qty
    }

    new_variant = Variant(user_id=user_id, data=json.dumps(new_data))
    db.session.add(new_variant)
    db.session.commit()

    return jsonify({"ok": True, "message": "Produk masuk cart"})
