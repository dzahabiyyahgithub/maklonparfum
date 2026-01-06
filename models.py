from datetime import datetime
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, JSON, ForeignKey
from extensions import db

class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(120), nullable=False)
    company_name = db.Column(db.String(120), nullable=False)
    phone_number = db.Column(db.String(30), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    profile_image = db.Column(db.String(255), nullable=True)
    role = db.Column(db.String(20), default="USER")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def set_password(self, raw_password):
        self.password_hash = generate_password_hash(raw_password)

    def check_password(self, raw_password):
        return check_password_hash(self.password_hash, raw_password)


class Review(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    role = db.Column(db.String(100))
    message = db.Column(db.Text, nullable=False)
    rating = db.Column(db.Integer, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class Variant(db.Model):
    __tablename__ = "variants"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    data = db.Column(db.JSON, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    user = db.relationship("User", backref="variants")


class Order(db.Model):
    __tablename__ = "orders"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    variant_id = db.Column(db.Integer, db.ForeignKey("variants.id"), nullable=True)

    data = db.Column(db.JSON, nullable=False)
    status = db.Column(db.String(30), nullable=False, default="PENDING_PAYMENT")
    payment_proof = db.Column(db.String(255), nullable=True)

    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    user = db.relationship("User", backref="orders")


class ContactMessage(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    company_name = db.Column(db.String(150), nullable=False)
    email = db.Column(db.String(120), nullable=False)
    phone = db.Column(db.String(30))
    message = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)



# ======================================================
# DATA BASE ORDER HISTORY
# ======================================================
from datetime import datetime

class OrderHistory(db.Model):
    __tablename__ = "order_history"

    id = db.Column(db.Integer, primary_key=True)

    # id order saat masih di tabel orders
    original_order_id = db.Column(db.Integer, nullable=False)

    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    variant_id = db.Column(db.Integer, db.ForeignKey("variants.id"), nullable=True)

    status = db.Column(db.String(30), nullable=False, default="DONE")
    data = db.Column(db.JSON, nullable=True)
    payment_proof = db.Column(db.String(255), nullable=True)

    created_at = db.Column(db.DateTime, nullable=True)  # kapan order dibuat
    done_at = db.Column(db.DateTime, default=datetime.utcnow)  # kapan selesai

    def __repr__(self):
        return f"<OrderHistory #{self.id} original={self.original_order_id}>"

# ======================================================
# DATA BASE PRDUCTS YANG UDAH JADI
# ======================================================
class Product(db.Model):
    __tablename__ = "products"

    id = db.Column(db.Integer, primary_key=True)

    name = db.Column(db.String(120), nullable=False)
    brand = db.Column(db.String(120), nullable=True)
    price = db.Column(db.Float, nullable=False, default=0)

    image = db.Column(db.String(255), nullable=True)  # gambar utama
    gallery = db.Column(db.Text, nullable=True)       # ✅ gambar thumbnail tambahan (JSON)

    rating = db.Column(db.Float, nullable=True, default=0)  # 0-5
    discount_percent = db.Column(db.Integer, nullable=True, default=0)  # contoh 41

    created_at = db.Column(db.DateTime, default=datetime.utcnow)

