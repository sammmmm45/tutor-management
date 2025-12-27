# app/auth.py
from flask import Blueprint, request, redirect, url_for, render_template, flash, session, current_app
from flask_login import login_user, logout_user, current_user
from .models import User
from . import db
from flask import current_app
from flask_mail import Message
import traceback

bp = Blueprint('auth', __name__, url_prefix='/auth')

@bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        user = User.query.filter_by(email=email).first()
        if user and user.check_password(password):
            login_user(user)
            print("DEBUG: login_user called for", user.id, user.email)
            return redirect(url_for('main.index'))
        flash('帳號或密碼錯誤')
    return render_template('login.html')


@bp.route('/logout')
def logout():
    logout_user()   # 登出 Flask-Login
    session.clear() # 清除所有 Session 資料
    return redirect(url_for('main.index'))

# app/auth.py (新增 import)
from .forms import RegisterForm
from flask import flash
from .models import User, Student, parent_student
from . import db

# 新增路由
@bp.route('/register', methods=['GET', 'POST'])
def register():
    form = RegisterForm()
    if form.validate_on_submit():
        email = form.email.data.lower().strip()
        name = form.name.data.strip()
        role = form.role.data
        password = form.password.data
        parent_email = (form.parent_email.data or '').lower().strip()

        # 檢查 email 是否已存在
        if User.query.filter_by(email=email).first():
            flash('此 Email 已被註冊', 'warning')
            return render_template('register.html', form=form)

        # 建立 user
        user = User(email=email, role=role, name=name)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()  # 先 commit 取得 user.id

        # 若為學生，建立 Student profile
        if role == 'student':
            student = Student(user_id=user.id)
            db.session.add(student)
            db.session.commit()
            # 若有填 parent_email，建立 parent-student 關聯（若 parent 存在）
            if parent_email:
                parent_user = User.query.filter_by(email=parent_email, role='parent').first()
                if parent_user:
                    # 建關聯（parent_student 是 association table）
                    ins = parent_student.insert().values(parent_id=parent_user.id, student_id=student.id)
                    db.session.execute(ins)
                    db.session.commit()
                else:
                    flash('找不到對應的家長帳號；請先讓家長註冊或由管理員手動關聯', 'info')

        flash('註冊成功，請使用帳號登入', 'success')
        return redirect(url_for('auth.login'))

    return render_template('register.html', form=form)


# app/auth.py (補充 imports)
from itsdangerous import URLSafeTimedSerializer
from flask import current_app, url_for
from flask_mail import Message
from .forms import ResetPasswordRequestForm, ResetPasswordForm
from . import mail
from .models import User

def generate_password_reset_token(user_id):
    s = URLSafeTimedSerializer(current_app.config['SECRET_KEY'])
    return s.dumps({'reset_password': user_id})

def verify_password_reset_token(token, expiration=None):
    s = URLSafeTimedSerializer(current_app.config['SECRET_KEY'])
    max_age = expiration or current_app.config.get('RESET_PASSWORD_TOKEN_EXPIRATION', 3600)
    try:
        data = s.loads(token, max_age=max_age)
    except Exception:
        return None
    user_id = data.get('reset_password')
    if user_id is None:
        return None
    return User.query.get(user_id)



# Request reset (send email)
@bp.route('/reset_password_request', methods=['GET', 'POST'])
def reset_password_request():
    form = ResetPasswordRequestForm()
    if form.validate_on_submit():
        email = form.email.data.lower().strip()
        user = User.query.filter_by(email=email).first()
        # Always show same flash to avoid disclosing whether email exists
        flash('若該 Email 已註冊，系統會發送重設密碼信至該信箱。請檢查您的收件匣。', 'info')
        if user:
            token = generate_password_reset_token(user.id)

            frontend = current_app.config.get('FRONTEND_URL')
            
            if frontend:
                # 生產環境 (Render)：手動拼接網址
                # rstrip('/') 是為了避免變成 https://...com//auth (雙斜線)
                reset_url = frontend.rstrip('/') + url_for('auth.reset_password', token=token)
            else:
                # 開發環境 (Localhost)：維持原樣
                reset_url = url_for('auth.reset_password', token=token, _external=True)
            # build external url
            reset_url = url_for('auth.reset_password', token=token, _external=True)
            # send email
            subject = '[家教管理系統] 密碼重設'
            text_body = render_template('email/reset_password.txt', user=user, reset_url=reset_url)
            html_body = render_template('email/reset_password.html', user=user, reset_url=reset_url)
            msg = Message(subject, recipients=[user.email])
            msg.body = text_body
            msg.html = html_body
            mail.send(msg)
        return redirect(url_for('auth.login'))
    return render_template('reset_password_request.html', form=form)



# Reset password via token
@bp.route('/reset_password/<token>', methods=['GET', 'POST'])
def reset_password(token):
    user = verify_password_reset_token(token)
    if not user:
        flash('重設連結無效或已過期', 'warning')
        return redirect(url_for('auth.reset_password_request'))
    form = ResetPasswordForm()
    if form.validate_on_submit():
        user.set_password(form.password.data)
        db.session.commit()
        flash('密碼已更新，請使用新密碼登入', 'success')
        return redirect(url_for('auth.login'))
    return render_template('reset_password.html', form=form)

