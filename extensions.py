from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from itsdangerous import URLSafeTimedSerializer

db = SQLAlchemy()
login_manager = LoginManager()
serializer = None  # nanti diinit dari app

def init_extensions(app):
    global serializer
    db.init_app(app)
    login_manager.init_app(app)
    serializer = URLSafeTimedSerializer(app.config["SECRET_KEY"])
