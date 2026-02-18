"""
Views for the Email System.
"""

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.models import User
from events.models import Event, Registration
from accounts.decorators import admin_required
from .forms import SystemEmailForm, EventEmailForm
from .utils import send_bulk_email, send_organizer_event_email


@login_required
@admin_required
def send_system_email(request):
    """
    View for admin to send system-wide emails.
    Only accessible by admins.
    """
    if request.method == 'POST':
        form = SystemEmailForm(request.POST)
        if form.is_valid():
            recipient_type = form.cleaned_data['recipients']
            subject = form.cleaned_data['subject']
            message = form.cleaned_data['message']
            
            # Get recipients based on selection
            if recipient_type == 'all':
                recipients = User.objects.filter(is_active=True).exclude(email='')
            elif recipient_type == 'participants':
                recipients = User.objects.filter(
                    is_active=True,
                    profile__role='participant'
                ).exclude(email='')
            elif recipient_type == 'organizers':
                recipients = User.objects.filter(
                    is_active=True,
                    profile__role='organizer'
                ).exclude(email='')
            else:
                recipients = []
            
            if recipients:
                sent_count = send_bulk_email(subject, message, recipients, sender=request.user)
                messages.success(request, f'Email sent successfully to {sent_count} recipients!')
            else:
                messages.warning(request, 'No recipients found for the selected group.')
            
            return redirect('emails:send_system_email')
    else:
        form = SystemEmailForm()
    
    # Get counts for display
    context = {
        'form': form,
        'total_users': User.objects.filter(is_active=True).exclude(email='').count(),
        'total_participants': User.objects.filter(is_active=True, profile__role='participant').exclude(email='').count(),
        'total_organizers': User.objects.filter(is_active=True, profile__role='organizer').exclude(email='').count(),
    }
    
    return render(request, 'emails/send_system_email.html', context)


@login_required
def send_event_email(request, event_pk):
    """
    View for organizers to send emails to event participants.
    Only accessible by the event organizer or admin.
    """
    event = get_object_or_404(Event, pk=event_pk)
    
    # Check permission
    if not (request.user == event.organizer or request.user.profile.is_admin()):
        messages.error(request, 'You do not have permission to send emails for this event.')
        return redirect('events:event_detail', pk=event_pk)
    
    # Get registered participants with emails
    registrations = Registration.objects.filter(event=event).select_related('user')
    recipients = [reg.user for reg in registrations if reg.user.email]
    
    if request.method == 'POST':
        form = EventEmailForm(request.POST)
        if form.is_valid():
            subject = form.cleaned_data['subject']
            message = form.cleaned_data['message']
            
            if recipients:
                sent_count = send_organizer_event_email(event, subject, message, recipients)
                messages.success(request, f'Email sent successfully to {sent_count} participants!')
            else:
                messages.warning(request, 'No participants with valid email addresses found.')
            
            return redirect('events:event_detail', pk=event_pk)
    else:
        form = EventEmailForm()
    
    context = {
        'form': form,
        'event': event,
        'recipient_count': len(recipients),
    }
    
    return render(request, 'emails/send_event_email.html', context)


@login_required
@admin_required
def email_history(request):
    """
    View for admin to see email sending history/stats.
    """
    context = {
        'total_users': User.objects.filter(is_active=True).exclude(email='').count(),
        'total_events': Event.objects.count(),
    }
    
    return render(request, 'emails/email_history.html', context)
