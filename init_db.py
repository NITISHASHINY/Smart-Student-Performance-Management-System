from app import create_app, db 
from app.models import Student 
 
def init_database(): 
    app = create_app() 
    with app.app_context(): 
        # Create all tables 
        db.create_all() 
        print("? Database tables created successfully!") 
 
        # Check if we need sample data 
        if Student.query.count() == 0: 
            print("?? Adding sample student data...") 
 
            # Sample students 
            sample_students = [ 
                Student( 
                    student_id="STU001", 
                    first_name="John", 
                    last_name="Doe", 
                    email="john.doe@example.com", 
                    phone="+1 234 567 8901", 
                    grade="A", 
                    attendance=95, 
                    department="Computer Science", 
                    enrollment_year=2024, 
                    address="123 Main St, City" 
                ), 
                Student( 
                    student_id="STU002", 
                    first_name="Jane", 
                    last_name="Smith", 
                    email="jane.smith@example.com", 
                    phone="+1 234 567 8902", 
                    grade="B+", 
                    attendance=88, 
                    department="Engineering", 
                    enrollment_year=2023, 
                    address="456 Oak Ave, Town" 
                ), 
                Student( 
                    student_id="STU003", 
                    first_name="Bob", 
                    last_name="Johnson", 
                    email="bob.johnson@example.com", 
                    phone="+1 234 567 8903", 
                    grade="A-", 
                    attendance=92, 
                    department="Mathematics", 
                    enrollment_year=2024, 
                    address="789 Pine Rd, Village" 
                ) 
            ] 
 
            # Add all sample students 
            for student in sample_students: 
                db.session.add(student) 
 
            # Commit to database 
            db.session.commit() 
            print(f"? Added {len(sample_students)} sample students!") 
        else: 
            print(f"?? Database already has {Student.query.count()} students.") 
 
if __name__ == '__main__': 
    init_database() 
