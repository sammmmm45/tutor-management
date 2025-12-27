from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import UserMixin
from . import db, login

# ParentStudent 關聯表
parent_student = db.Table(
    'parent_student',
    db.Column('parent_id', db.Integer, db.ForeignKey('user.id'), primary_key=True),
    db.Column('student_id', db.Integer, db.ForeignKey('student.id'), primary_key=True)
)

class User(UserMixin, db.Model):
    @property
    def role_name(self):
        mapping = {
            'admin': '管理員',
            'teacher': '老師',
            'parent': '家長',
            'student': '學生'
        }
        # 這裡加個防呆：如果 self.role 是 None，就回傳 '未設定'
        return mapping.get(self.role, self.role or '未設定')
    __tablename__ = 'user'
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(128))
    role = db.Column(db.String(20), nullable=False)  # 'admin' (家教老師), 'parent', 'student'
    name = db.Column(db.String(64))
    phone = db.Column(db.String(32))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # 若 user 是 Teacher，可建立關聯（one-to-one）
    teacher = db.relationship('Teacher', uselist=False, back_populates='user')
    student_profile = db.relationship('Student', uselist=False, back_populates='user')

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def __repr__(self):
        return f'<User {self.email} ({self.role})>'
@login.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


class Student(db.Model):
    __tablename__ = 'student'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    grade = db.Column(db.String(32))
    notes = db.Column(db.Text)

    user = db.relationship('User', back_populates='student_profile')
    parents = db.relationship('User', secondary=parent_student,
                              primaryjoin=(parent_student.c.student_id == id),
                              secondaryjoin=(parent_student.c.parent_id == User.id),
                              backref=db.backref('children', lazy='dynamic'))

    courses = db.relationship('Course', back_populates='student')
    attendances = db.relationship('Attendance', back_populates='student')

    def __repr__(self):
        return f'<Student {self.user.name}>'


class Teacher(db.Model):
    __tablename__ = 'teacher'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    subjects = db.Column(db.String(128))
    notes = db.Column(db.Text)
    rate_per_hour = db.Column(db.Float, default=0.0)

    user = db.relationship('User', back_populates='teacher')
    courses = db.relationship('Course', back_populates='teacher')

    def __repr__(self):
        return f'<Teacher {self.user.name}>'


class Course(db.Model):
    __tablename__ = 'course'
    id = db.Column(db.Integer, primary_key=True)
    teacher_id = db.Column(db.Integer, db.ForeignKey('teacher.id'), nullable=False)
    student_id = db.Column(db.Integer, db.ForeignKey('student.id'), nullable=False)
    start_datetime = db.Column(db.DateTime, nullable=False)
    end_datetime = db.Column(db.DateTime, nullable=False)
    location = db.Column(db.String(128))
    recurring_rule = db.Column(db.String(128))  # 簡易字串，未來可用 rrule

    teacher = db.relationship('Teacher', back_populates='courses')
    student = db.relationship('Student', back_populates='courses')
    attendances = db.relationship('Attendance', back_populates='course')
    progress_reports = db.relationship('ProgressReport', back_populates='course')

    def __repr__(self):
        return f'<Course {self.id} {self.start_datetime} - {self.end_datetime}>'


class Attendance(db.Model):
    __tablename__ = 'attendance'
    id = db.Column(db.Integer, primary_key=True)
    course_id = db.Column(db.Integer, db.ForeignKey('course.id'), nullable=False)
    student_id = db.Column(db.Integer, db.ForeignKey('student.id'), nullable=False)
    checkin_time = db.Column(db.DateTime, default=datetime.utcnow)
    status = db.Column(db.String(20), default='present')  # 'present'/'absent'
    hours = db.Column(db.Float, default=0.0)

    course = db.relationship('Course', back_populates='attendances')
    student = db.relationship('Student', back_populates='attendances')

    def __repr__(self):
        return f'<Attendance course={self.course_id} student={self.student_id}>'


class ProgressReport(db.Model):
    __tablename__ = 'progress_report'
    id = db.Column(db.Integer, primary_key=True)
    course_id = db.Column(db.Integer, db.ForeignKey('course.id'), nullable=False)
    teacher_id = db.Column(db.Integer, db.ForeignKey('teacher.id'), nullable=False)
    student_id = db.Column(db.Integer, db.ForeignKey('student.id'), nullable=False)
    summary = db.Column(db.Text)
    materials_used = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    visible_to_parent = db.Column(db.Boolean, default=True)

    course = db.relationship('Course', back_populates='progress_reports')

    def __repr__(self):
        return f'<ProgressReport {self.id} course={self.course_id}>'


class BillingItem(db.Model):
    __tablename__ = 'billing_item'
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('student.id'), nullable=False)
    teacher_id = db.Column(db.Integer, db.ForeignKey('teacher.id'), nullable=False)
    course_id = db.Column(db.Integer, db.ForeignKey('course.id'), nullable=True)
    date = db.Column(db.DateTime, default=datetime.utcnow)
    hours = db.Column(db.Float, default=0.0)
    rate_per_hour = db.Column(db.Float, default=0.0)
    amount = db.Column(db.Float, default=0.0)
    status = db.Column(db.String(20), default='unpaid')  # 'unpaid'/'paid'

    def __repr__(self):
        return f'<BillingItem {self.id} amount={self.amount} status={self.status}>'


class Notification(db.Model):
    __tablename__ = 'notification'
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(128))
    content = db.Column(db.Text)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=True)  # null 表示廣播
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    read_flag = db.Column(db.Boolean, default=False)
