# app/__init__.py
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_login import LoginManager
from flask_mail import Mail

mail = Mail()

db = SQLAlchemy()
migrate = Migrate()
login = LoginManager()
login.login_view = 'auth.login'

def create_app(config_class='config.Config'):
    app = Flask(__name__)
    app.config.from_object(config_class)


    print("--------------------------------------------------")
    print(f"Flask 讀到的 Email: {app.config.get('MAIL_USERNAME')}")
    print(f"Flask 讀到的 密碼: {app.config.get('MAIL_PASSWORD')}")
    print("--------------------------------------------------")

    db.init_app(app)
    migrate.init_app(app, db)
    login.init_app(app)
    mail.init_app(app)

    # 註冊 auth blueprint（若存在）
    from .auth import bp as auth_bp
    app.register_blueprint(auth_bp, url_prefix='/auth')

    # 註冊 main/routes blueprint（確保 routes.py 有定義 bp）
    from .routes import bp as main_bp
    app.register_blueprint(main_bp)

    return app
