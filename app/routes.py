from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from app import db
from app.models import Student
from sqlalchemy import or_, and_, func

main = Blueprint('main', __name__)

# Home Page
@main.route('/')
def home():
    return render_template('home.html')

# Dashboard Page with Advanced Stats
@main.route('/dashboard')
def dashboard():
    # Basic stats
    total_students = Student.query.count()
    avg_attendance = db.session.query(func.avg(Student.attendance)).scalar() or 0
    
    # Department distribution
    dept_stats = db.session.query(
        Student.department,
        func.count(Student.id).label('count'),
        func.avg(Student.attendance).label('avg_attendance')
    ).group_by(Student.department).all()
    
    # Grade distribution
    grade_stats = db.session.query(
        Student.grade,
        func.count(Student.id).label('count')
    ).group_by(Student.grade).all()
    
    # Recent students
    recent_students = Student.query.order_by(Student.created_at.desc()).limit(5).all()
    
    # Students needing attention (attendance < 80%)
    at_risk_students = Student.query.filter(Student.attendance < 80).count()
    
    return render_template(
        'dashboard.html',
        total_students=total_students,
        avg_attendance=round(avg_attendance, 1),
        dept_stats=dept_stats,
        grade_stats=grade_stats,
        recent_students=recent_students,
        at_risk_students=at_risk_students
    )

# About Page
@main.route('/about')
def about():
    return render_template('about.html')

# Students List with Search, Filter, Sort, Pagination
@main.route('/students')
@main.route('/students/page/<int:page>')
def students_list(page=1):
    # Get query parameters
    search_query = request.args.get('q', '')
    department_filter = request.args.get('department', '')
    grade_filter = request.args.get('grade', '')
    year_filter = request.args.get('year', '')
    sort_by = request.args.get('sort', 'last_name')
    sort_order = request.args.get('order', 'asc')
    
    # Build query
    query = Student.query
    
    # Apply search
    if search_query:
        query = query.filter(
            or_(
                Student.first_name.ilike(f'%{search_query}%'),
                Student.last_name.ilike(f'%{search_query}%'),
                Student.email.ilike(f'%{search_query}%'),
                Student.student_id.ilike(f'%{search_query}%')
            )
        )
    
    # Apply filters
    if department_filter:
        query = query.filter_by(department=department_filter)
    if grade_filter:
        query = query.filter_by(grade=grade_filter)
    if year_filter:
        query = query.filter_by(enrollment_year=int(year_filter))
    
    # Apply sorting
    if sort_order == 'asc':
        query = query.order_by(getattr(Student, sort_by).asc())
    else:
        query = query.order_by(getattr(Student, sort_by).desc())
    
    # Pagination (10 items per page)
    pagination = query.paginate(page=page, per_page=10, error_out=False)
    students = pagination.items
    
    # Get filter options for dropdowns
    departments = db.session.query(Student.department).distinct().order_by(Student.department).all()
    grades = db.session.query(Student.grade).distinct().order_by(Student.grade).all()
    years = db.session.query(Student.enrollment_year).distinct().order_by(Student.enrollment_year.desc()).all()
    
    return render_template(
        'students_advanced.html',
        students=students,
        pagination=pagination,
        page=page,
        search_query=search_query,
        department_filter=department_filter,
        grade_filter=grade_filter,
        year_filter=year_filter,
        sort_by=sort_by,
        sort_order=sort_order,
        departments=[d[0] for d in departments if d[0]],
        grades=[g[0] for g in grades if g[0]],
        years=[y[0] for y in years if y[0]]
    )

# Add Student Form Page (GET)
@main.route('/student/add', methods=['GET'])
def add_student_form():
    return render_template('add_student.html')

# Add Student Handler (POST)
@main.route('/student/add', methods=['POST'])
def add_student():
    # Get form data
    first_name = request.form.get('first_name')
    last_name = request.form.get('last_name')
    email = request.form.get('email')
    student_id = request.form.get('student_id')
    phone = request.form.get('phone')
    grade = request.form.get('grade')
    attendance = request.form.get('attendance')
    department = request.form.get('department')
    enrollment_year = request.form.get('enrollment_year')
    address = request.form.get('address')
    
    # Validation
    if not first_name or not last_name or not email:
        flash('Please fill in all required fields', 'error')
        return redirect(url_for('main.add_student_form'))
    
    # Check if email already exists
    existing_student = Student.query.filter_by(email=email).first()
    if existing_student:
        flash('Email already registered. Please use a different email.', 'error')
        return redirect(url_for('main.add_student_form'))
    
    # Create new student
    new_student = Student(
        student_id=student_id,
        first_name=first_name,
        last_name=last_name,
        email=email,
        phone=phone,
        grade=grade,
        attendance=int(attendance) if attendance else 100,
        department=department,
        enrollment_year=int(enrollment_year) if enrollment_year else None,
        address=address
    )
    
    # Save to database
    try:
        db.session.add(new_student)
        db.session.commit()
        flash('Student added successfully!')
    except Exception as e:
        db.session.rollback()
        flash('Error adding student. Please try again.', 'error')
    
    return redirect(url_for('main.students_list'))

# Single Student Page
@main.route('/student/<int:student_id>')
def student_profile(student_id):
    student = Student.query.get_or_404(student_id)
    return render_template('student_detail.html', student=student)

# Edit Student Form
@main.route('/student/<int:student_id>/edit', methods=['GET'])
def edit_student_form(student_id):
    student = Student.query.get_or_404(student_id)
    return render_template('edit_student.html', student=student)

# Update Student Handler
@main.route('/student/<int:student_id>/edit', methods=['POST'])
def update_student(student_id):
    student = Student.query.get_or_404(student_id)
    
    # Update fields
    student.first_name = request.form.get('first_name', student.first_name)
    student.last_name = request.form.get('last_name', student.last_name)
    student.email = request.form.get('email', student.email)
    student.phone = request.form.get('phone', student.phone)
    student.grade = request.form.get('grade', student.grade)
    student.attendance = int(request.form.get('attendance', student.attendance))
    student.department = request.form.get('department', student.department)
    student.enrollment_year = int(request.form.get('enrollment_year', student.enrollment_year or 0)) if request.form.get('enrollment_year') else None
    student.address = request.form.get('address', student.address)
    
    try:
        db.session.commit()
        flash('Student updated successfully!')
    except:
        db.session.rollback()
        flash('Error updating student.', 'error')
    
    return redirect(url_for('main.student_profile', student_id=student.id))

# Delete Student
@main.route('/student/<int:student_id>/delete')
def delete_student(student_id):
    student = Student.query.get_or_404(student_id)
    
    try:
        db.session.delete(student)
        db.session.commit()
        flash('Student deleted successfully!')
    except:
        db.session.rollback()
        flash('Error deleting student.', 'error')
    
    return redirect(url_for('main.students_list'))

# Contact Page (GET and POST)
@main.route('/contact', methods=['GET', 'POST'])
def contact():
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        subject = request.form.get('subject')
        message = request.form.get('message')
        
        if name and email and message:
            flash('Thank you for your message! We will respond within 24 hours.')
        else:
            flash('Please fill in all required fields.', 'error')
        
        return redirect(url_for('main.contact'))
    
    return render_template('contact.html')

# API Endpoint for Student Data (JSON)
@main.route('/api/students')
def api_students():
    students = Student.query.all()
    return jsonify([student.to_dict() for student in students])

# API Endpoint for Statistics
@main.route('/api/stats')
def api_stats():
    stats = {
        'total_students': Student.query.count(),
        'avg_attendance': round(db.session.query(func.avg(Student.attendance)).scalar() or 0, 1),
        'by_department': {},
        'by_grade': {}
    }
    
    # Department stats
    dept_stats = db.session.query(
        Student.department, func.count(Student.id)
    ).group_by(Student.department).all()
    for dept, count in dept_stats:
        stats['by_department'][dept] = count
    
    # Grade stats
    grade_stats = db.session.query(
        Student.grade, func.count(Student.id)
    ).group_by(Student.grade).all()
    for grade, count in grade_stats:
        stats['by_grade'][grade] = count
    
    return jsonify(stats)