"""
Admin configuration for Attendance app.
"""

from django.contrib import admin
from .models import Attendance


@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    """Admin for Attendance model."""
    list_display = ('user', 'event', 'marked_at', 'marked_via')
    list_filter = ('event', 'marked_via', 'marked_at')
    search_fields = ('user__username', 'user__email', 'event__title')
    readonly_fields = ('marked_at',)
    ordering = ['-marked_at']
    
    def get_queryset(self, request):
        """Optimize query with select_related."""
        return super().get_queryset(request).select_related('user', 'event')
