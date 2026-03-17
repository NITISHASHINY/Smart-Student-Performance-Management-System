\# 📚 EduTrack Pro - ML Prediction API Documentation



\## Base URL



http://localhost:5000/api





\## Authentication

All API endpoints require authentication. Include session cookie or token.



---



\## Endpoints



\### 1. Single Prediction

\*\*POST\*\* `/api/predict`



Predict performance for a single student.



\#### Request Body

```json

{

&nbsp;   "attendance": 85.0,

&nbsp;   "hours\_studied": 5.5,

&nbsp;   "previous\_marks": 72.0,

&nbsp;   "sleep\_hours": 7.0,

&nbsp;   "department": "Computer Science",

&nbsp;   "gender": "Male",

&nbsp;   "background": "Urban",

&nbsp;   "study\_habit": "Good"

}





