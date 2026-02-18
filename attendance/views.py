"""
Views for the Attendance app.
Handles QR code scanning, attendance marking, and leaderboard.
"""

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.db.models import Count
from django.contrib.auth.models import User
from django.utils import timezone
from .models import Attendance
from events.models import Event, Registration


@login_required
def scan_qr(request):
    """
    View for QR code scanning interface.
    Displays camera interface for scanning event QR codes.
    Only accessible by Participants, not Organizers or Admins.
    """
    # Only participants can scan QR codes
    if request.user.profile.is_organizer() or request.user.profile.is_admin():
        messages.error(request, 'Only participants can scan QR codes for attendance.')
        return redirect('events:dashboard')
    
    return render(request, 'attendance/scan_qr.html')


@login_required
def mark_attendance(request):
    """
    View for marking attendance via QR code.
    Handles both GET (manual code entry) and POST (QR scan) requests.
    """
    if request.method == 'POST':
        # Get event code from request
        event_code = request.POST.get('event_code', '').strip()
        
        # Handle QR code format: "QRVERSE-EVENT:CODE"
        if event_code.startswith('QRVERSE-EVENT:'):
            event_code = event_code.replace('QRVERSE-EVENT:', '')
        
        if not event_code:
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({
                    'success': False,
                    'message': 'Please provide an event code.'
                })
            messages.error(request, 'Please provide an event code.')
            return redirect('attendance:scan_qr')
        
        # Find event by unique code
        try:
            event = Event.objects.get(unique_code=event_code.upper())
        except Event.DoesNotExist:
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({
                    'success': False,
                    'message': 'Invalid event code. Event not found.'
                })
            messages.error(request, 'Invalid event code. Event not found.')
            return redirect('attendance:scan_qr')
        
        user = request.user
        
        # Check if user is registered for the event
        if not Registration.objects.filter(user=user, event=event).exists():
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({
                    'success': False,
                    'message': 'You are not registered for this event. Please register first.'
                })
            messages.error(request, 'You are not registered for this event. Please register first.')
            return redirect('events:event_detail', pk=event.pk)
        
        # Check if attendance already marked (prevent duplicates)
        if Attendance.objects.filter(user=user, event=event).exists():
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({
                    'success': False,
                    'message': 'Attendance already marked for this event!'
                })
            messages.warning(request, 'Attendance already marked for this event!')
            return redirect('events:event_detail', pk=event.pk)
        
        # Check event status
        if event.status == Event.CANCELLED:
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({
                    'success': False,
                    'message': 'This event has been cancelled.'
                })
            messages.error(request, 'This event has been cancelled.')
            return redirect('events:event_detail', pk=event.pk)
        
        # Mark attendance
        Attendance.objects.create(
            user=user,
            event=event,
            marked_via='qr_scan'
        )
        
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({
                'success': True,
                'message': f'Attendance marked successfully for {event.title}!',
                'event_id': event.pk,
                'event_title': event.title
            })
        
        messages.success(request, f'Attendance marked successfully for {event.title}!')
        return redirect('events:event_detail', pk=event.pk)
    
    # GET request - show manual entry form
    return render(request, 'attendance/mark_attendance.html')


@login_required
def manual_attendance(request, event_pk, user_pk):
    """
    View for manually marking attendance (Admin/Organizer only).
    """
    event = get_object_or_404(Event, pk=event_pk)
    target_user = get_object_or_404(User, pk=user_pk)
    
    # Check permission
    if not (request.user == event.organizer or request.user.profile.is_admin()):
        messages.error(request, 'You do not have permission to mark attendance manually.')
        return redirect('events:event_detail', pk=event_pk)
    
    # Check if user is registered
    if not Registration.objects.filter(user=target_user, event=event).exists():
        messages.error(request, f'{target_user.username} is not registered for this event.')
        return redirect('events:event_detail', pk=event_pk)
    
    # Check if attendance already marked
    if Attendance.objects.filter(user=target_user, event=event).exists():
        messages.warning(request, f'Attendance already marked for {target_user.username}.')
        return redirect('events:event_detail', pk=event_pk)
    
    # Mark attendance manually
    Attendance.objects.create(
        user=target_user,
        event=event,
        marked_via='manual',
        notes=f'Manually marked by {request.user.username}'
    )
    
    messages.success(request, f'Attendance marked for {target_user.username}.')
    return redirect('events:event_detail', pk=event_pk)


@login_required
def my_attendance(request):
    """
    View for showing user's attendance history.
    """
    user = request.user
    
    # Get user's attendance records
    attendances = Attendance.objects.filter(
        user=user
    ).select_related('event', 'event__organizer').order_by('-marked_at')
    
    # Calculate stats
    total_attended = attendances.count()
    
    context = {
        'attendances': attendances,
        'total_attended': total_attended,
    }
    
    return render(request, 'attendance/my_attendance.html', context)


@login_required
def leaderboard(request):
    """
    View for attendance-based leaderboard.
    Ranks users by number of events attended.
    Only participants are included in rankings (not organizers/admins).
    """
    # Get top participants by attendance count (exclude organizers and admins)
    leaderboard_data = User.objects.annotate(
        attendance_count=Count('attendances')
    ).filter(
        attendance_count__gt=0,
        profile__role='participant'  # Only participants in leaderboard
    ).order_by('-attendance_count')[:50]
    
    # Get current user's stats
    user = request.user
    user_attendance_count = Attendance.objects.filter(user=user).count()
    
    # Calculate user's rank (only if they are a participant)
    if user.profile.role == 'participant':
        user_rank = User.objects.annotate(
            attendance_count=Count('attendances')
        ).filter(
            attendance_count__gt=user_attendance_count,
            profile__role='participant'
        ).count() + 1
    else:
        # Organizers/Admins don't have a rank
        user_rank = '-'
    
    context = {
        'leaderboard': leaderboard_data,
        'user_rank': user_rank,
        'user_attendance_count': user_attendance_count,
        'is_participant': user.profile.role == 'participant',
    }
    
    return render(request, 'attendance/leaderboard.html', context)


@login_required
def event_attendance_list(request, pk):
    """
    View for showing all attendees of an event (Organizer only).
    """
    event = get_object_or_404(Event, pk=pk)
    
    # Check permission
    if not (request.user == event.organizer or request.user.profile.is_admin()):
        messages.error(request, 'You do not have permission to view attendance list.')
        return redirect('events:event_detail', pk=pk)
    
    # Get all attendances for this event
    attendances = Attendance.objects.filter(
        event=event
    ).select_related('user', 'user__profile').order_by('marked_at')
    
    # Get registered users who haven't attended
    registered_users = Registration.objects.filter(
        event=event
    ).exclude(
        user__in=attendances.values('user')
    ).select_related('user')
    
    context = {
        'event': event,
        'attendances': attendances,
        'registered_not_attended': registered_users,
    }
    
    return render(request, 'attendance/event_attendance_list.html', context)


@login_required
def analytics_view(request):
    """
    Analytics dashboard for admins and organizers.
    Shows attendance statistics and trends.
    """
    user = request.user
    
    # Check permission
    if not user.profile.can_create_event():
        messages.error(request, 'You do not have permission to view analytics.')
        return redirect('events:dashboard')
    
    # Get events organized by user
    if user.profile.is_admin():
        events = Event.objects.all()
    else:
        events = Event.objects.filter(organizer=user)
    
    # Calculate statistics
    total_events = events.count()
    total_registrations = Registration.objects.filter(event__in=events).count()
    total_attendance = Attendance.objects.filter(event__in=events).count()
    
    # Attendance rate
    attendance_rate = 0
    if total_registrations > 0:
        attendance_rate = round((total_attendance / total_registrations) * 100, 1)
    
    # Events with attendance data
    events_data = events.annotate(
        reg_count=Count('registrations'),
        att_count=Count('attendances')
    ).order_by('-event_date')[:10]
    
    context = {
        'total_events': total_events,
        'total_registrations': total_registrations,
        'total_attendance': total_attendance,
        'attendance_rate': attendance_rate,
        'events_data': events_data,
    }
    
    return render(request, 'attendance/analytics.html', context)
