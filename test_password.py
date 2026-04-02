from app import create_app, db
from app.models import User
from app import bcrypt

app = create_app()
with app.app_context():
    admin = User.query.filter_by(username='admin').first()
    
    if admin:
        print(f"✅ Admin found: {admin.username}")
        print(f"Role: {admin.role}")
        print(f"Active: {admin.is_active}")
        print(f"Password hash: {admin.password_hash[:50]}...")
        
        # Test the password
        test1 = bcrypt.check_password_hash(admin.password_hash, 'admin123')
        print(f"\n🔑 Testing 'admin123': {test1}")
        
        # Also try common variations
        test2 = bcrypt.check_password_hash(admin.password_hash, 'Admin123')
        print(f"🔑 Testing 'Admin123': {test2}")
        
        test3 = bcrypt.check_password_hash(admin.password_hash, 'password')
        print(f"🔑 Testing 'password': {test3}")
        
        if not test1:
            print("\n❌ Password doesn't match! Let's reset it...")
            
            # Reset password
            admin.password_hash = bcrypt.generate_password_hash('admin123').decode('utf-8')
            db.session.commit()
            print("✅ Password reset to: admin123")
            
            # Verify new password
            verify = bcrypt.check_password_hash(admin.password_hash, 'admin123')
            print(f"✅ New password works: {verify}")
    else:
        print("❌ Admin not found!")