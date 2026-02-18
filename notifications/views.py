from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.contrib import messages
from .models import Notification
from .forms import EventNotificationForm
from events.models import Event


@login_required
def notification_list(request):
    """Display all notifications for the logged-in user."""
    notifications = Notification.objects.filter(user=request.user)
    unread_count = notifications.filter(is_read=False).count()

    context = {
        'notifications': notifications,
        'unread_count': unread_count,
    }
    return render(request, 'notifications/notification_list.html', context)


@login_required
@require_POST
def mark_as_read(request, notification_id):
    """Mark a notification as read."""
    notification = get_object_or_404(
        Notification,
        id=notification_id,
        user=request.user
    )
    notification.mark_as_read()

    # If AJAX request, return JSON
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({'status': 'success'})

    return redirect('notification_list')


@login_required
@require_POST
def mark_all_as_read(request):
    """Mark all notifications as read for the logged-in user."""
    Notification.objects.filter(user=request.user, is_read=False).update(is_read=True)

    # If AJAX request, return JSON
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({'status': 'success'})

    return redirect('notification_list')


@login_required
def get_unread_count(request):
    """Get unread notification count (for AJAX requests)."""
    unread_count = Notification.objects.filter(
        user=request.user,
        is_read=False
    ).count()
    return JsonResponse({'unread_count': unread_count})


@login_required
def send_event_notification(request, event_pk):
    """
    Allow organizers to send notifications to registered participants of their events.
    Only the event organizer can send notifications.
    """
    event = get_object_or_404(Event, pk=event_pk)
    
    # Check permission - only the event organizer can send notifications
    if request.user != event.organizer:
        messages.error(request, 'You can only send notifications for your own events.')
        return redirect('events:event_detail', pk=event_pk)
    
    # Get registered participants count
    registrations = event.registrations.all()
    participant_count = registrations.count()
    
    if request.method == 'POST':
        form = EventNotificationForm(request.POST)
        if form.is_valid():
            subject = form.cleaned_data['subject']
            message_text = form.cleaned_data['message']
            
            # Create notification for each registered participant
            notifications_created = 0
            for registration in registrations:
                Notification.objects.create(
                    user=registration.user,
                    message=f"[{event.title}] {subject}: {message_text}",
                    notification_type='organizer_message',
                    related_event=event,
                    sent_by=request.user
                )
                notifications_created += 1
            
            messages.success(
                request, 
                f'Notification sent to {notifications_created} participant(s)!'
            )
            return redirect('events:event_detail', pk=event_pk)
    else:
        form = EventNotificationForm()
    
    context = {
        'form': form,
        'event': event,
        'participant_count': participant_count,
    }
    return render(request, 'notifications/send_event_notification.html', context)


@login_required
def sent_notifications(request, event_pk):
    """
    View notifications sent by the organizer for a specific event.
    """
    event = get_object_or_404(Event, pk=event_pk)
    
    # Check permission - only the event organizer can view sent notifications
    if request.user != event.organizer:
        messages.error(request, 'You can only view notifications for your own events.')
        return redirect('events:event_detail', pk=event_pk)
    
    # Get unique notifications sent by this organizer for this event
    # Group by timestamp to show each "batch" of sent notifications
    notifications = Notification.objects.filter(
        related_event=event,
        notification_type='organizer_message',
        sent_by=request.user
    ).order_by('-timestamp')
    
    # Group notifications by message (same message = same batch)
    seen_messages = {}
    grouped_notifications = []
    for notification in notifications:
        if notification.message not in seen_messages:
            seen_messages[notification.message] = {
                'message': notification.message,
                'timestamp': notification.timestamp,
                'count': 1
            }
        else:
            seen_messages[notification.message]['count'] += 1
    
    grouped_notifications = list(seen_messages.values())
    
    context = {
        'event': event,
        'grouped_notifications': grouped_notifications,
    }
    return render(request, 'notifications/sent_notifications.html', context)
