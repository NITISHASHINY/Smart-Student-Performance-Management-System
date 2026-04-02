from app import db
from datetime import datetime
from flask_login import UserMixin

class Student(db.Model):
    __tablename__ = 'students'

    # Basic Information
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.String(20), unique=True, nullable=False)
    first_name = db.Column(db.String(50), nullable=False)
    middle_name = db.Column(db.String(50))
    last_name = db.Column(db.String(50), nullable=False)
    
    # Personal Details
    date_of_birth = db.Column(db.Date)
    gender = db.Column(db.String(10))
    blood_group = db.Column(db.String(5))
    nationality = db.Column(db.String(50))
    
    # Contact Information
    email = db.Column(db.String(100), unique=True, nullable=False)
    phone = db.Column(db.String(20))
    emergency_contact = db.Column(db.String(20))
    emergency_contact_name = db.Column(db.String(100))
    
    # Address Information
    current_address = db.Column(db.Text)
    permanent_address = db.Column(db.Text)
    city = db.Column(db.String(100))
    state = db.Column(db.String(100))
    pincode = db.Column(db.String(10))
    
    # Academic Information
    grade = db.Column(db.String(5))
    attendance = db.Column(db.Integer, default=100)
    department = db.Column(db.String(50))
    enrollment_year = db.Column(db.Integer)
    previous_school = db.Column(db.String(200))
    admission_date = db.Column(db.DateTime, default=datetime.utcnow)
    current_semester = db.Column(db.Integer, default=1)
    credits_completed = db.Column(db.Integer, default=0)
    cgpa = db.Column(db.Float, default=0.0)
    
    # Parent/Guardian Information
    father_name = db.Column(db.String(100))
    father_phone = db.Column(db.String(20))
    mother_name = db.Column(db.String(100))
    mother_phone = db.Column(db.String(20))
    
    # Document Tracking
    has_documents = db.Column(db.Boolean, default=False)
    documents_submitted = db.Column(db.Text)
    
    # Status Fields
    is_active = db.Column(db.Boolean, default=True)
    status = db.Column(db.String(20), default='active')
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    @property
    def full_name(self):
        if self.middle_name:
            return f"{self.first_name} {self.middle_name} {self.last_name}"
        return f"{self.first_name} {self.last_name}"

    @property
    def age(self):
        if self.date_of_birth:
            today = datetime.today()
            return today.year - self.date_of_birth.year - (
                (today.month, today.day) < (self.date_of_birth.month, self.date_of_birth.day)
            )
        return None

    @property
    def attendance_status(self):
        if self.attendance >= 90:
            return 'excellent'
        elif self.attendance >= 75:
            return 'good'
        elif self.attendance >= 60:
            return 'average'
        else:
            return 'poor'

    @property
    def risk_level(self):
        if self.attendance < 75 or (self.cgpa and self.cgpa < 2.0):
            return 'high'
        elif self.attendance < 85 or (self.cgpa and self.cgpa < 2.5):
            return 'medium'
        return 'low'

    def validate(self):
        issues = []
        
        if not self.first_name:
            issues.append({"field": "first_name", "issue": "First name is required", "severity": "error"})
        if not self.last_name:
            issues.append({"field": "last_name", "issue": "Last name is required", "severity": "error"})
        if not self.email:
            issues.append({"field": "email", "issue": "Email is required", "severity": "error"})
        
        if self.email and '@' not in self.email:
            issues.append({"field": "email", "issue": "Invalid email format", "severity": "error"})
        
        if self.attendance is not None:
            if self.attendance < 0 or self.attendance > 100:
                issues.append({"field": "attendance", "issue": "Attendance must be between 0-100", "severity": "error"})
            elif self.attendance < 75:
                issues.append({"field": "attendance", "issue": "Low attendance", "severity": "warning"})
        
        if self.cgpa is not None:
            if self.cgpa < 0 or self.cgpa > 10:
                issues.append({"field": "cgpa", "issue": "CGPA must be between 0-10", "severity": "error"})
            elif self.cgpa < 5:
                issues.append({"field": "cgpa", "issue": "Low CGPA", "severity": "warning"})
        
        valid_grades = ['A', 'A-', 'B+', 'B', 'B-', 'C+', 'C', 'D', 'F']
        if self.grade and self.grade not in valid_grades:
            issues.append({"field": "grade", "issue": f"Invalid grade. Must be one of: {', '.join(valid_grades)}", "severity": "error"})
        
        if self.phone and not any(c.isdigit() for c in self.phone):
            issues.append({"field": "phone", "issue": "Phone should contain numbers", "severity": "warning"})
        
        if self.date_of_birth and self.date_of_birth > datetime.now().date():
            issues.append({"field": "date_of_birth", "issue": "Date of birth cannot be in future", "severity": "error"})
        
        if self.date_of_birth:
            age = self.age
            if age and age < 15:
                issues.append({"field": "date_of_birth", "issue": f"Unusual age: {age} years", "severity": "warning"})
            elif age and age > 100:
                issues.append({"field": "date_of_birth", "issue": f"Unusual age: {age} years", "severity": "warning"})
        
        return issues
    
    def is_duplicate(self):
        from sqlalchemy import or_
        
        if self.email:
            email_dup = Student.query.filter(
                Student.email == self.email,
                Student.id != self.id
            ).first()
            if email_dup:
                return {"field": "email", "matches": [email_dup]}
        
        if self.first_name and self.last_name:
            name_matches = Student.query.filter(
                Student.first_name.ilike(f'%{self.first_name}%'),
                Student.last_name.ilike(f'%{self.last_name}%'),
                Student.id != self.id
            ).limit(5).all()
            if name_matches:
                return {"field": "name", "matches": name_matches}
        
        return None
    
    def completeness_score(self):
        total_fields = 20
        filled_fields = 0
        
        if self.first_name: filled_fields += 1
        if self.last_name: filled_fields += 1
        if self.email: filled_fields += 1
        if self.phone: filled_fields += 1
        if self.grade: filled_fields += 1
        if self.department: filled_fields += 1
        if self.enrollment_year: filled_fields += 1
        if self.date_of_birth: filled_fields += 1
        if self.gender: filled_fields += 1
        if self.blood_group: filled_fields += 1
        if self.nationality: filled_fields += 1
        if self.current_address: filled_fields += 1
        if self.permanent_address: filled_fields += 1
        if self.city: filled_fields += 1
        if self.state: filled_fields += 1
        if self.pincode: filled_fields += 1
        if self.father_name: filled_fields += 1
        if self.mother_name: filled_fields += 1
        if self.emergency_contact: filled_fields += 1
        if self.previous_school: filled_fields += 1
        
        return round((filled_fields / total_fields) * 100, 1)

    def to_dict(self):
        return {
            'id': self.id,
            'student_id': self.student_id,
            'name': self.full_name,
            'first_name': self.first_name,
            'middle_name': self.middle_name,
            'last_name': self.last_name,
            'email': self.email,
            'phone': self.phone,
            'grade': self.grade,
            'attendance': self.attendance,
            'attendance_status': self.attendance_status,
            'department': self.department,
            'enrollment_year': self.enrollment_year,
            'cgpa': self.cgpa,
            'current_semester': self.current_semester,
            'is_active': self.is_active,
            'status': self.status,
            'risk_level': self.risk_level,
            'gender': self.gender,
            'date_of_birth': self.date_of_birth.isoformat() if self.date_of_birth else None,
            'age': self.age,
            'blood_group': self.blood_group,
            'nationality': self.nationality,
            'current_address': self.current_address,
            'city': self.city,
            'state': self.state,
            'pincode': self.pincode,
            'father_name': self.father_name,
            'mother_name': self.mother_name,
            'emergency_contact': self.emergency_contact,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

    def __repr__(self):
        return f'<Student {self.full_name} ({self.student_id})>'


class SearchHistory(db.Model):
    __tablename__ = 'search_history'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, default=1)
    search_query = db.Column(db.String(200))
    filters = db.Column(db.Text)
    result_count = db.Column(db.Integer)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<Search {self.search_query} ({self.result_count} results)>'


class SavedSearch(db.Model):
    __tablename__ = 'saved_searches'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.String(200))
    search_query = db.Column(db.String(200))
    filters = db.Column(db.Text)
    user_id = db.Column(db.Integer, default=1)
    is_public = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<SavedSearch {self.name}>'


class User(UserMixin, db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)
    first_name = db.Column(db.String(50))
    last_name = db.Column(db.String(50))
    
    # Role: admin, teacher, staff
    role = db.Column(db.String(20), default='staff')
    
    # Status
    is_active = db.Column(db.Boolean, default=True)
    last_login = db.Column(db.DateTime)
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    @property
    def full_name(self):
        if self.first_name and self.last_name:
            return f"{self.first_name} {self.last_name}"
        return self.username
    
    def has_role(self, role):
        """Check if user has specific role"""
        if self.role == 'admin':
            return True
        return self.role == role
    
    def can_access_student(self, student_id=None):
        """Check if user can access student data"""
        if self.role == 'admin':
            return True
        if self.role == 'teacher':
            return True
        return True
    
    def can_edit(self):
        """Check if user can edit data"""
        return self.role in ['admin', 'teacher']
    
    def can_delete(self):
        """Check if user can delete data"""
        return self.role == 'admin'
    
    def can_view_ml(self):
        """Check if user can view ML predictions"""
        return True
    
    def __repr__(self):
        return f'<User {self.username} ({self.role})>'