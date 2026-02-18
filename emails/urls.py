"""
URL configuration for the Email System.
"""

from django.urls import path
from . import views

app_name = 'emails'

urlpatterns = [
    path('send-system/', views.send_system_email, name='send_system_email'),
    path('send-event/<int:event_pk>/', views.send_event_email, name='send_event_email'),
    path('history/', views.email_history, name='email_history'),
]
