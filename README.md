# Early Student Dropout Risk Prediction and Alert System

A complete, production-ready web application for identifying at-risk students early through consolidated data analysis and machine learning predictions.

## Features

- ✅ **Data Consolidation**: Merges student data from multiple sources (attendance, test scores, fee status)
- ✅ **Early Detection**: Identifies at-risk students using transparent rule-based logic + ML predictions
- ✅ **Dual Prediction Approach**:
  - **Rule-Based**: Clear, explainable thresholds (attendance < 75%, failed exams > 2, etc.)
  - **Machine Learning**: Logistic Regression model for data-driven predictions
  - **Ensemble**: Combines both approaches for robust final risk assessment
- ✅ **Role-Based Dashboards**: Separate interfaces for students and teachers
- ✅ **Automated Alerts**: Daily risk evaluation with automatic alert generation
- ✅ **CSV Data Import**: Easy upload and processing of batch student data
- ✅ **Color-Coded UI**: Green (Low) / Yellow (Medium) / Red (High) risk visualization
- ✅ **Charts & Analytics**: Attendance trends, score distributions, risk analytics
- ✅ **Minimal Budget**: No external APIs, works with SQLite, suitable for institutions with limited resources

## Tech Stack

- **Frontend**: HTML, CSS, Vanilla JavaScript (Canvas for charts)
- **Backend**: Python, Django 4.2.4
- **Database**: SQLite3 (single file, easy deployment)
- **ML**: Scikit-Learn (Logistic Regression, Random Forest)
- **Data Processing**: Pandas, NumPy

## Installation & Setup

### 1. Create Virtual Environment

```bash
python -m venv venv

# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Initialize Database

```bash
python manage.py migrate
```

This creates the SQLite database with all required tables.

### 4. Create Superuser (Admin Account)

```bash
python manage.py createsuperuser
```

You'll be prompted for username, email, and password. Later, you can promote this user as a teacher in Django admin.

### 5. Run Development Server

```bash
python manage.py runserver
```

Visit `http://localhost:8000` in your browser.

## User Guide

### For Students

1. **Register**: Go to `/register/`, create an account as a "Student"
2. **Complete Profile**: Provide Student ID, Department, Semester
3. **View Dashboard**: See attendance %, test scores, fee status, and risk level
4. **Review Alerts**: Check recommendations if flagged as at-risk
5. **Track Progress**: Monitor your risk level as new data is added

**Color Mapping**:
- 🟢 **Low Risk (Green)**: Performing well, no action needed
- 🟡 **Medium Risk (Yellow)**: Some concerns, engage with tutors
- 🔴 **High Risk (Red)**: Urgent intervention needed, contact mentor

### For Teachers/Mentors

1. **Register as Teacher**: Go to `/register/`, create an account as "Teacher/Mentor"
2. **Upload Data**: Navigate to `/upload/`
   - Upload `attendance.csv`
   - Upload `marks.csv`
   - Upload `fees.csv`
3. **View Teacher Dashboard**: See all students with risk levels in a table
4. **Filter Students**: By department, semester, risk level, or name
5. **Drill-Down View**: Click "View" on a student to see detailed analysis
6. **Manage Alerts**: Acknowledge alerts to track interventions
7. **Generate Reports**: Use the pie chart to monitor risk distribution

## Data Model

### Database Models

```
User (Django built-in)
├── StudentProfile
│   ├── student_id (unique)
│   ├── department (CS, ECE, ME, CE, EEE, BT)
│   ├── semester (1-8)
│   ├── cgpa
│   └── is_active
├── Attendance
│   ├── student
│   ├── subject
│   ├── date
│   ├── is_present
│   └── remarks
├── Assessment
│   ├── student
│   ├── subject
│   ├── assessment_type (QUIZ, MID, FINAL, ASSIGNMENT, PROJECT, PRACTICAL)
│   ├── score (0-100)
│   ├── date
│   └── remarks
├── FeeStatus
│   ├── student
│   ├── total_fee
│   ├── paid_amount
│   ├── status (PAID, PENDING, OVERDUE, PARTIAL)
│   ├── due_date
│   ├── is_overdue
│   └── last_payment_date
└── RiskAssessment (stores predictions)
    ├── student
    ├── attendance_score
    ├── assessment_score
    ├── fee_score
    ├── combined_risk_score
    ├── rule_based_risk_level
    ├── ml_dropout_probability
    ├── final_risk_level
    ├── risk_factors (text)
    ├── recommendations
    └── alert_issued
```

## Risk Assessment Logic

### Rule-Based Thresholds

#### Attendance Score (0-100)
- ≥ 85%: 100 points
- 75-85%: 80 points
- 65-75%: 60 points
- < 65%: 40 points
- 0%: 0 points

#### Assessment Score (0-100)
- Average ≥ 75%: 100 points
- Average 60-75%: 80 points
- Average 50-60%: 60 points
- Average < 50%: 40 points
- No assessments: 50 points (neutral)
- **Penalties**:
  - More than 2 failed (< 40%): -20 points
  - Declining score trend: -10 points

#### Fee Score (0-100)
- PAID: 100 points
- PARTIAL: 70 points
- PENDING (on-time): 60 points
- OVERDUE: 40 points

#### Combined Score (Weighted Average)
```
Combined = (Attendance × 0.35) + (Assessment × 0.35) + (Fee × 0.30)
```

#### Final Risk Level Classification
```
Combined Score → Rule-Based Risk Level
0-30     → HIGH RISK      (Red)
30-70    → MEDIUM RISK    (Yellow)
70-100   → LOW RISK       (Green)
```

### Machine Learning Prediction

**Algorithm**: Logistic Regression

**Features Extracted**:
1. Attendance percentage (normalized 0-1)
2. Average test score (normalized 0-1)
3. Number of failed assessments (normalized)
4. Declining score trend (0 or 1)
5. Fee status code (0=paid, 1=pending, 2=overdue)
6. Days overdue on fees (normalized)
7. Number of subjects with low average

**Training Approach**:
- Generates synthetic data if insufficient real data exists
- Uses class weighting to handle imbalanced data
- Outputs: Dropout probability (0.0 to 1.0)

**ML-Based Risk Level**:
```
Probability > 0.7  → HIGH RISK    (Red)
Probability 0.4-0.7 → MEDIUM RISK  (Yellow)
Probability < 0.4  → LOW RISK     (Green)
```

### Ensemble Final Decision

```
IF (Rule_Level = HIGH OR ML_Level = HIGH)
    THEN Final_Level = HIGH
ELSE IF (Rule_Level = LOW AND ML_Level = LOW)
    THEN Final_Level = LOW
ELSE
    Final_Level = MEDIUM
```

## CSV File Formats

### attendance.csv
```
student_id,subject,date,is_present
CS101001,Mathematics,2024-01-15,1
CS101001,Mathematics,2024-01-16,0
```

- **is_present**: 1 = present, 0 = absent
- **date**: YYYY-MM-DD format

### marks.csv
```
student_id,subject,assessment_type,score,total_marks,date
CS101001,Mathematics,QUIZ,18,20,2024-01-15
CS101001,Mathematics,MID,65,100,2024-02-01
```

- **assessment_type**: QUIZ, MID, FINAL, ASSIGNMENT, PROJECT, PRACTICAL
- **score**: Marks obtained
- **total_marks**: Total marks available
- **date**: YYYY-MM-DD format

### fees.csv
```
student_id,total_fee,paid_amount,due_date,status
CS101001,50000,50000,2024-06-30,PAID
CS101002,50000,20000,2024-06-30,OVERDUE
```

- **status**: PAID, PENDING, OVERDUE, PARTIAL

## Management Commands

### Run Risk Evaluation

```bash
# Evaluate all students
python manage.py evaluate_risk

# Evaluate specific student
python manage.py evaluate_risk --student-id=CS101001
```

This command:
1. Calculates rule-based scores for all active students
2. Gets ML predictions
3. Combines both into final risk levels
4. Issues alerts for high-risk students
5. Logs results to console

**Expected Output**:
```
Starting risk evaluation...
CS101001: MEDIUM (ML: 0.45)
CS101002: HIGH (ML: 0.78)
CS101003: LOW (ML: 0.25)

Evaluation complete!
High-risk students: 1
  - CS101002: John Doe
```

### Train ML Model (Optional)

```bash
python manage.py shell

from ml.model_training import ModelTrainer
trainer = ModelTrainer()
trainer.train(use_real_data=False)  # Use synthetic data
```

Output: Saves pickled model to `ml/models/dropout_model.pkl`

## Admin Panel

Access Django admin at `/admin/`:
- Username/Password: Your superuser credentials
- Manage all models (Students, Attendance, Assessments, Fees, Risk Assessments)
- View student profiles with color-coded risk levels
- Edit and delete records as needed

## API Endpoints

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/` | GET | Home page |
| `/login/` | GET, POST | User login |
| `/register/` | GET, POST | User registration |
| `/logout/` | GET | User logout |
| `/dashboard/` | GET | Student dashboard |
| `/dashboard/teacher/` | GET | Teacher dashboard |
| `/student/<id>/` | GET | Student detail view |
| `/upload/` | GET, POST | CSV file upload |
| `/alert/<id>/acknowledge/` | POST | Acknowledge alert |
| `/api/chart-data/<id>/` | GET JSON | Chart data for student |

## Directory Structure

```
edutech/
├── manage.py                      # Django management script
├── requirements.txt               # Python dependencies
├── db.sqlite3                     # SQLite database (created after migrate)
│
├── edutech/                       # Project settings
│   ├── __init__.py
│   ├── settings.py                # Django configuration
│   ├── urls.py                    # Main URL routing
│   ├── asgi.py
│   └── wsgi.py
│
├── dashboard/                     # Main application
│   ├── migrations/                # Database migrations
│   ├── management/commands/
│   │   └── evaluate_risk.py       # Risk evaluation command
│   ├── static/
│   │   ├── css/
│   │   │   └── style.css          # Main stylesheet
│   │   └── js/
│   │       └── main.js            # JavaScript logic & charts
│   ├── templates/dashboard/
│   │   ├── base.html              # Base template
│   │   ├── home.html              # Landing page
│   │   ├── login.html
│   │   ├── register.html
│   │   ├── create_profile.html
│   │   ├── student_dashboard.html
│   │   ├── teacher_dashboard.html
│   │   ├── student_detail.html
│   │   └── upload_data.html
│   ├── __init__.py
│   ├── admin.py                   # Admin site configuration
│   ├── apps.py
│   ├── forms.py                   # Form classes & validation
│   ├── models.py                  # Database models
│   ├── urls.py                    # App URL routing
│   └── views.py                   # View functions
│
├── ml/                            # Machine learning module
│   ├── __init__.py
│   ├── model_training.py          # Model training & prediction
│   └── risk_predictor.py          # Risk prediction wrapper
│
└── data/                          # Sample CSV files
    ├── attendance.csv
    ├── marks.csv
    └── fees.csv
```

## Testing with Sample Data

1. **Create Students (Admin Panel)**:
   - Go to `/admin/`
   - Add students with these IDs: CS101001, CS101002, CS101003, ECE101001, ECE101002, ME101001, ME101002

2. **Upload Sample Data**:
   - Copy CSV files from `data/` folder
   - Upload via `/upload/` page

3. **Run Risk Evaluation**:
   ```bash
   python manage.py evaluate_risk
   ```

4. **View Results**:
   - Login as student to see personal dashboard
   - Login as teacher to see all students with risk levels

## Key Features Explained

### Explainability
Every risk assessment includes:
- **Risk Factors**: Clear indication of why a student is flagged
- **Recommendations**: Actionable interventions (tutoring, fee resolution, etc.)
- **Score Breakdown**: Component scores for attendance, assessments, fees

### Automation
- **Daily Evaluation**: Run `evaluate_risk` command daily via cron
- **Alert Generation**: High-risk students automatically flagged
- **Email Integration**: Prepared for email notifications (configurable)

### Privacy
- All data stored locally in SQLite
- No external API calls or data sharing
- Student dashboards show only personal data
- Teacher can see all students (as expected in institutional context)

### Scalability
- Lightweight: SQLite works well for ~5,000 students
- Fast: Evaluation runs in seconds
- Portable: Single database file, no complex setup

## Troubleshooting

### Database Issues
```bash
# Reset database (WARNING: Deletes all data)
rm db.sqlite3
python manage.py migrate
python manage.py createsuperuser
```

### Student Not Found During Upload
- Ensure student profile exists in `/admin/`
- Check Student ID matches exactly (case-sensitive)

### Charts Not Showing
- Check browser console for JavaScript errors
- Ensure canvas element IDs match JavaScript file
- Verify chart data endpoint returns valid JSON

### ML Model Not Working
- Check `ml/models/` directory exists
- Run `python manage.py shell` to manually train model
- If training fails, system uses fallback rule-based prediction

## Performance Tips

1. **Database Optimization**:
   - Create indexes for frequently filtered fields
   - Use `select_related()` and `prefetch_related()` in queries

2. **Chart Performance**:
   - Limit chart data to last 30 records
   - Use Canvas instead of SVG for better performance

3. **File Uploads**:
   - Split large CSV files into chunks (10,000 rows max)
   - Process uploads asynchronously for large datasets

## Security Considerations

### Production Deployment

1. **Settings.py Changes**:
   ```python
   DEBUG = False
   SECRET_KEY = os.environ.get('SECRET_KEY')  # Use environment variable
   ALLOWED_HOSTS = ['yourdomain.com']
   ```

2. **HTTPS**: Enable SSL/TLS in production

3. **Database**: Use PostgreSQL for production (not SQLite)

4. **Authentication**: Consider adding OAuth for institutional SSO

5. **Data Encryption**: Store sensitive data (fees, CGPA) encrypted

## Future Enhancements

- [ ] Email notifications for alerts
- [ ] Advanced analytics dashboard
- [ ] Intervention tracking
- [ ] Predictive modeling with deep learning
- [ ] Mobile app for students
- [ ] Batch processing for large institutions
- [ ] Multi-institution support
- [ ] Custom rule configuration via UI
- [ ] Excel file support (in addition to CSV)
- [ ] Data export & reporting

## Support & Documentation

For issues or questions:
1. Check console output for error messages
2. Review Django admin for data validation
3. Check `settings.LOGGING` configuration for detailed logs
4. Verify CSV file formats match specifications

## License

This is an open-source educational system. Modify and distribute freely for educational institutions.

## Credits

Developed as a comprehensive system for early student dropout risk prediction and intervention support for educational institutions with minimal resources.

---

**Version**: 1.0
**Last Updated**: February 2024
