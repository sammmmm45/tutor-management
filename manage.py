from app import create_app, db
from app.models import User, Student, Teacher, Course, Attendance, ProgressReport, BillingItem, Notification
from dotenv import load_dotenv
load_dotenv()  # 會自動讀取根目錄的 .env

app = create_app()

@app.shell_context_processor
def make_shell_context():
    return {
        'db': db,
        'User': User,
        'Student': Student,
        'Teacher': Teacher,
        'Course': Course,
        'Attendance': Attendance,
        'ProgressReport': ProgressReport,
        'BillingItem': BillingItem,
        'Notification': Notification
    }
