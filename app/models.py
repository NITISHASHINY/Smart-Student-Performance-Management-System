from app import db
from datetime import datetime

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
    documents_submitted = db.Column(db.Text)  # JSON field for document list
    
    # Status Fields
    is_active = db.Column(db.Boolean, default=True)
    status = db.Column(db.String(20), default='active')  # active, graduated, dropped, etc.
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    @property
    def full_name(self):
        """Returns the full name of the student"""
        if self.middle_name:
            return f"{self.first_name} {self.middle_name} {self.last_name}"
        return f"{self.first_name} {self.last_name}"

    @property
    def age(self):
        """Calculates age from date of birth"""
        if self.date_of_birth:
            today = datetime.today()
            return today.year - self.date_of_birth.year - (
                (today.month, today.day) < (self.date_of_birth.month, self.date_of_birth.day)
            )
        return None

    @property
    def attendance_status(self):
        """Returns attendance status category"""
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
        """Determines if student is at risk"""
        if self.attendance < 75 or (self.cgpa and self.cgpa < 2.0):
            return 'high'
        elif self.attendance < 85 or (self.cgpa and self.cgpa < 2.5):
            return 'medium'
        return 'low'

    def to_dict(self):
        """Converts student object to dictionary"""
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
    user_id = db.Column(db.Integer, default=1)  # For future multi-user support
    search_query = db.Column(db.String(200))
    filters = db.Column(db.Text)  # JSON string of filters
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
    filters = db.Column(db.Text)  # JSON string of filters
    user_id = db.Column(db.Integer, default=1)
    is_public = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<SavedSearch {self.name}>'