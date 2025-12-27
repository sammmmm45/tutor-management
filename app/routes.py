# app/routes.py
from flask import Blueprint, render_template
from flask import session, jsonify
from flask_login import current_user, login_required
from flask import redirect, url_for, flash, request
from . import db
from .forms import ProfileForm  # C 部分需要，先建立 forms.py


bp = Blueprint('main', __name__, template_folder='templates', static_folder='static')

@bp.route('/')
def index():
    return render_template('index.html')

@bp.route('/courses')
def courses():
    # 未連結資料庫前先顯示範例內容
    sample_courses = [
        {'id': 1, 'student': '學生A', 'teacher': '老師甲', 'start': '2025-01-02 10:00', 'end': '2025-01-02 11:00'},
        {'id': 2, 'student': '學生B', 'teacher': '老師乙', 'start': '2025-01-03 14:00', 'end': '2025-01-03 15:30'},
    ]
    return render_template('courses.html', courses=sample_courses)

@bp.route('/checkin')
def checkin():
    # 簡單簽到頁面（之後會接 QR token 與 API）
    return render_template('checkin.html')

@bp.route('/billing')
def billing():
    # 範例帳單清單
    sample_bills = [
        {'id': 1, 'student': '學生A', 'date': '2025-01-02', 'hours': 1.0, 'amount': 600},
        {'id': 2, 'student': '學生B', 'date': '2025-01-03', 'hours': 1.5, 'amount': 900},
    ]
    return render_template('billing.html', bills=sample_bills)


#debug用
# 若你的 main blueprint 變數名稱不是 bp，請相應調整
@bp.route('/_debug_session')
def _debug_session():
    data = {
        'session_keys': list(session.keys()),
        'session': {k: session.get(k) for k in session.keys()},
        'is_authenticated': bool(current_user.is_authenticated),
        'current_user_id': current_user.get_id(),
        'current_user_role': getattr(current_user, 'role', None),
        'current_user_name': getattr(current_user, 'name', None),
    }
    return jsonify(data)


# app/routes.py（新增測試路由）
from flask import session, redirect, url_for
from flask_login import logout_user

@bp.route('/_force_logout')
def _force_logout():
    logout_user()
    session.clear()
    return redirect(url_for('main.index'))

# B: 只讀個人資料
@bp.route('/profile')
@login_required
def profile():
    # current_user 為 flask-login 提供的 User 物件
    # 你可以在 template 中直接使用 current_user
    return render_template('profile_view.html', user=current_user)

# C: 編輯個人資料（GET 顯示、POST 儲存）
@bp.route('/profile/edit', methods=['GET', 'POST'])
@login_required
def profile_edit():
    form = ProfileForm(obj=current_user)  # 以 current_user 預填表單
    if form.validate_on_submit():
        # 更新使用者可編輯的欄位，例如 name、phone
        current_user.name = form.name.data.strip()
        current_user.phone = form.phone.data.strip() if form.phone.data else None
        db.session.commit()
        flash('已更新個人資料', 'success')
        return redirect(url_for('main.profile'))
    # 若 GET 或驗證失敗，呈現表單
    return render_template('profile_edit.html', form=form, user=current_user)
