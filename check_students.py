from app import create_app, db
from app.models import Student

app = create_app()
with app.app_context():
    students = Student.query.all()
    print("="*50)
    print("STUDENTS IN DATABASE")
    print("="*50)
    for s in students:
        print(f"ID: {s.id} | Name: {s.full_name} | Attendance: {s.attendance}% | Dept: {s.department}")
    print("="*50)
    print(f"Total students: {len(students)}")