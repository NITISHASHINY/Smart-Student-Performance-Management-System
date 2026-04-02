from app import create_app, db
from app.models import User
from app import bcrypt

app = create_app()
with app.app_context():
    admin = User.query.filter_by(username='admin').first()
    if admin:
        admin.password_hash = bcrypt.generate_password_hash('admin123').decode('utf-8')
        db.session.commit()
        print("✅ Admin password reset to: admin123")
    else:
        print("❌ Admin not found!")