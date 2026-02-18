"""
URL patterns for the Events app.
"""

from django.urls import path
from . import views

app_name = 'events'

urlpatterns = [
    # Dashboard
    path('dashboard/', views.DashboardView.as_view(), name='dashboard'),
    
    # Event CRUD
    path('', views.EventListView.as_view(), name='event_list'),
    path('create/', views.EventCreateView.as_view(), name='event_create'),
    path('<int:pk>/', views.EventDetailView.as_view(), name='event_detail'),
    path('<int:pk>/edit/', views.EventUpdateView.as_view(), name='event_edit'),
    path('<int:pk>/delete/', views.EventDeleteView.as_view(), name='event_delete'),
    
    # Registration
    path('<int:pk>/register/', views.register_for_event, name='event_register'),
    path('<int:pk>/unregister/', views.unregister_from_event, name='event_unregister'),
    
    # My Events
    path('my-events/', views.my_events, name='my_events'),
    
    # QR Code
    path('<int:pk>/qr-code/', views.event_qr_code, name='event_qr_code'),
    path('<int:pk>/qr-code/download/', views.download_qr_code, name='download_qr_code'),
    
    # Real-Time API Endpoints
    path('api/dashboard-stats/', views.api_dashboard_stats, name='api_dashboard_stats'),
    path('api/event-stats/<int:pk>/', views.api_event_stats, name='api_event_stats'),
]
