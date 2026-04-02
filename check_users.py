from app import create_app, db
from app.models import User

app = create_app()
with app.app_context():
    users = User.query.all()
    print("="*50)
    print("USERS IN DATABASE")
    print("="*50)
    for u in users:
        print(f"Username: {u.username} | Role: {u.role} | Active: {u.is_active}")
    print("="*50)
    print(f"Total users: {len(users)}")