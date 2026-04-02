from app import create_app, db
from app.models import User
from app import bcrypt

app = create_app()
with app.app_context():
    admin = User.query.filter_by(username='admin').first()
    if admin:
        admin.password_hash = bcrypt.generate_password_hash('Admin@123').decode('utf-8')
        db.session.commit()
        print('✅ Password changed to: Admin@123')
        print(f'Username: {admin.username}')
        print(f'Role: {admin.role}')
    else:
        print('❌ Admin user not found!')