"""
URL patterns for the Feedback app.
"""

from django.urls import path
from . import views

app_name = 'feedback'

urlpatterns = [
    # Submit feedback for an event
    path('event/<int:event_pk>/submit/', views.submit_feedback, name='submit_feedback'),
    
    # View feedback for an event
    path('event/<int:event_pk>/', views.view_feedback, name='view_feedback'),
    
    # Edit feedback
    path('event/<int:event_pk>/edit/', views.edit_feedback, name='edit_feedback'),
    
    # Delete feedback
    path('event/<int:event_pk>/delete/', views.delete_feedback, name='delete_feedback'),
    
    # My feedbacks
    path('my-feedbacks/', views.my_feedbacks, name='my_feedbacks'),
]
