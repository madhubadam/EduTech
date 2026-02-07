# Setup Guide: Early Student Dropout Risk Prediction System

Complete step-by-step instructions to get the system running on your machine.

## Prerequisites

- Python 3.8 or higher
- pip (Python package manager)
- Git (optional, if cloning)

## Step 1: Prepare Your Environment

### On Windows PowerShell:

```powershell
# Navigate to the edutech folder
cd c:\Users\YourUsername\OneDrive\Desktop\edutech

# Create virtual environment
python -m venv venv

# Activate virtual environment
.\venv\Scripts\Activate.ps1

# You should see (venv) at the start of your PowerShell prompt
```

### On macOS/Linux Terminal:

```bash
cd ~/Desktop/edutech
python3 -m venv venv
source venv/bin/activate
# You should see (venv) at the start of your terminal
```

## Step 2: Install Dependencies

With the virtual environment activated, run:

```bash
pip install -r requirements.txt
```

This installs:
- Django 4.2.4
- scikit-learn 1.3.0
- pandas 2.0.3
- numpy 1.24.3

**Wait for installation to complete** (about 2-3 minutes on first install).

## Step 3: Initialize the Database

```bash
python manage.py migrate
```

This creates `db.sqlite3` with all required database tables. You should see output like:

```
Operations to perform:
  Apply all migrations: admin, auth, contenttypes, sessions, dashboard
Running migrations:
  Applying contenttypes.0001_initial... OK
  Applying auth.0001_initial... OK
  ... (more migrations)
  Applying dashboard.0001_initial... OK
```

## Step 4: Create Administrator Account

```bash
python manage.py createsuperuser
```

You'll be prompted for:
```
Username: admin
Email address: your.email@example.com
Password: ••••••••
Password (again): ••••••••
Superuser created successfully.
```

**Save these credentials** - you'll need them to access `/admin/`.

## Step 5: Create Test Students (Admin Panel)

Before uploading data, you need to create student records:

1. Start the server:
   ```bash
   python manage.py runserver
   ```

2. Open your browser and go to: `http://localhost:8000/admin/`

3. Login with the superuser credentials you created

4. Click on **Student Profiles** and add students:
   - Click **Add Student Profile**
   - Select a User (or create new user in User section first)
   - Enter:
     - **Student ID**: CS101001
     - **Department**: Computer Science
     - **Semester**: 1
   - Click **Save**

5. Repeat for these student IDs:
   - CS101002, CS101003
   - ECE101001, ECE101002
   - ME101001, ME101002

## Step 6: Upload Sample Data

1. Go to: `http://localhost:8000/upload/`

2. **Upload Attendance Data**:
   - File: `data/attendance.csv`
   - Click **Upload Attendance**
   - You should see: "Successfully uploaded X attendance records"

3. **Upload Assessment Data**:
   - File: `data/marks.csv`
   - Click **Upload Assessments**
   - You should see: "Successfully uploaded X assessment records"

4. **Upload Fee Data**:
   - File: `data/fees.csv`
   - Click **Upload Fee Data**
   - You should see: "Successfully uploaded X fee records"

## Step 7: Evaluate Risk (Run Analysis)

```bash
python manage.py evaluate_risk
```

You should see output like:

```
Starting risk evaluation...
CS101001: MEDIUM (ML: 0.45)
CS101002: HIGH (ML: 0.78)
CS101003: LOW (ML: 0.25)
ECE101001: MEDIUM (ML: 0.52)
ECE101002: LOW (ML: 0.30)
ME101001: HIGH (ML: 0.82)
ME101002: LOW (ML: 0.28)

Evaluation complete!
High-risk students: 2
  - CS101002: Student Name
  - ME101001: Student Name
```

## Step 8: Test the System

### As a Student:

1. Go to: `http://localhost:8000/register/`
2. Create a student account:
   - First Name: John
   - Last Name: Doe
   - Username: student1
   - Email: student1@example.com
   - Role: **Student**
   - Password: (at least 8 chars)
3. Complete the profile:
   - Student ID: **CS101001** (must match a student from admin)
   - Department: Computer Science
   - Semester: 1
4. Login and view your dashboard at: `http://localhost:8000/dashboard/`

### As a Teacher:

1. Go to: `http://localhost:8000/register/`
2. Create a teacher account:
   - First Name: Jane
   - Last Name: Smith
   - Username: teacher1
   - Email: teacher1@example.com
   - Role: **Teacher/Mentor**
   - Password: (at least 8 chars)
3. Login and you'll see: `http://localhost:8000/dashboard/teacher/`
   - You should see all 7 students
   - Risk distribution pie chart
   - Alerts for high-risk students

## Common Issues & Solutions

### Issue: "No module named 'django'"
**Solution**: 
```bash
# Ensure virtual environment is activated
pip install -r requirements.txt
```

### Issue: "ModuleNotFoundError: No module named 'dashboard'"
**Solution**:
- Make sure you're in the correct directory (`edutech/`)
- Check that `dashboard/` folder exists with `__init__.py`

### Issue: Database errors when migrating
**Solution**:
```bash
# Backup the database
cp db.sqlite3 db.sqlite3.backup

# Reset migrations
rm db.sqlite3
rm dashboard/migrations/0*
python manage.py makemigrations
python manage.py migrate
```

### Issue: Students don't appear in teacher dashboard
**Solution**:
- Create students first in `/admin/`
- Student ID must match exactly when uploading CSV
- Run `python manage.py evaluate_risk` after uploading data

### Issue: "Chart is not showing"
**Solution**:
- Check browser Developer Tools (F12) for JavaScript errors
- Ensure canvas elements exist in HTML
- Make sure chart data endpoint returns valid JSON

## Daily Operations

### Add a New Student

1. Go to `/admin/`
2. Users → Add User → fill details
3. Student Profiles → Add Student Profile → select user, enter ID/dept/sem

### Batch Data Updates

1. Prepare CSV files with latest data
2. Go to `/upload/`
3. Upload each file type
4. Run `python manage.py evaluate_risk`

### Manage High-Risk Alerts

1. Teacher views `/dashboard/teacher/`
2. See alerts for high-risk students
3. Click on student name to see detailed analysis
4. Click **Acknowledge** to mark alert as handled
5. Provide intervention and track progress

### Schedule Automatic Risk Evaluation

#### Windows (Task Scheduler):

1. Open Task Scheduler
2. Create Basic Task
3. Set schedule (Daily, 8 AM)
4. Action:
   ```
   Program: C:\Users\YourUsername\OneDrive\Desktop\edutech\venv\Scripts\python.exe
   Arguments: manage.py evaluate_risk
   Start in: C:\Users\YourUsername\OneDrive\Desktop\edutech
   ```

#### Linux/macOS (Cron):

```bash
# Edit crontab
crontab -e

# Add this line to run daily at 8 AM
0 8 * * * cd /path/to/edutech && source venv/bin/activate && python manage.py evaluate_risk
```

## What Next?

### Customize for Your Institution

1. **Modify Risk Thresholds**:
   - Edit `dashboard/management/commands/evaluate_risk.py`
   - Adjust attendance percentage, score cutoffs, etc.

2. **Add More Assessment Types**:
   - Edit `StudentProfile.DEPARTMENT_CHOICES` in models.py
   - Run `python manage.py migrate`

3. **Customize Dashboard**:
   - Edit templates in `dashboard/templates/dashboard/`
   - Modify CSS in `dashboard/static/css/style.css`
   - Modify JavaScript in `dashboard/static/js/main.js`

4. **Add Email Alerts**:
   - Edit `django.conf.settings` to add email configuration
   - Uncomment email sending code in `dashboard/management/commands/evaluate_risk.py`

### Production Deployment

When ready for production:

1. **Change DEBUG Mode**:
   ```python
   # In settings.py
   DEBUG = False
   ALLOWED_HOSTS = ['yourinstitution.edu']
   ```

2. **Use PostgreSQL** instead of SQLite:
   ```python
   DATABASES = {
       'default': {
           'ENGINE': 'django.db.backends.postgresql',
           'NAME': 'edutech_db',
           'USER': 'postgres',
           'PASSWORD': 'password',
           'HOST': 'localhost',
           'PORT': '5432',
       }
   }
   ```

3. **Enable HTTPS** and secure cookies

4. **Set strong SECRET_KEY** from environment variable

5. **Deploy** using Gunicorn + Nginx (see Django deployment docs)

## Getting Help

### Check Logs

```bash
# Run with verbose output
python manage.py runserver --verbosity=2

# Check specific command
python manage.py evaluate_risk --help
```

### Django Shell for Debugging

```bash
python manage.py shell

# In Python shell:
>>> from dashboard.models import StudentProfile
>>> StudentProfile.objects.count()  # Check how many students
>>> students = StudentProfile.objects.all()
>>> print(students)
```

### Validate Data

```bash
# Check for data integrity
python manage.py check

# Verify migrations
python manage.py showmigrations
```

## Quick Reference

| Task | Command |
|------|---------|
| Start server | `python manage.py runserver` |
| Create admin | `python manage.py createsuperuser` |
| Update database | `python manage.py migrate` |
| Run analysis | `python manage.py evaluate_risk` |
| Access admin | `http://localhost:8000/admin/` |
| Student dashboard | `http://localhost:8000/dashboard/` |
| Teacher dashboard | `http://localhost:8000/dashboard/teacher/` |
| Upload data | `http://localhost:8000/upload/` |

## You're All Set!

Your system is now ready to:
✅ Track student attendance, scores, and fees
✅ Predict dropout risk using AI + rules
✅ Alert teachers to at-risk students
✅ Support early intervention

**Questions?** Check the README.md for detailed documentation.

Good luck! 🎓
