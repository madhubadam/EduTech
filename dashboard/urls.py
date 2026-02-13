"""
URL Configuration for dashboard app.
"""

from django.urls import path
from dashboard import views

urlpatterns = [
    # Home and Auth
    path('', views.home, name='home'),
    path('login/', views.login_view, name='login'),
    path('register/', views.register, name='register'),
    path('logout/', views.logout_view, name='logout'),
    path('register/profile/<int:user_id>/', views.create_student_profile, name='create_student_profile'),
    
    # Dashboards
    path('dashboard/', views.student_dashboard, name='student_dashboard'),
    path('dashboard/teacher/', views.teacher_dashboard, name='teacher_dashboard'),
    path('student/<str:student_id>/', views.student_detail, name='student_detail'),
    
    # Data operations
    path('upload/', views.upload_data, name='upload_data'),
    path('alert/<int:alert_id>/acknowledge/', views.acknowledge_alert, name='acknowledge_alert'),
    
    # API endpoints
    path('api/chart-data/<str:student_id>/', views.get_student_chart_data, name='chart_data'),

    path('manual-entry/', views.manual_data_entry, name='manual_data_entry'),

]
