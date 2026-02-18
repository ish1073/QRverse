"""
Admin configuration for Events app.
"""

from django.contrib import admin
from .models import Event, Registration


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    """Admin for Event model."""
    list_display = (
        'title', 'organizer', 'event_date', 'status', 
        'registered_count', 'attendance_count', 'created_at'
    )
    list_filter = ('status', 'event_date', 'organizer')
    search_fields = ('title', 'description', 'venue', 'unique_code')
    readonly_fields = ('unique_code', 'qr_code', 'created_at', 'updated_at')
    ordering = ['-event_date']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('title', 'description', 'organizer')
        }),
        ('Date & Time', {
            'fields': ('event_date', 'start_time', 'end_time')
        }),
        ('Location & Capacity', {
            'fields': ('venue', 'max_participants')
        }),
        ('Status & QR Code', {
            'fields': ('status', 'unique_code', 'qr_code')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(Registration)
class RegistrationAdmin(admin.ModelAdmin):
    """Admin for Registration model."""
    list_display = ('user', 'event', 'registration_code', 'registered_at')
    list_filter = ('event', 'registered_at')
    search_fields = ('user__username', 'user__email', 'event__title', 'registration_code')
    readonly_fields = ('registration_code', 'registered_at')
    ordering = ['-registered_at']
