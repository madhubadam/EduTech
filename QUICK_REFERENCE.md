# Quick Reference Guide

## 🚀 Quick Start (First Time)

```bash
# 1. Activate environment
.\venv\Scripts\Activate.ps1        # Windows
source venv/bin/activate           # macOS/Linux

# 2. Create/reset database
python manage.py migrate

# 3. Create admin user
python manage.py createsuperuser

# 4. Start server
python manage.py runserver

# 5. Access at http://localhost:8000
```

---

## 📱 URLs at a Glance

| URL | Purpose | Who |
|-----|---------|-----|
| `http://localhost:8000/` | Home page | Everyone |
| `/login/` | User login | Everyone |
| `/register/` | Create account | Everyone |
| `/dashboard/` | My dashboard | Students |
| `/dashboard/teacher/` | All students | Teachers |
| `/student/<id>/` | Student details | Teachers |
| `/upload/` | Upload CSV files | Teachers |
| `/admin/` | Manage data | Admin |

---

## 🎓 How It Works

### For Students

1. **Register** → Complete Profile → **View Dashboard**
2. See your: Attendance %, Test Scores, Fee Status
3. Check your **Risk Level** (🟢 Low / 🟡 Medium / 🔴 High)
4. Read **Recommendations** if you're at risk
5. Review **Alerts** from your teacher

### For Teachers

1. **Register** → **Go to Teacher Dashboard**
2. **Upload CSVs**: Attendance, Marks, Fees
3. **Run Risk Analysis**: `python manage.py evaluate_risk`
4. See **All Students** with risk levels in table
5. **Filter** by department, semester, risk, name
6. **Click Student** to see detailed analysis
7. **Acknowledge** high-risk alerts

---

## ⚙️ Common Commands

```bash
# Evaluate risk for all students
python manage.py evaluate_risk

# Evaluate one student
python manage.py evaluate_risk --student-id=CS101001

# Access Django shell for debugging
python manage.py shell

# Reset everything (WARNING)
rm db.sqlite3
python manage.py migrate
python manage.py createsuperuser

# Collect static files (before deployment)
python manage.py collectstatic
```

---

## 📊 Risk Level Meanings

| Level | Color | Meaning | Action |
|-------|-------|---------|--------|
| **LOW** | 🟢 | Good student | Continue current pace |
| **MEDIUM** | 🟡 | Some concerns | Tutoring / Fee help |
| **HIGH** | 🔴 | Critical risk | Immediate intervention |

---

## 📋 CSV File Formats

### attendance.csv
```
student_id,subject,date,is_present
CS101001,Math,2024-01-15,1
```
- `is_present`: 1=present, 0=absent

### marks.csv
```
student_id,subject,assessment_type,score,total_marks,date
CS101001,Math,QUIZ,18,20,2024-01-15
```
- `assessment_type`: QUIZ, MID, FINAL, ASSIGNMENT, PROJECT, PRACTICAL

### fees.csv
```
student_id,total_fee,paid_amount,due_date,status
CS101001,50000,50000,2024-06-30,PAID
```
- `status`: PAID, PENDING, OVERDUE, PARTIAL

---

## 🔍 Testing Checklist

- [ ] Can register as student
- [ ] Can register as teacher
- [ ] Can login with correct credentials
- [ ] Student sees own dashboard
- [ ] Teacher sees all students
- [ ] Can upload CSV files
- [ ] Risk evaluation runs without errors
- [ ] High-risk students are flagged
- [ ] Alerts appear for high-risk
- [ ] Charts display correctly

---

## 🆘 Troubleshooting

### Database Issues
```bash
# Reset database
rm db.sqlite3
python manage.py migrate
```

### Student Not Found in Dashboard
```bash
# Create student in admin first
# http://localhost:8000/admin/
# Add to Student Profiles
```

### CSV Upload Fails
- Check student IDs match exactly (case-sensitive)
- Check date format: YYYY-MM-DD
- Check numeric columns don't have text

### Charts Not Showing
- Press F12 to open browser dev tools
- Check Console for JavaScript errors
- Ensure student has assessment/attendance data

---

## 📈 Risk Calculation Example

**Student CS101001:**
- Attendance: 80% → Score 80/100
- Avg Score: 65% → Score 80/100 (no penalties)
- Fee: PAID → Score 100/100

Combined = (80 × 0.35) + (80 × 0.35) + (100 × 0.30)
         = 28 + 28 + 30
         = **86/100**

Since 86 > 70 → **🟢 LOW RISK**

---

## 💾 Backup Your Data

```bash
# Backup database
cp db.sqlite3 db.sqlite3.backup

# Backup student data
# Export via admin panel or:
python manage.py dumpdata dashboard > backup.json
```

---

## 🚀 Performance Tips

1. Limit chart data to last 30 records
2. Batch process large CSV files (10,000 rows max)
3. Index frequently filtered fields
4. Use `select_related()` in queries

---

## 📞 Key Files to Know

| File | Purpose |
|------|---------|
| `settings.py` | Django configuration |
| `models.py` | Database structure |
| `views.py` | Page logic |
| `evaluate_risk.py` | Risk calculation |
| `style.css` | Styling |
| `main.js` | Charts & UI |

---

## 🎯 Admin Panel Features

- Create/edit/delete students
- View all records
- Color-coded risk levels
- Bulk actions
- Search functionality

---

## 🔐 Security Reminders

✅ Change DEBUG to False before production
✅ Don't share SECRET_KEY
✅ Use strong passwords
✅ Enable HTTPS in production
✅ Regular database backups

---

## 📱 What Happens When

### Daily Workflow
```
8:00 AM → Cron runs evaluate_risk
         → Calculates all risk scores
         → Issues new alerts
         → Teachers review dashboard
         
2:00 PM → Teachers upload new data
         → Run evaluate_risk manually
         → Review updated risk levels
```

---

## 🎓 Key Concepts

**Rule-Based**: Clear, transparent logic educators understand
**ML-Based**: Data-driven patterns from historical data
**Ensemble**: Combine both for robust decisions
**Explainable**: Every risk assessment has reasons

---

## ✨ Tips & Tricks

- Use Django admin to manually add data (small quantities)
- Export student details for reports via admin
- Use browser inspect (F12) to debug frontend
- Run `python manage.py check` before deployment
- Schedule `evaluate_risk` with cron/Task Scheduler

---

## 🆘 Still Stuck?

1. Read the detailed **README.md**
2. Follow **SETUP_GUIDE.md** step-by-step
3. Check code comments in views/models
4. Use Django shell to test queries
5. Check admin panel data validity

---

**Quick Reference v1.0** | February 2024
