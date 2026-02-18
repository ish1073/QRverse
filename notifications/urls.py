from django.urls import path
from . import views

app_name = 'notifications'

urlpatterns = [
    path('', views.notification_list, name='list'),
    path('<int:notification_id>/read/', views.mark_as_read, name='mark_as_read'),
    path('mark-all-read/', views.mark_all_as_read, name='mark_all_as_read'),
    path('unread-count/', views.get_unread_count, name='unread_count'),
    
    # Organizer notification features
    path('event/<int:event_pk>/send/', views.send_event_notification, name='send_event_notification'),
    path('event/<int:event_pk>/sent/', views.sent_notifications, name='sent_notifications'),
]
