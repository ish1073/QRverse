"""
Views for the Feedback app.
Handles feedback submission and viewing.
"""

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import Http404
from events.models import Event
from attendance.models import Attendance
from .models import Feedback
from .forms import FeedbackForm


@login_required
def submit_feedback(request, event_pk):
    """
    View for submitting feedback for an event.
    Only participants who attended can submit feedback.
    """
    event = get_object_or_404(Event, pk=event_pk)
    user = request.user
    
    # Check if user attended this event
    if not Attendance.objects.filter(user=user, event=event).exists():
        messages.error(request, 'You can only submit feedback for events you have attended.')
        return redirect('events:event_detail', pk=event_pk)
    
    # Check if feedback already exists
    existing_feedback = Feedback.objects.filter(user=user, event=event).first()
    
    if existing_feedback:
        messages.info(request, 'You have already submitted feedback for this event.')
        return redirect('feedback:view_feedback', event_pk=event_pk)
    
    if request.method == 'POST':
        form = FeedbackForm(request.POST)
        if form.is_valid():
            feedback = form.save(commit=False)
            feedback.user = user
            feedback.event = event
            feedback.save()
            
            messages.success(request, 'Thank you for your feedback!')
            return redirect('events:event_detail', pk=event_pk)
    else:
        form = FeedbackForm()
    
    context = {
        'form': form,
        'event': event,
    }
    return render(request, 'feedback/submit_feedback.html', context)


@login_required
def view_feedback(request, event_pk):
    """
    View feedback for an event.
    - Participants can view their own feedback
    - Organizers/Admins can view all feedback for their events
    """
    event = get_object_or_404(Event, pk=event_pk)
    user = request.user
    
    # Check permission
    is_organizer_or_admin = (user == event.organizer or user.profile.is_admin())
    
    if is_organizer_or_admin:
        # Show all feedback for this event
        feedbacks = Feedback.objects.filter(event=event).select_related('user')
    else:
        # Show only user's own feedback
        feedbacks = Feedback.objects.filter(event=event, user=user)
        
        # If user hasn't submitted feedback and attended, redirect to submit
        if not feedbacks.exists():
            if Attendance.objects.filter(user=user, event=event).exists():
                return redirect('feedback:submit_feedback', event_pk=event_pk)
            else:
                messages.error(request, 'You cannot view feedback for events you have not attended.')
                return redirect('events:event_detail', pk=event_pk)
    
    # Calculate average rating
    total_feedbacks = feedbacks.count()
    avg_rating = None
    if total_feedbacks > 0:
        total_rating = sum(f.rating for f in feedbacks)
        avg_rating = round(total_rating / total_feedbacks, 1)
    
    context = {
        'event': event,
        'feedbacks': feedbacks,
        'total_feedbacks': total_feedbacks,
        'avg_rating': avg_rating,
        'is_organizer_or_admin': is_organizer_or_admin,
    }
    return render(request, 'feedback/view_feedback.html', context)


@login_required
def my_feedbacks(request):
    """
    View all feedbacks submitted by the current user.
    """
    feedbacks = Feedback.objects.filter(user=request.user).select_related('event')
    
    context = {
        'feedbacks': feedbacks,
    }
    return render(request, 'feedback/my_feedbacks.html', context)


@login_required
def edit_feedback(request, event_pk):
    """
    Edit existing feedback for an event.
    """
    event = get_object_or_404(Event, pk=event_pk)
    user = request.user
    
    # Get existing feedback
    feedback = get_object_or_404(Feedback, user=user, event=event)
    
    if request.method == 'POST':
        form = FeedbackForm(request.POST, instance=feedback)
        if form.is_valid():
            form.save()
            messages.success(request, 'Your feedback has been updated.')
            return redirect('feedback:view_feedback', event_pk=event_pk)
    else:
        form = FeedbackForm(instance=feedback)
    
    context = {
        'form': form,
        'event': event,
        'is_edit': True,
    }
    return render(request, 'feedback/submit_feedback.html', context)


@login_required
def delete_feedback(request, event_pk):
    """
    Delete feedback for an event.
    """
    event = get_object_or_404(Event, pk=event_pk)
    user = request.user
    
    # Get existing feedback
    feedback = get_object_or_404(Feedback, user=user, event=event)
    
    if request.method == 'POST':
        feedback.delete()
        messages.success(request, 'Your feedback has been deleted.')
        return redirect('events:event_detail', pk=event_pk)
    
    context = {
        'event': event,
        'feedback': feedback,
    }
    return render(request, 'feedback/delete_feedback.html', context)
