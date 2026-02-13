#!/usr/bin/env python
"""
Script to populate sample student data with risk assessments
"""
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'edutech.settings')
django.setup()

from django.contrib.auth.models import User
from dashboard.models import StudentProfile, RiskAssessment

departments = ['CS', 'ECE', 'ME', 'CE']

# HIGH RISK STUDENTS
print("Creating HIGH RISK students...")
for i in range(3):
    user, created = User.objects.get_or_create(
        username=f'high_risk_student_{i+1}',
        defaults={
            'email': f'high_risk_{i+1}@college.edu',
            'first_name': f'HighRisk',
            'last_name': f'Student{i+1}'
        }
    )
    
    student, created = StudentProfile.objects.get_or_create(
        user=user,
        defaults={
            'student_id': f'HR000{i+1}',
            'department': departments[i % 4],
            'semester': (i % 8) + 1,
            'cgpa': 1.5 + (i * 0.3)
        }
    )
    
    risk, created = RiskAssessment.objects.get_or_create(
        student=student,
        defaults={
            'attendance_score': 25 + (i * 5),
            'assessment_score': 20 + (i * 5),
            'fee_score': 30,
            'combined_risk_score': 25,
            'rule_based_risk_level': 'HIGH',
            'ml_dropout_probability': 0.75 + (i * 0.05),
            'ml_risk_level': 'HIGH',
            'final_risk_level': 'HIGH',
            'risk_factors': 'Low attendance, Poor scores, Fee issues',
            'recommendations': 'Schedule student meeting, Provide tutoring support'
        }
    )
    print(f"  ✓ Created {student.student_id}")

# MEDIUM RISK STUDENTS
print("\nCreating MEDIUM RISK students...")
for i in range(4):
    user, created = User.objects.get_or_create(
        username=f'medium_risk_student_{i+1}',
        defaults={
            'email': f'medium_risk_{i+1}@college.edu',
            'first_name': f'MediumRisk',
            'last_name': f'Student{i+1}'
        }
    )
    
    student, created = StudentProfile.objects.get_or_create(
        user=user,
        defaults={
            'student_id': f'MR000{i+1}',
            'department': departments[i % 4],
            'semester': (i % 8) + 1,
            'cgpa': 5.5 + (i * 0.3)
        }
    )
    
    risk, created = RiskAssessment.objects.get_or_create(
        student=student,
        defaults={
            'attendance_score': 45 + (i * 5),
            'assessment_score': 50 + (i * 5),
            'fee_score': 50,
            'combined_risk_score': 48,
            'rule_based_risk_level': 'MEDIUM',
            'ml_dropout_probability': 0.45 + (i * 0.05),
            'ml_risk_level': 'MEDIUM',
            'final_risk_level': 'MEDIUM',
            'risk_factors': 'Inconsistent attendance, Average scores',
            'recommendations': 'Monitor progress, Encourage participation'
        }
    )
    print(f"  ✓ Created {student.student_id}")

# LOW RISK STUDENTS
print("\nCreating LOW RISK students...")
for i in range(5):
    user, created = User.objects.get_or_create(
        username=f'low_risk_student_{i+1}',
        defaults={
            'email': f'low_risk_{i+1}@college.edu',
            'first_name': f'LowRisk',
            'last_name': f'Student{i+1}'
        }
    )
    
    student, created = StudentProfile.objects.get_or_create(
        user=user,
        defaults={
            'student_id': f'LR000{i+1}',
            'department': departments[i % 4],
            'semester': (i % 8) + 1,
            'cgpa': 7.5 + (i * 0.3)
        }
    )
    
    risk, created = RiskAssessment.objects.get_or_create(
        student=student,
        defaults={
            'attendance_score': 80 + (i * 2),
            'assessment_score': 75 + (i * 2),
            'fee_score': 95,
            'combined_risk_score': 83,
            'rule_based_risk_level': 'LOW',
            'ml_dropout_probability': 0.15 + (i * 0.02),
            'ml_risk_level': 'LOW',
            'final_risk_level': 'LOW',
            'risk_factors': 'None identified',
            'recommendations': 'Continue current performance'
        }
    )
    print(f"  ✓ Created {student.student_id}")

print("\n✓ Sample data created successfully!")
