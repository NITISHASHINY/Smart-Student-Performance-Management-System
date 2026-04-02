from app import create_app, db
from app.models import User
from app import bcrypt

app = create_app()
with app.app_context():
    # Delete existing admin if any issues
    admin = User.query.filter_by(username='admin').first()
    if admin:
        db.session.delete(admin)
        db.session.commit()
        print("✅ Deleted old admin")
    
    # Create fresh admin
    admin = User(
        username='admin',
        email='admin@edutrack.com',
        password_hash=bcrypt.generate_password_hash('admin123').decode('utf-8'),
        first_name='Admin',
        last_name='User',
        role='admin',
        is_active=True
    )
    db.session.add(admin)
    db.session.commit()
    print("✅ Fresh admin created!")
    print("="*50)
    print("Username: admin")
    print("Password: admin123")
    print("Role: admin")
    print("="*50)