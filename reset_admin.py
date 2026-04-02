from app import create_app, db
from app.models import User
from app import bcrypt

app = create_app()
with app.app_context():
    # Find admin user
    admin = User.query.filter_by(username='admin').first()
    
    if admin:
        # Reset password to a simple one
        admin.password_hash = bcrypt.generate_password_hash('admin123').decode('utf-8')
        db.session.commit()
        print("="*50)
        print("✅ ADMIN PASSWORD RESET SUCCESSFUL!")
        print("="*50)
        print(f"Username: {admin.username}")
        print(f"New Password: admin123")
        print(f"Role: {admin.role}")
        print(f"Email: {admin.email}")
    else:
        print("❌ Admin user not found! Creating new admin...")
        # Create admin if doesn't exist
        admin = User(
            username='admin',
            email='admin@edutrack.com',
            password_hash=bcrypt.generate_password_hash('admin123').decode('utf-8'),
            first_name='Admin',
            last_name='User',
            role='admin'
        )
        db.session.add(admin)
        db.session.commit()
        print("="*50)
        print("✅ NEW ADMIN CREATED!")
        print("="*50)
        print("Username: admin")
        print("Password: admin123")