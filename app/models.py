from app import db 
from datetime import datetime 
 
class Student(db.Model): 
    __tablename__ = 'students' 
 
    id = db.Column(db.Integer, primary_key=True) 
    student_id = db.Column(db.String(20), unique=True, nullable=False) 
    first_name = db.Column(db.String(50), nullable=False) 
    last_name = db.Column(db.String(50), nullable=False) 
    email = db.Column(db.String(100), unique=True, nullable=False) 
    phone = db.Column(db.String(20)) 
    grade = db.Column(db.String(5)) 
    attendance = db.Column(db.Integer, default=100) 
    department = db.Column(db.String(50)) 
    enrollment_year = db.Column(db.Integer) 
    address = db.Column(db.Text) 
    created_at = db.Column(db.DateTime, default=datetime.utcnow) 
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow) 
 
    @property 
    def full_name(self): 
        return f"{self.first_name} {self.last_name}" 
 
    def to_dict(self): 
        return { 
            'id': self.id, 
            'student_id': self.student_id, 
            'name': self.full_name, 
            'first_name': self.first_name, 
            'last_name': self.last_name, 
            'email': self.email, 
            'phone': self.phone, 
            'grade': self.grade, 
            'attendance': self.attendance, 
            'department': self.department, 
            'enrollment_year': self.enrollment_year, 
            'address': self.address 
        } 
 
    def __repr__(self): 
        return f'<Student {self.full_name}>' 
