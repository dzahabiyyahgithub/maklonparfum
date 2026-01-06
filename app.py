import os
from flask import Flask
from dotenv import load_dotenv

from extensions import init_extensions, db, login_manager
from models import User

from controllers.pages_controller import pages_bp
from controllers.auth_controller import auth_bp
from controllers.variants_controller import variants_bp
from controllers.orders_controller import orders_bp
from controllers.admin_controller import admin_bp
from controllers.contact_controller import contact_bp
from controllers.profile_controller import profile_bp
from controllers.api_controller import api_bp
from utils import create_default_admin, seed_products
from utils import create_default_admin

load_dotenv()

app = Flask(__name__, template_folder="templates", static_folder="static")

# ======================================================
# ✅ CONFIG
# ======================================================
app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "dev-secret-change-me")


# ======================================================
# ✅ DATABASE CONFIG (MySQL dari env kamu)
# ======================================================
DB_USER = os.getenv("DB_USER", "root")
DB_PASS = os.getenv("DB_PASS", "")
DB_HOST = os.getenv("DB_HOST", "127.0.0.1")
DB_PORT = os.getenv("DB_PORT", "3306")
DB_NAME = os.getenv("DB_NAME", "auralab")

# mysql+pymysql://user:pass@host:port/dbname
app.config["SQLALCHEMY_DATABASE_URI"] = (
    f"mysql+pymysql://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
)
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False


# ======================================================
# ✅ UPLOAD FOLDER
# ======================================================
app.config["UPLOAD_FOLDER"] = os.path.join(app.root_path, "static", "uploads")
os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)


# ======================================================
# ✅ CONTACT EMAIL CONFIG
# ======================================================
app.config["CONTACT_ADMIN_EMAIL"] = os.getenv("CONTACT_ADMIN_EMAIL", "")

# Gmail SMTP (utils.py pakai SMTP_SSL gmail 465)
app.config["SMTP_USER"] = os.getenv("SMTP_USER", "")
app.config["SMTP_PASS"] = os.getenv("SMTP_PASS", "")


# ======================================================
# ✅ WhatsApp Config
# ======================================================
app.config["WA_ENABLED"] = os.getenv("WA_ENABLED", "0") in ["1", "true", "True"]
app.config["WA_TOKEN"] = os.getenv("WA_TOKEN", "")
app.config["WA_PHONE_NUMBER_ID"] = os.getenv("WA_PHONE_NUMBER_ID", "")
app.config["WA_TO"] = os.getenv("WA_TO", "")


# ======================================================
# ✅ reCAPTCHA Config
# ======================================================
app.config["RECAPTCHA_ENABLED"] = os.getenv("RECAPTCHA_ENABLED", "0") in ["1", "true", "True"]
app.config["RECAPTCHA_SITE_KEY"] = os.getenv("RECAPTCHA_SITE_KEY", "")
app.config["RECAPTCHA_SECRET_KEY"] = os.getenv("RECAPTCHA_SECRET_KEY", "")


# ======================================================
# ✅ INIT EXTENSIONS
# ======================================================
init_extensions(app)

login_manager.login_view = "pages_bp.login_page"


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


# ======================================================
# ✅ REGISTER BLUEPRINTS
# ======================================================
app.register_blueprint(pages_bp)
app.register_blueprint(auth_bp)
app.register_blueprint(variants_bp)
app.register_blueprint(orders_bp)
app.register_blueprint(admin_bp)
app.register_blueprint(contact_bp)
app.register_blueprint(profile_bp)
app.register_blueprint(api_bp)

from utils import create_default_admin, seed_products
# ======================================================
# ✅ RUN
# ======================================================
if __name__ == "__main__":
    with app.app_context():
        db.create_all()
        create_default_admin(db, User)
        seed_products(db)
    app.run(debug=True)
