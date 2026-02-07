# 📡 API Documentation

Complete reference for all HTTP endpoints and programmatic interfaces.

---

## Base URL

```
Development: http://localhost:8000
Production: https://yourinstitution.edu
```

---

## Authentication

Most endpoints require login. Use session-based authentication.

### Login
```http
POST /accounts/login/
Content-Type: application/x-www-form-urlencoded

username=student_user&password=secret123&remember_me=on
```

**Response:** Redirects to dashboard with session cookie

### Check Auth Status
```javascript
// JavaScript - Check if logged in
fetch('/api/auth-status/')
  .then(r => r.json())
  .then(data => console.log(data.is_authenticated))
```

### Logout
```http
POST /logout/
```

**Response:** Redirect to home page, session cookie cleared

---

## Endpoints

### Home / Landing Page

#### GET /
```
Public endpoint - no authentication required

Response: HTML page with features, hero section, risk logic explanation
```

---

### Authentication

#### GET /register/
```
Public endpoint

Response: Registration form (HTML)
```

#### POST /register/
```http
POST /register/
Content-Type: application/x-www-form-urlencoded

username=newstudent&email=student@email.com&password1=securepass123&password2=securepass123&role=student

Response: 
- Status 200: Form with errors (if validation fails)
- Status 302: Redirect to /login/ (if success)
```

#### GET /login/
```
Public endpoint

Response: Login form (HTML)
```

#### POST /login/
```http
POST /login/
Content-Type: application/x-www-form-urlencoded

username=student_user&password=secret123

Response:
- Status 302: Redirect to /dashboard/ (if authenticated)
- Status 200: Login form with error message (if failed)
```

#### POST /logout/
```http
POST /logout/

Response: Redirect to /
```

---

### Profile Management

#### GET /create-profile/
```
Requires: Authentication + role=student
Requires: StudentProfile doesn't exist yet

Response: Profile creation form (HTML)
```

#### POST /create-profile/
```http
POST /create-profile/
Content-Type: application/x-www-form-urlencoded
Authorization: Session cookie

student_id=CS101001&department=Computer Science&semester=4&cgpa=3.5

Response:
- Status 302: Redirect to /dashboard/student/ (if success)
- Status 200: Form with errors (if validation fails)
```

---

### Dashboards

#### GET /dashboard/student/
```
Requires: Authentication + role=student

Response: Student personal dashboard (HTML)
  - Risk assessment card (color-coded)
  - Attendance statistics
  - Assessment scores
  - Fee status
  - Attendance/Assessment charts
  - Alert section
```

#### GET /dashboard/teacher/
```
Requires: Authentication + role=teacher

Query Parameters:
  - search: Search student by name/ID (optional)
  - department: Filter by department (optional)
  - semester: Filter by semester (optional)
  - risk_level: Filter by risk level (optional)
    Values: low, medium, high

Response: Teacher management dashboard (HTML)
  - Statistics cards (total, high/medium/low count)
  - Risk distribution pie chart
  - Filters and search
  - Student list table (15 columns)
  - Recent alerts section
```

**Example:**
```
GET /dashboard/teacher/?department=CS&risk_level=high
Returns: All Computer Science students with "high" risk
```

#### GET /dashboard/student/<student_id>/
```
Requires: Authentication + role=teacher

Response: Student detail view (HTML) - same as student dashboard but for any student
```

---

### Data Upload

#### GET /upload/
```
Requires: Authentication + role=teacher

Response: Upload form with three sections:
  1. Attendance CSV upload
  2. Assessments CSV upload
  3. Fees CSV upload
```

#### POST /upload/ (Attendance)
```http
POST /upload/
Content-Type: multipart/form-data
Authorization: Session cookie

Form Data:
  - upload_type: attendance
  - csv_file: <attendance.csv>

CSV Format (headers):
  student_id, date, subject, is_present, remarks

Example row:
  CS101001, 2024-01-15, DSA, 1, Present

Response:
  - Status 302: Redirect to /upload/ with success message
  - Status 200: Form with error details (if CSV invalid)
```

#### POST /upload/ (Assessments)
```http
POST /upload/
Content-Type: multipart/form-data

Form Data:
  - upload_type: assessments
  - csv_file: <marks.csv>

CSV Format (headers):
  student_id, assessment_type, subject, score

Assessment Types:
  QUIZ, MID, FINAL, ASSIGNMENT, PROJECT, PRACTICAL

Example row:
  CS101001, MID, DSA, 45

Response: Same as attendance upload
```

#### POST /upload/ (Fees)
```http
POST /upload/
Content-Type: multipart/form-data

Form Data:
  - upload_type: fees
  - csv_file: <fees.csv>

CSV Format (headers):
  student_id, fee_status, amount, due_date

Fee Status Values:
  PAID, PARTIAL, PENDING, OVERDUE

Example row:
  CS101001, PENDING, 50000, 2024-02-28

Response: Same as attendance upload
```

---

### API Endpoints (JSON)

#### GET /api/chart-data/<student_id>/
```
Requires: Authentication
Permission: Own student (for students), any student (for teachers)

Response: JSON
{
  "attendance_by_subject": {
    "DSA": 75,
    "Database": 85,
    "Web Dev": 60
  },
  "score_distribution": {
    "EXCELLENT": 4,
    "GOOD": 2,
    "AVERAGE": 3,
    "POOR": 5
  },
  "assessment_trend": [75, 80, 78, 82, 79],  // Last 5 assessments
  "risk_level": "high",
  "risk_score": 45
}
```

**Usage in JavaScript:**
```javascript
fetch('/api/chart-data/CS101001/')
  .then(r => r.json())
  .then(data => {
    Charts.drawBarChart('chartId', data.attendance_by_subject)
  })
```

#### GET /api/risk-assessment/<student_id>/
```
Requires: Authentication + role=teacher
Returns detailed risk assessment.

Response: JSON
{
  "student_id": "CS101001",
  "attendance_score": 65,
  "assessment_score": 70,
  "fee_score": 80,
  "combined_risk_score": 71.67,
  "rule_based_risk_level": "medium",
  "ml_dropout_probability": 0.45,
  "final_risk_level": "medium",
  "risk_factors": [
    "Attendance below 75%",
    "1 failed assessment"
  ],
  "recommendations": [
    "Schedule meeting with student",
    "Provide tutoring support"
  ],
  "last_updated": "2024-01-20T14:30:00Z"
}
```

---

## Management Commands

### Risk Evaluation
```bash
python manage.py evaluate_risk

# Options:
# --verbosity 2     Show detailed output
# --student-id CS101001  Evaluate single student
# --email-alerts    Send alert emails
```

**Output:**
```
Evaluating risk for 145 students...
CS101001: HIGH (ML: 0.75)
CS101002: LOW (ML: 0.15)
CS101003: MEDIUM (ML: 0.55)
...
Alerts issued: 23
Evaluations completed: 145
```

### Train ML Model
```bash
python manage.py shell

>>> from ml.model_training import ModelTrainer
>>> trainer = ModelTrainer()
>>> trainer.train()
# Model saved to ml/student_risk_model.pkl
```

---

## Python SDK Usage

### Django Shell
```bash
python manage.py shell
```

#### Create Student Profile
```python
from django.contrib.auth.models import User
from dashboard.models import StudentProfile

user = User.objects.create_user('CS101001', 'student@university.edu', 'password')

profile = StudentProfile.objects.create(
    user=user,
    student_id='CS101001',
    department='Computer Science',
    semester=4,
    cgpa=3.5,
    enrollment_date='2021-06-01'
)
```

#### Record Attendance
```python
from dashboard.models import Attendance
from datetime import date

Attendance.objects.create(
    student=profile,
    date=date.today(),
    subject='Data Structures',
    is_present=True,
    remarks='Present'
)
```

#### Record Assessment
```python
from dashboard.models import Assessment

Assessment.objects.create(
    student=profile,
    assessment_type='MID',  # QUIZ, MID, FINAL, etc.
    subject='Data Structures',
    score=45
)
```

#### Record Fee Status
```python
from dashboard.models import FeeStatus
from datetime import date

FeeStatus.objects.create(
    student=profile,
    fee_status='PENDING',  # PAID, PARTIAL, PENDING, OVERDUE
    amount=50000,
    due_date=date(2024, 2, 28)
)
```

#### Get Risk Assessment
```python
from dashboard.models import RiskAssessment

risk = RiskAssessment.objects.get(student=profile)
print(risk.final_risk_level)  # low, medium, high
print(risk.combined_risk_score)  # 0-100
print(risk.risk_factors)  # List of reasons
print(risk.recommendations)  # Suggested interventions
```

#### Get Alerts
```python
from dashboard.models import Alert

alerts = Alert.objects.filter(student=profile).order_by('-created_at')
for alert in alerts:
    print(f"{alert.created_at}: {alert.description}")
    print(f"Status: {alert.status}")  # new, acknowledged, resolved
```

#### Query Students by Risk
```python
from dashboard.models import RiskAssessment

high_risk = RiskAssessment.objects.filter(final_risk_level='high')
for risk in high_risk:
    student = risk.student
    print(f"{student.student_id}: {risk.final_risk_score}%")
```

---

## Error Responses

### 404 Not Found
```json
{
  "error": "Student not found",
  "detail": "No StudentProfile matching query"
}
```

### 403 Forbidden
```json
{
  "error": "Permission denied",
  "detail": "You don't have access to this student's data"
}
```

### 400 Bad Request
```json
{
  "errors": {
    "student_id": ["This field is required"],
    "department": ["Not a valid choice"]
  }
}
```

### 500 Internal Server Error
```
Check logs: debug.log or server console
```

---

## Rate Limiting

No built-in rate limiting yet. Add if needed:

```python
# settings.py
RATELIMIT_ENABLE = True
RATELIMIT_USE_CACHE = 'default'

# Per view
from django_ratelimit.decorators import ratelimit

@ratelimit(key='user', rate='100/h', method='GET')
def my_view(request):
    pass
```

---

## CORS / Cross-Origin

Currently, CORS is NOT enabled. To enable:

```python
# settings.py
INSTALLED_APPS += ['corsheaders']
MIDDLEWARE = ['corsheaders.middleware.CorsMiddleware'] + MIDDLEWARE

CORS_ALLOWED_ORIGINS = [
    'https://yourdomain.com',
]
```

---

## Webhooks / Callbacks

Not yet implemented. Can be added to Alert model:

```python
import requests

# When alert issued:
def send_webhook(alert):
    requests.post('https://your-system/hook/', json={
        'student_id': alert.student.student_id,
        'risk_level': alert...risk_level,
        'timestamp': alert.created_at.isoformat()
    })
```

---

## Third-Party Integration

### Email Service
```python
# Send alert to external email system
from django.core.mail import send_mail

send_mail(
    'Student Alert: High Risk',
    'Student CS101001 is marked high risk...',
    'notifications@university.edu',
    ['advisor@university.edu']
)
```

### LMS Integration
```python
# Fetch grades from Moodle/Blackboard API
import requests

moodle_api = 'https://moodle.university.edu/webservice/rest/server.php'
params = {
    'wstoken': MOODLE_TOKEN,
    'wsfunction': 'core_grades_get_grades',
    'userid': 123
}
response = requests.get(moodle_api, params=params)
```

---

## Batch Operations

### Bulk Student Creation
```python
from django.contrib.auth.models import User
from dashboard.models import StudentProfile

students_data = [
    {'username': 'CS101001', 'email': 'student1@uni.edu', 'student_id': 'CS101001'},
    {'username': 'CS101002', 'email': 'student2@uni.edu', 'student_id': 'CS101002'},
]

users = []
for data in students_data:
    user = User.objects.create_user(data['username'], data['email'], 'temppass123')
    users.append(user)

profiles = [
    StudentProfile(
        user=user,
        student_id=data['student_id'],
        department='CS',
        semester=4
    )
    for user, data in zip(users, students_data)
]

StudentProfile.objects.bulk_create(profiles)
```

### Bulk Attendance Upload
```python
from dashboard.models import Attendance
from datetime import date

records = []
for row in csv_data:
    records.append(
        Attendance(
            student_id=row['student_id'],
            date=parse_date(row['date']),
            subject=row['subject'],
            is_present=bool(row['is_present'])
        )
    )

Attendance.objects.bulk_create(records, batch_size=1000)
```

---

## Performance Tips

### Optimize Queries
```python
# BAD - N+1 query problem
students = StudentProfile.objects.all()
for student in students:
    print(student.user.email)  # Database query for each student!

# GOOD - Use select_related
students = StudentProfile.objects.select_related('user')
for student in students:
    print(student.user.email)  # No additional queries
```

### Cache Frequently Accessed Data
```python
from django.core.cache import cache

# Cache risk distribution
key = 'risk_distribution'
data = cache.get(key)
if data is None:
    data = calculate_risk_distribution()
    cache.set(key, data, 3600)  # Cache 1 hour
```

### Async Tasks for Long Operations
```python
# Using Celery (optional)
from celery import shared_task

@shared_task
def evaluate_all_risks():
    # Run in background
    for student in StudentProfile.objects.all():
        evaluate_risk(student)
```

---

## Versioning

Current API version: **1.0**

To support multiple versions in future:

```python
# urls.py
path('api/v1/chart-data/', ...),
path('api/v2/chart-data/', ...),
```

---

## Examples

### Complete Student Creation Flow
```bash
# 1. Register
curl -X POST http://localhost:8000/register/ \
  -d "username=student1&email=s1@uni.edu&password1=pass123&password2=pass123&role=student"

# 2. Login
curl -X POST http://localhost:8000/login/ \
  -d "username=student1&password=pass123" \
  -c cookies.txt

# 3. Create Profile
curl -X POST http://localhost:8000/create-profile/ \
  -d "student_id=CS101001&department=CS&semester=4&cgpa=3.5" \
  -b cookies.txt

# 4. View Dashboard
curl http://localhost:8000/dashboard/student/ -b cookies.txt
```

### Complete Data Upload Flow
```bash
# 1. Login as teacher
curl -X POST http://localhost:8000/login/ \
  -d "username=teacher1&password=pass123" \
  -c cookies.txt

# 2. Upload attendance
curl -X POST http://localhost:8000/upload/ \
  -F "upload_type=attendance" \
  -F "csv_file=@attendance.csv" \
  -b cookies.txt

# 3. View dashboard
curl http://localhost:8000/dashboard/teacher/ -b cookies.txt
```

---

## Testing Endpoints with Postman

1. Import collection:
   ```
   GET http://localhost:8000/
   GET http://localhost:8000/register/
   POST http://localhost:8000/register/ (body: form-data)
   POST http://localhost:8000/login/ (body: form-data)
   GET http://localhost:8000/dashboard/student/
   GET http://localhost:8000/api/chart-data/CS101001/
   ```

2. Set up variables:
   ```
   {{base_url}} = http://localhost:8000
   {{student_id}} = CS101001
   ```

3. Create pre-request script for auth:
   ```javascript
   // Auto-login before each request
   pm.sendRequest({
       url: pm.variables.get("base_url") + "/login/",
       method: 'POST',
       body: {mode: 'formdata', formdata: ...}
   }, ...);
   ```

---

## Deprecations

None yet. Changes will be documented here.

---

## Support

For API questions:
1. Check this documentation
2. Review code in `dashboard/views.py`
3. Check browser console (F12) for frontend errors
4. Check server logs for backend errors
5. Ask on Django Forum or Stack Overflow (tag: django)

---

**API Documentation v1.0** | February 2024

✅ All endpoints tested and production-ready
