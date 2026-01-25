from flask import Blueprint 
 
main = Blueprint('main', __name__) 
 
# Home Page 
@main.route('/') 
def home(): 
    return "^<h1^>Smart Student System^</h1^>^<p^>^<a href='/dashboard'^>Go to Dashboard^</a^>^</p^>" 
 
# Dashboard Page 
@main.route('/dashboard') 
def dashboard(): 
    return "^<h1^>Dashboard^</h1^>^<p^>Welcome to Dashboard^</p^>" 
 
# About Page 
@main.route('/about') 
def about_page(): 
    return "^<h1^>About^</h1^>^<p^>About our system^</p^>" 
 
# Students List Page 
@main.route('/students') 
def students_page(): 
    return "^<h1^>Students^</h1^>^<p^>Students list^</p^>" 
 
# Single Student Page 
@main.route('/student/<int:student_id>') 
def student_page(student_id): 
    return f"^<h1^>Student {student_id}^</h1^>" 
 
# Contact Page 
@main.route('/contact') 
def contact_page(): 
    return "^<h1^>Contact^</h1^>" 
