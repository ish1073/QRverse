"""
Models for the Feedback app.
Collect feedback from participants after attending events.
"""

from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator
from events.models import Event


class Feedback(models.Model):
    """
    Feedback model for collecting participant feedback after events.
    Only users who attended an event can submit feedback.
    One feedback per user per event.
    """
    
    RATING_CHOICES = [
        (1, '⭐ Poor'),
        (2, '⭐⭐ Fair'),
        (3, '⭐⭐⭐ Good'),
        (4, '⭐⭐⭐⭐ Very Good'),
        (5, '⭐⭐⭐⭐⭐ Excellent'),
    ]
    
    # User who submitted feedback
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='feedbacks'
    )
    
    # Event the feedback is for
    event = models.ForeignKey(
        Event,
        on_delete=models.CASCADE,
        related_name='feedbacks'
    )
    
    # Rating (1-5 stars)
    rating = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        choices=RATING_CHOICES
    )
    
    # Optional comment
    comment = models.TextField(
        max_length=500,
        blank=True,
        help_text='Share your thoughts about the event (max 500 characters)'
    )
    
    # Timestamp
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        # Prevent duplicate feedback
        unique_together = ['user', 'event']
        ordering = ['-created_at']
        verbose_name = 'Feedback'
        verbose_name_plural = 'Feedbacks'
    
    def __str__(self):
        return f"{self.user.username} - {self.event.title} ({self.rating}★)"
    
    def get_rating_display_stars(self):
        """Return star rating as emoji string."""
        return '⭐' * self.rating
