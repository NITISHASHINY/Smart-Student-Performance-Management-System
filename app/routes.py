from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify, make_response
from app.ml.model_loader import get_model_loader
import json
from flask_login import login_user, logout_user, login_required, current_user
from app import db, bcrypt
from app.models import Student, SearchHistory, SavedSearch, User
from sqlalchemy import or_, and_, func
from datetime import datetime, date, timedelta
import csv
import io
from collections import defaultdict

main = Blueprint('main', __name__)

# ==================== PUBLIC ROUTES ====================

@main.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        # Redirect based on role
        if current_user.role == 'admin':
            return redirect(url_for('main.admin_dashboard'))
        elif current_user.role == 'teacher':
            return redirect(url_for('main.faculty_dashboard'))
        else:
            return redirect(url_for('main.home'))
    
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        remember = True if request.form.get('remember') else False
        
        user = User.query.filter_by(username=username).first()
        
        if not user or not bcrypt.check_password_hash(user.password_hash, password):
            flash('Invalid username or password', 'error')
            return redirect(url_for('main.login'))
        
        if not user.is_active:
            flash('Your account has been deactivated. Please contact administrator.', 'error')
            return redirect(url_for('main.login'))
        
        user.last_login = datetime.utcnow()
        db.session.commit()
        
        login_user(user, remember=remember)
        flash(f'Welcome back, {user.full_name}!', 'success')
        
        next_page = request.args.get('next')
        if next_page:
            return redirect(next_page)
        
        # Redirect based on role
        if user.role == 'admin':
            return redirect(url_for('main.admin_dashboard'))
        elif user.role == 'teacher':
            return redirect(url_for('main.faculty_dashboard'))
        else:
            return redirect(url_for('main.home'))
    
    return render_template('login.html')
# Home Page
@main.route('/')
def home():
    if current_user.is_authenticated:
        return render_template('home.html')
    return redirect(url_for('main.login'))

# About Page
@main.route('/about')
def about():
    return render_template('about.html')

# Contact Page
@main.route('/contact', methods=['GET', 'POST'])
def contact():
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        subject = request.form.get('subject')
        message = request.form.get('message')
        
        if name and email and message:
            flash('Thank you for your message! We will respond within 24 hours.', 'success')
        else:
            flash('Please fill in all required fields.', 'error')
        
        return redirect(url_for('main.contact'))
    
    return render_template('contact.html')

# Register Page
@main.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect('/')
    
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        first_name = request.form.get('first_name')
        last_name = request.form.get('last_name')
        
        # Validation
        if len(password) < 6:
            flash('Password must be at least 6 characters long.', 'error')
            return redirect(url_for('main.register'))
        
        # Check if user exists
        user_exists = User.query.filter_by(username=username).first()
        email_exists = User.query.filter_by(email=email).first()
        
        if user_exists:
            flash('Username already exists', 'error')
            return redirect(url_for('main.register'))
        
        if email_exists:
            flash('Email already registered', 'error')
            return redirect(url_for('main.register'))
        
        # Create new user
        hashed_password = bcrypt.generate_password_hash(password).decode('utf-8')
        
        new_user = User(
            username=username,
            email=email,
            password_hash=hashed_password,
            first_name=first_name,
            last_name=last_name,
            role='staff'  # Default role
        )
        
        db.session.add(new_user)
        db.session.commit()
        
        flash('Registration successful! Please log in.', 'success')
        return redirect(url_for('main.login'))
    
    return render_template('register.html')

# Logout
@main.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out.', 'info')
    return redirect(url_for('main.login'))

# Profile Page
@main.route('/profile')
@login_required
def profile():
    return render_template('profile.html', user=current_user)

# Update Profile
@main.route('/profile/update', methods=['POST'])
@login_required
def update_profile():
    user = current_user
    
    user.first_name = request.form.get('first_name', user.first_name)
    user.last_name = request.form.get('last_name', user.last_name)
    
    # Password change
    current_password = request.form.get('current_password')
    new_password = request.form.get('new_password')
    confirm_password = request.form.get('confirm_password')
    
    if current_password and new_password and confirm_password:
        if not bcrypt.check_password_hash(user.password_hash, current_password):
            flash('Current password is incorrect.', 'error')
            return redirect(url_for('main.profile'))
        
        if new_password != confirm_password:
            flash('New passwords do not match.', 'error')
            return redirect(url_for('main.profile'))
        
        if len(new_password) < 6:
            flash('Password must be at least 6 characters long.', 'error')
            return redirect(url_for('main.profile'))
        
        user.password_hash = bcrypt.generate_password_hash(new_password).decode('utf-8')
        flash('Password updated successfully!', 'success')
    
    db.session.commit()
    flash('Profile updated successfully!', 'success')
    return redirect(url_for('main.profile'))

# Admin Dashboard
@main.route('/admin')
@login_required
def admin_dashboard():
    if current_user.role != 'admin':
        flash('You do not have permission to access this page.', 'error')
        return redirect(url_for('main.home'))
    
    users = User.query.all()
    return render_template('admin_dashboard.html', users=users)

# Update User Role (Admin only)
@main.route('/admin/user/<int:user_id>/role', methods=['POST'])
@login_required
def update_user_role(user_id):
    if current_user.role != 'admin':
        flash('Permission denied', 'error')
        return redirect(url_for('main.home'))
    
    user = User.query.get_or_404(user_id)
    new_role = request.form.get('role')
    
    if new_role in ['admin', 'teacher', 'staff']:
        user.role = new_role
        db.session.commit()
        flash(f'Updated {user.username}\'s role to {new_role}', 'success')
    
    return redirect(url_for('main.admin_dashboard'))

@main.route('/faculty-dashboard')
@login_required
def faculty_dashboard():
    """Faculty dashboard - only for teachers"""
    if current_user.role != 'teacher':
        flash('Access denied. This page is for faculty only.', 'error')
        return redirect(url_for('main.home'))
    
    # Get students in teacher's department (assuming teacher has a department field)
    # For now, we'll show all students but can filter by teacher's department later
    dept = getattr(current_user, 'department', None)
    
    if dept:
        students = Student.query.filter_by(department=dept).all()
        dept_students = len(students)
        recent_students = Student.query.filter_by(department=dept).order_by(Student.created_at.desc()).limit(5).all()
        avg_attendance = db.session.query(func.avg(Student.attendance)).filter_by(department=dept).scalar() or 0
        at_risk_count = Student.query.filter_by(department=dept).filter(Student.attendance < 75).count()
        top_performers = Student.query.filter_by(department=dept).filter(Student.grade.in_(['A', 'A-'])).count()
    else:
        # Fallback to all students
        students = Student.query.all()
        dept_students = len(students)
        recent_students = Student.query.order_by(Student.created_at.desc()).limit(5).all()
        avg_attendance = db.session.query(func.avg(Student.attendance)).scalar() or 0
        at_risk_count = Student.query.filter(Student.attendance < 75).count()
        top_performers = Student.query.filter(Student.grade.in_(['A', 'A-'])).count()
    
    return render_template('faculty_dashboard.html',
                         dept_students=dept_students,
                         recent_students=recent_students,
                         avg_attendance=round(avg_attendance, 1),
                         at_risk_count=at_risk_count,
                         top_performers=top_performers)

# Toggle User Status (Admin only)
@main.route('/admin/user/<int:user_id>/toggle')
@login_required
def toggle_user_status(user_id):
    if current_user.role != 'admin':
        flash('Permission denied', 'error')
        return redirect(url_for('main.home'))
    
    user = User.query.get_or_404(user_id)
    user.is_active = not user.is_active
    db.session.commit()
    
    status = 'activated' if user.is_active else 'deactivated'
    flash(f'User {user.username} {status}', 'success')
    
    return redirect(url_for('main.admin_dashboard'))

# ==================== SEARCH ROUTES ====================

# Advanced Search
@main.route('/search/advanced', methods=['GET'])
@login_required
def advanced_search():
    departments = db.session.query(Student.department).distinct().order_by(Student.department).all()
    grades = db.session.query(Student.grade).distinct().order_by(Student.grade).all()
    
    search_history = SearchHistory.query.order_by(SearchHistory.created_at.desc()).limit(10).all()
    saved_searches = SavedSearch.query.order_by(SavedSearch.created_at.desc()).all()
    
    query = Student.query
    filters_applied = False
    
    q = request.args.get('q', '')
    department = request.args.get('department', '')
    grade = request.args.get('grade', '')
    status = request.args.get('status', '')
    attendance_min = request.args.get('attendance_min', '')
    attendance_max = request.args.get('attendance_max', '')
    
    if q:
        query = query.filter(
            or_(
                Student.first_name.ilike(f'%{q}%'),
                Student.last_name.ilike(f'%{q}%'),
                Student.email.ilike(f'%{q}%')
            )
        )
        filters_applied = True
    
    if department:
        query = query.filter_by(department=department)
        filters_applied = True
    
    if grade:
        query = query.filter_by(grade=grade)
        filters_applied = True
    
    if status:
        query = query.filter_by(status=status)
        filters_applied = True
    
    if attendance_min:
        query = query.filter(Student.attendance >= int(attendance_min))
        filters_applied = True
    
    if attendance_max:
        query = query.filter(Student.attendance <= int(attendance_max))
        filters_applied = True
    
    results = query.all() if filters_applied else []
    
    return render_template('advanced_search.html',
                         departments=[d[0] for d in departments if d[0]],
                         grades=[g[0] for g in grades if g[0]],
                         search_history=search_history,
                         saved_searches=saved_searches,
                         results=results if filters_applied else None)

# Save search
@main.route('/search/save', methods=['POST'])
@login_required
def save_search():
    name = request.form.get('search_name')
    description = request.form.get('search_description')
    
    # Get current filters from request.args (passed as hidden fields)
    filters = {}
    for key, value in request.args.items():
        if value:
            filters[key] = value
    
    saved_search = SavedSearch(
        name=name,
        description=description,
        search_query=request.args.get('q', ''),
        filters=json.dumps(filters) if filters else None
    )
    
    db.session.add(saved_search)
    db.session.commit()
    
    flash(f'Search "{name}" saved successfully!', 'success')
    return redirect(url_for('main.advanced_search', **request.args))

# Load saved search
@main.route('/search/load/<int:search_id>')
@login_required
def load_saved_search(search_id):
    saved = SavedSearch.query.get_or_404(search_id)
    
    if saved.filters:
        filters = json.loads(saved.filters)
        return redirect(url_for('main.advanced_search', **filters))
    else:
        return redirect(url_for('main.advanced_search', q=saved.search_query))

# Delete saved search
@main.route('/search/delete/<int:search_id>')
@login_required
def delete_saved_search(search_id):
    saved = SavedSearch.query.get_or_404(search_id)
    db.session.delete(saved)
    db.session.commit()
    flash('Saved search deleted', 'success')
    return redirect(url_for('main.advanced_search'))

# ==================== PROTECTED ROUTES ====================

# Dashboard Page
@main.route('/dashboard')
@login_required
def dashboard():
    total_students = Student.query.count()
    avg_attendance = db.session.query(func.avg(Student.attendance)).scalar() or 0
    
    dept_stats = db.session.query(
        Student.department,
        func.count(Student.id).label('count'),
        func.avg(Student.attendance).label('avg_attendance')
    ).group_by(Student.department).all()
    
    grade_stats = db.session.query(
        Student.grade,
        func.count(Student.id).label('count')
    ).group_by(Student.grade).all()
    
    recent_students = Student.query.order_by(Student.created_at.desc()).limit(5).all()
    at_risk_students = Student.query.filter(Student.attendance < 80).count()
    
    return render_template('dashboard.html',
                         total_students=total_students,
                         avg_attendance=round(avg_attendance, 1),
                         dept_stats=dept_stats,
                         grade_stats=grade_stats,
                         recent_students=recent_students,
                         at_risk_students=at_risk_students)

# Students List
@main.route('/students')
@main.route('/students/page/<int:page>')
@login_required
def students_list(page=1):
    search_query = request.args.get('q', '')
    department_filter = request.args.get('department', '')
    grade_filter = request.args.get('grade', '')
    year_filter = request.args.get('year', '')
    sort_by = request.args.get('sort', 'last_name')
    sort_order = request.args.get('order', 'asc')
    
    query = Student.query
    
    if search_query:
        query = query.filter(
            or_(
                Student.first_name.ilike(f'%{search_query}%'),
                Student.last_name.ilike(f'%{search_query}%'),
                Student.email.ilike(f'%{search_query}%'),
                Student.student_id.ilike(f'%{search_query}%')
            )
        )
    
    if department_filter:
        query = query.filter_by(department=department_filter)
    if grade_filter:
        query = query.filter_by(grade=grade_filter)
    if year_filter:
        query = query.filter_by(enrollment_year=int(year_filter))
    
    if sort_order == 'asc':
        query = query.order_by(getattr(Student, sort_by).asc())
    else:
        query = query.order_by(getattr(Student, sort_by).desc())
    
    pagination = query.paginate(page=page, per_page=10, error_out=False)
    students = pagination.items
    
    departments = db.session.query(Student.department).distinct().order_by(Student.department).all()
    grades = db.session.query(Student.grade).distinct().order_by(Student.grade).all()
    years = db.session.query(Student.enrollment_year).distinct().order_by(Student.enrollment_year.desc()).all()
    
    return render_template('students_advanced.html',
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
                         years=[y[0] for y in years if y[0]])

# Add Student Form
@main.route('/student/add', methods=['GET'])
@login_required
def add_student_form():
    if not current_user.can_edit():
        flash('You do not have permission to add students.', 'error')
        return redirect(url_for('main.students_list'))
    return render_template('add_student.html')

# Add Student Handler
@main.route('/student/add', methods=['POST'])
@login_required
def add_student():
    if not current_user.can_edit():
        flash('You do not have permission to add students.', 'error')
        return redirect(url_for('main.students_list'))
    
    first_name = request.form.get('first_name')
    last_name = request.form.get('last_name')
    email = request.form.get('email')
    grade = request.form.get('grade')
    
    if not first_name or not last_name or not email or not grade:
        flash('Please fill in all required fields', 'error')
        return redirect(url_for('main.add_student_form'))
    
    existing_student = Student.query.filter_by(email=email).first()
    if existing_student:
        flash('Email already registered.', 'error')
        return redirect(url_for('main.add_student_form'))
    
    new_student = Student(
        first_name=first_name,
        last_name=last_name,
        email=email,
        grade=grade,
        attendance=int(request.form.get('attendance')) if request.form.get('attendance') else 100,
        department=request.form.get('department'),
        enrollment_year=int(request.form.get('enrollment_year')) if request.form.get('enrollment_year') else None
    )
    
    try:
        db.session.add(new_student)
        db.session.commit()
        flash('Student added successfully!', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Error adding student: {str(e)}', 'error')
    
    return redirect(url_for('main.students_list'))

# Student Profile
@main.route('/student/<int:student_id>')
@login_required
def student_profile(student_id):
    student = Student.query.get_or_404(student_id)
    return render_template('student_detail.html', student=student)

# Edit Student
@main.route('/student/<int:student_id>/edit', methods=['GET'])
@login_required
def edit_student_form(student_id):
    if not current_user.can_edit():
        flash('You do not have permission to edit students.', 'error')
        return redirect(url_for('main.student_profile', student_id=student_id))
    
    student = Student.query.get_or_404(student_id)
    return render_template('edit_student.html', student=student)

# Update Student
@main.route('/student/<int:student_id>/edit', methods=['POST'])
@login_required
def update_student(student_id):
    if not current_user.can_edit():
        flash('You do not have permission to edit students.', 'error')
        return redirect(url_for('main.student_profile', student_id=student_id))
    
    student = Student.query.get_or_404(student_id)
    
    student.first_name = request.form.get('first_name', student.first_name)
    student.last_name = request.form.get('last_name', student.last_name)
    student.email = request.form.get('email', student.email)
    student.phone = request.form.get('phone', student.phone)
    student.grade = request.form.get('grade', student.grade)
    student.attendance = int(request.form.get('attendance', student.attendance))
    student.department = request.form.get('department', student.department)
    
    try:
        db.session.commit()
        flash('Student updated successfully!', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Error updating student: {str(e)}', 'error')
    
    return redirect(url_for('main.student_profile', student_id=student.id))

# Delete Student
@main.route('/student/<int:student_id>/delete')
@login_required
def delete_student(student_id):
    if not current_user.can_delete():
        flash('Only administrators can delete students.', 'error')
        return redirect(url_for('main.student_profile', student_id=student_id))
    
    student = Student.query.get_or_404(student_id)
    
    try:
        db.session.delete(student)
        db.session.commit()
        flash('Student deleted successfully!', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Error deleting student: {str(e)}', 'error')
    
    return redirect(url_for('main.students_list'))

# Toggle student status
@main.route('/student/<int:student_id>/toggle-status')
@login_required
def toggle_student_status(student_id):
    if not current_user.can_edit():
        flash('You do not have permission to modify student status.', 'error')
        return redirect(url_for('main.student_profile', student_id=student_id))
    
    student = Student.query.get_or_404(student_id)
    student.is_active = not student.is_active
    student.status = 'active' if student.is_active else 'inactive'
    db.session.commit()
    flash(f'Student status updated to {"active" if student.is_active else "inactive"}', 'success')
    return redirect(url_for('main.student_profile', student_id=student.id))

# ==================== BULK OPERATIONS ====================

# Bulk Operations Page
@main.route('/students/bulk')
@login_required
def bulk_operations():
    departments = db.session.query(Student.department).distinct().order_by(Student.department).all()
    grades = db.session.query(Student.grade).distinct().order_by(Student.grade).all()
    
    return render_template('bulk_operations.html',
                         departments=[d[0] for d in departments if d[0]],
                         grades=[g[0] for g in grades if g[0]])

# Bulk Update Missing Field Page
@main.route('/students/bulk-update-missing/<field>')
@login_required
def bulk_update_missing(field):
    if not current_user.can_edit():
        flash('You do not have permission to update data.', 'error')
        return redirect(url_for('main.data_quality'))
    
    # Convert display name to actual field name
    field_map = {
        'Previous School': 'previous_school',
        'First Name': 'first_name',
        'Last Name': 'last_name',
        'Date Of Birth': 'date_of_birth',
        'Blood Group': 'blood_group',
        'Emergency Contact': 'emergency_contact',
        'Father Name': 'father_name',
        'Mother Name': 'mother_name',
        'Enrollment Year': 'enrollment_year',
        'Current Address': 'current_address',
        'Permanent Address': 'permanent_address'
    }
    
    # Use mapped field if available, otherwise convert
    if field in field_map:
        actual_field = field_map[field]
    else:
        actual_field = field.lower().replace(' ', '_')
    
    try:
        students = Student.query.filter(getattr(Student, actual_field).is_(None)).all()
    except AttributeError:
        students = Student.query.filter(getattr(Student, field, None).is_(None)).all()
    
    count = len(students)
    
    if count == 0:
        flash(f'No students missing {field}', 'info')
        return redirect(url_for('main.data_quality'))
    
    return render_template('bulk_update_missing.html',
                         field=actual_field,
                         display_field=field,
                         students=students,
                         count=count)

# Bulk Update Field
@main.route('/students/bulk-update-field/<field>', methods=['POST'])
@login_required
def bulk_update_field(field):
    if not current_user.can_edit():
        flash('You do not have permission to update data.', 'error')
        return redirect(url_for('main.data_quality'))
    
    value = request.form.get('value')
    
    if not value:
        flash('Please provide a value', 'error')
        return redirect(url_for('main.data_quality'))
    
    students = Student.query.filter(getattr(Student, field).is_(None)).all()
    count = len(students)
    
    try:
        for student in students:
            setattr(student, field, value)
        db.session.commit()
        flash(f'Updated {count} students with {field} = {value}', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Error updating students: {str(e)}', 'error')
    
    return redirect(url_for('main.data_quality'))

# Mark as Not Duplicate
@main.route('/students/not-duplicate')
@login_required
def not_duplicate():
    id1 = request.args.get('id1')
    id2 = request.args.get('id2')
    
    flash(f'Marked students {id1} and {id2} as not duplicates', 'success')
    return redirect(url_for('main.data_quality'))

# Merge Students
@main.route('/students/merge')
@login_required
def merge_students():
    if not current_user.can_delete():
        flash('Only administrators can merge students.', 'error')
        return redirect(url_for('main.data_quality'))
    
    id1 = request.args.get('id1')
    id2 = request.args.get('id2')
    
    student1 = Student.query.get_or_404(id1)
    student2 = Student.query.get_or_404(id2)
    
    # Simple merge logic
    if not student1.email and student2.email:
        student1.email = student2.email
    if not student1.phone and student2.phone:
        student1.phone = student2.phone
    
    try:
        db.session.delete(student2)
        db.session.commit()
        flash(f'Merged {student2.full_name} into {student1.full_name}', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Error merging students: {str(e)}', 'error')
    
    return redirect(url_for('main.student_profile', student_id=student1.id))

# ==================== DATA QUALITY ====================

# Data Quality Dashboard
@main.route('/data-quality')
@login_required
def data_quality():
    students = Student.query.all()
    total_students = len(students)
    
    all_issues = []
    complete_count = 0
    total_issues_count = 0
    
    for student in students:
        issues = student.validate()
        if not issues:
            complete_count += 1
        else:
            total_issues_count += len(issues)
            for issue in issues:
                all_issues.append({
                    'student': student,
                    'field': issue['field'],
                    'issue': issue['issue'],
                    'severity': issue['severity']
                })
    
    duplicate_groups = []
    email_seen = {}
    name_groups = defaultdict(list)
    
    for student in students:
        if student.email:
            email_key = student.email.lower()
            if email_key in email_seen:
                duplicate_groups.append([email_seen[email_key], student])
            else:
                email_seen[email_key] = student
        
        if student.first_name and student.last_name:
            name_key = f"{student.first_name.lower()}_{student.last_name.lower()}"
            name_groups[name_key].append(student)
    
    for group in name_groups.values():
        if len(group) > 1:
            duplicate_groups.append(group)
    
    fields_to_check = [
        'first_name', 'last_name', 'email', 'phone', 'grade', 
        'department', 'enrollment_year', 'date_of_birth', 'gender',
        'blood_group', 'nationality', 'current_address', 'city',
        'state', 'pincode', 'father_name', 'mother_name',
        'emergency_contact', 'previous_school', 'cgpa'
    ]
    
    missing_data = []
    for field in fields_to_check:
        missing = sum(1 for s in students if not getattr(s, field, None))
        percent = round(((total_students - missing) / total_students * 100), 1) if total_students > 0 else 0
        missing_data.append({
            'name': field.replace('_', ' ').title(),
            'actual_name': field,
            'missing': missing,
            'percent': percent
        })
    
    completeness_avg = sum(item['percent'] for item in missing_data) / len(missing_data) if missing_data else 0
    uniqueness_score = max(0, 100 - (len(duplicate_groups) * 5))
    validity_score = max(0, 100 - (total_issues_count * 2))
    
    quality_score = round((completeness_avg * 0.4) + (uniqueness_score * 0.3) + (validity_score * 0.3), 1)
    
    return render_template('data_quality.html',
                         total_students=total_students,
                         complete_records=complete_count,
                         complete_percent=round((complete_count/total_students*100),1) if total_students>0 else 0,
                         total_issues=total_issues_count,
                         duplicate_count=len(duplicate_groups),
                         issues=all_issues[:50],
                         duplicates=duplicate_groups[:10],
                         missing_data=missing_data,
                         quality_score=quality_score)

# Export Quality Report
@main.route('/data-quality/export')
@login_required
def export_quality_report():
    students = Student.query.all()
    
    output = io.StringIO()
    writer = csv.writer(output)
    
    writer.writerow(['Student ID', 'Name', 'Email', 'Issues', 'Completeness %', 'Status'])
    
    for student in students:
        issues = student.validate()
        completeness = student.completeness_score()
        
        writer.writerow([
            student.student_id or student.id,
            student.full_name,
            student.email,
            len(issues),
            completeness,
            'Active' if student.is_active else 'Inactive'
        ])
    
    response = make_response(output.getvalue())
    response.headers['Content-Disposition'] = 'attachment; filename=data_quality_report.csv'
    response.headers['Content-type'] = 'text/csv'
    
    return response

# ==================== API ENDPOINTS ====================

@main.route('/api/students')
@login_required
def api_students():
    students = Student.query.all()
    return jsonify([student.to_dict() for student in students])

@main.route('/api/stats')
@login_required
def api_stats():
    stats = {
        'total_students': Student.query.count(),
        'avg_attendance': round(db.session.query(func.avg(Student.attendance)).scalar() or 0, 1),
        'by_department': {},
        'by_grade': {}
    }
    
    dept_stats = db.session.query(
        Student.department, func.count(Student.id)
    ).group_by(Student.department).all()
    for dept, count in dept_stats:
        stats['by_department'][dept] = count
    
    grade_stats = db.session.query(
        Student.grade, func.count(Student.id)
    ).group_by(Student.grade).all()
    for grade, count in grade_stats:
        stats['by_grade'][grade] = count
    
    return jsonify(stats)

# ==================== ML PREDICTION APIs ====================

# Initialize model loader (loads once at startup)
model_loader = get_model_loader()

@main.route('/api/predict', methods=['POST'])
@login_required
def api_predict():
    """
    API endpoint for student performance prediction
    
    Expected JSON input:
    {
        "attendance": 85.0,
        "hours_studied": 5.5,
        "previous_marks": 72.0,
        "sleep_hours": 7.0,
        "department": "Computer Science",
        "gender": "Male",
        "background": "Urban",
        "study_habit": "Good"
    }
    """
    try:
        # Get JSON data
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'No data provided'}), 400
        
        # Validate required fields
        required_fields = ['attendance', 'hours_studied', 'previous_marks', 
                          'sleep_hours', 'department', 'gender', 'background', 'study_habit']
        
        missing_fields = [field for field in required_fields if field not in data]
        if missing_fields:
            return jsonify({
                'error': f'Missing required fields: {", ".join(missing_fields)}'
            }), 400
        
        # Validate numeric fields
        numeric_fields = ['attendance', 'hours_studied', 'previous_marks', 'sleep_hours']
        for field in numeric_fields:
            try:
                float(data[field])
            except (ValueError, TypeError):
                return jsonify({'error': f'{field} must be a number'}), 400
        
        # Make prediction
        prediction = model_loader.predict_performance(data)
        
        # Add timestamp
        prediction['timestamp'] = datetime.utcnow().isoformat()
        
        return jsonify({
            'success': True,
            'prediction': prediction
        }), 200
        
    except Exception as e:
        return jsonify({
            'error': f'Prediction failed: {str(e)}'
        }), 500

@main.route('/api/predict/student/<int:student_id>', methods=['GET'])
@login_required
def api_predict_student(student_id):
    """Predict performance for an existing student from database"""
    try:
        # Get student from database
        student = Student.query.get_or_404(student_id)
        
        # Prepare student data for prediction
        student_data = {
            'attendance': student.attendance,
            'hours_studied': getattr(student, 'hours_studied', 5.0),
            'previous_marks': getattr(student, 'previous_marks', 70.0),
            'sleep_hours': getattr(student, 'sleep_hours', 7.0),
            'department': student.department or 'Computer Science',
            'gender': student.gender or 'Male',
            'background': getattr(student, 'background', 'Urban'),
            'study_habit': getattr(student, 'study_habit', 'Average')
        }
        
        # DEBUG: Print what we're sending
        print("\n🔍 DEBUG - Student data from DB:", student_data)
        
        # Make prediction
        from app.ml.model_loader import get_model_loader
        model_loader = get_model_loader()
        prediction = model_loader.predict_performance(student_data)
        
        return jsonify({
            'success': True,
            'prediction': prediction
        }), 200
        
    except Exception as e:
        print(f"❌ Prediction error: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@main.route('/api/predict/batch', methods=['POST'])
@login_required
def api_predict_batch():
    """
    Batch prediction for multiple students
    """
    try:
        data = request.get_json()
        
        if not data or 'students' not in data:
            return jsonify({'error': 'No student data provided'}), 400
        
        students = data['students']
        results = []
        
        for student_data in students:
            try:
                pred = model_loader.predict_performance(student_data)
                results.append({
                    'input': student_data,
                    'prediction': pred,
                    'status': 'success'
                })
            except Exception as e:
                results.append({
                    'input': student_data,
                    'error': str(e),
                    'status': 'failed'
                })
        
        return jsonify({
            'success': True,
            'total': len(students),
            'successful': sum(1 for r in results if r['status'] == 'success'),
            'failed': sum(1 for r in results if r['status'] == 'failed'),
            'results': results
        }), 200
        
    except Exception as e:
        return jsonify({'error': f'Batch prediction failed: {str(e)}'}), 500

@main.route('/api/model/info', methods=['GET'])
@login_required
def api_model_info():
    """
    Get information about the loaded ML models
    """
    try:
        # Load model metadata
        with open('app/ml/models/model_metadata.json', 'r') as f:
            metadata = json.load(f)
        
        return jsonify({
            'success': True,
            'model_info': metadata
        }), 200
        
    except Exception as e:
        return jsonify({'error': f'Could not load model info: {str(e)}'}), 500

@main.route('/api-test')
@login_required
def api_test_page():
    """Page for testing ML prediction APIs"""
    return render_template('api_test.html')

# ==================== COMPREHENSIVE REST APIs ====================

# Get all students (already exists, but enhanced)
@main.route('/api/v1/students', methods=['GET'])
@login_required
def api_v1_students():
    """Get all students with optional filters"""
    try:
        # Get query parameters for filtering
        department = request.args.get('department')
        grade = request.args.get('grade')
        search = request.args.get('search')
        limit = request.args.get('limit', 100, type=int)
        offset = request.args.get('offset', 0, type=int)
        
        query = Student.query
        
        if department:
            query = query.filter_by(department=department)
        if grade:
            query = query.filter_by(grade=grade)
        if search:
            query = query.filter(
                or_(
                    Student.first_name.ilike(f'%{search}%'),
                    Student.last_name.ilike(f'%{search}%'),
                    Student.email.ilike(f'%{search}%')
                )
            )
        
        total = query.count()
        students = query.limit(limit).offset(offset).all()
        
        return jsonify({
            'success': True,
            'total': total,
            'limit': limit,
            'offset': offset,
            'students': [student.to_dict() for student in students]
        }), 200
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# Get single student by ID
@main.route('/api/v1/students/<int:student_id>', methods=['GET'])
@login_required
def api_v1_get_student(student_id):
    """Get a single student by ID"""
    try:
        student = Student.query.get(student_id)
        if not student:
            return jsonify({'success': False, 'error': 'Student not found'}), 404
        
        return jsonify({
            'success': True,
            'student': student.to_dict()
        }), 200
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# Create new student
@main.route('/api/v1/students', methods=['POST'])
@login_required
def api_v1_create_student():
    """Create a new student"""
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'success': False, 'error': 'No data provided'}), 400
        
        # Validate required fields
        required_fields = ['first_name', 'last_name', 'email']
        missing = [field for field in required_fields if field not in data]
        if missing:
            return jsonify({
                'success': False, 
                'error': f'Missing required fields: {", ".join(missing)}'
            }), 400
        
        # Check if email already exists
        existing = Student.query.filter_by(email=data['email']).first()
        if existing:
            return jsonify({'success': False, 'error': 'Email already exists'}), 409
        
        # Create new student
        student = Student(
            first_name=data['first_name'],
            middle_name=data.get('middle_name'),
            last_name=data['last_name'],
            email=data['email'],
            phone=data.get('phone'),
            grade=data.get('grade'),
            attendance=data.get('attendance', 100),
            department=data.get('department'),
            enrollment_year=data.get('enrollment_year'),
            gender=data.get('gender'),
            date_of_birth=datetime.strptime(data['date_of_birth'], '%Y-%m-%d').date() if data.get('date_of_birth') else None,
            address=data.get('address')
        )
        
        db.session.add(student)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Student created successfully',
            'student': student.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

# Update student
@main.route('/api/v1/students/<int:student_id>', methods=['PUT'])
@login_required
def api_v1_update_student(student_id):
    """Update an existing student"""
    try:
        student = Student.query.get(student_id)
        if not student:
            return jsonify({'success': False, 'error': 'Student not found'}), 404
        
        data = request.get_json()
        if not data:
            return jsonify({'success': False, 'error': 'No data provided'}), 400
        
        # Update fields
        updatable_fields = [
            'first_name', 'middle_name', 'last_name', 'email', 'phone',
            'grade', 'attendance', 'department', 'enrollment_year',
            'gender', 'address'
        ]
        
        for field in updatable_fields:
            if field in data:
                if field == 'date_of_birth' and data[field]:
                    setattr(student, field, datetime.strptime(data[field], '%Y-%m-%d').date())
                else:
                    setattr(student, field, data[field])
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Student updated successfully',
            'student': student.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

# Partial update student (PATCH)
@main.route('/api/v1/students/<int:student_id>', methods=['PATCH'])
@login_required
def api_v1_patch_student(student_id):
    """Partially update a student"""
    try:
        student = Student.query.get(student_id)
        if not student:
            return jsonify({'success': False, 'error': 'Student not found'}), 404
        
        data = request.get_json()
        if not data:
            return jsonify({'success': False, 'error': 'No data provided'}), 400
        
        # Update only provided fields
        for field, value in data.items():
            if hasattr(student, field):
                if field == 'date_of_birth' and value:
                    setattr(student, field, datetime.strptime(value, '%Y-%m-%d').date())
                else:
                    setattr(student, field, value)
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Student updated successfully',
            'student': student.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

# Delete student
@main.route('/api/v1/students/<int:student_id>', methods=['DELETE'])
@login_required
def api_v1_delete_student(student_id):
    """Delete a student"""
    try:
        if not current_user.can_delete():
            return jsonify({'success': False, 'error': 'Permission denied'}), 403
        
        student = Student.query.get(student_id)
        if not student:
            return jsonify({'success': False, 'error': 'Student not found'}), 404
        
        db.session.delete(student)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Student deleted successfully'
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

# Bulk create students
@main.route('/api/v1/students/bulk', methods=['POST'])
@login_required
def api_v1_bulk_create():
    """Create multiple students at once"""
    try:
        if not current_user.can_edit():
            return jsonify({'success': False, 'error': 'Permission denied'}), 403
        
        data = request.get_json()
        if not data or 'students' not in data:
            return jsonify({'success': False, 'error': 'No students data provided'}), 400
        
        students_data = data['students']
        created = []
        errors = []
        
        for student_data in students_data:
            try:
                # Validate required fields
                if not all(k in student_data for k in ('first_name', 'last_name', 'email')):
                    errors.append({'data': student_data, 'error': 'Missing required fields'})
                    continue
                
                # Check duplicate email
                if Student.query.filter_by(email=student_data['email']).first():
                    errors.append({'data': student_data, 'error': 'Email already exists'})
                    continue
                
                student = Student(
                    first_name=student_data['first_name'],
                    last_name=student_data['last_name'],
                    email=student_data['email'],
                    phone=student_data.get('phone'),
                    grade=student_data.get('grade'),
                    attendance=student_data.get('attendance', 100),
                    department=student_data.get('department')
                )
                db.session.add(student)
                created.append(student_data)
                
            except Exception as e:
                errors.append({'data': student_data, 'error': str(e)})
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'created': len(created),
            'failed': len(errors),
            'errors': errors
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

# Get API usage statistics
@main.route('/api/v1/stats', methods=['GET'])
@login_required
def api_v1_stats():
    """Get API usage statistics"""
    try:
        total_students = Student.query.count()
        active_students = Student.query.filter_by(is_active=True).count()
        
        # Department stats
        dept_stats = db.session.query(
            Student.department, 
            func.count(Student.id).label('count')
        ).group_by(Student.department).all()
        
        # Grade stats
        grade_stats = db.session.query(
            Student.grade, 
            func.count(Student.id).label('count')
        ).group_by(Student.grade).all()
        
        return jsonify({
            'success': True,
            'stats': {
                'total_students': total_students,
                'active_students': active_students,
                'departments': {dept or 'Not specified': count for dept, count in dept_stats},
                'grades': {grade or 'Not specified': count for grade, count in grade_stats}
            }
        }), 200
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@main.route('/api/docs')
@login_required
def api_docs():
    """API documentation page"""
    return render_template('api_docs.html')