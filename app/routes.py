import csv
import json
from collections import defaultdict
from flask import make_response
from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from app import db
from app.models import Student
from sqlalchemy import or_, and_, func
from datetime import datetime
import json
from app.models import SearchHistory, SavedSearch
from datetime import datetime, timedelta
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
    # Get all form data
    first_name = request.form.get('first_name')
    middle_name = request.form.get('middle_name')
    last_name = request.form.get('last_name')
    student_id = request.form.get('student_id')
    
    # Personal info
    date_of_birth = request.form.get('date_of_birth')
    gender = request.form.get('gender')
    blood_group = request.form.get('blood_group')
    nationality = request.form.get('nationality')
    
    # Contact info
    email = request.form.get('email')
    phone = request.form.get('phone')
    current_address = request.form.get('current_address')
    permanent_address = request.form.get('permanent_address')
    city = request.form.get('city')
    state = request.form.get('state')
    pincode = request.form.get('pincode')
    emergency_contact_name = request.form.get('emergency_contact_name')
    emergency_contact = request.form.get('emergency_contact')
    
    # Academic info
    grade = request.form.get('grade')
    attendance = request.form.get('attendance')
    department = request.form.get('department')
    enrollment_year = request.form.get('enrollment_year')
    previous_school = request.form.get('previous_school')
    current_semester = request.form.get('current_semester')
    cgpa = request.form.get('cgpa')
    
    # Parent info
    father_name = request.form.get('father_name')
    father_phone = request.form.get('father_phone')
    mother_name = request.form.get('mother_name')
    mother_phone = request.form.get('mother_phone')
    
    # Documents & status
    has_documents = True if request.form.get('has_documents') else False
    status = request.form.get('status', 'active')
    
    # Validation
    if not first_name or not last_name or not email or not grade:
        flash('Please fill in all required fields (First Name, Last Name, Email, Grade)', 'error')
        return redirect(url_for('main.add_student_form'))
    
    # Check if email already exists
    existing_student = Student.query.filter_by(email=email).first()
    if existing_student:
        flash('Email already registered. Please use a different email.', 'error')
        return redirect(url_for('main.add_student_form'))
    
    # Parse date if provided
    dob = None
    if date_of_birth:
        try:
            dob = datetime.strptime(date_of_birth, '%Y-%m-%d').date()
        except:
            dob = None
    
    # Create new student with all fields
    new_student = Student(
        # Basic Info
        student_id=student_id,
        first_name=first_name,
        middle_name=middle_name,
        last_name=last_name,
        
        # Personal
        date_of_birth=dob,
        gender=gender,
        blood_group=blood_group,
        nationality=nationality,
        
        # Contact
        email=email,
        phone=phone,
        current_address=current_address,
        permanent_address=permanent_address,
        city=city,
        state=state,
        pincode=pincode,
        emergency_contact_name=emergency_contact_name,
        emergency_contact=emergency_contact,
        
        # Academic
        grade=grade,
        attendance=int(attendance) if attendance else 100,
        department=department,
        enrollment_year=int(enrollment_year) if enrollment_year else None,
        previous_school=previous_school,
        current_semester=int(current_semester) if current_semester else 1,
        cgpa=float(cgpa) if cgpa else 0.0,
        
        # Parent
        father_name=father_name,
        father_phone=father_phone,
        mother_name=mother_name,
        mother_phone=mother_phone,
        
        # Status
        has_documents=has_documents,
        status=status,
        is_active=(status == 'active')
    )
    
    # Save to database
    try:
        db.session.add(new_student)
        db.session.commit()
        flash('Student added successfully!')
    except Exception as e:
        db.session.rollback()
        flash(f'Error adding student: {str(e)}', 'error')
        print(f"Error: {e}")  # For debugging
    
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
# Bulk Import Students
@main.route('/students/import', methods=['GET', 'POST'])
def import_students():
    if request.method == 'POST':
        if 'file' not in request.files:
            flash('No file uploaded', 'error')
            return redirect(request.url)
        
        file = request.files['file']
        if file.filename == '':
            flash('No file selected', 'error')
            return redirect(request.url)
        
        if file and file.filename.endswith('.csv'):
            import csv
            import io
            
            stream = io.StringIO(file.stream.read().decode("UTF8"), newline=None)
            csv_input = csv.reader(stream)
            next(csv_input)  # Skip header row
            
            success_count = 0
            error_count = 0
            
            for row in csv_input:
                try:
                    # Expected CSV format: first_name,last_name,email,grade,attendance,department
                    if len(row) >= 6:
                        student = Student(
                            first_name=row[0],
                            last_name=row[1],
                            email=row[2],
                            grade=row[3],
                            attendance=int(row[4]) if row[4] else 100,
                            department=row[5]
                        )
                        db.session.add(student)
                        success_count += 1
                    else:
                        error_count += 1
                except:
                    error_count += 1
                    continue
            
            db.session.commit()
            flash(f'Successfully imported {success_count} students. {error_count} failed.')
            return redirect(url_for('main.students_list'))
    
    return render_template('import_students.html')

# Export Students
@main.route('/students/export')
def export_students():
    import csv
    from flask import make_response
    import io
    
    students = Student.query.all()
    
    output = io.StringIO()
    writer = csv.writer(output)
    
    # Write header
    writer.writerow(['ID', 'First Name', 'Last Name', 'Email', 'Grade', 
                    'Attendance', 'Department', 'Enrollment Year', 'Status'])
    
    # Write data
    for student in students:
        writer.writerow([
            student.id,
            student.first_name,
            student.last_name,
            student.email,
            student.grade,
            student.attendance,
            student.department,
            student.enrollment_year,
            student.status if hasattr(student, 'status') else 'active'
        ])
    
    response = make_response(output.getvalue())
    response.headers['Content-Disposition'] = 'attachment; filename=students.csv'
    response.headers['Content-type'] = 'text/csv'
    
    return response

# Student Statistics
@main.route('/students/stats')
def student_stats():
    total_students = Student.query.count()
    active_students = Student.query.filter_by(is_active=True).count()
    
    # Grade distribution
    grade_stats = db.session.query(
        Student.grade, func.count(Student.id)
    ).group_by(Student.grade).all()
    
    # Department distribution
    dept_stats = db.session.query(
        Student.department, func.count(Student.id)
    ).group_by(Student.department).all()
    
    # Attendance statistics
    avg_attendance = db.session.query(func.avg(Student.attendance)).scalar() or 0
    
    # At risk students (attendance < 75%)
    at_risk = Student.query.filter(Student.attendance < 75).count()
    
    return render_template('student_stats.html',
                         total=total_students,
                         active=active_students,
                         grade_stats=grade_stats,
                         dept_stats=dept_stats,
                         avg_attendance=round(avg_attendance, 1),
                         at_risk=at_risk)

# Toggle student status
@main.route('/student/<int:student_id>/toggle-status')
def toggle_student_status(student_id):
    student = Student.query.get_or_404(student_id)
    student.is_active = not student.is_active
    student.status = 'active' if student.is_active else 'inactive'
    db.session.commit()
    flash(f'Student status updated to {"active" if student.is_active else "inactive"}')
    return redirect(url_for('main.student_profile', student_id=student.id))

# Quick edit via AJAX
@main.route('/api/student/<int:student_id>/update-field', methods=['POST'])
def update_student_field(student_id):
    if not request.is_json:
        return jsonify({'error': 'Invalid request'}), 400
    
    student = Student.query.get_or_404(student_id)
    data = request.get_json()
    field = data.get('field')
    value = data.get('value')
    
    if hasattr(student, field):
        setattr(student, field, value)
        db.session.commit()
        return jsonify({'success': True, 'message': f'{field} updated successfully'})
    
    return jsonify({'error': 'Invalid field'}), 400

# Advanced Search Page
@main.route('/search/advanced', methods=['GET'])
def advanced_search():
    # Get filter options
    departments = db.session.query(Student.department).distinct().order_by(Student.department).all()
    grades = db.session.query(Student.grade).distinct().order_by(Student.grade).all()
    
    # Get search history
    search_history = SearchHistory.query.order_by(SearchHistory.created_at.desc()).limit(10).all()
    
    # Get saved searches
    saved_searches = SavedSearch.query.order_by(SavedSearch.created_at.desc()).all()
    
    # Build query based on filters
    query = Student.query
    filters_applied = False
    
    # Get all filter parameters
    q = request.args.get('q', '')
    first_name = request.args.get('first_name', '')
    last_name = request.args.get('last_name', '')
    email = request.args.get('email', '')
    student_id = request.args.get('student_id', '')
    department = request.args.get('department', '')
    grade = request.args.get('grade', '')
    status = request.args.get('status', '')
    attendance_min = request.args.get('attendance_min', '')
    attendance_max = request.args.get('attendance_max', '')
    cgpa_min = request.args.get('cgpa_min', '')
    cgpa_max = request.args.get('cgpa_max', '')
    year_min = request.args.get('year_min', '')
    year_max = request.args.get('year_max', '')
    age_min = request.args.get('age_min', '')
    age_max = request.args.get('age_max', '')
    admission_from = request.args.get('admission_from', '')
    admission_to = request.args.get('admission_to', '')
    
    # Apply filters
    if q:
        query = query.filter(
            or_(
                Student.first_name.ilike(f'%{q}%'),
                Student.last_name.ilike(f'%{q}%'),
                Student.email.ilike(f'%{q}%'),
                Student.student_id.ilike(f'%{q}%')
            )
        )
        filters_applied = True
    
    if first_name:
        query = query.filter(Student.first_name.ilike(f'%{first_name}%'))
        filters_applied = True
    
    if last_name:
        query = query.filter(Student.last_name.ilike(f'%{last_name}%'))
        filters_applied = True
    
    if email:
        query = query.filter(Student.email.ilike(f'%{email}%'))
        filters_applied = True
    
    if student_id:
        query = query.filter(Student.student_id.ilike(f'%{student_id}%'))
        filters_applied = True
    
    if department:
        query = query.filter_by(department=department)
        filters_applied = True
    
    if grade:
        if grade == 'none':
            query = query.filter(Student.grade.is_(None))
        else:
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
    
    if cgpa_min:
        query = query.filter(Student.cgpa >= float(cgpa_min))
        filters_applied = True
    
    if cgpa_max:
        query = query.filter(Student.cgpa <= float(cgpa_max))
        filters_applied = True
    
    if year_min:
        query = query.filter(Student.enrollment_year >= int(year_min))
        filters_applied = True
    
    if year_max:
        query = query.filter(Student.enrollment_year <= int(year_max))
        filters_applied = True
    
    # Age filter (calculated from date_of_birth)
    if age_min or age_max:
        today = date.today()
        if age_min:
            max_birth_date = today - timedelta(days=int(age_min)*365)
            query = query.filter(Student.date_of_birth <= max_birth_date)
        if age_max:
            min_birth_date = today - timedelta(days=int(age_max)*365)
            query = query.filter(Student.date_of_birth >= min_birth_date)
        filters_applied = True
    
    if admission_from:
        query = query.filter(Student.admission_date >= datetime.strptime(admission_from, '%Y-%m-%d'))
        filters_applied = True
    
    if admission_to:
        query = query.filter(Student.admission_date <= datetime.strptime(admission_to, '%Y-%m-%d') + timedelta(days=1))
        filters_applied = True
    
    # Execute query
    results = query.all() if filters_applied else []
    
    # Save to search history if filters were applied
    if filters_applied and results:
        # Create a summary of applied filters
        filter_summary = []
        for key, value in request.args.items():
            if value and key not in ['page']:
                filter_summary.append(f"{key}:{value}")
        
        search_entry = SearchHistory(
            search_query=q or 'Advanced search',
            filters=json.dumps(dict(request.args)),
            result_count=len(results)
        )
        db.session.add(search_entry)
        db.session.commit()
    
    return render_template('advanced_search.html',
                         departments=[d[0] for d in departments if d[0]],
                         grades=[g[0] for g in grades if g[0]],
                         search_history=search_history,
                         saved_searches=saved_searches,
                         results=results if filters_applied else None)

# Save search
@main.route('/search/save', methods=['POST'])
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
    
    flash(f'Search "{name}" saved successfully!')
    return redirect(url_for('main.advanced_search', **request.args))

# Load saved search
@main.route('/search/load/<int:search_id>')
def load_saved_search(search_id):
    saved = SavedSearch.query.get_or_404(search_id)
    
    if saved.filters:
        filters = json.loads(saved.filters)
        return redirect(url_for('main.advanced_search', **filters))
    else:
        return redirect(url_for('main.advanced_search', q=saved.search_query))

# Delete saved search
@main.route('/search/delete/<int:search_id>')
def delete_saved_search(search_id):
    saved = SavedSearch.query.get_or_404(search_id)
    db.session.delete(saved)
    db.session.commit()
    flash('Saved search deleted')
    return redirect(url_for('main.advanced_search'))

# Bulk Operations Page
@main.route('/students/bulk', methods=['GET'])
def bulk_operations():
    # Get filter options
    departments = db.session.query(Student.department).distinct().order_by(Student.department).all()
    grades = db.session.query(Student.grade).distinct().order_by(Student.grade).all()
    
    return render_template('bulk_operations.html',
                         departments=[d[0] for d in departments if d[0]],
                         grades=[g[0] for g in grades if g[0]])

# Bulk Delete
@main.route('/students/bulk-delete', methods=['GET'])
def bulk_delete():
    # Get parameters
    ids = request.args.get('ids', '')
    department = request.args.get('department', '')
    grade = request.args.get('grade', '')
    status = request.args.get('status', '')
    
    query = Student.query
    
    if ids:
        id_list = [int(id.strip()) for id in ids.split(',') if id.strip().isdigit()]
        if id_list:
            query = query.filter(Student.id.in_(id_list))
    else:
        if department:
            query = query.filter_by(department=department)
        if grade:
            query = query.filter_by(grade=grade)
        if status:
            query = query.filter_by(status=status)
    
    count = query.count()
    
    if count == 0:
        flash('No students found matching the criteria', 'warning')
        return redirect(url_for('main.bulk_operations'))
    
    # Ask for confirmation
    if not request.args.get('confirmed'):
        return render_template('confirm_delete.html', 
                             count=count, 
                             department=department, 
                             grade=grade, 
                             status=status,
                             ids=ids)
    
    # Perform delete
    try:
        query.delete(synchronize_session=False)
        db.session.commit()
        flash(f'Successfully deleted {count} students.', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Error deleting students: {str(e)}', 'error')
    
    return redirect(url_for('main.students_list'))

# Bulk Update
@main.route('/students/bulk-update', methods=['GET', 'POST'])
def bulk_update():
    if request.method == 'GET':
        # Get parameters
        scope = request.args.get('scope', 'all')
        field = request.args.get('field', '')
        value = request.args.get('value', '')
        department = request.args.get('department', '')
        grade_filter = request.args.get('grade', '')
        status_filter = request.args.get('status', '')
        ids = request.args.get('ids', '')
        
        query = Student.query
        
        # Build query based on scope
        if scope == 'all':
            pass  # All students
        elif scope == 'department' and department:
            query = query.filter_by(department=department)
        elif scope == 'grade' and grade_filter:
            query = query.filter_by(grade=grade_filter)
        elif scope == 'status' and status_filter:
            query = query.filter_by(status=status_filter)
        elif scope == 'ids' and ids:
            id_list = [int(id.strip()) for id in ids.split(',') if id.strip().isdigit()]
            if id_list:
                query = query.filter(Student.id.in_(id_list))
        
        count = query.count()
        
        if count == 0:
            flash('No students found matching the criteria', 'warning')
            return redirect(url_for('main.bulk_operations'))
        
        # Ask for confirmation
        if not request.args.get('confirmed'):
            return render_template('confirm_update.html',
                                 count=count,
                                 field=field,
                                 value=value,
                                 scope=scope,
                                 department=department,
                                 grade=grade_filter,
                                 status=status_filter,
                                 ids=ids)
        
        # Perform update
        try:
            if field == 'grade':
                query.update({Student.grade: value}, synchronize_session=False)
            elif field == 'department':
                query.update({Student.department: value}, synchronize_session=False)
            elif field == 'status':
                query.update({Student.status: value, Student.is_active: (value == 'active')}, synchronize_session=False)
            elif field == 'attendance':
                try:
                    attendance_value = int(value)
                    if 0 <= attendance_value <= 100:
                        query.update({Student.attendance: attendance_value}, synchronize_session=False)
                except ValueError:
                    flash('Invalid attendance value', 'error')
                    return redirect(url_for('main.bulk_operations'))
            
            db.session.commit()
            flash(f'Successfully updated {count} students.', 'success')
        except Exception as e:
            db.session.rollback()
            flash(f'Error updating students: {str(e)}', 'error')
        
        return redirect(url_for('main.students_list'))
    
    return redirect(url_for('main.bulk_operations'))

# Enhanced Export with format options
@main.route('/students/export-enhanced', methods=['GET'])
def export_enhanced():
    scope = request.args.get('scope', 'all')
    format_type = request.args.get('format', 'csv')
    fields = request.args.get('fields', 'id,name,email,grade,attendance,department,cgpa,status')
    department = request.args.get('department', '')
    
    # Build query
    query = Student.query
    
    if scope == 'active':
        query = query.filter_by(status='active', is_active=True)
    elif scope == 'graduated':
        query = query.filter_by(status='graduated')
    elif scope == 'at_risk':
        query = query.filter(Student.attendance < 75)
    elif scope == 'department' and department:
        query = query.filter_by(department=department)
    
    students = query.all()
    field_list = fields.split(',')
    
    if format_type == 'csv':
        # CSV export
        output = io.StringIO()
        writer = csv.writer(output)
        
        # Write header
        writer.writerow(field_list)
        
        # Write data
        for student in students:
            row = []
            for field in field_list:
                if field == 'id':
                    row.append(student.id)
                elif field == 'name':
                    row.append(student.full_name)
                elif field == 'first_name':
                    row.append(student.first_name)
                elif field == 'last_name':
                    row.append(student.last_name)
                elif field == 'email':
                    row.append(student.email)
                elif field == 'grade':
                    row.append(student.grade)
                elif field == 'attendance':
                    row.append(student.attendance)
                elif field == 'department':
                    row.append(student.department)
                elif field == 'cgpa':
                    row.append(student.cgpa)
                elif field == 'status':
                    row.append(student.status)
            writer.writerow(row)
        
        response = make_response(output.getvalue())
        response.headers['Content-Disposition'] = f'attachment; filename=students_{scope}.csv'
        response.headers['Content-type'] = 'text/csv'
        return response
    
    elif format_type == 'json':
        # JSON export
        data = []
        for student in students:
            student_data = {}
            for field in field_list:
                if field == 'id':
                    student_data['id'] = student.id
                elif field == 'name':
                    student_data['name'] = student.full_name
                elif field == 'email':
                    student_data['email'] = student.email
                elif field == 'grade':
                    student_data['grade'] = student.grade
                elif field == 'attendance':
                    student_data['attendance'] = student.attendance
                elif field == 'department':
                    student_data['department'] = student.department
                elif field == 'cgpa':
                    student_data['cgpa'] = student.cgpa
                elif field == 'status':
                    student_data['status'] = student.status
            data.append(student_data)
        
        response = make_response(json.dumps(data, indent=2))
        response.headers['Content-Disposition'] = f'attachment; filename=students_{scope}.json'
        response.headers['Content-type'] = 'application/json'
        return response
    
    else:
        flash('Export format not supported', 'error')
        return redirect(url_for('main.bulk_operations'))
# Data Quality Dashboard
@main.route('/data-quality')
def data_quality():
    students = Student.query.all()
    total_students = len(students)
    
    # Collect all issues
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
    
    # Find potential duplicates
    duplicate_groups = []
    email_seen = {}
    name_groups = defaultdict(list)
    
    for student in students:
        # Group by email similarity
        if student.email:
            email_key = student.email.lower()
            if email_key in email_seen:
                # Found duplicate by email
                duplicate_groups.append([email_seen[email_key], student])
            else:
                email_seen[email_key] = student
        
        # Group by name similarity
        if student.first_name and student.last_name:
            name_key = f"{student.first_name.lower()}_{student.last_name.lower()}"
            name_groups[name_key].append(student)
    
    # Add name-based duplicate groups
    for group in name_groups.values():
        if len(group) > 1:
            duplicate_groups.append(group)
    
    # Calculate completeness per field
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
            'missing': missing,
            'percent': percent
        })
    
    # Calculate overall quality score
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
                         issues=all_issues[:50],  # Limit to 50 issues
                         duplicates=duplicate_groups[:10],  # Limit to 10 groups
                         missing_data=missing_data,
                         quality_score=quality_score)

# Export Quality Report
@main.route('/data-quality/export')
def export_quality_report():
    students = Student.query.all()
    
    import csv
    from flask import make_response
    import io
    
    output = io.StringIO()
    writer = csv.writer(output)
    
    # Write header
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

# Mark as Not Duplicate
@main.route('/students/not-duplicate')
def not_duplicate():
    id1 = request.args.get('id1')
    id2 = request.args.get('id2')
    
    # In a real app, you might store this in a separate table
    flash(f'Marked students {id1} and {id2} as not duplicates', 'success')
    return redirect(url_for('main.data_quality'))

# Merge Students
@main.route('/students/merge')
def merge_students():
    id1 = request.args.get('id1')
    id2 = request.args.get('id2')
    
    student1 = Student.query.get_or_404(id1)
    student2 = Student.query.get_or_404(id2)
    
    # Simple merge logic - keep student1, transfer data from student2 if missing
    if not student1.email and student2.email:
        student1.email = student2.email
    if not student1.phone and student2.phone:
        student1.phone = student2.phone
    
    # Delete student2
    try:
        db.session.delete(student2)
        db.session.commit()
        flash(f'Merged {student2.full_name} into {student1.full_name}', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Error merging students: {str(e)}', 'error')
    
    return redirect(url_for('main.student_profile', student_id=student1.id))
# Bulk Update Field
@main.route('/students/bulk-update-field/<field>', methods=['POST'])
def bulk_update_field(field):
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
# Bulk Update Missing Field Page
@main.route('/students/bulk-update-missing/<field>')
def bulk_update_missing(field):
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
        # Fallback to original field name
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