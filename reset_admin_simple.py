from app import create_app, db
from app.models import User
from app import bcrypt

app = create_app()
with app.app_context():
    # Check if admin exists
    admin = User.query.filter_by(username='admin').first()
    
    if admin:
        print(f"✅ Found admin: {admin.username}")
        print(f"   Current role: {admin.role}")
        print(f"   Current active: {admin.is_active}")
        
        # Force reset everything
        admin.role = 'admin'
        admin.is_active = True
        admin.password_hash = bcrypt.generate_password_hash('admin123').decode('utf-8')
        db.session.commit()
        
        print("\n✅ Admin RESET COMPLETE!")
        print("="*50)
        print("Username: admin")
        print("Password: admin123")
        print("Role: admin")
        print("="*50)
    else:
        print("❌ Admin not found! Creating new...")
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
        print("✅ New admin created!")