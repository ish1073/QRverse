"""
URL patterns for the Attendance app.
"""

from django.urls import path
from . import views

app_name = 'attendance'

urlpatterns = [
    # QR Scanning
    path('scan/', views.scan_qr, name='scan_qr'),
    path('mark/', views.mark_attendance, name='mark_attendance'),
    
    # Manual attendance (for organizers)
    path('manual/<int:event_pk>/<int:user_pk>/', views.manual_attendance, name='manual_attendance'),
    
    # User attendance history
    path('my-attendance/', views.my_attendance, name='my_attendance'),
    
    # Event attendance list
    path('event/<int:pk>/', views.event_attendance_list, name='event_attendance_list'),
    
    # Leaderboard
    path('leaderboard/', views.leaderboard, name='leaderboard'),
    
    # Analytics
    path('analytics/', views.analytics_view, name='analytics'),
]
