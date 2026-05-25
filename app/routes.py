from flask import Blueprint, render_template 
 
main = Blueprint('main', __name__) 
 
# Home Page 
@main.route('/') 
def home(): 
    return render_template('home.html') 
 
# Dashboard Page 
@main.route('/dashboard') 
def dashboard(): 
    return render_template('dashboard.html') 
 
# About Page 
@main.route('/about') 
def about(): 
    return render_template('about.html') 
 
# Students List Page 
@main.route('/students') 
def students_list(): 
    students = [ 
        {"id": 1, "name": "John Doe", "grade": "A", "email": "john@example.com"}, 
        {"id": 2, "name": "Jane Smith", "grade": "B+", "email": "jane@example.com"}, 
        {"id": 3, "name": "Bob Johnson", "grade": "A-", "email": "bob@example.com"}, 
        {"id": 4, "name": "Alice Brown", "grade": "B", "email": "alice@example.com"}, 
        {"id": 5, "name": "Charlie Wilson", "grade": "C+", "email": "charlie@example.com"} 
    ] 
    return render_template('students.html', students=students) 
 
# Single Student Page 
@main.route('/student/<int:student_id>') 
def student_profile(student_id): 
    students = { 
        1: {"name": "John Doe", "grade": "A", "attendance": 95, "subjects": ["Math", "Science"], "email": "john@example.com"}, 
        2: {"name": "Jane Smith", "grade": "B+", "attendance": 88, "subjects": ["English", "History"], "email": "jane@example.com"}, 
        3: {"name": "Bob Johnson", "grade": "A-", "attendance": 92, "subjects": ["Physics", "Chemistry"], "email": "bob@example.com"}, 
        4: {"name": "Alice Brown", "grade": "B", "attendance": 85, "subjects": ["Biology", "Math"], "email": "alice@example.com"}, 
        5: {"name": "Charlie Wilson", "grade": "C+", "attendance": 78, "subjects": ["Art", "Music"], "email": "charlie@example.com"} 
    } 
 
    if student_id in students: 
        student = students[student_id] 
        return render_template('student_detail.html', student=student, student_id=student_id) 
    else: 
        return "Student not found", 404 
 
# Contact Page 
@main.route('/contact') 
def contact(): 
    return render_template('contact.html') 
