"""
Views for the Accounts app.
Handles user registration, login, logout, and profile management.
Includes user management for Admin role.
"""

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout
from django.contrib.auth.views import LoginView, LogoutView
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from django.views.generic import CreateView, ListView
from django.urls import reverse_lazy
from django.db.models import Count, Q
from .forms import UserRegistrationForm, UserLoginForm, UserProfileForm, UserUpdateForm
from .models import UserProfile
from .decorators import admin_required, AdminRequiredMixin


class UserRegisterView(CreateView):
    """
    View for user registration.
    Creates a new user with profile information.
    """
    form_class = UserRegistrationForm
    template_name = 'accounts/register.html'
    success_url = reverse_lazy('accounts:login')
    
    def form_valid(self, form):
        """Handle successful form submission."""
        response = super().form_valid(form)
        messages.success(self.request, 'Account created successfully! Please login.')
        return response
    
    def dispatch(self, request, *args, **kwargs):
        """Redirect authenticated users to home."""
        if request.user.is_authenticated:
            return redirect('home')
        return super().dispatch(request, *args, **kwargs)


class UserLoginView(LoginView):
    """
    View for user login.
    """
    form_class = UserLoginForm
    template_name = 'accounts/login.html'
    redirect_authenticated_user = True
    
    def get_success_url(self):
        """Redirect to home page after login."""
        return reverse_lazy('home')
    
    def form_valid(self, form):
        """Handle successful login."""
        messages.success(self.request, f'Welcome back, {form.get_user().first_name}!')
        return super().form_valid(form)


class UserLogoutView(LogoutView):
    """
    View for user logout.
    """
    next_page = reverse_lazy('welcome')
    http_method_names = ['get', 'post', 'options']  # Allow GET request for logout
    
    def dispatch(self, request, *args, **kwargs):
        """Show logout message."""
        messages.info(request, 'You have been logged out successfully.')
        return super().dispatch(request, *args, **kwargs)


@login_required
def profile_view(request):
    """
    View for displaying and updating user profile.
    """
    if request.method == 'POST':
        user_form = UserUpdateForm(request.POST, instance=request.user)
        profile_form = UserProfileForm(request.POST, instance=request.user.profile)
        
        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            messages.success(request, 'Your profile has been updated!')
            return redirect('accounts:profile')
    else:
        user_form = UserUpdateForm(instance=request.user)
        profile_form = UserProfileForm(instance=request.user.profile)
    
    context = {
        'user_form': user_form,
        'profile_form': profile_form,
    }
    return render(request, 'accounts/profile.html', context)


# ==================== ADMIN ONLY VIEWS ====================

class UserListView(AdminRequiredMixin, ListView):
    """
    Admin view for listing all users.
    Only accessible by Admin role.
    """
    model = User
    template_name = 'accounts/user_list.html'
    context_object_name = 'users'
    paginate_by = 20
    
    def get_queryset(self):
        """Get all users with their profiles and stats."""
        queryset = User.objects.select_related('profile').annotate(
            events_count=Count('organized_events', distinct=True),
            registrations_count=Count('registrations', distinct=True),
            attendances_count=Count('attendances', distinct=True)
        ).order_by('-date_joined')
        
        # Search filter
        search = self.request.GET.get('search', '')
        if search:
            queryset = queryset.filter(
                Q(username__icontains=search) |
                Q(email__icontains=search) |
                Q(first_name__icontains=search) |
                Q(last_name__icontains=search)
            )
        
        # Role filter
        role = self.request.GET.get('role', '')
        if role:
            queryset = queryset.filter(profile__role=role)
        
        return queryset
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['roles'] = UserProfile.ROLE_CHOICES
        context['total_users'] = User.objects.count()
        context['total_admins'] = UserProfile.objects.filter(role='admin').count()
        context['total_organizers'] = UserProfile.objects.filter(role='organizer').count()
        context['total_participants'] = UserProfile.objects.filter(role='participant').count()
        return context


@admin_required
def user_detail_view(request, pk):
    """
    Admin view for viewing user details.
    """
    user_obj = get_object_or_404(User.objects.select_related('profile'), pk=pk)
    
    context = {
        'user_obj': user_obj,
        'events_organized': user_obj.organized_events.all()[:5],
        'registrations': user_obj.registrations.select_related('event').all()[:5],
        'attendances': user_obj.attendances.select_related('event').all()[:5],
    }
    return render(request, 'accounts/user_detail.html', context)


@admin_required
def toggle_user_status(request, pk):
    """
    Admin view for activating/deactivating users.
    """
    user_obj = get_object_or_404(User, pk=pk)
    
    # Prevent admin from deactivating themselves
    if user_obj == request.user:
        messages.error(request, 'You cannot deactivate your own account.')
        return redirect('accounts:user_list')
    
    # Toggle active status
    user_obj.is_active = not user_obj.is_active
    user_obj.save()
    
    status = 'activated' if user_obj.is_active else 'deactivated'
    messages.success(request, f'User {user_obj.username} has been {status}.')
    
    return redirect('accounts:user_list')


@admin_required
def change_user_role(request, pk):
    """
    Admin view for changing user role.
    """
    if request.method == 'POST':
        user_obj = get_object_or_404(User, pk=pk)
        new_role = request.POST.get('role')
        
        # Prevent admin from changing their own role
        if user_obj == request.user:
            messages.error(request, 'You cannot change your own role.')
            return redirect('accounts:user_detail', pk=pk)
        
        if new_role in dict(UserProfile.ROLE_CHOICES):
            user_obj.profile.role = new_role
            user_obj.profile.save()
            messages.success(request, f'Role for {user_obj.username} changed to {user_obj.profile.get_role_display()}.')
        else:
            messages.error(request, 'Invalid role selected.')
        
        return redirect('accounts:user_detail', pk=pk)
    
    return redirect('accounts:user_list')
