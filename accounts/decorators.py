"""
Custom decorators for role-based access control.
"""

from functools import wraps
from django.shortcuts import redirect
from django.contrib import messages
from django.core.exceptions import PermissionDenied


def admin_required(view_func):
    """
    Decorator that checks if the user is an Admin.
    Redirects to dashboard if not authorized.
    """
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            messages.error(request, 'Please login to access this page.')
            return redirect('accounts:login')
        
        if not hasattr(request.user, 'profile') or not request.user.profile.is_admin():
            messages.error(request, 'You do not have permission to access this page. Admin access required.')
            return redirect('events:dashboard')
        
        return view_func(request, *args, **kwargs)
    return wrapper


def organizer_required(view_func):
    """
    Decorator that checks if the user is an Admin or Organizer.
    Redirects to dashboard if not authorized.
    """
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            messages.error(request, 'Please login to access this page.')
            return redirect('accounts:login')
        
        if not hasattr(request.user, 'profile') or not request.user.profile.can_create_event():
            messages.error(request, 'You do not have permission to access this page. Organizer access required.')
            return redirect('events:dashboard')
        
        return view_func(request, *args, **kwargs)
    return wrapper


def participant_required(view_func):
    """
    Decorator that checks if the user is a Participant.
    """
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            messages.error(request, 'Please login to access this page.')
            return redirect('accounts:login')
        
        return view_func(request, *args, **kwargs)
    return wrapper


class AdminRequiredMixin:
    """
    Mixin that checks if the user is an Admin.
    """
    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            messages.error(request, 'Please login to access this page.')
            return redirect('accounts:login')
        
        if not hasattr(request.user, 'profile') or not request.user.profile.is_admin():
            messages.error(request, 'You do not have permission to access this page. Admin access required.')
            return redirect('events:dashboard')
        
        return super().dispatch(request, *args, **kwargs)


class OrganizerRequiredMixin:
    """
    Mixin that checks if the user is an Admin or Organizer.
    """
    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            messages.error(request, 'Please login to access this page.')
            return redirect('accounts:login')
        
        if not hasattr(request.user, 'profile') or not request.user.profile.can_create_event():
            messages.error(request, 'You do not have permission to access this page. Organizer access required.')
            return redirect('events:dashboard')
        
        return super().dispatch(request, *args, **kwargs)
