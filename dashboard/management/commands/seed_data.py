from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from dashboard.models import StudentProfile, Attendance, Assessment, FeeStatus, RiskAssessment
from django.utils import timezone
from datetime import timedelta
import random

class Command(BaseCommand):
    help = 'Seed the database with example student data'

    def handle(self, *args, **kwargs):
        self.stdout.write('Seeding student data...')

        # Student data templates
        students_data = [
            {'username': 'alice_cs', 'first_name': 'Alice', 'last_name': 'Johnson', 'id': 'CS101002', 'dept': 'CS', 'sem': 2, 'risk': 'LOW'},
            {'username': 'bob_ece', 'first_name': 'Bob', 'last_name': 'Smith', 'id': 'ECE101001', 'dept': 'ECE', 'sem': 4, 'risk': 'MEDIUM'},
            {'username': 'charlie_me', 'first_name': 'Charlie', 'last_name': 'Brown', 'id': 'ME101001', 'dept': 'ME', 'sem': 1, 'risk': 'HIGH'},
            {'username': 'david_ce', 'first_name': 'David', 'last_name': 'Wilson', 'id': 'CE101001', 'dept': 'CE', 'sem': 6, 'risk': 'LOW'},
            {'username': 'eve_eee', 'first_name': 'Eve', 'last_name': 'Davis', 'id': 'EEE101001', 'dept': 'EEE', 'sem': 3, 'risk': 'MEDIUM'},
            {'username': 'frank_bt', 'first_name': 'Frank', 'last_name': 'Miller', 'id': 'BT101001', 'dept': 'BT', 'sem': 5, 'risk': 'HIGH'},
        ]

        subjects = ['Mathematics', 'Physics', 'Programming', 'Electronics', 'Mechanics']

        for data in students_data:
            # Create User
            user, created = User.objects.get_or_create(
                username=data['username'],
                defaults={
                    'first_name': data['first_name'],
                    'last_name': data['last_name'],
                    'email': f"{data['username']}@example.com"
                }
            )
            if created:
                user.set_password('password123')
                user.save()

            # Create StudentProfile
            profile, created = StudentProfile.objects.get_or_create(
                user=user,
                defaults={
                    'student_id': data['id'],
                    'department': data['dept'],
                    'semester': data['sem'],
                    'cgpa': 9.0 if data['risk'] == 'LOW' else (7.0 if data['risk'] == 'MEDIUM' else 5.0)
                }
            )

            if not created:
                self.stdout.write(f"Student {data['id']} already exists. Skipping.")
                continue

            # Create RiskAssessment object
            RiskAssessment.objects.get_or_create(student=profile)

            # Add Attendance
            num_days = 20
            attendance_rate = 0.95 if data['risk'] == 'LOW' else (0.75 if data['risk'] == 'MEDIUM' else 0.5)
            
            for i in range(num_days):
                for sub in subjects[:3]: # 3 subjects each
                    Attendance.objects.create(
                        student=profile,
                        subject=sub,
                        date=timezone.now().date() - timedelta(days=i),
                        is_present=random.random() < attendance_rate
                    )

            # Add Assessments
            score_base = 85 if data['risk'] == 'LOW' else (65 if data['risk'] == 'MEDIUM' else 45)
            for sub in subjects[:3]:
                for i, a_type in enumerate(['QUIZ', 'MID', 'ASSIGNMENT']):
                    Assessment.objects.create(
                        student=profile,
                        subject=sub,
                        assessment_type=a_type,
                        score=max(0, min(100, score_base + random.randint(-15, 15))),
                        total_marks=100,
                        date=timezone.now().date() - timedelta(days=i*10)
                    )

            # Add Fee Status
            fee_status = 'PAID' if data['risk'] == 'LOW' else ('PENDING' if data['risk'] == 'MEDIUM' else 'OVERDUE')
            FeeStatus.objects.create(
                student=profile,
                total_fee=50000,
                paid_amount=50000 if fee_status == 'PAID' else (25000 if fee_status == 'PENDING' else 0),
                status=fee_status,
                due_date=timezone.now().date() - (timedelta(days=30) if fee_status == 'OVERDUE' else timedelta(days=-30)),
                is_overdue=(fee_status == 'OVERDUE')
            )

            self.stdout.write(self.style.SUCCESS(f"Successfully added student {data['id']}"))

        self.stdout.write(self.style.SUCCESS('Database seeding complete!'))
