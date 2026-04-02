import requests
import json

# Login
s = requests.Session()
login_resp = s.post('http://127.0.0.1:5000/login', 
                    data={'username': 'admin', 'password': 'admin123'})

# Get prediction for student 1
resp = s.get('http://127.0.0.1:5000/api/predict/student/2')

print(f"Status: {resp.status_code}")
print("="*50)
print("PREDICTION RESULT")
print("="*50)

if resp.status_code == 200:
    data = resp.json()
    print(json.dumps(data, indent=2))
else:
    print(f"Error: {resp.text}")