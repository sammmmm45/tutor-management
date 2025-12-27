# app/email.py
from flask_mail import Message
from flask import render_template, current_app
from . import mail  # 需在 app/__init__.py 初始化 mail

def send_email(subject, recipients, text_body, html_body):
    msg = Message(subject, recipients=recipients)
    msg.body = text_body
    msg.html = html_body
    mail.send(msg)

def send_password_reset_email(user, token):
    # user: User instance; token: str
    # 修正：直接把變數放進去
    frontend = current_app.config.get('FRONTEND_URL', '')
    reset_url = f"{frontend}/auth/reset_password/{token}"
    # Better to use url_for with _external=True inside an app context; we'll call it outside here
    # We'll instead construct url in caller using url_for with _external=True
    # But keep this helper to send generic subject/body
    pass  # we'll call send_email directly in auth route