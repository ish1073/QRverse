"""
Views for the Events app.
Handles event CRUD operations, registration, and dashboard.
"""

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib import messages
from django.views.generic import (
    ListView, DetailView, CreateView, UpdateView, DeleteView
)
from django.urls import reverse_lazy
from django.db.models import Q, Count
from django.http import HttpResponse
from .models import Event, Registration
from .forms import EventForm, EventSearchForm
from attendance.models import Attendance


class DashboardView(LoginRequiredMixin, ListView):
    """
    Dashboard view showing overview and user-specific data.
    """
    model = Event
    template_name = 'events/dashboard.html'
    context_object_name = 'events'
    
    def get_queryset(self):
        """Get events based on user role."""
        user = self.request.user
        
        # If admin, show all events
        if user.profile.is_admin():
            return Event.objects.all().order_by('-created_at')[:5]
        
        # If organizer, show their organized events
        if user.profile.is_organizer():
            return Event.objects.filter(organizer=user).order_by('-created_at')[:5]
        
        # For participants, show registered events
        return Event.objects.filter(
            registrations__user=user
        ).distinct()[:5]
    
    def get_context_data(self, **kwargs):
        """Add additional context for dashboard."""
        context = super().get_context_data(**kwargs)
        user = self.request.user
        
        # Statistics for dashboard based on role
        if user.profile.is_admin():
            # Admin sees system-wide stats
            context['total_events'] = Event.objects.count()
            context['total_registrations'] = Registration.objects.count()
            context['total_attendance'] = Attendance.objects.count()
            context['upcoming_events'] = Event.objects.filter(
                status=Event.UPCOMING
            ).count()
            context['total_users'] = user.__class__.objects.count()
            context['is_admin'] = True
        elif user.profile.is_organizer():
            # Organizer sees only their event stats
            context['total_events'] = Event.objects.filter(
                organizer=user
            ).count()
            context['total_registrations'] = Registration.objects.filter(
                event__organizer=user
            ).count()
            context['total_attendance'] = Attendance.objects.filter(
                event__organizer=user
            ).count()
            context['upcoming_events'] = Event.objects.filter(
                organizer=user, 
                status=Event.UPCOMING
            ).count()
            context['is_organizer'] = True
        else:
            # Participant stats
            context['registered_events'] = Registration.objects.filter(
                user=user
            ).count()
            context['attended_events'] = Attendance.objects.filter(
                user=user
            ).count()
            context['upcoming_registrations'] = Registration.objects.filter(
                user=user,
                event__status=Event.UPCOMING
            ).count()
            context['is_participant'] = True
        
        # Recent activities
        context['recent_registrations'] = Registration.objects.filter(
            user=user
        ).select_related('event')[:5]
        
        return context


class EventListView(LoginRequiredMixin, ListView):
    """
    View for listing all events with search/filter functionality.
    """
    model = Event
    template_name = 'events/event_list.html'
    context_object_name = 'events'
    paginate_by = 10
    
    def get_queryset(self):
        """Filter events based on search parameters."""
        queryset = Event.objects.all()
        
        # Search filter
        search = self.request.GET.get('search', '')
        if search:
            queryset = queryset.filter(
                Q(title__icontains=search) |
                Q(description__icontains=search) |
                Q(venue__icontains=search)
            )
        
        # Status filter
        status = self.request.GET.get('status', '')
        if status:
            queryset = queryset.filter(status=status)
        
        # Date range filter
        date_from = self.request.GET.get('date_from', '')
        date_to = self.request.GET.get('date_to', '')
        if date_from:
            queryset = queryset.filter(event_date__gte=date_from)
        if date_to:
            queryset = queryset.filter(event_date__lte=date_to)
        
        return queryset.select_related('organizer')
    
    def get_context_data(self, **kwargs):
        """Add search form to context."""
        context = super().get_context_data(**kwargs)
        context['search_form'] = EventSearchForm(self.request.GET)
        return context


class EventDetailView(LoginRequiredMixin, DetailView):
    """
    View for showing event details.
    """
    model = Event
    template_name = 'events/event_detail.html'
    context_object_name = 'event'
    
    def get_context_data(self, **kwargs):
        """Add registration status and participants to context."""
        context = super().get_context_data(**kwargs)
        user = self.request.user
        event = self.object
        
        # Check if user is registered
        context['is_registered'] = Registration.objects.filter(
            user=user, 
            event=event
        ).exists()
        
        # Check if user has marked attendance
        context['has_attended'] = Attendance.objects.filter(
            user=user, 
            event=event
        ).exists()
        
        # Get registered participants
        context['registrations'] = Registration.objects.filter(
            event=event
        ).select_related('user')[:20]
        
        # Get attendance list
        context['attendances'] = Attendance.objects.filter(
            event=event
        ).select_related('user')[:20]
        
        return context


class EventCreateView(LoginRequiredMixin, UserPassesTestMixin, CreateView):
    """
    View for creating new events.
    Only accessible by Admin and Organizer roles.
    """
    model = Event
    form_class = EventForm
    template_name = 'events/event_form.html'
    success_url = reverse_lazy('events:event_list')
    
    def test_func(self):
        """Check if user can create events."""
        return self.request.user.profile.can_create_event()
    
    def form_valid(self, form):
        """Set the organizer to current user."""
        form.instance.organizer = self.request.user
        messages.success(self.request, 'Event created successfully!')
        return super().form_valid(form)
    
    def get_context_data(self, **kwargs):
        """Add form title to context."""
        context = super().get_context_data(**kwargs)
        context['form_title'] = 'Create New Event'
        return context


class EventUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    """
    View for updating existing events.
    Only accessible by event organizer.
    """
    model = Event
    form_class = EventForm
    template_name = 'events/event_form.html'
    
    def test_func(self):
        """Check if user is the event organizer."""
        event = self.get_object()
        return (self.request.user == event.organizer or 
                self.request.user.profile.is_admin())
    
    def form_valid(self, form):
        """Show success message."""
        messages.success(self.request, 'Event updated successfully!')
        return super().form_valid(form)
    
    def get_success_url(self):
        """Redirect to event detail page."""
        return reverse_lazy('events:event_detail', kwargs={'pk': self.object.pk})
    
    def get_context_data(self, **kwargs):
        """Add form title to context."""
        context = super().get_context_data(**kwargs)
        context['form_title'] = 'Edit Event'
        return context


class EventDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    """
    View for deleting events.
    Only accessible by event organizer.
    """
    model = Event
    template_name = 'events/event_confirm_delete.html'
    success_url = reverse_lazy('events:event_list')
    
    def test_func(self):
        """Check if user is the event organizer."""
        event = self.get_object()
        return (self.request.user == event.organizer or 
                self.request.user.profile.is_admin())
    
    def delete(self, request, *args, **kwargs):
        """Show success message on delete."""
        messages.success(request, 'Event deleted successfully!')
        return super().delete(request, *args, **kwargs)


@login_required
def register_for_event(request, pk):
    """
    View for registering user for an event.
    """
    event = get_object_or_404(Event, pk=pk)
    user = request.user
    
    # Organizers and Admins cannot register for events
    if user.profile.is_organizer() or user.profile.is_admin():
        messages.error(request, 'Only participants can register for events.')
        return redirect('events:event_detail', pk=pk)
    
    # Check if already registered
    if Registration.objects.filter(user=user, event=event).exists():
        messages.warning(request, 'You are already registered for this event!')
        return redirect('events:event_detail', pk=pk)
    
    # Check if registration is open
    if not event.is_registration_open():
        messages.error(request, 'Registration is closed for this event.')
        return redirect('events:event_detail', pk=pk)
    
    # Create registration
    Registration.objects.create(user=user, event=event)
    messages.success(request, f'Successfully registered for {event.title}!')
    
    return redirect('events:event_detail', pk=pk)


@login_required
def unregister_from_event(request, pk):
    """
    View for unregistering user from an event.
    """
    event = get_object_or_404(Event, pk=pk)
    user = request.user
    
    # Check if registered
    registration = Registration.objects.filter(user=user, event=event).first()
    if not registration:
        messages.warning(request, 'You are not registered for this event!')
        return redirect('events:event_detail', pk=pk)
    
    # Check if already attended
    if Attendance.objects.filter(user=user, event=event).exists():
        messages.error(request, 'Cannot unregister - you have already marked attendance.')
        return redirect('events:event_detail', pk=pk)
    
    # Delete registration
    registration.delete()
    messages.success(request, f'Successfully unregistered from {event.title}.')
    
    return redirect('events:event_detail', pk=pk)


@login_required
def my_events(request):
    """
    View for showing user's registered events.
    """
    user = request.user
    
    # Get user's registrations
    registrations = Registration.objects.filter(
        user=user
    ).select_related('event', 'event__organizer')
    
    # Get user's organized events if organizer/admin
    organized_events = None
    if user.profile.can_create_event():
        organized_events = Event.objects.filter(organizer=user)
    
    context = {
        'registrations': registrations,
        'organized_events': organized_events,
    }
    
    return render(request, 'events/my_events.html', context)


@login_required
def event_qr_code(request, pk):
    """
    View for displaying/downloading event QR code.
    Only accessible by event organizer.
    """
    event = get_object_or_404(Event, pk=pk)
    
    # Check permission
    if not (request.user == event.organizer or request.user.profile.is_admin()):
        messages.error(request, 'You do not have permission to view this QR code.')
        return redirect('events:event_detail', pk=pk)
    
    # Regenerate QR code if needed
    if not event.qr_code:
        event.generate_qr_code()
    
    context = {
        'event': event,
    }
    
    return render(request, 'events/event_qr_code.html', context)


@login_required
def download_qr_code(request, pk):
    """
    Download QR code as image file.
    """
    event = get_object_or_404(Event, pk=pk)
    
    # Check permission
    if not (request.user == event.organizer or request.user.profile.is_admin()):
        messages.error(request, 'You do not have permission to download this QR code.')
        return redirect('events:event_detail', pk=pk)
    
    # Return QR code image
    if event.qr_code:
        response = HttpResponse(event.qr_code.read(), content_type='image/png')
        response['Content-Disposition'] = f'attachment; filename="qr_{event.unique_code}.png"'
        return response
    
    messages.error(request, 'QR code not found.')
    return redirect('events:event_qr_code', pk=pk)


# ============================================
# Real-Time API Endpoints
# ============================================

from django.http import JsonResponse
from django.views.decorators.http import require_GET


@login_required
@require_GET
def api_dashboard_stats(request):
    """
    API endpoint for real-time dashboard statistics.
    Returns stats based on user role.
    """
    user = request.user
    stats = {}
    
    if user.profile.is_admin():
        # Admin sees system-wide stats
        stats = {
            'total_events': Event.objects.count(),
            'total_registrations': Registration.objects.count(),
            'total_attendance': Attendance.objects.count(),
            'upcoming_events': Event.objects.filter(status=Event.UPCOMING).count(),
            'total_users': user.__class__.objects.count(),
        }
    elif user.profile.is_organizer():
        # Organizer sees only their event stats
        stats = {
            'total_events': Event.objects.filter(organizer=user).count(),
            'total_registrations': Registration.objects.filter(event__organizer=user).count(),
            'total_attendance': Attendance.objects.filter(event__organizer=user).count(),
            'upcoming_events': Event.objects.filter(organizer=user, status=Event.UPCOMING).count(),
        }
    else:
        # Participant stats
        stats = {
            'registered_events': Registration.objects.filter(user=user).count(),
            'attended_events': Attendance.objects.filter(user=user).count(),
            'upcoming_registrations': Registration.objects.filter(
                user=user,
                event__status=Event.UPCOMING
            ).count(),
        }
    
    return JsonResponse({
        'success': True,
        'stats': stats
    })


@login_required
@require_GET
def api_event_stats(request, pk):
    """
    API endpoint for real-time event statistics.
    Returns registered count, attendance count, and percentages.
    """
    try:
        event = Event.objects.get(pk=pk)
    except Event.DoesNotExist:
        return JsonResponse({'success': False, 'error': 'Event not found'}, status=404)
    
    registered_count = event.registered_count()
    attendance_count = event.attendance_count()
    max_participants = event.max_participants
    
    # Calculate percentages
    registration_percent = int((registered_count / max_participants) * 100) if max_participants > 0 else 0
    attendance_percent = int((attendance_count / registered_count) * 100) if registered_count > 0 else 0
    
    return JsonResponse({
        'success': True,
        'event_id': event.pk,
        'registered_count': registered_count,
        'attendance_count': attendance_count,
        'max_participants': max_participants,
        'registration_percent': registration_percent,
        'attendance_percent': attendance_percent,
        'status': event.status,
    })

