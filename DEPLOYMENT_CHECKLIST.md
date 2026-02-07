# 🚀 Deployment Checklist

Use this checklist to prepare your system for production deployment.

---

## Pre-Deployment Verification

### Local Testing ✅
- [ ] All migrations complete: `python manage.py migrate`
- [ ] Superuser created: `python manage.py createsuperuser`
- [ ] Server runs: `python manage.py runserver`
- [ ] Admin panel works: `http://localhost:8000/admin/`
- [ ] Home page loads: `http://localhost:8000/`
- [ ] Registration works
- [ ] Login works
- [ ] Student dashboard displays
- [ ] Teacher dashboard displays
- [ ] CSV upload works
- [ ] Risk evaluation works: `python manage.py evaluate_risk`
- [ ] Charts render correctly
- [ ] No console errors (check browser F12)

---

## Settings Configuration

### In `edutech/settings.py`

```python
# Change these before deployment:

DEBUG = False  # ❌ MUST BE FALSE in production

ALLOWED_HOSTS = ['yourinstitution.edu', 'www.yourinstitution.edu']

SECRET_KEY = os.environ.get('SECRET_KEY', 'fallback-key')
# Store actual secret in environment variable

SECURE_SSL_REDIRECT = True  # Redirect HTTP to HTTPS

SESSION_COOKIE_SECURE = True  # Only send over HTTPS

CSRF_COOKIE_SECURE = True  # CSRF token only over HTTPS

SECURE_BROWSER_XSS_FILTER = True

SECURE_CONTENT_SECURITY_POLICY = {
    'default-src': ("'self'",),
}
```

---

## Database Migration

### From SQLite to PostgreSQL

1. **Install PostgreSQL**
   ```bash
   pip install psycopg2-binary
   ```

2. **Create PostgreSQL database**
   ```sql
   CREATE DATABASE edutech_db;
   CREATE USER edutech_user WITH PASSWORD 'strong_password';
   GRANT ALL PRIVILEGES ON DATABASE edutech_db TO edutech_user;
   ```

3. **Update settings.py**
   ```python
   DATABASES = {
       'default': {
           'ENGINE': 'django.db.backends.postgresql',
           'NAME': 'edutech_db',
           'USER': 'edutech_user',
           'PASSWORD': os.environ.get('DB_PASSWORD'),
           'HOST': 'localhost',
           'PORT': '5432',
       }
   }
   ```

4. **Migrate data**
   ```bash
   python manage.py migrate
   ```

---

## Static Files & Media

### Collect Static Files
```bash
python manage.py collectstatic --noinput
```

Creates `staticfiles/` directory with all CSS, JS, images.

### Configure Web Server (Nginx)
```nginx
location /static/ {
    alias /path/to/edutech/staticfiles/;
}

location /media/ {
    alias /path/to/edutech/media/;
}
```

---

## Web Server Setup

### Option 1: Gunicorn + Nginx

1. **Install Gunicorn**
   ```bash
   pip install gunicorn
   ```

2. **Create systemd service** (`/etc/systemd/system/edutech.service`)
   ```ini
   [Unit]
   Description=edutech Gunicorn
   After=network.target

   [Service]
   User=www-data
   WorkingDirectory=/path/to/edutech
   Environment="PATH=/path/to/edutech/venv/bin"
   ExecStart=/path/to/edutech/venv/bin/gunicorn \
       --workers 4 \
       --bind unix:/path/to/edutech/edutech.sock \
       edutech.wsgi:application

   [Install]
   WantedBy=multi-user.target
   ```

3. **Start service**
   ```bash
   sudo systemctl start edutech
   sudo systemctl enable edutech
   ```

4. **Configure Nginx**
   ```bash
   sudo nano /etc/nginx/sites-available/edutech
   # Add server block (see below)
   sudo ln -s /etc/nginx/sites-available/edutech /etc/nginx/sites-enabled/
   ```

5. **Nginx configuration**
   ```nginx
   server {
       listen 443 ssl http2;
       server_name yourinstitution.edu;

       ssl_certificate /path/to/cert.pem;
       ssl_certificate_key /path/to/key.pem;

       client_max_body_size 10M;

       location / {
           proxy_pass http://unix:/path/to/edutech/edutech.sock;
           proxy_set_header Host $host;
           proxy_set_header X-Real-IP $remote_addr;
           proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
           proxy_set_header X-Forwarded-Proto $scheme;
       }

       location /static/ {
           alias /path/to/edutech/staticfiles/;
           expires 30d;
       }

       location /media/ {
           alias /path/to/edutech/media/;
       }
   }

   # Redirect HTTP to HTTPS
   server {
       listen 80;
       server_name yourinstitution.edu;
       return 301 https://$server_name$request_uri;
   }
   ```

### Option 2: Docker (Recommended)

Create `Dockerfile`:
```dockerfile
FROM python:3.9-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
RUN python manage.py collectstatic --noinput

EXPOSE 8000
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "edutech.wsgi:application"]
```

Create `docker-compose.yml`:
```yaml
version: '3'

services:
  db:
    image: postgres:13
    environment:
      POSTGRES_DB: edutech_db
      POSTGRES_USER: edutech_user
      POSTGRES_PASSWORD: ${DB_PASSWORD}
    volumes:
      - postgres_data:/var/lib/postgresql/data

  web:
    build: .
    command: gunicorn edutech.wsgi:application --bind 0.0.0.0:8000
    ports:
      - "8000:8000"
    environment:
      DEBUG: "False"
      SECRET_KEY: ${SECRET_KEY}
      DB_PASSWORD: ${DB_PASSWORD}
    depends_on:
      - db
    volumes:
      - ./media:/app/media

volumes:
  postgres_data:
```

---

## Email Configuration

### Gmail SMTP
```python
# settings.py
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = 'smtp.gmail.com'
EMAIL_PORT = 587
EMAIL_USE_TLS = True
EMAIL_HOST_USER = os.environ.get('EMAIL_USER')
EMAIL_HOST_PASSWORD = os.environ.get('EMAIL_PASSWORD')

# Use app-specific password for Gmail
```

### SendGrid
```python
import sendgrid
EMAIL_BACKEND = 'sendgrid_backend.SendgridBackend'
SENDGRID_API_KEY = os.environ.get('SENDGRID_API_KEY')
```

### Send Test Email
```bash
python manage.py shell
from django.core.mail import send_mail
send_mail('Test', 'Message', 'from@email.com', ['to@email.com'])
```

---

## SSL/HTTPS Certificate

### Using Let's Encrypt (Free)

```bash
sudo apt-get install certbot python3-certbot-nginx
sudo certbot certonly --nginx -d yourinstitution.edu
sudo certbot renew --dry-run  # Test auto-renewal
```

### Manual certificate (paid)
- Purchase from Certificate Authority
- Place in `/etc/ssl/certs/`
- Reference in Nginx config

---

## Environment Variables

### Create `.env` file
```
SECRET_KEY=your-secret-key-here
DEBUG=False
ALLOWED_HOSTS=yourinstitution.edu,www.yourinstitution.edu
DB_NAME=edutech_db
DB_USER=edutech_user
DB_PASSWORD=strong_password
DB_HOST=localhost
DB_PORT=5432
EMAIL_USER=notifications@yourinstitution.edu
EMAIL_PASSWORD=app_password_here
```

### Load in settings.py
```python
from decouple import config
SECRET_KEY = config('SECRET_KEY')
DEBUG = config('DEBUG', default=False, cast=bool)
```

---

## Scheduled Tasks

### Risk Evaluation (Daily)

**Option 1: Cron** (Linux/macOS)
```bash
crontab -e

# Add this line to run daily at 8 AM
0 8 * * * cd /path/to/edutech && /path/to/venv/bin/python manage.py evaluate_risk
```

**Option 2: APScheduler** (Any platform)
```bash
pip install django-apscheduler
```

```python
# settings.py
INSTALLED_APPS = [
    # ...
    'django_apscheduler',
]

APSCHEDULER_DATETIME_FORMAT = "N j, Y, f:s a"
APSCHEDULER_RUN_NOW_TIMEOUT = 25

# Configure schedule in admin panel or programmatically
```

**Option 3: Celery** (For large systems)
```bash
pip install celery redis django-celery-beat
```

---

## Backups

### Database Backup
```bash
# PostgreSQL
pg_dump edutech_db > backup.sql

# Restore
psql edutech_db < backup.sql

# Automate daily
0 2 * * * pg_dump edutech_db > /backups/edutech_$(date +\%Y\%m\%d).sql
```

### Media Files Backup
```bash
tar -czf media_backup.tar.gz media/
# Store in secure location
```

### Backup Script
```bash
#!/bin/bash
BACKUP_DIR="/backups/edutech"
mkdir -p $BACKUP_DIR

# Database
pg_dump edutech_db > $BACKUP_DIR/db_$(date +%Y%m%d).sql

# Media files
tar -czf $BACKUP_DIR/media_$(date +%Y%m%d).tar.gz /path/to/edutech/media

# Keep last 30 days
find $BACKUP_DIR -type f -mtime +30 -delete
```

---

## Monitoring

### Application Monitoring
```bash
pip install django-extensions django-debug-toolbar
```

### Log Monitoring
```python
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'handlers': {
        'file': {
            'level': 'ERROR',
            'class': 'logging.FileHandler',
            'filename': '/var/log/edutech/error.log',
        },
    },
    'root': {
        'handlers': ['file'],
        'level': 'ERROR',
    },
}
```

### Performance Monitoring
- Monitor database query times
- Monitor view response times
- Monitor server resource usage (CPU, RAM, disk)

---

## Security Hardening

### Django Security
- [ ] `SECURE_SSL_REDIRECT = True`
- [ ] `SESSION_COOKIE_SECURE = True`
- [ ] `CSRF_COOKIE_SECURE = True`
- [ ] `SECURE_BROWSER_XSS_FILTER = True`
- [ ] `SECURE_CONTENT_SECURITY_POLICY` configured
- [ ] Regular security updates: `pip list --outdated`

### Server Security
- [ ] Firewall configured (allow only ports 80, 443)
- [ ] SSH key-based authentication only
- [ ] Fail2Ban installed (prevent brute force)
- [ ] Regular OS updates: `sudo apt update && sudo apt upgrade`
- [ ] No default credentials remaining

### Data Security
- [ ] Database password is strong (20+ chars)
- [ ] SECRET_KEY is random and strong
- [ ] SSL certificate valid
- [ ] Regular backups tested

---

## Performance Optimization

### Database
```python
# Use select_related() for foreign keys
queryset = StudentProfile.objects.select_related('user')

# Use prefetch_related() for many-to-many
queryset = StudentProfile.objects.prefetch_related('attendance_records')

# Add database indexes
class StudentProfile(models.Model):
    student_id = models.CharField(max_length=20, unique=True, db_index=True)
```

### Caching
```python
from django.views.decorators.cache import cache_page

@cache_page(60 * 5)  # Cache for 5 minutes
def teacher_dashboard(request):
    # ...
```

### Query Optimization
```python
# Use .only() to select specific fields
StudentProfile.objects.only('student_id', 'department')

# Use .exists() instead of .count() when checking if records exist
if StudentProfile.objects.filter(student_id=student_id).exists():
    # ...
```

---

## Testing Before Launch

### Load Testing
```bash
pip install locust

# locustfile.py
from locust import HttpUser, task

class EduTechUser(HttpUser):
    @task
    def view_dashboard(self):
        self.client.get("/dashboard/teacher/")

# Run: locust -f locustfile.py
```

### Browser Compatibility
- [ ] Chrome latest
- [ ] Firefox latest
- [ ] Safari latest
- [ ] Edge latest
- [ ] Mobile browsers

### Accessibility
- [ ] Keyboard navigation works
- [ ] Screen reader compatible
- [ ] Color blind friendly
- [ ] Sufficient contrast ratio

---

## Post-Launch

### Monitor First Week
- [ ] Check error logs daily
- [ ] Monitor database size
- [ ] Monitor server resources
- [ ] Get user feedback
- [ ] Test all features

### Regular Maintenance
- [ ] Weekly security updates check
- [ ] Monthly backup verification
- [ ] Quarterly performance review
- [ ] Quarterly data archival

### User Support
- [ ] Document known issues
- [ ] Create FAQ page
- [ ] Monitor feedback
- [ ] Plan improvements

---

## Rollback Plan

If something goes wrong:

```bash
# Restore from backup
psql edutech_db < /backups/edutech_<date>.sql

# Stop web server
sudo systemctl stop edutech

# Restore previous code version
git checkout previous-tag

# Run migrations
python manage.py migrate

# Start web server
sudo systemctl start edutech
```

---

## Launch Day Checklist

- [ ] All tests pass locally
- [ ] Database backups working
- [ ] Email configuration tested
- [ ] SSL certificate installed
- [ ] Access logs configured
- [ ] Error logs configured
- [ ] Monitoring tools active
- [ ] Team trained on system
- [ ] Documentation reviewed
- [ ] Rollback plan ready
- [ ] Go live at off-peak time
- [ ] Monitor closely first hour
- [ ] Send welcome emails to users

---

**Deployment Checklist v1.0** | February 2024

✅ Ready for production deployment!
