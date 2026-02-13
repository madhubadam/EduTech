"""
Django Views for Early Student Dropout Risk Prediction System.

Handles:
- User authentication (login, registration, logout)
- Student dashboard (own data, risk status)
- Teacher dashboard (all students, filtering, alerts)
- Data upload (CSV processing)
- Risk assessment management
"""

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.decorators.http import require_POST
from django.http import JsonResponse, HttpResponse
from django.db.models import Q, Avg, Count
from django.utils import timezone
from datetime import datetime, timedelta
import json
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from django.contrib import messages

from .models import StudentProfile
from .forms import AttendanceForm, AssessmentForm, FeeStatusForm


from dashboard.models import (
    StudentProfile, Attendance, Assessment, FeeStatus,
    RiskAssessment, Alert
)
from dashboard.forms import (
    UserRegistrationForm, StudentProfileForm,
    AttendanceUploadForm, AssessmentUploadForm, FeeUploadForm
)
from ml.risk_predictor import RiskPredictor


def home(request):
    """
    Home page / Landing page.
    Redirects authenticated users to appropriate dashboard.
    """
    if request.user.is_authenticated:
        try:
            student = StudentProfile.objects.get(user=request.user)
            return redirect('student_dashboard')
        except StudentProfile.DoesNotExist:
            return redirect('teacher_dashboard')
    
    return render(request, 'dashboard/home.html')


def register(request):
    """
    User registration view.
    Handles student and teacher registration.
    """
    if request.user.is_authenticated:
        return redirect('home')
    
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            
            # Create student profile if applicable
            if form.cleaned_data.get('user_role') == 'student':
                return redirect('create_student_profile', user_id=user.id)
            
            messages.success(request, 'Registration successful! Please login.')
            return redirect('login')
    else:
        form = UserRegistrationForm()
    
    return render(request, 'dashboard/register.html', {'form': form})


def create_student_profile(request, user_id):
    """
    Create student profile after registration.
    """
    from django.contrib.auth.models import User
    user = get_object_or_404(User, id=user_id)
    
    # Check if profile already exists
    try:
        profile = StudentProfile.objects.get(user=user)
        return redirect('login')
    except StudentProfile.DoesNotExist:
        pass
    
    if request.method == 'POST':
        form = StudentProfileForm(request.POST)
        if form.is_valid():
            profile = form.save(commit=False)
            profile.user = user
            profile.save()
            
            # Create empty risk assessment
            RiskAssessment.objects.create(student=profile)
            
            messages.success(request, 'Profile created! Please login.')
            return redirect('login')
    else:
        form = StudentProfileForm()
    
    return render(request, 'dashboard/create_profile.html', {'form': form, 'user': user})


def login_view(request):
    """
    User login view.
    """
    if request.user.is_authenticated:
        return redirect('home')
    
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect('home')
        else:
            messages.error(request, 'Invalid username or password.')
    
    return render(request, 'dashboard/login.html')


def logout_view(request):
    """
    User logout view.
    """
    logout(request)
    messages.success(request, 'You have been logged out.')
    return redirect('home')


@login_required(login_url='login')
def student_dashboard(request):
    """
    Student dashboard view.
    Displays student's own data, attendance, scores, and risk status.
    """
    try:
        student = StudentProfile.objects.get(user=request.user)
    except StudentProfile.DoesNotExist:
        messages.error(request, 'Student profile not found.')
        return redirect('home')
    
    # Get student data
    risk_assessment = RiskAssessment.objects.get(student=student)
    attendance_records = Attendance.objects.filter(student=student).order_by('-date')
    assessment_records = Assessment.objects.filter(student=student).order_by('-date')
    fee_status = FeeStatus.objects.get(student=student) if hasattr(student, 'fee_status') else None
    alerts = Alert.objects.filter(risk_assessment=risk_assessment)
    
    # Calculate statistics
    attendance_percentage = student.get_attendance_percentage()
    average_score = student.get_average_scores()
    failed_count = Assessment.objects.filter(student=student, score__lt=40).count()
    
    context = {
        'student': student,
        'risk_assessment': risk_assessment,
        'attendance_records': attendance_records[:10],  # Last 10 records
        'assessment_records': assessment_records[:10],  # Last 10 records
        'fee_status': fee_status,
        'alerts': alerts,
        'attendance_percentage': round(attendance_percentage, 2),
        'average_score': round(average_score, 2),
        'failed_count': failed_count,
        'subjects': list(set(Attendance.objects.filter(student=student).values_list('subject', flat=True))),
    }
    
    return render(request, 'dashboard/student_dashboard.html', context)


@login_required(login_url='login')
def teacher_dashboard(request):
    """
    Teacher/Mentor dashboard view.
    Displays all students with risk levels, filtering options, and alerts.
    """
    # Check if user is teacher (not in StudentProfile)
    try:
        StudentProfile.objects.get(user=request.user)
        messages.error(request, 'Students cannot access teacher dashboard.')
        return redirect('student_dashboard')
    except StudentProfile.DoesNotExist:
        pass
    
    # Get all students
    students = StudentProfile.objects.all().select_related('risk_assessment')
    
    # Filtering
    department = request.GET.get('department')
    semester = request.GET.get('semester')
    risk_level = request.GET.get('risk_level')
    search_query = request.GET.get('search')
    
    if department:
        students = students.filter(department=department)
    if semester:
        students = students.filter(semester=semester)
    if risk_level:
        students = students.filter(risk_assessment__final_risk_level=risk_level)
    if search_query:
        students = students.filter(
            Q(student_id__icontains=search_query) |
            Q(user__first_name__icontains=search_query) |
            Q(user__last_name__icontains=search_query)
        )
    
    # Count statistics
    total_students = StudentProfile.objects.count()
    high_risk_count = RiskAssessment.objects.filter(final_risk_level='HIGH').count()
    medium_risk_count = RiskAssessment.objects.filter(final_risk_level='MEDIUM').count()
    low_risk_count = RiskAssessment.objects.filter(final_risk_level='LOW').count()
    
    # Calculate detailed risk statistics
    risk_stats = {
        'HIGH': {
            'count': high_risk_count,
            'avg_attendance': StudentProfile.objects.filter(
                risk_assessment__final_risk_level='HIGH'
            ).aggregate(Avg('attendance_records__is_present'))['attendance_records__is_present__avg'] or 0,
            'avg_score': StudentProfile.objects.filter(
                risk_assessment__final_risk_level='HIGH'
            ).aggregate(avg_score=Avg('assessments__score'))['avg_score'] or 0,
        },
        'MEDIUM': {
            'count': medium_risk_count,
            'avg_attendance': StudentProfile.objects.filter(
                risk_assessment__final_risk_level='MEDIUM'
            ).aggregate(Avg('attendance_records__is_present'))['attendance_records__is_present__avg'] or 0,
            'avg_score': StudentProfile.objects.filter(
                risk_assessment__final_risk_level='MEDIUM'
            ).aggregate(avg_score=Avg('assessments__score'))['avg_score'] or 0,
        },
        'LOW': {
            'count': low_risk_count,
            'avg_attendance': StudentProfile.objects.filter(
                risk_assessment__final_risk_level='LOW'
            ).aggregate(Avg('attendance_records__is_present'))['attendance_records__is_present__avg'] or 0,
            'avg_score': StudentProfile.objects.filter(
                risk_assessment__final_risk_level='LOW'
            ).aggregate(avg_score=Avg('assessments__score'))['avg_score'] or 0,
        }
    }
    
    # Recent alerts
    recent_alerts = Alert.objects.filter(status__in=['ISSUED', 'VIEWED']).order_by('-created_at')[:10]
    
    context = {
        'students': students,
        'recent_alerts': recent_alerts,
        'total_students': total_students,
        'high_risk_count': high_risk_count,
        'medium_risk_count': medium_risk_count,
        'low_risk_count': low_risk_count,
        'risk_stats': risk_stats,
        'departments': StudentProfile.DEPARTMENT_CHOICES,
        'risk_levels': RiskAssessment.RISK_LEVEL_CHOICES,
        'selected_department': department,
        'selected_semester': semester,
        'selected_risk_level': risk_level,
        'search_query': search_query,
    }
    
    return render(request, 'dashboard/teacher_dashboard.html', context)


@login_required(login_url='login')
def student_detail(request, student_id):
    """
    Detailed view for a specific student (for teacher viewing).
    """
    student = get_object_or_404(StudentProfile, student_id=student_id)
    
    # Check if user is teacher
    try:
        StudentProfile.objects.get(user=request.user)
        messages.error(request, 'Students cannot view other students.')
        return redirect('student_dashboard')
    except StudentProfile.DoesNotExist:
        pass
    
    risk_assessment = RiskAssessment.objects.get(student=student)
    attendance_records = Attendance.objects.filter(student=student).order_by('-date')
    assessment_records = Assessment.objects.filter(student=student).order_by('-date')
    fee_status = getattr(student, 'fee_status', None)
    alerts = Alert.objects.filter(risk_assessment=risk_assessment)
    
    # Calculate statistics
    attendance_percentage = student.get_attendance_percentage()
    average_score = student.get_average_scores()
    
    context = {
        'student': student,
        'risk_assessment': risk_assessment,
        'attendance_records': attendance_records[:20],
        'assessment_records': assessment_records[:20],
        'fee_status': fee_status,
        'alerts': alerts,
        'attendance_percentage': round(attendance_percentage, 2),
        'average_score': round(average_score, 2),
    }
    
    return render(request, 'dashboard/student_detail.html', context)


@login_required(login_url='login')
@require_POST
def acknowledge_alert(request, alert_id):
    """
    Mark an alert as acknowledged.
    """
    alert = get_object_or_404(Alert, id=alert_id)
    alert.status = 'ACKNOWLEDGED'
    alert.acknowledged_by = request.user
    alert.save()
    
    messages.success(request, 'Alert acknowledged.')
    return redirect('teacher_dashboard')


@login_required(login_url='login')
def upload_data(request):
    """
    Data upload view for CSV files.
    Requires teacher role.
    """
    # Check if user is teacher
    try:
        StudentProfile.objects.get(user=request.user)
        messages.error(request, 'Only teachers can upload data.')
        return redirect('student_dashboard')
    except StudentProfile.DoesNotExist:
        pass
    
    if request.method == 'POST':
        data_type = request.POST.get('data_type')
        
        try:
            if data_type == 'attendance':
                form = AttendanceUploadForm(request.POST, request.FILES)
                if form.is_valid():
                    records = form.process_csv()
                    _process_attendance_records(records)
                    messages.success(request, f'Successfully uploaded {len(records)} attendance records.')
                    return redirect('teacher_dashboard')
            
            elif data_type == 'assessment':
                form = AssessmentUploadForm(request.POST, request.FILES)
                if form.is_valid():
                    records = form.process_csv()
                    _process_assessment_records(records)
                    messages.success(request, f'Successfully uploaded {len(records)} assessment records.')
                    return redirect('teacher_dashboard')
            
            elif data_type == 'fees':
                form = FeeUploadForm(request.POST, request.FILES)
                if form.is_valid():
                    records = form.process_csv()
                    _process_fee_records(records)
                    messages.success(request, f'Successfully uploaded {len(records)} fee records.')
                    return redirect('teacher_dashboard')
        
        except Exception as e:
            messages.error(request, f'Error processing file: {str(e)}')
    
    context = {
        'attendance_form': AttendanceUploadForm(),
        'assessment_form': AssessmentUploadForm(),
        'fee_form': FeeUploadForm(),
    }
    
    return render(request, 'dashboard/upload_data.html', context)


def _process_attendance_records(records):
    """
    Process and save attendance records from CSV.
    """
    for record in records:
        try:
            student = StudentProfile.objects.get(student_id=record['student_id'])
            date = datetime.strptime(record['date'], '%Y-%m-%d').date()
            
            attendance, created = Attendance.objects.update_or_create(
                student=student,
                subject=record['subject'],
                date=date,
                defaults={'is_present': record['is_present']}
            )
        except StudentProfile.DoesNotExist:
            print(f"Warning: Student {record['student_id']} not found")
        except ValueError as e:
            print(f"Warning: Invalid data in record {record}: {e}")


def _process_assessment_records(records):
    """
    Process and save assessment records from CSV.
    """
    for record in records:
        try:
            student = StudentProfile.objects.get(student_id=record['student_id'])
            date = datetime.strptime(record['date'], '%Y-%m-%d').date()
            
            # Convert score to percentage
            score = (record['score'] / record['total_marks']) * 100
            
            assessment, created = Assessment.objects.update_or_create(
                student=student,
                subject=record['subject'],
                assessment_type=record['assessment_type'],
                date=date,
                defaults={'score': score, 'total_marks': 100}
            )
        except StudentProfile.DoesNotExist:
            print(f"Warning: Student {record['student_id']} not found")
        except ValueError as e:
            print(f"Warning: Invalid data in record {record}: {e}")


def _process_fee_records(records):
    """
    Process and save fee records from CSV.
    """
    for record in records:
        try:
            student = StudentProfile.objects.get(student_id=record['student_id'])
            due_date = datetime.strptime(record['due_date'], '%Y-%m-%d').date()
            
            fee_status, created = FeeStatus.objects.update_or_create(
                student=student,
                defaults={
                    'total_fee': record['total_fee'],
                    'paid_amount': record['paid_amount'],
                    'due_date': due_date,
                    'status': record['status'],
                }
            )
            fee_status.update_status()
        except StudentProfile.DoesNotExist:
            print(f"Warning: Student {record['student_id']} not found")
        except ValueError as e:
            print(f"Warning: Invalid data in record {record}: {e}")


@login_required(login_url='login')
def get_student_chart_data(request, student_id):
    """
    Return JSON data for student chart visualization.
    """
    student = get_object_or_404(StudentProfile, student_id=student_id)
    
    # Get assessment scores by subject
    assessments = Assessment.objects.filter(student=student).order_by('subject')
    subjects = {}
    
    for assessment in assessments:
        if assessment.subject not in subjects:
            subjects[assessment.subject] = []
        subjects[assessment.subject].append({
            'date': assessment.date.isoformat(),
            'score': assessment.score,
            'type': assessment.assessment_type,
        })
    
    # Get attendance by subject
    attendance = Attendance.objects.filter(student=student)
    attendance_by_subject = {}
    
    for record in attendance:
        if record.subject not in attendance_by_subject:
            attendance_by_subject[record.subject] = {'present': 0, 'total': 0}
        attendance_by_subject[record.subject]['total'] += 1
        if record.is_present:
            attendance_by_subject[record.subject]['present'] += 1
    
    # Calculate percentages
    attendance_pct = {}
    for subject, data in attendance_by_subject.items():
        if data['total'] > 0:
            attendance_pct[subject] = round((data['present'] / data['total']) * 100, 2)
    
    return JsonResponse({
        'scores_by_subject': subjects,
        'attendance_by_subject': attendance_pct,
    })



@login_required(login_url='login')
def manual_data_entry(request):
    # block students
    if hasattr(request.user, 'student_profile'):
        messages.error(request, 'Students are not allowed here.')
        return redirect('student_dashboard')

    attendance_form = AttendanceForm()
    assessment_form = AssessmentForm()
    fee_form = FeeStatusForm()

    if request.method == 'POST':
        entry_type = request.POST.get('entry_type')

        if entry_type == 'attendance':
            attendance_form = AttendanceForm(request.POST)
            if attendance_form.is_valid():
                attendance_form.save()
                messages.success(request, 'Attendance record added.')
                return redirect('manual_data_entry')

        elif entry_type == 'assessment':
            assessment_form = AssessmentForm(request.POST)
            if assessment_form.is_valid():
                assessment_form.save()
                messages.success(request, 'Assessment record added.')
                return redirect('manual_data_entry')

        elif entry_type == 'fees':
            fee_form = FeeStatusForm(request.POST)
            if fee_form.is_valid():
                fee_form.save()
                messages.success(request, 'Fee record updated.')
                return redirect('manual_data_entry')

    context = {
        'attendance_form': attendance_form,
        'assessment_form': assessment_form,
        'fee_form': fee_form,
    }
    return render(request, 'dashboard/manual_data_entry.html', context)
