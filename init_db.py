from app import create_app, db
from app.models import Student, SearchHistory, SavedSearch
from datetime import datetime

def init_database():
    app = create_app()
    with app.app_context():
        # Create all tables
        db.create_all()
        print("✅ Database tables created successfully!")
        
        # Check if we need sample data
        if Student.query.count() == 0:
            print("📝 Adding sample student data...")
            
            # Sample students with updated fields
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
                    current_address="123 Main St, City",
                    permanent_address="123 Main St, City",
                    city="New York",
                    state="NY",
                    pincode="10001",
                    status="active",
                    is_active=True,
                    cgpa=3.8,
                    current_semester=4,
                    father_name="Robert Doe",
                    mother_name="Mary Doe"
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
                    current_address="456 Oak Ave, Town",
                    permanent_address="456 Oak Ave, Town",
                    city="Boston",
                    state="MA",
                    pincode="02101",
                    status="active",
                    is_active=True,
                    cgpa=3.4,
                    current_semester=6,
                    father_name="John Smith",
                    mother_name="Sarah Smith"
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
                    current_address="789 Pine Rd, Village",
                    permanent_address="789 Pine Rd, Village",
                    city="Chicago",
                    state="IL",
                    pincode="60601",
                    status="active",
                    is_active=True,
                    cgpa=3.6,
                    current_semester=4,
                    father_name="Mike Johnson",
                    mother_name="Lisa Johnson"
                )
            ]
            
            # Add all sample students
            for student in sample_students:
                db.session.add(student)
            
            # Commit to database
            db.session.commit()
            print(f"✅ Added {len(sample_students)} sample students!")
            
            # Add sample saved searches
            print("📝 Adding sample saved searches...")
            sample_searches = [
                SavedSearch(
                    name="At Risk Students",
                    description="Students with attendance below 75%",
                    search_query="at_risk",
                    filters='{"attendance_max": "74"}',
                    is_public=True
                ),
                SavedSearch(
                    name="Top Performers",
                    description="Students with A grade",
                    search_query="top_performers",
                    filters='{"grade": "A"}',
                    is_public=True
                )
            ]
            
            for search in sample_searches:
                db.session.add(search)
            
            db.session.commit()
            print(f" Added {len(sample_searches)} sample saved searches!")
            
        else:
            print(f" Database already has {Student.query.count()} students.")

if __name__ == '__main__':
    init_database()