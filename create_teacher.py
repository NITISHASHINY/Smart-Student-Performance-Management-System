from app import create_app, db
from app.models import User
from app import bcrypt

app = create_app()
with app.app_context():
    # Check if teacher already exists
    teacher = User.query.filter_by(username='teacher').first()
    if teacher:
        print(f"Teacher already exists: {teacher.username} (role: {teacher.role})")
    else:
        teacher = User(
            username='teacher',
            email='teacher@edutrack.com',
            password_hash=bcrypt.generate_password_hash('teacher123').decode('utf-8'),
            first_name='John',
            last_name='Teacher',
            role='teacher',
            is_active=True
        )
        db.session.add(teacher)
        db.session.commit()
        print("="*50)
        print("✅ TEACHER CREATED!")
        print("="*50)
        print("Username: teacher")
        print("Password: teacher123")
        print("Role: teacher")