from flask import Blueprint, render_template, request, redirect, url_for, flash 
 
main = Blueprint('main', __name__) 
 
# Sample student data (temporary storage) 
students = { 
    1: {"id": 1, "name": "John Doe", "grade": "A", "attendance": 95, "email": "john@example.com", "department": "Computer Science"}, 
    2: {"id": 2, "name": "Jane Smith", "grade": "B+", "attendance": 88, "email": "jane@example.com", "department": "Engineering"}, 
    3: {"id": 3, "name": "Bob Johnson", "grade": "A-", "attendance": 92, "email": "bob@example.com", "department": "Mathematics"}, 
    4: {"id": 4, "name": "Alice Brown", "grade": "B", "attendance": 85, "email": "alice@example.com", "department": "Physics"}, 
    5: {"id": 5, "name": "Charlie Wilson", "grade": "C+", "attendance": 78, "email": "charlie@example.com", "department": "Biology"} 
} 
next_id = 6 
 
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
    return render_template('students.html', students=students.values()) 
 
# Add Student Form Page (GET) 
@main.route('/student/add', methods=['GET']) 
def add_student_form(): 
    return render_template('add_student.html') 
 
# Add Student Handler (POST) 
@main.route('/student/add', methods=['POST']) 
def add_student(): 
    global next_id 
    # Get form data 
    first_name = request.form.get('first_name') 
    last_name = request.form.get('last_name') 
    email = request.form.get('email') 
    student_id = request.form.get('student_id') 
    grade = request.form.get('grade') 
    attendance = request.form.get('attendance') 
    department = request.form.get('department') 
 
    # Simple validation 
    if not first_name or not last_name or not email: 
        flash('Please fill in all required fields') 
        return redirect(url_for('main.add_student_form')) 
 
    # Create new student 
    new_student = { 
        "id": next_id, 
        "name": f"{first_name} {last_name}", 
        "email": email, 
        "student_id": student_id, 
        "grade": grade, 
        "attendance": int(attendance) if attendance else 0, 
        "department": department 
    } 
 
    # Save to dictionary 
    students[next_id] = new_student 
    next_id += 1 
 
    # Flash success message 
    flash('Student added successfully!') 
    return redirect(url_for('main.students_list')) 
 
# Single Student Page 
@main.route('/student/<int:student_id>') 
def student_profile(student_id): 
    if student_id in students: 
        return render_template('student_detail.html', student=students[student_id], student_id=student_id) 
    else: 
        return "Student not found", 404 
 
# Contact Page (GET and POST) 
@main.route('/contact', methods=['GET', 'POST']) 
def contact(): 
    if request.method == 'POST': 
        # Get form data 
        name = request.form.get('name') 
        email = request.form.get('email') 
        subject = request.form.get('subject') 
        message = request.form.get('message') 
 
        # Validate 
        if name and email and message: 
            # In real app, send email or save to database 
            flash('Thank you for your message! We will respond within 24 hours.') 
        else: 
            flash('Please fill in all required fields.', 'error') 
 
        return redirect(url_for('main.contact')) 
 
    return render_template('contact.html') 
