"""
Models for the Events app.
Event management and participant registration.
"""

import qrcode
import uuid
import os
from io import BytesIO
from django.db import models
from django.contrib.auth.models import User
from django.core.files import File
from django.urls import reverse
from django.utils import timezone


class Event(models.Model):
    """
    Event model for storing event information.
    Each event has a unique QR code for attendance tracking.
    """
    
    # Event status choices
    UPCOMING = 'upcoming'
    ONGOING = 'ongoing'
    COMPLETED = 'completed'
    CANCELLED = 'cancelled'
    
    STATUS_CHOICES = [
        (UPCOMING, 'Upcoming'),
        (ONGOING, 'Ongoing'),
        (COMPLETED, 'Completed'),
        (CANCELLED, 'Cancelled'),
    ]
    
    # Basic event information
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    
    # Event organizer (FK to User)
    organizer = models.ForeignKey(
        User, 
        on_delete=models.CASCADE, 
        related_name='organized_events'
    )
    
    # Event date and time
    event_date = models.DateField()
    start_time = models.TimeField()
    end_time = models.TimeField()
    
    # Location information
    venue = models.CharField(max_length=200)
    
    # Event capacity
    max_participants = models.PositiveIntegerField(default=100)
    
    # Event status
    status = models.CharField(
        max_length=20, 
        choices=STATUS_CHOICES, 
        default=UPCOMING
    )
    
    # Unique code for QR and attendance
    unique_code = models.CharField(
        max_length=50, 
        unique=True, 
        blank=True
    )
    
    # QR code image
    qr_code = models.ImageField(
        upload_to='qrcodes/', 
        blank=True, 
        null=True
    )
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-event_date', '-start_time']
        verbose_name = 'Event'
        verbose_name_plural = 'Events'
    
    def __str__(self):
        return f"{self.title} - {self.event_date}"
    
    def save(self, *args, **kwargs):
        """Override save to generate unique code and QR code."""
        # Generate unique code if not exists
        if not self.unique_code:
            self.unique_code = str(uuid.uuid4())[:12].upper()
        
        # Save first to get the ID
        super().save(*args, **kwargs)
        
        # Generate QR code if not exists
        if not self.qr_code:
            self.generate_qr_code()
    
    def generate_qr_code(self):
        """Generate QR code for the event."""
        # QR code data - URL for marking attendance
        qr_data = f"QRVERSE-EVENT:{self.unique_code}"
        
        # Create QR code
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_L,
            box_size=10,
            border=4,
        )
        qr.add_data(qr_data)
        qr.make(fit=True)
        
        # Create image
        img = qr.make_image(fill_color="black", back_color="white")
        
        # Save to BytesIO
        buffer = BytesIO()
        img.save(buffer, format='PNG')
        
        # Save to model
        filename = f'qr_{self.unique_code}.png'
        self.qr_code.save(filename, File(buffer), save=True)
    
    def get_absolute_url(self):
        """Return URL for event detail page."""
        return reverse('events:event_detail', kwargs={'pk': self.pk})
    
    def is_upcoming(self):
        """Check if event is upcoming."""
        return self.event_date > timezone.now().date()
    
    def is_ongoing(self):
        """Check if event is happening now."""
        today = timezone.now().date()
        now = timezone.now().time()
        return (self.event_date == today and 
                self.start_time <= now <= self.end_time)
    
    def is_past(self):
        """Check if event has ended."""
        return self.event_date < timezone.now().date()
    
    def registered_count(self):
        """Get count of registered participants."""
        return self.registrations.count()
    
    def attendance_count(self):
        """Get count of attendees who marked attendance."""
        return self.attendances.count()
    
    def is_registration_open(self):
        """Check if registration is still open."""
        return (self.status in [self.UPCOMING, self.ONGOING] and 
                self.registered_count() < self.max_participants)


class Registration(models.Model):
    """
    Registration model for event participant registration.
    Links users to events they've registered for.
    """
    
    # User who registered
    user = models.ForeignKey(
        User, 
        on_delete=models.CASCADE, 
        related_name='registrations'
    )
    
    # Event registered for
    event = models.ForeignKey(
        Event, 
        on_delete=models.CASCADE, 
        related_name='registrations'
    )
    
    # Registration timestamp
    registered_at = models.DateTimeField(auto_now_add=True)
    
    # Unique registration code
    registration_code = models.CharField(
        max_length=20, 
        unique=True, 
        blank=True
    )
    
    class Meta:
        unique_together = ['user', 'event']
        ordering = ['-registered_at']
        verbose_name = 'Registration'
        verbose_name_plural = 'Registrations'
    
    def __str__(self):
        return f"{self.user.username} - {self.event.title}"
    
    def save(self, *args, **kwargs):
        """Generate registration code if not exists."""
        if not self.registration_code:
            self.registration_code = f"REG-{uuid.uuid4().hex[:8].upper()}"
        super().save(*args, **kwargs)
