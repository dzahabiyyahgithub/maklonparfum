from flask import Blueprint, render_template, request, redirect, url_for, current_app
from models import Review
from models import Review, Product
from models import Product
from flask import render_template
import json

pages_bp = Blueprint("pages_bp", __name__)


# ======================================================
# ✅ HOME
# ======================================================
@pages_bp.route("/")
def home():
    products = Product.query.order_by(Product.created_at.desc()).limit(10).all()
    return render_template("index.html", products=products)


# ======================================================
# ✅ ABOUT (load review rating 5)
# ======================================================
@pages_bp.route("/about")
def about_page():
    reviews = (
        Review.query
        .filter(Review.rating == 5)
        .order_by(Review.created_at.desc())
        .limit(6)
        .all()
    )
    return render_template("about.html", reviews=reviews)

from flask import request, jsonify
from models import db, Review

@pages_bp.route("/api/reviews", methods=["POST"])
def create_review():
    data = request.get_json(force=True)

    name = (data.get("name") or "").strip()
    role = (data.get("role") or "").strip()
    message = (data.get("message") or "").strip()
    rating = data.get("rating")

    # validasi sederhana
    if not name or not message or not rating:
        return jsonify(ok=False, message="Nama, pesan, dan rating wajib diisi."), 400

    try:
        rating = int(rating)
    except:
        return jsonify(ok=False, message="Rating tidak valid."), 400

    if rating < 1 or rating > 5:
        return jsonify(ok=False, message="Rating harus 1 - 5."), 400

    rv = Review(
        name=name,
        role=role,
        message=message,
        rating=rating
    )
    db.session.add(rv)
    db.session.commit()

    return jsonify(ok=True, message="✅ Review berhasil dikirim!")

# ======================================================
# ✅ TRENDS
# ======================================================
@pages_bp.route("/trends")
def trends_page():
    return render_template("trends.html")


# ======================================================
# ✅ STUDIO
# ======================================================
@pages_bp.route("/studio")
def studio_page():
    # ✅ studio page kadang dipanggil pakai querystring, ini aman
    return render_template("studio.html")


# ======================================================
# ✅ STUDIO.HTML alias -> redirect ke /studio
# ======================================================
@pages_bp.route("/studio.html")
def studio_html_alias():
    qs = request.query_string.decode()
    target = url_for("pages_bp.studio_page")
    if qs:
        target = f"{target}?{qs}"
    return redirect(target)


# ======================================================
# ✅ AUTH PAGE (login/register)
# ======================================================
@pages_bp.route("/auth")
def login_page():
    # ✅ supaya template kamu aman jika pakai recaptcha
    return render_template(
        "login_register.html",
        recaptcha_enabled=current_app.config.get("RECAPTCHA_ENABLED", False),
        recaptcha_site_key=current_app.config.get("RECAPTCHA_SITE_KEY", "")
    )


# ======================================================
# ✅ FORGOT PASSWORD PAGE
# ======================================================
@pages_bp.route("/forgot")
def forgot_page():
    return render_template(
        "forgot_password.html",
        recaptcha_enabled=current_app.config.get("RECAPTCHA_ENABLED", False),
        recaptcha_site_key=current_app.config.get("RECAPTCHA_SITE_KEY", "")
    )


# ======================================================
# ✅ OPTIONAL STATIC PAGES (hapus jika gak ada template)
# ======================================================
@pages_bp.route("/terms")
def terms_page():
    return render_template("terms.html")


@pages_bp.route("/privacy")
def privacy_page():
    return render_template("privacy.html")



# ======================================================
# HALAMAN PRODUCTS PAS CEKCOT
# ======================================================
@pages_bp.route("/product/<int:product_id>")
def product_detail(product_id):
    product = Product.query.get_or_404(product_id)
    related_products = Product.query.filter(Product.id != product_id).limit(10).all()

    # ✅ ambil gallery dari database (JSON string)
    gallery = [product.image]  # fallback kalau gallery kosong
    if product.gallery:
        gallery = json.loads(product.gallery)

    return render_template(
        "product_detail.html",
        product=product,
        related_products=related_products,
        gallery=gallery
    )


