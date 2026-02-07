# 🔧 Troubleshooting Guide

Solutions to common problems and issues.

---

## Installation Issues

### Problem: `Python not found`
```
'python' is not recognized as an internal or external command
```

**Solution:**
1. Download Python from https://www.python.org
2. Check "Add Python to PATH" during installation
3. Restart terminal/PowerShell
4. Verify: `python --version`

---

### Problem: `pip install` fails with permission error
```
ERROR: Could not install packages due to an EnvironmentError: [Errno 13] Permission denied
```

**Solution:**
```bash
# Option 1: Use virtual environment (RECOMMENDED)
python -m venv venv
source venv/bin/activate  # Linux/macOS
.\venv\Scripts\Activate.ps1  # Windows PowerShell

# Option 2: Use --user flag
pip install -r requirements.txt --user

# Option 3: Use sudo (not recommended)
sudo pip install -r requirements.txt
```

---

### Problem: `ModuleNotFoundError: No module named 'django'`

**Solution:**
1. Verify you're using the virtual environment:
   ```bash
   which python  # Should show venv path
   ```

2. Reinstall packages:
   ```bash
   pip install -r requirements.txt
   ```

3. Check installation:
   ```bash
   pip list | grep Django
   ```

---

### Problem: `psycopg2` installation fails on Windows

**Solution:**
```bash
# Use pre-built wheel instead
pip install psycopg2-binary
```

---

## Database Issues

### Problem: `django.db.utils.OperationalError: no such table: auth_user`

**Solution:**
```bash
python manage.py migrate
python manage.py createsuperuser
```

---

### Problem: Migration conflicts or errors
```
Conflicting migrations detected
```

**Solution:**
```bash
# Reset migrations (development only!)
python manage.py migrate dashboard zero

# Create fresh migration
python manage.py makemigrations dashboard
python manage.py migrate dashboard

# Or manually delete conflicting migration files and retry
```

---

### Problem: Database is locked (using SQLite)
```
sqlite3.OperationalError: database is locked
```

**Solution:**
1. Stop the development server (Ctrl+C)
2. Close any other connections to database
3. Delete `.db-journal` file if it exists
4. Restart server

**Prevention:** Use PostgreSQL for production

---

### Problem: Lost data during reset
```bash
# Backup before reset!
cp db.sqlite3 db.sqlite3.backup

# Then reset if needed
rm db.sqlite3
python manage.py migrate
```

---

## Server Issues

### Problem: `Address already in use` port 8000

```
Error: That port is already in use
```

**Solution:**
```bash
# Use different port
python manage.py runserver 8001

# Or find and kill process using port 8000
# Windows
netstat -ano | findstr :8000
taskkill /PID <PID> /F

# Linux/macOS
lsof -i :8000
kill -9 <PID>
```

---

### Problem: Server doesn't start - no error message

**Solution:**
1. Check python version:
   ```bash
   python --version  # Should be 3.7+
   ```

2. Check settings.py:
   ```python
   # Verify these exist:
   INSTALLED_APPS
   DATABASES
   SECRET_KEY
   ALLOWED_HOSTS
   ```

3. Run with verbose output:
   ```bash
   python manage.py runserver --verbosity 3
   ```

---

### Problem: Static files not loading (images, CSS, JS)

```
Browser console shows 404 errors for /static/...
```

**Solution:**

**Development:**
```bash
# Ensure STATIC_URL is set in settings.py
STATIC_URL = '/static/'
STATICFILES_DIRS = [BASE_DIR / 'static']

# Server should auto-serve in debug mode
# If not, collect static files:
python manage.py collectstatic --noinput
```

**Production:**
```bash
python manage.py collectstatic --noinput

# Configure web server (Nginx/Apache) to serve staticfiles/
# See DEPLOYMENT_CHECKLIST.md
```

---

## Authentication Issues

### Problem: Login always fails

**Solution:**
1. Verify user exists in database:
   ```bash
   python manage.py shell
   >>> from django.contrib.auth.models import User
   >>> User.objects.all()
   ```

2. Create test user:
   ```bash
   python manage.py createsuperuser
   ```

3. Check password:
   ```bash
   # Reset password
   python manage.py changepassword <username>
   ```

---

### Problem: `CSRF token missing or incorrect`

**Solution:**
1. Ensure form includes `{% csrf_token %}`
2. Check CSRF_TRUSTED_ORIGINS in settings.py
3. Clear browser cookies
4. Verify cookie settings in settings.py:
   ```python
   SESSION_COOKIE_AGE = 1209600  # 2 weeks
   CSRF_COOKIE_AGE = 31449600  # 1 year
   ```

---

### Problem: Session expires immediately

**Solution:**
```python
# settings.py
SESSION_COOKIE_AGE = 86400 * 7  # 7 days in seconds
SESSION_EXPIRE_AT_BROWSER_CLOSE = False
SESSION_COOKIE_SECURE = False  # Only True if using HTTPS
SESSION_SAVE_EVERY_REQUEST = True  # Refresh on each request
```

---

### Problem: `login_required` decorator not working

**Solution:**
1. Verify user is authenticated:
   ```python
   if request.user.is_authenticated:
       # User is logged in
   ```

2. Check LOGIN_URL:
   ```python
   # settings.py
   LOGIN_URL = 'login'  # or full URL
   ```

3. Function decorated correctly:
   ```python
   from django.contrib.auth.decorators import login_required
   
   @login_required
   def protected_view(request):
       pass
   ```

---

## Data Upload Issues

### Problem: CSV upload fails with schema error

```
Error: Column 'X' not found in CSV
```

**Solution:**
1. Check CSV headers match template:
   ```
   Attendance: student_id, date, subject, is_present, remarks
   Assessment: student_id, assessment_type, subject, score
   Fees: student_id, fee_status, amount, due_date
   ```

2. View sample files:
   - `data/sample_attendance.csv`
   - `data/sample_marks.csv`
   - `data/sample_fees.csv`

3. Acceptable date formats:
   - `2024-01-15`
   - `01/15/2024`
   - `15-Jan-2024`

---

### Problem: CSV file too large

```
413 Request Entity Too Large
```

**Solution:**
1. Increase file size limit in Nginx:
   ```nginx
   client_max_body_size 100M;
   ```

2. Or split CSV into smaller files

3. Upload in batches

---

### Problem: Encoding errors when uploading CSV

```
UnicodeDecodeError: 'utf-8' codec can't decode byte
```

**Solution:**
1. Save CSV as UTF-8:
   - Excel: Save As → CSV UTF-8
   - LibreOffice: Edit Filter Options → UTF-8

2. If that doesn't work, try different encoding:
   ```python
   # forms.py - modify process_csv() method
   file_content = csv_file.read().decode('latin-1')  # or 'iso-8859-1'
   ```

---

### Problem: Duplicate entries created

**Solution:**
1. Records with same (student_id, date, subject) are updates, not inserts
2. Verify database doesn't have duplicates:
   ```bash
   python manage.py shell
   >>> from dashboard.models import Attendance
   >>> Attendance.objects.filter(student_id='CS101001').count()
   ```

3. If duplicates exist, delete:
   ```bash
   python manage.py shell
   >>> from dashboard.models import Attendance
   >>> Attendance.objects.filter(student_id='CS101001').delete()
   ```

---

## Risk Assessment Issues

### Problem: Risk evaluation produces no alerts

**Solution:**
1. Run evaluation with verbose output:
   ```bash
   python manage.py evaluate_risk --verbosity 2
   ```

2. Check if students exist:
   ```bash
   python manage.py shell
   >>> from dashboard.models import StudentProfile
   >>> StudentProfile.objects.count()
   ```

3. Check if data exists:
   ```bash
   >>> from dashboard.models import Attendance, Assessment, FeeStatus
   >>> Attendance.objects.count()
   >>> Assessment.objects.count()
   >>> FeeStatus.objects.count()
   ```

4. Manually create test data:
   ```bash
   python manage.py shell
   # See QUICK_REFERENCE.md "Creating Test Data" section
   ```

---

### Problem: All students marked high risk

**Solution:**
1. Check risk thresholds in `dashboard/management/commands/evaluate_risk.py`:
   ```python
   # Default thresholds:
   # Attendance: < 75% = risk
   # Assessments: > 2 failures = risk
   # Fees: OVERDUE = risk
   ```

2. Adjust thresholds if needed (institutional standards may differ)

3. Verify sample data was loaded:
   ```bash
   python manage.py shell
   >>> from dashboard.models import Attendance
   >>> Attendance.objects.aggregate(avg_present=Avg('is_present'))
   ```

---

### Problem: ML model fails with `FileNotFoundError`

```
FileNotFoundError: [Errno 2] No such file or directory: 'ml/student_risk_model.pkl'
```

**Solution:**
1. Train the model:
   ```bash
   python manage.py shell
   >>> from ml.model_training import ModelTrainer
   >>> trainer = ModelTrainer()
   >>> trainer.train()
   # Model saved to ml/student_risk_model.pkl
   ```

2. Verify file exists:
   ```bash
   ls -la ml/  # Linux/macOS
   dir ml\     # Windows
   ```

---

### Problem: Risk score doesn't change after visiting

**Solution:**
1. Risk score is updated only when:
   - New attendance record added
   - New assessment record added
   - New fee record added OR fee status changes
   - Management command runs: `python manage.py evaluate_risk`

2. To force update:
   ```bash
   python manage.py evaluate_risk
   ```

---

## Mail/Email Issues

### Problem: Alerts email not sending

```
SMTPAuthenticationError: (535, b'5.7.8 Username and password not accepted')
```

**Solution:**
1. Verify email credentials in settings.py:
   ```python
   EMAIL_HOST_USER = 'your-email@gmail.com'
   EMAIL_HOST_PASSWORD = 'app-specific-password'  # NOT regular password
   ```

2. For Gmail, use app-specific password:
   - Go to myaccount.google.com/security
   - Enable 2-factor authentication
   - Create app password
   - Use this in EMAIL_HOST_PASSWORD

3. Test connection:
   ```bash
   python manage.py shell
   >>> from django.conf import settings
   >>> from django.core.mail import send_mail
   >>> send_mail('Test', 'This is a test', settings.EMAIL_HOST_USER, ['your-email@example.com'])
   ```

---

### Problem: Email provider blocking sends

```
554 Service unavailable: Too many connections from your IP
```

**Solution:**
1. Add delay between sends:
   ```python
   # evaluate_risk.py
   import time
   time.sleep(0.5)  # 0.5 second delay between emails
   ```

2. Use email queue (Celery):
   ```bash
   pip install celery django-celery-beat
   ```

---

## Performance Issues

### Problem: Dashboard loads slowly

**Solution:**
1. Check database queries:
   ```bash
   # Enable query logging in settings.py
   LOGGING = {
       'version': 1,
       'handlers': {
           'console': {'class': 'logging.StreamHandler'},
       },
       'loggers': {
           'django.db.backends': {
               'handlers': ['console'],
               'level': 'DEBUG',
           },
       },
   }
   ```

2. Optimize views with select_related/prefetch_related:
   ```python
   # views.py
   StudentProfile.objects.select_related('user').prefetch_related('attendance_records')
   ```

3. Add database indexes:
   ```python
   # models.py
   class Attendance(models.Model):
       student = models.ForeignKey(StudentProfile, db_index=True)
       created_at = models.DateTimeField(auto_now_add=True, db_index=True)
   ```

---

### Problem: Memory usage high

**Solution:**
1. Check for memory leaks:
   ```bash
   python -m memory_profiler manage.py evaluate_risk
   ```

2. Optimize large queries:
   ```python
   # Instead of loading all records
   records = Attendance.objects.all()  # ❌ Memory heavy
   
   # Use iterator()
   for record in Attendance.objects.iterator(chunk_size=1000):  # ✅ Memory efficient
       process(record)
   ```

---

### Problem: Charts don't render (blank canvas)

**Solution:**
1. Check browser console (F12) for JavaScript errors
2. Verify chart data endpoint:
   ```
   GET /api/chart-data/<student_id>/
   ```
   Should return JSON like:
   ```json
   {"attendance_by_subject": {...}, "score_distribution": {...}}
   ```

3. Check if student has data:
   ```bash
   python manage.py shell
   >>> from dashboard.models import Attendance
   >>> Attendance.objects.filter(student_id='CS101001').count()
   ```

---

## Browser/Frontend Issues

### Problem: Layout broken on mobile

**Solution:**
1. Check viewport meta tag in `base.html`:
   ```html
   <meta name="viewport" content="width=device-width, initial-scale=1.0">
   ```

2. Test responsive CSS:
   - Open browser DevTools (F12)
   - Press Ctrl+Shift+M for responsive mode
   - Test at 320px, 768px, 1024px widths

3. Common issues:
   - Tables overflow: See `style.css` table-responsive class
   - Navigation collapses: Mobile menu in `base.html`

---

### Problem: Form validation not working

**Solution:**
1. Check form includes method="POST":
   ```html
   <form method="POST">
       {% csrf_token %}
       {{ form.as_p }}
       <button type="submit">Submit</button>
   </form>
   ```

2. Verify JavaScript validation in `main.js`:
   ```javascript
   FormValidator.validateForm(formId)
   ```

3. Check browser console for errors (F12)

---

### Problem: Dropdown/Select not showing options

**Solution:**
1. Ensure form is rendered:
   ```html
   {{ form.role }}  <!-- or -->
   <select name="role">
       <option>Student</option>
       <option>Teacher</option>
   </select>
   ```

2. Check CSS selects aren't hidden:
   ```css
   select { display: block; }
   ```

---

## Admin Panel Issues

### Problem: Admin panel inaccessible

```
404 Page not found: /admin/
```

**Solution:**
1. Ensure django.contrib.admin in INSTALLED_APPS:
   ```python
   # settings.py
   INSTALLED_APPS = [
       'django.contrib.admin',
       # ...
   ]
   ```

2. Verify URL is included:
   ```python
   # main urls.py
   path('admin/', admin.site.urls),
   ```

3. Create superuser:
   ```bash
   python manage.py createsuperuser
   ```

---

### Problem: Models don't show in admin

**Solution:**
Register in `dashboard/admin.py`:
```python
from django.contrib import admin
from .models import StudentProfile

@admin.register(StudentProfile)
class StudentProfileAdmin(admin.ModelAdmin):
    list_display = ['student_id', 'user', 'department']
```

---

## Backup/Recovery Issues

### Problem: Backup file corrupted

**Solution:**
1. Keep multiple backup copies
2. Test restoration regularly:
   ```bash
   # Create test database
   cp db.sqlite3 db.sqlite3.test
   
   # Restore from backup
   cp backup.sql db.backup
   ```

3. Use automated backups (see DEPLOYMENT_CHECKLIST.md)

---

### Problem: Can't restore from backup

**Solution:**
1. Verify backup file isn't corrupted:
   ```bash
   file backup.sql  # Should show text file
   head backup.sql  # Should show SQL commands
   ```

2. Check database permissions:
   ```bash
   sudo chown $USER: db.sqlite3
   chmod 644 db.sqlite3
   ```

3. Restore step by step:
   ```bash
   python manage.py flush  # Empty database
   python manage.py migrate  # Recreate schema
   # Then manually restore data
   ```

---

## Logging & Debugging

### Enable Debug Logging

```python
# settings.py
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'verbose': {
            'format': '{levelname} {asctime} {module} {message}',
            'style': '{',
        },
    },
    'handlers': {
        'file': {
            'level': 'DEBUG',
            'class': 'logging.FileHandler',
            'filename': 'debug.log',
            'formatter': 'verbose',
        },
    },
    'root': {
        'handlers': ['file'],
        'level': 'DEBUG',
    },
}
```

Check logs:
```bash
tail -f debug.log  # Follow log file
grep ERROR debug.log  # Find errors
```

---

### Python Debugger

```python
# In views.py - add at suspicious line
import pdb; pdb.set_trace()

# Then when running server:
# Server will pause, drop to debugger prompt
# Commands: n (next), s (step), c (continue), l (list), p variable_name
```

---

## Getting Help

### Collect Information for Support

Before asking for help, gather:
1. Error message (full stack trace)
2. Python version: `python --version`
3. Django version: `django-admin --version`
4. Recent changes made
5. Steps to reproduce
6. System info: OS, memory, disk space

### Where to Get Help

- **Django Documentation:** https://docs.djangoproject.com
- **Django Forum:** https://forum.djangoproject.com
- **Stack Overflow:** Tag with `django`, `python`
- **Project Issues:** Check existing GitHub issues
- **Community Chat:** Django Discord server

---

## Quick Fixes

| Issue | Quick Fix |
|-------|-----------|
| Blank page | Check DEBUG, run migrations |
| 404 error | Check URLs, static file path |
| 500 error | Check logs, check syntax |
| Slow page | Optimize queries, add indexes |
| No emails | Check EMAIL settings, auth |
| Forms don't submit | Check CSRF token, method=POST |
| Styling broken | Collect static files |
| Charts blank | Check JS console errors |

---

**Troubleshooting Guide v1.0** | February 2024

✅ For more help, see README.md or SETUP_GUIDE.md
