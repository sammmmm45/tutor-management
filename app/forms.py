# app/forms.py
from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField, SelectField
from wtforms.validators import DataRequired, Email, EqualTo, Length, Optional

class RegisterForm(FlaskForm):
    email = StringField('Email', validators=[DataRequired(), Email()])
    name = StringField('姓名', validators=[DataRequired(), Length(min=2, max=64)])
    password = PasswordField('密碼', validators=[DataRequired(), Length(min=6)])
    password2 = PasswordField('確認密碼', validators=[DataRequired(), EqualTo('password', message='兩次密碼需相同')])
    role = SelectField('身分', choices=[('parent','家長'), ('student','學生')], validators=[DataRequired()])
    parent_email = StringField('家長 Email（學生註冊時選填）', validators=[Optional(), Email()])
    submit = SubmitField('註冊')

class ProfileForm(FlaskForm):
    name = StringField('姓名', validators=[DataRequired(), Length(min=2, max=64)])
    phone = StringField('電話', validators=[Optional(), Length(max=32)])
    submit = SubmitField('儲存變更')

# app/forms.py (補充)
class ResetPasswordRequestForm(FlaskForm):
    email = StringField('Email', validators=[DataRequired(), Email()])
    submit = SubmitField('發送重設信')

class ResetPasswordForm(FlaskForm):
    password = PasswordField('新密碼', validators=[DataRequired(), Length(min=6)])
    password2 = PasswordField('確認新密碼', validators=[DataRequired(), EqualTo('password')])
    submit = SubmitField('設定新密碼')

