"""
Django management command to evaluate and update risk assessments.

This command:
1. Calculates rule-based risk scores for all students
2. Runs ML predictions
3. Updates final risk levels
4. Issues alerts for high-risk students
5. Can be run as a scheduled job (cron)

Usage:
    python manage.py evaluate_risk
    python manage.py evaluate_risk --student-id=CS101001
"""

from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import timedelta
from dashboard.models import StudentProfile, RiskAssessment, Alert, Assessment, Attendance, FeeStatus
from ml.risk_predictor import RiskPredictor
import logging

logger = logging.getLogger(__name__)


class Command(BaseCommand):
    help = 'Evaluate and update risk assessments for all students'

    def add_arguments(self, parser):
        parser.add_argument(
            '--student-id',
            type=str,
            help='Evaluate risk for specific student',
        )

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('Starting risk evaluation...'))
        
        # Get students to evaluate
        if options.get('student_id'):
            try:
                students = [StudentProfile.objects.get(student_id=options['student_id'])]
            except StudentProfile.DoesNotExist:
                self.stdout.write(self.style.ERROR(f"Student {options['student_id']} not found"))
                return
        else:
            students = StudentProfile.objects.filter(is_active=True)
        
        high_risk_students = []
        
        for student in students:
            try:
                risk_assessment = RiskAssessment.objects.get(student=student)
                
                # Calculate rule-based scores
                self._calculate_rule_based_scores(student, risk_assessment)
                
                # Get ML prediction
                self._calculate_ml_prediction(student, risk_assessment)
                
                # Determine final risk level
                risk_assessment.determine_final_risk_level()
                risk_assessment.save()
                
                # Log result
                self.stdout.write(
                    f"{student.student_id}: {risk_assessment.final_risk_level} "
                    f"(ML: {risk_assessment.ml_dropout_probability:.2f})"
                )
                
                # Issue alert if high risk and not already issued
                if risk_assessment.final_risk_level == 'HIGH':
                    high_risk_students.append(student)
                    self._issue_alert(risk_assessment)
            
            except RiskAssessment.DoesNotExist:
                self.stdout.write(self.style.WARNING(f"No risk assessment for {student.student_id}"))
            except Exception as e:
                self.stdout.write(self.style.ERROR(f"Error processing {student.student_id}: {e}"))
                logger.error(f"Error evaluating risk for {student.student_id}: {e}")
        
        # Summary
        self.stdout.write(self.style.SUCCESS(f'\nEvaluation complete!'))
        self.stdout.write(f'High-risk students: {len(high_risk_students)}')
        for student in high_risk_students:
            self.stdout.write(f'  - {student.student_id}: {student.user.get_full_name()}')

    def _calculate_rule_based_scores(self, student, risk_assessment):
        """
        Calculate rule-based risk scores.
        
        RULE-BASED LOGIC:
        
        1. ATTENDANCE SCORE (0-100, higher is better):
           - >= 85%: 100 points
           - 75-85%: 80 points
           - 65-75%: 60 points
           - < 65%: 40 points
           - 0%: 0 points
        
        2. ASSESSMENT SCORE (0-100, higher is better):
           - Average score >= 75%: 100 points
           - Average score 60-75%: 80 points
           - Average score 50-60%: 60 points
           - Average score < 50%: 40 points
           - No assessments: 50 points (neutral)
           - More than 2 failed attempts: -20 points
           - Declining trend: -10 points
        
        3. FEE SCORE (0-100, higher is better):
           - All paid: 100 points
           - Partial payment: 70 points
           - Pending (on time): 60 points
           - Overdue: 40 points
        
        Combined score is weighted average (35% attendance, 35% assessment, 30% fee)
        """
        
        # 1. ATTENDANCE SCORE
        attendance_pct = student.get_attendance_percentage()
        
        if attendance_pct >= 85:
            attendance_score = 100
        elif attendance_pct >= 75:
            attendance_score = 80
        elif attendance_pct >= 65:
            attendance_score = 60
        elif attendance_pct > 0:
            attendance_score = 40
        else:
            attendance_score = 0
        
        risk_assessment.attendance_score = attendance_score
        
        # 2. ASSESSMENT SCORE
        assessments = Assessment.objects.filter(student=student)
        
        if not assessments.exists():
            assessment_score = 50  # Neutral if no data
        else:
            avg_score = assessments.aggregate(models.Avg('score'))['score__avg']
            
            if avg_score >= 75:
                assessment_score = 100
            elif avg_score >= 60:
                assessment_score = 80
            elif avg_score >= 50:
                assessment_score = 60
            else:
                assessment_score = 40
            
            # Penalty for multiple failures
            failed_count = assessments.filter(score__lt=40).count()
            if failed_count > 2:
                assessment_score -= 20
            
            # Check for declining trend (last 3 recent assessments)
            recent = assessments.order_by('-date')[:3]
            if len(recent) >= 3:
                scores = [a.score for a in recent]
                if scores[0] < scores[1] and scores[1] < scores[2]:  # Declining
                    assessment_score -= 10
            
            assessment_score = max(0, min(100, assessment_score))  # Clamp 0-100
        
        risk_assessment.assessment_score = assessment_score
        
        # 3. FEE SCORE
        try:
            fee_status = FeeStatus.objects.get(student=student)
            
            if fee_status.status == 'PAID':
                fee_score = 100
            elif fee_status.status == 'PARTIAL':
                fee_score = 70
            elif fee_status.status == 'PENDING':
                fee_score = 60
            elif fee_status.status == 'OVERDUE':
                fee_score = 40
            else:
                fee_score = 50
        
        except FeeStatus.DoesNotExist:
            fee_score = 50  # Neutral if no fee data
        
        risk_assessment.fee_score = fee_score
        
        # Calculate combined score
        risk_assessment.calculate_combined_score()
        
        # Determine rule-based level
        risk_assessment.determine_rule_based_level()
        
        # Generate risk factors description
        risk_assessment.risk_factors = self._generate_risk_factors(
            student, attendance_pct, assessment_score, fee_status if 'fee_status' in locals() else None
        )
        
        risk_assessment.recommendations = self._generate_recommendations(risk_assessment)

    def _calculate_ml_prediction(self, student, risk_assessment):
        """
        Get ML prediction for dropout probability.
        Uses trained model from ml module.
        """
        predictor = RiskPredictor()
        
        try:
            dropout_probability = predictor.predict(student)
            risk_assessment.ml_dropout_probability = dropout_probability
            risk_assessment.determine_ml_risk_level()
        except Exception as e:
            self.stdout.write(self.style.WARNING(f"ML prediction failed for {student.student_id}: {e}"))
            logger.warning(f"ML prediction error for {student.student_id}: {e}")
            # Keep previous ML prediction if available

    def _generate_risk_factors(self, student, attendance_pct, assessment_score, fee_status):
        """
        Generate human-readable risk factors.
        """
        factors = []
        
        if attendance_pct < 75:
            factors.append(f"Low attendance ({attendance_pct:.1f}%)")
        
        if assessment_score < 60:
            factors.append("Low academic scores")
        
        failed_count = Assessment.objects.filter(student=student, score__lt=40).count()
        if failed_count > 2:
            factors.append(f"{failed_count} failed assessments")
        
        if fee_status and fee_status.is_overdue:
            factors.append("Overdue fee payment")
        
        if not factors:
            factors.append("Student performing reasonably well")
        
        return " | ".join(factors)

    def _generate_recommendations(self, risk_assessment):
        """
        Generate recommendations based on risk level.
        """
        recommendations = []
        
        if risk_assessment.attendance_score < 70:
            recommendations.append("Improve class attendance")
        
        if risk_assessment.assessment_score < 70:
            recommendations.append("Seek tutoring support")
        
        if risk_assessment.fee_score < 70:
            recommendations.append("Resolve fee payment issues")
        
        if not recommendations:
            recommendations.append("Continue good performance")
        
        return " | ".join(recommendations)

    def _issue_alert(self, risk_assessment):
        """
        Create alert for high-risk student.
        """
        # Check if recent alert already exists (within 7 days)
        recent_alert = Alert.objects.filter(
            risk_assessment=risk_assessment,
            created_at__gte=timezone.now() - timedelta(days=7),
            status__in=['ISSUED', 'VIEWED']
        ).exists()
        
        if not recent_alert:
            alert = Alert.objects.create(
                risk_assessment=risk_assessment,
                alert_type='High Dropout Risk',
                message=f"Student {risk_assessment.student.student_id} flagged as HIGH RISK. "
                        f"Factors: {risk_assessment.risk_factors}. "
                        f"Recommended: {risk_assessment.recommendations}",
                status='ISSUED'
            )
            
            risk_assessment.alert_issued = True
            risk_assessment.alert_date = timezone.now()
            risk_assessment.save()
            
            logger.info(f"Alert issued for {risk_assessment.student.student_id}")
            
            # Print alert to console
            self.stdout.write(
                self.style.WARNING(
                    f"\n⚠️  ALERT: {risk_assessment.student.student_id} - {alert.message}\n"
                )
            )


# Import models.Avg for aggregation
from django.db import models
