"""
Django Admin Configuration for Early Student Dropout Risk Prediction System.
"""

from django.contrib import admin
from django.utils.html import format_html
from dashboard.models import (
    StudentProfile, Attendance, Assessment, FeeStatus,
    RiskAssessment, Alert
)


@admin.register(StudentProfile)
class StudentProfileAdmin(admin.ModelAdmin):
    """
    Admin interface for student profiles.
    """
    list_display = ('student_id', 'get_full_name', 'department', 'semester', 'cgpa', 'is_active')
    list_filter = ('department', 'semester', 'is_active')
    search_fields = ('student_id', 'user__first_name', 'user__last_name')
    readonly_fields = ('enrollment_date',)
    
    fieldsets = (
        ('User Information', {'fields': ('user',)}),
        ('Student Details', {'fields': ('student_id', 'department', 'semester', 'cgpa')}),
        ('Status', {'fields': ('is_active', 'enrollment_date')}),
    )
    
    def get_full_name(self, obj):
        return obj.user.get_full_name()
    
    get_full_name.short_description = 'Name'


@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    """
    Admin interface for attendance records.
    """
    list_display = ('student', 'subject', 'date', 'get_attendance_status')
    list_filter = ('subject', 'date', 'is_present')
    search_fields = ('student__student_id', 'subject')
    date_hierarchy = 'date'
    
    def get_attendance_status(self, obj):
        if obj.is_present:
            return format_html('<span style="color: green;">✓ Present</span>')
        else:
            return format_html('<span style="color: red;">✗ Absent</span>')
    
    get_attendance_status.short_description = 'Status'


@admin.register(Assessment)
class AssessmentAdmin(admin.ModelAdmin):
    """
    Admin interface for assessments.
    """
    list_display = ('student', 'subject', 'assessment_type', 'score', 'date', 'get_status')
    list_filter = ('assessment_type', 'date', 'subject')
    search_fields = ('student__student_id', 'subject')
    date_hierarchy = 'date'
    
    def get_status(self, obj):
        if obj.is_failing_grade():
            return format_html('<span style="color: red; font-weight: bold;">Fail</span>')
        else:
            return format_html('<span style="color: green;">Pass</span>')
    
    get_status.short_description = 'Result'


@admin.register(FeeStatus)
class FeeStatusAdmin(admin.ModelAdmin):
    """
    Admin interface for fee status.
    """
    list_display = ('student', 'status', 'get_pending_amount', 'due_date', 'get_status_color')
    list_filter = ('status', 'is_overdue')
    search_fields = ('student__student_id',)
    readonly_fields = ('last_payment_date',)
    
    def get_pending_amount(self, obj):
        pending = obj.total_fee - obj.paid_amount
        return f"₹ {pending}"
    
    get_pending_amount.short_description = 'Pending Amount'
    
    def get_status_color(self, obj):
        colors = {
            'PAID': 'green',
            'PENDING': 'orange',
            'OVERDUE': 'red',
            'PARTIAL': 'blue',
        }
        color = colors.get(obj.status, 'gray')
        return format_html(
            '<span style="color: {}; font-weight: bold;">{}</span>',
            color, obj.get_status_display()
        )
    
    get_status_color.short_description = 'Status'


@admin.register(RiskAssessment)
class RiskAssessmentAdmin(admin.ModelAdmin):
    """
    Admin interface for risk assessments.
    """
    list_display = ('student', 'get_risk_level_color', 'combined_risk_score', 'ml_dropout_probability', 'last_evaluated')
    list_filter = ('final_risk_level', 'alert_issued')
    search_fields = ('student__student_id',)
    readonly_fields = (
        'combined_risk_score', 'rule_based_risk_level',
        'ml_risk_level', 'final_risk_level', 'last_evaluated'
    )
    
    fieldsets = (
        ('Student', {'fields': ('student',)}),
        ('Rule-Based Scores', {
            'fields': ('attendance_score', 'assessment_score', 'fee_score', 'combined_risk_score'),
            'classes': ('collapse',),
        }),
        ('Risk Levels', {
            'fields': ('rule_based_risk_level', 'ml_risk_level', 'final_risk_level'),
        }),
        ('ML Prediction', {
            'fields': ('ml_dropout_probability',),
        }),
        ('Analysis', {
            'fields': ('risk_factors', 'recommendations'),
        }),
        ('Alerts', {
            'fields': ('alert_issued', 'alert_date'),
        }),
        ('Metadata', {
            'fields': ('last_evaluated',),
        }),
    )
    
    def get_risk_level_color(self, obj):
        colors = {
            'LOW': 'green',
            'MEDIUM': 'orange',
            'HIGH': 'red',
        }
        color = colors.get(obj.final_risk_level, 'gray')
        return format_html(
            '<span style="color: {}; font-weight: bold;">{}</span>',
            color, obj.get_final_risk_level_display()
        )
    
    get_risk_level_color.short_description = 'Risk Level'


@admin.register(Alert)
class AlertAdmin(admin.ModelAdmin):
    """
    Admin interface for alerts.
    """
    list_display = ('get_student', 'alert_type', 'status', 'created_at', 'get_status_color')
    list_filter = ('status', 'created_at', 'alert_type')
    search_fields = ('risk_assessment__student__student_id',)
    readonly_fields = ('created_at', 'viewed_at')
    date_hierarchy = 'created_at'
    
    def get_student(self, obj):
        return obj.risk_assessment.student.student_id
    
    get_student.short_description = 'Student'
    
    def get_status_color(self, obj):
        colors = {
            'ISSUED': 'orange',
            'VIEWED': 'blue',
            'ACKNOWLEDGED': 'green',
            'RESOLVED': 'gray',
        }
        color = colors.get(obj.status, 'gray')
        return format_html(
            '<span style="color: {}; font-weight: bold;">{}</span>',
            color, obj.get_status_display()
        )
    
    get_status_color.short_description = 'Status'


# Customize admin site
admin.site.site_header = "Early Student Dropout Risk Prediction System"
admin.site.site_title = "Admin Portal"
admin.site.index_title = "Welcome to Dashboard Admin"
