from flask import Blueprint, jsonify, request, render_template, flash, redirect, url_for
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename
import os

from extensions import db
from utils import ORDER_STATUSES
from models import Order, OrderHistory, Variant


orders_bp = Blueprint("orders_bp", __name__)


# ======================================================
# ✅ CREATE ORDER (API)
# ======================================================
@orders_bp.route("/api/orders", methods=["POST"])
@login_required
def create_order():
    data = request.get_json(silent=True) or {}

    if not isinstance(data, dict) or not data:
        return jsonify({"ok": False, "message": "Data order kosong"}), 400

    order = Order(
        user_id=current_user.id,
        variant_id=data.get("variant_id"),
        data=data,
        status="PENDING_PAYMENT",
    )

    db.session.add(order)
    db.session.commit()

    return jsonify({"ok": True, "order_id": order.id}), 201


# ======================================================
# ✅ LIST ORDERS (API)
# ======================================================
@orders_bp.route("/api/orders", methods=["GET"])
@login_required
def list_orders():
    status = request.args.get("status", "").strip()
    exclude_done = request.args.get("exclude_done", "").strip()

    page = request.args.get("page", 1, type=int)
    per_page = request.args.get("per_page", 10, type=int)

    query = Order.query.filter_by(user_id=current_user.id)

    # ✅ safety: exclude DONE bila diminta
    if exclude_done in ("1", "true", "True", "yes"):
        query = query.filter(Order.status != "DONE")

    if status:
        if status not in ORDER_STATUSES:
            return jsonify({"ok": False, "message": "Status tidak valid"}), 400
        query = query.filter(Order.status == status)

    pagination = query.order_by(Order.created_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )

    items = []
    for o in pagination.items:
        items.append({
            "id": o.id,
            "status": o.status,
            "variant_id": o.variant_id,
            "created_at": o.created_at.isoformat() if o.created_at else None,
            "updated_at": o.updated_at.isoformat() if o.updated_at else None,
            "data": o.data,
            "payment_proof": o.payment_proof,
        })

    return jsonify({
        "ok": True,
        "items": items,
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
# ✅ MY ORDERS PAGE (HTML) — hanya order aktif
# ======================================================
@orders_bp.route("/my-orders")
@login_required
def my_orders_page():
    page = request.args.get("page", 1, type=int)

    # ✅ DONE tidak ada di orders karena sudah dipindahkan,
    # tapi tetap kita exclude untuk safety
    query = Order.query.filter_by(user_id=current_user.id).filter(Order.status != "DONE")

    pagination = query.order_by(Order.created_at.desc()).paginate(
        page=page, per_page=10, error_out=False
    )

    return render_template(
        "my_orders.html",
        orders=pagination.items,
        pagination=pagination,
        statuses=ORDER_STATUSES,
        status=""
    )


# ======================================================
# ✅ ORDER HISTORY PAGE (HTML) — ambil dari OrderHistory table
# ======================================================
@orders_bp.route("/order-history")
@login_required
def order_history_page():
    page = request.args.get("page", 1, type=int)

    pagination = (
        OrderHistory.query
        .filter_by(user_id=current_user.id)
        .order_by(OrderHistory.done_at.desc())
        .paginate(page=page, per_page=10, error_out=False)
    )

    return render_template(
        "order_history.html",
        orders=pagination.items,
        pagination=pagination
    )

# ======================================================
# CHECKOUT
# ======================================================
@orders_bp.route("/checkout")
@login_required
def checkout_page():
    mode = request.args.get("mode", "cart")

    # ✅ CHECKOUT MULTI SELECT PRODUCT DARI MY_VARIANTS
    if mode == "variants":
        ids = request.args.get("ids", "")
        ids = [int(x) for x in ids.split(",") if x.strip().isdigit()]

        if not ids:
            flash("Tidak ada product yang dipilih.", "warning")
            return redirect(url_for("variants_bp.my_variants_page"))

        variants = Variant.query.filter(
            Variant.user_id == current_user.id,
            Variant.id.in_(ids)
        ).all()

        product_variants = [
            v for v in variants
            if isinstance(v.data, dict) and v.data.get("type") == "cart_product"
        ]

        if not product_variants:
            flash("Variant product tidak ditemukan.", "danger")
            return redirect(url_for("variants_bp.my_variants_page"))

        return render_template("checkout.html", cart_items=product_variants, mode=mode)

    # ✅ CHECKOUT DARI TRENDS VARIANT (1 item)
    elif mode == "trends_variant":
        variant_id = request.args.get("id", type=int)

        if not variant_id:
            flash("Variant trends tidak valid.", "warning")
            return redirect(url_for("variants_bp.my_variants_page"))

        v = Variant.query.filter_by(id=variant_id, user_id=current_user.id).first_or_404()

        if not isinstance(v.data, dict) or v.data.get("type") not in ("trends", "cart_trends"):
            flash("Bukan trends variant", "danger")
            return redirect(url_for("variants_bp.my_variants_page"))

        return render_template("checkout.html", cart_items=[v], mode=mode)
    
    # ✅ BUY NOW
    elif mode == "buynow":
        product_id = request.args.get("product_id", type=int)
        qty = request.args.get("qty", type=int, default=1)

        if not product_id:
            return render_template("checkout.html", cart_items=[], mode=mode)

        from models import Product
        product = Product.query.get_or_404(product_id)

        fake_variant = {
            "data": {
                "name": product.name,
                "brand": product.brand,
                "price": float(product.price),
                "qty": qty,
                "product_id": product.id
            }
        }

        return render_template("checkout.html", cart_items=[fake_variant], mode=mode)

    # ✅ CART DEFAULT
    cart_items = Variant.query.filter_by(user_id=current_user.id).all()
    cart_items = [
        v for v in cart_items
        if isinstance(v.data, dict) and v.data.get("type") == "cart_product"
    ]

    return render_template("checkout.html", cart_items=cart_items, mode=mode)

@orders_bp.route("/api/checkout", methods=["POST"])
@login_required
def api_checkout():
    data = request.get_json(silent=True) or {}
    mode = data.get("mode", "cart")

    items = []
    subtotal = 0
    cart_items = []

    # ✅ MODE BUY NOW
    if mode == "buynow":
        product_id = int(data.get("product_id", 0))
        qty = int(data.get("qty", 1))

        if not product_id:
            return jsonify({"ok": False, "message": "Product tidak valid"}), 400

        from models import Product
        product = Product.query.get_or_404(product_id)

        price = float(product.price)
        total_item = price * qty

        items.append({
            "product_id": product.id,
            "name": product.name,
            "brand": product.brand,
            "price": price,
            "qty": qty,
            "total": total_item
        })

        subtotal = total_item

    # ✅ MODE VARIANTS (multi select product dari My Variants)
    elif mode == "variants":
        ids = data.get("ids", "")
        ids = [int(x) for x in str(ids).split(",") if str(x).strip().isdigit()]

        if not ids:
            return jsonify({"ok": False, "message": "Tidak ada product dipilih"}), 400

        variants = Variant.query.filter(
            Variant.user_id == current_user.id,
            Variant.id.in_(ids)
        ).all()

        cart_items = [
            v for v in variants
            if isinstance(v.data, dict) and v.data.get("type") == "cart_product"
        ]

        if not cart_items:
            return jsonify({"ok": False, "message": "Variant product tidak ditemukan"}), 400

        for v in cart_items:
            qty = int(v.data.get("qty", 1))
            price = float(v.data.get("price", 0))
            total_item = qty * price

            items.append({
                "product_id": v.data.get("product_id"),
                "name": v.data.get("name"),
                "brand": v.data.get("brand"),
                "price": price,
                "qty": qty,
                "total": total_item
            })

            subtotal += total_item

    # ✅ MODE TRENDS VARIANT (checkout 1 trends variant)
    elif mode == "trends_variant":
        variant_id = int(data.get("variant_id", 0))

        if not variant_id:
            return jsonify({"ok": False, "message": "Trends variant tidak valid"}), 400

        v = Variant.query.filter_by(id=variant_id, user_id=current_user.id).first_or_404()

        if not isinstance(v.data, dict) or v.data.get("type") != "trends":
            return jsonify({"ok": False, "message": "Bukan trends variant"}), 400

        qty = int(v.data.get("qty", 1))
        price = float(v.data.get("price", 0))
        total_item = qty * price

        items.append({
            "variant_id": v.id,
            "name": v.data.get("title") or "Trends Variant",
            "brand": v.data.get("brand") or "Trends",
            "price": price,
            "qty": qty,
            "total": total_item,
            "spec": v.data.get("spec", {})
        })

        subtotal = total_item

    # ✅ MODE CART
    else:
        cart_items = Variant.query.filter_by(user_id=current_user.id).all()
        cart_items = [
            v for v in cart_items
            if isinstance(v.data, dict) and v.data.get("type") == "cart_product"
        ]

        if not cart_items:
            return jsonify({"ok": False, "message": "Keranjang masih kosong"}), 400

        for v in cart_items:
            qty = int(v.data.get("qty", 1))
            price = float(v.data.get("price", 0))
            total_item = qty * price

            items.append({
                "product_id": v.data.get("product_id"),
                "name": v.data.get("name"),
                "brand": v.data.get("brand"),
                "price": price,
                "qty": qty,
                "total": total_item
            })

            subtotal += total_item

    # ✅ SHIPPING + TOTAL
    shipping_cost = float(data.get("shipping_cost", 0))
    grand_total = subtotal + shipping_cost

    # ✅ source otomatis
    source = "product"
    if mode == "trends_variant":
        source = "trends"

    # ✅ simpan payload
    order_payload = {
        "customer": {
            "first_name": data.get("first_name"),
            "last_name": data.get("last_name"),
            "company": data.get("company"),
            "email": data.get("email"),
            "phone": data.get("phone"),
        },
        "shipping": {
            "country": data.get("country"),
            "state": data.get("state"),
            "city": data.get("city"),
            "address": data.get("address"),
            "zip": data.get("zip"),
            "courier": data.get("courier"),
            "service": data.get("service"),
        },
        "notes": data.get("notes"),
        "payment_method": data.get("payment_method", "TRANSFER"),
        "mode": mode,
        "source": source,
        "items": items,
        "subtotal": subtotal,
        "shipping_cost": shipping_cost,
        "grand_total": grand_total
    }

    # ✅ create order
    order = Order(
        user_id=current_user.id,
        data=order_payload,
        status="PENDING_PAYMENT"
    )

    db.session.add(order)

    # ✅ Hapus variant hanya kalau checkout dari CART biasa
    if mode == "cart":
        for v in cart_items:
            db.session.delete(v)

    db.session.commit()

    return jsonify({"ok": True, "order_id": order.id}), 201

# ======================================================
# ✅ UPLOAD PROOF (TRANSFER)
# ======================================================
@orders_bp.route("/api/upload-proof/<int:order_id>", methods=["POST"])
@login_required
def upload_payment_proof(order_id):

    order = Order.query.filter_by(id=order_id, user_id=current_user.id).first_or_404()

    if "file" not in request.files:
        return jsonify({"ok": False, "message": "File tidak ditemukan"}), 400

    file = request.files["file"]
    if file.filename == "":
        return jsonify({"ok": False, "message": "Nama file kosong"}), 400

    filename = secure_filename(file.filename)

    save_dir = os.path.join("static", "uploads", "proofs")
    os.makedirs(save_dir, exist_ok=True)

    save_path = os.path.join(save_dir, filename)
    file.save(save_path)

    # simpan path proof ke database
    order.payment_proof = f"uploads/proofs/{filename}"
    order.status = "WAITING_CONFIRMATION"

    db.session.commit()

    return jsonify({"ok": True}), 200


# ======================================================
# ✅ CONFIRM COD
# ======================================================
@orders_bp.route("/api/confirm-cod/<int:order_id>", methods=["POST"])
@login_required
def confirm_cod(order_id):

    order = Order.query.filter_by(id=order_id, user_id=current_user.id).first_or_404()
    order.status = "COD_CONFIRMED"

    db.session.commit()
    return jsonify({"ok": True}), 200


# ======================================================
# ✅ CONFIRM QRIS
# ======================================================
@orders_bp.route("/api/confirm-qris/<int:order_id>", methods=["POST"])
@login_required
def confirm_qris(order_id):

    order = Order.query.filter_by(id=order_id, user_id=current_user.id).first_or_404()
    order.status = "WAITING_CONFIRMATION"

    db.session.commit()
    return jsonify({"ok": True}), 200

@orders_bp.route("/payment/<int:order_id>")
@login_required
def payment_page(order_id):
    order = Order.query.filter_by(id=order_id, user_id=current_user.id).first_or_404()
    return render_template("payment.html", order=order)
# ======================================================
# GET ORDER DETAIL
# ======================================================
@orders_bp.route("/api/order/<int:order_id>")
@login_required
def api_order_detail(order_id):
    order = Order.query.filter_by(id=order_id, user_id=current_user.id).first_or_404()

    data = order.data or {}
    items = data.get("items", [])
    customer = data.get("customer", {})
    shipping = data.get("shipping", {})

    return jsonify({
        "ok": True,
        "order": {
            "id": order.id,
            "status": order.status,
            "payment_method": data.get("payment_method"),
            "shipping_cost": data.get("shipping_cost", 0),
            "subtotal": data.get("subtotal", 0),
            "grand_total": data.get("grand_total", 0),
            "items": items,
            "customer": customer,
            "shipping": shipping
        }
    }), 200
