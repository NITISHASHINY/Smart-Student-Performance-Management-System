"""
API Test Script
Run with: python test_api.py
"""

import requests
import json

BASE_URL = "http://localhost:5000/api/v1"
s = requests.Session()

def login():
    """Login to get session"""
    response = s.post("http://localhost:5000/login", 
                     data={"username": "admin", "password": "admin123"})
    print("✅ Logged in successfully")

def test_get_all_students():
    """Test GET /students"""
    response = s.get(f"{BASE_URL}/students")
    print(f"\n📋 GET /students: {response.status_code}")
    if response.status_code == 200:
        data = response.json()
        print(f"   Total students: {data['total']}")
        print(f"   Returned: {len(data['students'])}")

def test_get_single_student():
    """Test GET /students/1"""
    response = s.get(f"{BASE_URL}/students/1")
    print(f"\n👤 GET /students/1: {response.status_code}")
    if response.status_code == 200:
        student = response.json()['student']
        print(f"   Name: {student['name']}")
        print(f"   Email: {student['email']}")

def test_create_student():
    """Test POST /students"""
    new_student = {
        "first_name": "Test",
        "last_name": "User",
        "email": "test.user@example.com",
        "grade": "B",
        "attendance": 85,
        "department": "Engineering"
    }
    response = s.post(f"{BASE_URL}/students", json=new_student)
    print(f"\n✨ POST /students: {response.status_code}")
    if response.status_code == 201:
        print(f"   Created: {response.json()['student']['name']}")

def test_update_student():
    """Test PUT /students/1"""
    update_data = {"grade": "A+"}
    response = s.put(f"{BASE_URL}/students/1", json=update_data)
    print(f"\n📝 PUT /students/1: {response.status_code}")
    if response.status_code == 200:
        print(f"   Updated grade to: {response.json()['student']['grade']}")

def test_prediction():
    """Test prediction endpoint"""
    response = s.get("http://localhost:5000/api/predict/student/1")
    print(f"\n🤖 GET /predict/student/1: {response.status_code}")
    if response.status_code == 200:
        pred = response.json()['prediction']
        print(f"   Score: {pred['predicted_score']}")
        print(f"   Risk: {pred['risk_level']}")

def test_stats():
    """Test stats endpoint"""
    response = s.get(f"{BASE_URL}/stats")
    print(f"\n📊 GET /stats: {response.status_code}")
    if response.status_code == 200:
        stats = response.json()['stats']
        print(f"   Total students: {stats['total_students']}")

if __name__ == "__main__":
    login()
    test_get_all_students()
    test_get_single_student()
    test_create_student()
    test_update_student()
    test_prediction()
    test_stats()