from flask import Flask 
from flask_sqlalchemy import SQLAlchemy 
from dotenv import load_dotenv 
import os 
 
# Initialize SQLAlchemy 
db = SQLAlchemy() 
 
def create_app(): 
    app = Flask(__name__) 
 
    # Load environment variables 
    load_dotenv() 
 
    # Configuration 
    app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev_key_123') 
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///students.db' 
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False 
 
    # Initialize database with app 
    db.init_app(app) 
 
    # Create tables within app context 
    with app.app_context(): 
        db.create_all() 
 
    # Import and register routes 
    from app.routes import main 
    app.register_blueprint(main) 
 
    return app 
