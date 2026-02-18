"""
Admin configuration for Accounts app.
Provides comprehensive user and profile management in Django admin.
"""

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.models import User
from .models import UserProfile


class UserProfileInline(admin.StackedInline):
    """Inline admin for UserProfile."""
    model = UserProfile
    can_delete = False
    verbose_name_plural = 'Profile Information'
    fields = ('role', 'phone', 'department', 'student_id', 'created_at', 'updated_at')
    readonly_fields = ('created_at', 'updated_at')
    
    def formfield_for_choice_field(self, db_field, request, **kwargs):
        """Restrict role choices to admin and participant only."""
        if db_field.name == 'role':
            kwargs['choices'] = [
                ('admin', 'Admin'),
                ('participant', 'Participant'),
            ]
        return super().formfield_for_choice_field(db_field, request, **kwargs)


class UserAdmin(BaseUserAdmin):
    """Extended User admin with profile inline and role management."""
    inlines = (UserProfileInline,)
    list_display = ('username', 'email', 'first_name', 'last_name', 'get_role', 'is_active', 'is_staff')
    list_filter = ('is_active', 'is_staff', 'profile__role', 'date_joined')
    search_fields = ('username', 'email', 'first_name', 'last_name')
    fieldsets = (
        (None, {'fields': ('username', 'password')}),
        ('Personal info', {'fields': ('first_name', 'last_name', 'email')}),
        ('Permissions', {
            'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions'),
            'classes': ('collapse',),
        }),
        ('Important dates', {
            'fields': ('last_login', 'date_joined'),
            'classes': ('collapse',),
        }),
    )
    
    def get_role(self, obj):
        """Get user role from profile."""
        try:
            return obj.profile.get_role_display()
        except UserProfile.DoesNotExist:
            return '-'
    get_role.short_description = 'Role'
    get_role.admin_order_field = 'profile__role'


# Re-register UserAdmin
admin.site.unregister(User)
admin.site.register(User, UserAdmin)


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    """Admin for UserProfile model with role management."""
    list_display = ('user', 'role', 'department', 'student_id', 'user_is_active', 'created_at')
    list_filter = ('role', 'department', 'created_at')
    search_fields = ('user__username', 'user__email', 'user__first_name', 'user__last_name', 'student_id')
    readonly_fields = ('created_at', 'updated_at')
    fieldsets = (
        ('User', {'fields': ('user',)}),
        ('Role & Status', {
            'fields': ('role',),
            'description': 'Admins or Participants only (Organizers are managed separately)',
        }),
        ('Contact Information', {
            'fields': ('phone', 'department', 'student_id'),
            'classes': ('collapse',),
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',),
        }),
    )
    
    def formfield_for_choice_field(self, db_field, request, **kwargs):
        """Restrict role choices to admin and participant only."""
        if db_field.name == 'role':
            kwargs['choices'] = [
                ('admin', 'Admin'),
                ('participant', 'Participant'),
            ]
        return super().formfield_for_choice_field(db_field, request, **kwargs)
    
    def user_is_active(self, obj):
        """Display user active status."""
        return obj.user.is_active
    user_is_active.short_description = 'Active'
    user_is_active.admin_order_field = 'user__is_active'
    user_is_active.boolean = True
    
    def get_readonly_fields(self, request, obj=None):
        """Make user field read-only for existing profiles."""
        if obj:  # Editing an existing object
            return self.readonly_fields + ('user',)
        return self.readonly_fields
