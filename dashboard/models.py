"""
Django Models for Early Student Dropout Risk Prediction System.

Models:
- User: Extended user with role (student/teacher)
- StudentProfile: Additional student information
- Attendance: Attendance records
- Assessment: Test scores and assessments
- FeeStatus: Fee payment tracking
- RiskAssessment: Calculated risk scores and predictions
"""

from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone


class StudentProfile(models.Model):
    """
    Extended user profile for students.
    Stores additional information beyond the default User model.
    """
    DEPARTMENT_CHOICES = [
        ('CS', 'Computer Science'),
        ('ECE', 'Electronics & Communication'),
        ('ME', 'Mechanical Engineering'),
        ('CE', 'Civil Engineering'),
        ('EEE', 'Electrical Engineering'),
        ('BT', 'Biotechnology'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='student_profile')
    student_id = models.CharField(max_length=20, unique=True, help_text="Unique student identifier")
    department = models.CharField(max_length=3, choices=DEPARTMENT_CHOICES)
    semester = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(8)])
    enrollment_date = models.DateField(auto_now_add=True)
    cgpa = models.FloatField(default=0.0, validators=[MinValueValidator(0.0), MaxValueValidator(10.0)])
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['student_id']
        verbose_name_plural = "Student Profiles"

    def __str__(self):
        return f"{self.user.get_full_name()} ({self.student_id})"

    def get_attendance_percentage(self):
        """Calculate overall attendance percentage."""
        if not hasattr(self, '_attendance_percentage'):
            total_classes = self.attendance_records.count()
            if total_classes == 0:
                return 0.0
            attended = self.attendance_records.filter(is_present=True).count()
            self._attendance_percentage = (attended / total_classes) * 100
        return self._attendance_percentage

    def get_average_scores(self):
        """Get average test scores."""
        assessments = self.assessments.all()
        if not assessments.exists():
            return 0.0
        return assessments.aggregate(models.Avg('score'))['score__avg'] or 0.0


class Attendance(models.Model):
    """
    Attendance records for students.
    Each record represents attendance for a class session.
    """
    student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE, related_name='attendance_records')
    subject = models.CharField(max_length=100)
    date = models.DateField()
    is_present = models.BooleanField(default=False)
    remarks = models.CharField(max_length=255, blank=True, help_text="Medical leave, sick leave, etc.")

    class Meta:
        ordering = ['-date']
        verbose_name_plural = "Attendance Records"
        unique_together = ('student', 'subject', 'date')

    def __str__(self):
        return f"{self.student.student_id} - {self.subject} - {self.date}"


class Assessment(models.Model):
    """
    Test scores and internal assessments.
    Tracks internal tests, assignments, quizzes, etc.
    """
    ASSESSMENT_TYPE_CHOICES = [
        ('QUIZ', 'Quiz'),
        ('MID', 'Midterm'),
        ('FINAL', 'Final Exam'),
        ('ASSIGNMENT', 'Assignment'),
        ('PROJECT', 'Project'),
        ('PRACTICAL', 'Practical'),
    ]

    student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE, related_name='assessments')
    subject = models.CharField(max_length=100)
    assessment_type = models.CharField(max_length=20, choices=ASSESSMENT_TYPE_CHOICES)
    score = models.FloatField(validators=[MinValueValidator(0.0), MaxValueValidator(100.0)])
    total_marks = models.FloatField(default=100.0)
    date = models.DateField()
    remarks = models.CharField(max_length=255, blank=True)

    class Meta:
        ordering = ['-date']
        verbose_name_plural = "Assessments"

    def __str__(self):
        return f"{self.student.student_id} - {self.subject} - {self.assessment_type}"

    def is_failing_grade(self):
        """Check if score is below 40% (failing threshold)."""
        return self.score < 40


class FeeStatus(models.Model):
    """
    Fee payment status and tracking.
    Maintains fee records and payment status.
    """
    STATUS_CHOICES = [
        ('PAID', 'Paid'),
        ('PENDING', 'Pending'),
        ('OVERDUE', 'Overdue'),
        ('PARTIAL', 'Partial Payment'),
    ]

    student = models.OneToOneField(StudentProfile, on_delete=models.CASCADE, related_name='fee_status')
    total_fee = models.DecimalField(max_digits=10, decimal_places=2)
    paid_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0.0)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING')
    due_date = models.DateField()
    last_payment_date = models.DateField(null=True, blank=True)
    is_overdue = models.BooleanField(default=False)

    class Meta:
        verbose_name_plural = "Fee Status"

    def __str__(self):
        return f"{self.student.student_id} - {self.status}"

    def update_status(self):
        """Update fee status based on payment."""
        if self.paid_amount >= self.total_fee:
            self.status = 'PAID'
        elif self.paid_amount > 0:
            self.status = 'PARTIAL'
        elif timezone.now().date() > self.due_date:
            self.status = 'OVERDUE'
            self.is_overdue = True
        else:
            self.status = 'PENDING'
        self.save()


class RiskAssessment(models.Model):
    """
    Risk assessment results for students.
    Stores both rule-based and ML-based risk predictions.
    """
    RISK_LEVEL_CHOICES = [
        ('LOW', 'Low Risk'),
        ('MEDIUM', 'Medium Risk'),
        ('HIGH', 'High Risk'),
    ]

    student = models.OneToOneField(StudentProfile, on_delete=models.CASCADE, related_name='risk_assessment')
    
    # Rule-based metrics
    attendance_score = models.FloatField(default=0.0, validators=[MinValueValidator(0.0), MaxValueValidator(100.0)])
    assessment_score = models.FloatField(default=0.0, validators=[MinValueValidator(0.0), MaxValueValidator(100.0)])
    fee_score = models.FloatField(default=0.0, validators=[MinValueValidator(0.0), MaxValueValidator(100.0)])
    
    # Combined risk score (weighted average of above)
    combined_risk_score = models.FloatField(default=0.0, validators=[MinValueValidator(0.0), MaxValueValidator(100.0)])
    
    # Rule-based risk level
    rule_based_risk_level = models.CharField(max_length=10, choices=RISK_LEVEL_CHOICES, default='LOW')
    
    # ML-based prediction
    ml_dropout_probability = models.FloatField(default=0.0, validators=[MinValueValidator(0.0), MaxValueValidator(1.0)])
    ml_risk_level = models.CharField(max_length=10, choices=RISK_LEVEL_CHOICES, default='LOW')
    
    # Final decision
    final_risk_level = models.CharField(max_length=10, choices=RISK_LEVEL_CHOICES, default='LOW')
    
    # Reasoning
    risk_factors = models.TextField(blank=True, help_text="Key factors contributing to risk")
    recommendations = models.TextField(blank=True, help_text="Recommended interventions")
    
    # Metadata
    last_evaluated = models.DateTimeField(auto_now=True)
    alert_issued = models.BooleanField(default=False, help_text="Alert for high-risk student issued")
    alert_date = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name_plural = "Risk Assessments"

    def __str__(self):
        return f"{self.student.student_id} - {self.final_risk_level}"

    def calculate_combined_score(self):
        """
        Calculate combined risk score from component scores.
        Lower is better (opposite of risk).
        """
        weights = {'attendance': 0.35, 'assessment': 0.35, 'fee': 0.30}
        combined = (
            self.attendance_score * weights['attendance'] +
            self.assessment_score * weights['assessment'] +
            self.fee_score * weights['fee']
        )
        self.combined_risk_score = combined
        return combined

    def determine_rule_based_level(self):
        """
        Determine risk level from combined score using rule-based approach.
        
        Risk Logic:
        - Score 0-30: HIGH RISK (Red)
        - Score 30-70: MEDIUM RISK (Yellow)
        - Score 70-100: LOW RISK (Green)
        """
        score = self.combined_risk_score
        
        if score < 30:
            self.rule_based_risk_level = 'HIGH'
        elif score < 70:
            self.rule_based_risk_level = 'MEDIUM'
        else:
            self.rule_based_risk_level = 'LOW'
        
        return self.rule_based_risk_level

    def determine_ml_risk_level(self):
        """
        Determine risk level from ML probability.
        
        ML Conversion:
        - Probability > 0.7: HIGH RISK
        - Probability 0.4-0.7: MEDIUM RISK
        - Probability < 0.4: LOW RISK
        """
        prob = self.ml_dropout_probability
        
        if prob > 0.7:
            self.ml_risk_level = 'HIGH'
        elif prob > 0.4:
            self.ml_risk_level = 'MEDIUM'
        else:
            self.ml_risk_level = 'LOW'
        
        return self.ml_risk_level

    def determine_final_risk_level(self):
        """
        Combine rule-based and ML predictions.
        If either predicts HIGH, final is HIGH.
        If both predict LOW, final is LOW.
        Otherwise, final is MEDIUM.
        """
        if self.rule_based_risk_level == 'HIGH' or self.ml_risk_level == 'HIGH':
            self.final_risk_level = 'HIGH'
        elif self.rule_based_risk_level == 'LOW' and self.ml_risk_level == 'LOW':
            self.final_risk_level = 'LOW'
        else:
            self.final_risk_level = 'MEDIUM'
        
        return self.final_risk_level


class Alert(models.Model):
    """
    High-risk student alerts.
    Tracks automated alerts issued to teachers/mentors.
    """
    ALERT_STATUS = [
        ('ISSUED', 'Issued'),
        ('VIEWED', 'Viewed'),
        ('ACKNOWLEDGED', 'Acknowledged'),
        ('RESOLVED', 'Resolved'),
    ]

    risk_assessment = models.ForeignKey(RiskAssessment, on_delete=models.CASCADE, related_name='alerts')
    alert_type = models.CharField(max_length=50, help_text="e.g., 'High Dropout Risk', 'Low Attendance'")
    message = models.TextField()
    status = models.CharField(max_length=20, choices=ALERT_STATUS, default='ISSUED')
    created_at = models.DateTimeField(auto_now_add=True)
    viewed_at = models.DateTimeField(null=True, blank=True)
    acknowledged_by = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Alert for {self.risk_assessment.student.student_id} - {self.alert_type}"
