"""
Django Forms for Early Student Dropout Risk Prediction System.

Forms for user authentication, data upload, and profile management.
"""

from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from dashboard.models import StudentProfile, Attendance, Assessment, FeeStatus
import csv
from io import StringIO




class UserRegistrationForm(UserCreationForm):
    """
    Extended user registration form with role assignment.
    """
    email = forms.EmailField(required=True)
    first_name = forms.CharField(max_length=30, required=True)
    last_name = forms.CharField(max_length=30, required=True)
    user_role = forms.ChoiceField(choices=[('student', 'Student'), ('teacher', 'Teacher/Mentor')])

    class Meta:
        model = User
        fields = ('first_name', 'last_name', 'username', 'email', 'password1', 'password2', 'user_role')

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        if commit:
            user.save()
            # Store role in user's groups or custom field
            self.instance = user
        return user


class StudentProfileForm(forms.ModelForm):
    """
    Form for student profile creation and editing.
    """
    class Meta:
        model = StudentProfile
        fields = ['student_id', 'department', 'semester']
        widgets = {
            'student_id': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., CS101001'}),
            'department': forms.Select(attrs={'class': 'form-control'}),
            'semester': forms.NumberInput(attrs={'class': 'form-control', 'min': 1, 'max': 8}),
        }


class AttendanceUploadForm(forms.Form):
    """
    CSV file upload form for attendance data.
    Expected columns: student_id, subject, date, is_present
    """
    csv_file = forms.FileField(
        label='Upload Attendance CSV',
        help_text='CSV format: student_id, subject, date (YYYY-MM-DD), is_present (1/0)'
    )

    def clean_csv_file(self):
        file = self.cleaned_data['csv_file']
        if not file.name.endswith('.csv'):
            raise forms.ValidationError("File must be a CSV file.")
        return file

    def process_csv(self):
        """
        Process CSV file and return parsed data.
        Returns: list of dictionaries with attendance records
        """
        file_content = self.cleaned_data['csv_file'].read().decode('utf-8')
        csv_reader = csv.DictReader(StringIO(file_content))
        records = []
        
        for row in csv_reader:
            try:
                records.append({
                    'student_id': row['student_id'].strip(),
                    'subject': row['subject'].strip(),
                    'date': row['date'].strip(),
                    'is_present': row['is_present'].strip() == '1',
                })
            except KeyError as e:
                raise forms.ValidationError(f"Missing column: {e}")
        
        return records


class AssessmentUploadForm(forms.Form):
    """
    CSV file upload form for assessment/test scores.
    Expected columns: student_id, subject, assessment_type, score, total_marks, date
    """
    csv_file = forms.FileField(
        label='Upload Assessment CSV',
        help_text='CSV format: student_id, subject, assessment_type (QUIZ/MID/FINAL), score, total_marks, date'
    )

    def clean_csv_file(self):
        file = self.cleaned_data['csv_file']
        if not file.name.endswith('.csv'):
            raise forms.ValidationError("File must be a CSV file.")
        return file

    def process_csv(self):
        """
        Process CSV file and return parsed data.
        Returns: list of dictionaries with assessment records
        """
        file_content = self.cleaned_data['csv_file'].read().decode('utf-8')
        csv_reader = csv.DictReader(StringIO(file_content))
        records = []
        
        valid_types = ['QUIZ', 'MID', 'FINAL', 'ASSIGNMENT', 'PROJECT', 'PRACTICAL']
        
        for row in csv_reader:
            try:
                assessment_type = row['assessment_type'].strip().upper()
                if assessment_type not in valid_types:
                    raise forms.ValidationError(f"Invalid assessment type: {assessment_type}")
                
                records.append({
                    'student_id': row['student_id'].strip(),
                    'subject': row['subject'].strip(),
                    'assessment_type': assessment_type,
                    'score': float(row['score']),
                    'total_marks': float(row['total_marks']),
                    'date': row['date'].strip(),
                })
            except KeyError as e:
                raise forms.ValidationError(f"Missing column: {e}")
            except ValueError as e:
                raise forms.ValidationError(f"Invalid data format: {e}")
        
        return records


class FeeUploadForm(forms.Form):
    """
    CSV file upload form for fee status.
    Expected columns: student_id, total_fee, paid_amount, due_date, status
    """
    csv_file = forms.FileField(
        label='Upload Fee Status CSV',
        help_text='CSV format: student_id, total_fee, paid_amount, due_date (YYYY-MM-DD), status (PAID/PENDING/OVERDUE)'
    )

    def clean_csv_file(self):
        file = self.cleaned_data['csv_file']
        if not file.name.endswith('.csv'):
            raise forms.ValidationError("File must be a CSV file.")
        return file

    def process_csv(self):
        """
        Process CSV file and return parsed data.
        Returns: list of dictionaries with fee records
        """
        file_content = self.cleaned_data['csv_file'].read().decode('utf-8')
        csv_reader = csv.DictReader(StringIO(file_content))
        records = []
        
        valid_statuses = ['PAID', 'PENDING', 'OVERDUE', 'PARTIAL']
        
        for row in csv_reader:
            try:
                status = row['status'].strip().upper()
                if status not in valid_statuses:
                    raise forms.ValidationError(f"Invalid fee status: {status}")
                
                records.append({
                    'student_id': row['student_id'].strip(),
                    'total_fee': float(row['total_fee']),
                    'paid_amount': float(row['paid_amount']),
                    'due_date': row['due_date'].strip(),
                    'status': status,
                })
            except KeyError as e:
                raise forms.ValidationError(f"Missing column: {e}")
            except ValueError as e:
                raise forms.ValidationError(f"Invalid data format: {e}")
        
        return records



class AttendanceForm(forms.ModelForm):
    class Meta:
        model = Attendance
        fields = ['student', 'subject', 'date', 'is_present', 'remarks']
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date'}),
        }


class AssessmentForm(forms.ModelForm):
    class Meta:
        model = Assessment
        fields = [
            'student',
            'subject',
            'assessment_type',
            'score',
            'total_marks',
            'date',
            'remarks',
        ]
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date'}),
        }


class FeeStatusForm(forms.ModelForm):
    class Meta:
        model = FeeStatus
        fields = [
            'student',
            'total_fee',
            'paid_amount',
            'due_date',
            'status',
        ]
        widgets = {
            'due_date': forms.DateInput(attrs={'type': 'date'}),
        }

    def save(self, commit=True):
        fee = super().save(commit=False)
        fee.update_status()
        if commit:
            fee.save()
        return fee
