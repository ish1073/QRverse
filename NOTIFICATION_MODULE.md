# QRVerse Notification Module Documentation

## Overview
The Notification module provides a database-driven notification system for QRVerse. It notifies users about important events without requiring real-time socket connections, keeping the system simple and lightweight.

## Features
- **User Notifications**: Each user has their own notification inbox
- **Multiple Notification Types**: Event registration, attendance marked, and event updates
- **Read Status Tracking**: Mark notifications as read or unread
- **Automatic Creation**: Notifications are automatically created via Django signals
- **In-App Display**: Notification list and bell icon in navbar with unread count
- **AJAX Support**: Unread count updates via AJAX polling (30-second intervals)

---

## Models

### Notification Model
Located in: `notifications/models.py`

```python
class Notification(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    message = models.TextField()
    notification_type = models.CharField(max_length=20, choices=NOTIFICATION_TYPES)
    is_read = models.BooleanField(default=False)
    timestamp = models.DateTimeField(auto_now_add=True)
    related_event = models.ForeignKey('events.Event', null=True, blank=True)
```

**Fields:**
- `user`: The user receiving the notification
- `message`: Notification message text
- `notification_type`: Type of notification (event_registration, attendance_marked, event_updated)
- `is_read`: Boolean flag for read/unread status
- `timestamp`: When the notification was created
- `related_event`: Optional reference to the related event

**Methods:**
- `mark_as_read()`: Mark notification as read

---

## Views

### notification_list
**URL**: `/notifications/`  
**Method**: GET  
**Login Required**: Yes  

Displays all notifications for the logged-in user with unread count.

**Template**: `notifications/notification_list.html`  
**Context**:
- `notifications`: QuerySet of user's notifications
- `unread_count`: Number of unread notifications

### mark_as_read
**URL**: `/notifications/<id>/read/`  
**Method**: POST  
**Login Required**: Yes  

Marks a specific notification as read.

**Returns**: Redirects to notification list (or JSON if AJAX request)

### mark_all_as_read
**URL**: `/notifications/mark-all-read/`  
**Method**: POST  
**Login Required**: Yes  

Marks all unread notifications as read for the user.

**Returns**: Redirects to notification list (or JSON if AJAX request)

### get_unread_count
**URL**: `/notifications/unread-count/`  
**Method**: GET  
**Login Required**: Yes  

Returns unread notification count as JSON (used for AJAX polling).

**Returns**:
```json
{
    "unread_count": 5
}
```

---

## Signals

Notifications are automatically created when certain events occur:

### notify_on_event_registration
**Triggered**: When a new `Registration` is created  
**Notification Type**: `event_registration`  
**Message**: "You have successfully registered for '[Event Title]'."

### notify_on_event_update
**Triggered**: When an existing `Event` is updated (not on creation)  
**Notification Type**: `event_updated`  
**Message**: "Event '[Event Title]' has been updated."  
**Recipients**: All registered participants

### notify_on_attendance_marked
**Triggered**: When a new `Attendance` is created  
**Notification Type**: `attendance_marked`  
**Message**: "Your attendance has been marked for event '[Event Title]'."

---

## URLs

All notification URLs are prefixed with `/notifications/`:

```python
# notifications/urls.py
path('', views.notification_list, name='list')  # /notifications/
path('<int:notification_id>/read/', views.mark_as_read, name='mark_as_read')  # /notifications/1/read/
path('mark-all-read/', views.mark_all_as_read, name='mark_all_as_read')  # /notifications/mark-all-read/
path('unread-count/', views.get_unread_count, name='unread_count')  # /notifications/unread-count/
```

Access via: `{% url 'notifications:list' %}`

---

## Templates

### notification_list.html
Located in: `templates/notifications/notification_list.html`

Displays:
- List of all user notifications
- Unread badge for unread notifications
- Mark as read button for each unread notification
- "Mark all as read" button if unread notifications exist
- Notification type, message, and timestamp

---

## Frontend Integration

### Navbar Bell Icon
The base template includes a notification bell in the navbar showing:
- Bell icon with "Notifications" label
- Red badge with unread count (hidden if 0)
- AJAX polling updates every 30 seconds

**JavaScript**: `static/js/main.js` - `loadUnreadNotificationCount()` function

### AJAX Polling
The unread notification count is automatically fetched every 30 seconds and updates the badge.

---

## Admin Interface

The Notification model is registered in Django admin at `/admin/notifications/notification/`

**Features**:
- List view with filters (type, read status, timestamp)
- Search by username and message
- Fieldset organization for better UX
- Read-only timestamp field
- Quick edit of read status

---

## Usage Examples

### Getting User's Notifications
```python
from django.contrib.auth.models import User
from notifications.models import Notification

user = User.objects.get(username='john')
notifications = Notification.objects.filter(user=user).order_by('-timestamp')
unread_count = notifications.filter(is_read=False).count()
```

### Creating Notifications Manually
```python
from notifications.models import Notification
from django.contrib.auth.models import User
from events.models import Event

user = User.objects.get(username='john')
event = Event.objects.get(id=1)

Notification.objects.create(
    user=user,
    message="Custom notification message",
    notification_type='event_registration',
    related_event=event
)
```

### Mark as Read
```python
notification = Notification.objects.get(id=1)
notification.mark_as_read()
```

---

## Database

### Migration
The notification model was created with Django migrations:
```bash
python manage.py makemigrations notifications
python manage.py migrate
```

### Query Examples
```python
# Get unread notifications
unread = Notification.objects.filter(is_read=False, user=request.user)

# Get recent notifications (last 7 days)
from django.utils import timezone
from datetime import timedelta

recent = Notification.objects.filter(
    user=request.user,
    timestamp__gte=timezone.now() - timedelta(days=7)
)

# Get notifications by type
registrations = Notification.objects.filter(
    user=request.user,
    notification_type='event_registration'
)
```

---

## Settings

The `notifications` app is registered in `qrverse/settings.py`:
```python
INSTALLED_APPS = [
    ...
    'notifications.apps.NotificationsConfig',
]
```

The app config is defined in `notifications/apps.py` with auto-loading of signals.

---

## Performance Considerations

1. **Polling Interval**: Currently set to 30 seconds. Adjust in `main.js` if needed
2. **Database Queries**: Notifications use efficient filtering by user
3. **No Real-Time**: Uses polling instead of WebSockets for simplicity
4. **Duplicate Prevention**: Event update notifications check for duplicates

---

## Future Enhancements

Potential improvements:
- Email notifications
- Notification categories/filtering
- Notification preferences per user
- Real-time WebSocket updates
- Notification expiration/deletion policy
- Bulk notification management
- Push notifications

---

## Troubleshooting

### Notifications not appearing
1. Check if app is in `INSTALLED_APPS`
2. Verify signals.py is imported in apps.py
3. Check database migration was applied

### Unread count not updating
1. Check browser console for AJAX errors
2. Verify `/notifications/unread-count/` is accessible
3. Check if user is authenticated

### Duplicate notifications
1. Event update signals check for duplicates
2. If duplicates occur, check signal logic

---

## File Structure
```
notifications/
├── __init__.py              # App config
├── admin.py                 # Admin registration
├── apps.py                  # App config (loads signals)
├── models.py                # Notification model
├── views.py                 # Views for list, mark as read
├── urls.py                  # URL routing
├── signals.py               # Auto-notification signals
├── migrations/
│   ├── __init__.py
│   └── 0001_initial.py     # Initial migration

templates/
└── notifications/
    └── notification_list.html  # Notification list template

static/
└── js/
    └── main.js             # loadUnreadNotificationCount() function
```
