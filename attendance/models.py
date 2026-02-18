"""
Models for the Attendance app.
Attendance tracking with timestamps.
"""

from django.db import models
from django.contrib.auth.models import User
from events.models import Event


class Attendance(models.Model):
    """
    Attendance model for tracking event attendance.
    Created when user scans QR code at event.
    """
    
    # User who attended
    user = models.ForeignKey(
        User, 
        on_delete=models.CASCADE, 
        related_name='attendances'
    )
    
    # Event attended
    event = models.ForeignKey(
        Event, 
        on_delete=models.CASCADE, 
        related_name='attendances'
    )
    
    # Attendance timestamp
    marked_at = models.DateTimeField(auto_now_add=True)
    
    # Device/method used for marking attendance
    marked_via = models.CharField(
        max_length=50, 
        default='qr_scan',
        choices=[
            ('qr_scan', 'QR Code Scan'),
            ('manual', 'Manual Entry'),
        ]
    )
    
    # Optional notes
    notes = models.TextField(blank=True, null=True)
    
    class Meta:
        # Prevent duplicate attendance
        unique_together = ['user', 'event']
        ordering = ['-marked_at']
        verbose_name = 'Attendance'
        verbose_name_plural = 'Attendances'
    
    def __str__(self):
        return f"{self.user.username} - {self.event.title} @ {self.marked_at}"
