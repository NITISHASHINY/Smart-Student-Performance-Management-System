from flask import Blueprint 
 
main = Blueprint('main', __name__) 
 
# Home Page 
@main.route('/') 
def home(): 
    return "Home Page - Day 2 Working!" 
 
# Dashboard Page 
@main.route('/dashboard') 
def dashboard(): 
    return "Dashboard Page" 
 
# About Page 
@main.route('/about') 
def about(): 
    return "About Page" 
 
# Students List Page 
@main.route('/students') 
def students_list(): 
    students = [ 
        {"id": 1, "name": "John Doe", "grade": "A"}, 
        {"id": 2, "name": "Jane Smith", "grade": "B+"}, 
        {"id": 3, "name": "Bob Johnson", "grade": "A-"} 
    ] 
 
    html = "^<h1^>All Students^</h1^>" 
    html += "^<ul^>" 
 
    for student in students: 
        html += f"^<li^>^<a href='/student/{student['id']}'^>{student['name']}^</a^> - Grade: {student['grade']}^</li^>" 
 
    html += "^</ul^>" 
    html += "^<p^>^<a href='/'^>Back to Home^</a^>^</p^>" 
 
    return html 
 
# Students List Page 
@main.route('/students') 
def students_list(): 
    students = [ 
        {"id": 1, "name": "John Doe", "grade": "A"}, 
        {"id": 2, "name": "Jane Smith", "grade": "B+"}, 
        {"id": 3, "name": "Bob Johnson", "grade": "A-"} 
    ] 
 
    html = "^<h1^>All Students^</h1^>" 
    html += "^<ul^>" 
 
    for student in students: 
        html += f"^<li^>^<a href='/student/{student['id']}'^>{student['name']}^</a^> - Grade: {student['grade']}^</li^>" 
 
    html += "^</ul^>" 
    html += "^<p^>^<a href='/'^>Back to Home^</a^>^</p^>" 
 
    return html 
 
# Single Student Profile 
@main.route('/student/<int:student_id>') 
def student_profile(student_id): 
    students = { 
        1: {"name": "John Doe", "grade": "A", "attendance": 95}, 
        2: {"name": "Jane Smith", "grade": "B+", "attendance": 88}, 
        3: {"name": "Bob Johnson", "grade": "A-", "attendance": 92} 
    } 
 
    if student_id in students: 
        student = students[student_id] 
        html = f"^<h1^>{student['name']}'s Profile^</h1^>" 
        html += f"^<p^>^<strong^>ID:^</strong^> {student_id}^</p^>" 
        html += f"^<p^>^<strong^>Grade:^</strong^> {student['grade']}^</p^>" 
        html += f"^<p^>^<strong^>Attendance:^</strong^> {student['attendance']}%^</p^>" 
        html += "^<p^>^<a href='/students'^>Back to Students List^</a^>^</p^>" 
    else: 
        html = "^<h1^>Student Not Found^</h1^>" 
        html += f"^<p^>No student with ID {student_id}^</p^>" 
        html += "^<p^>^<a href='/students'^>Back to Students List^</a^>^</p^>" 
 
    return html 
 
# Contact Page 
@main.route('/contact') 
def contact(): 
    return "^<h1^>Contact Us^</h1^>^<p^>Email: admin@studentsystem.com^</p^>^<p^>^<a href='/'^>Back to Home^</a^>^</p^>" 
