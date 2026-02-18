"""
Models for the Accounts app.
Extends Django's built-in User model with a UserProfile for role management.
"""

from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver


class UserProfile(models.Model):
    """
    Extended user profile with role information.
    Roles: Admin, Organizer, Participant
    """
    
    # Role choices
    ADMIN = 'admin'
    ORGANIZER = 'organizer'
    PARTICIPANT = 'participant'
    
    ROLE_CHOICES = [
        (ADMIN, 'Admin'),
        (ORGANIZER, 'Organizer'),
        (PARTICIPANT, 'Participant'),
    ]
    
    # One-to-one relationship with Django's User model
    user = models.OneToOneField(
        User, 
        on_delete=models.CASCADE, 
        related_name='profile'
    )
    
    # User role in the system
    role = models.CharField(
        max_length=20, 
        choices=ROLE_CHOICES, 
        default=PARTICIPANT
    )
    
    # Additional profile fields
    phone = models.CharField(max_length=15, blank=True, null=True)
    department = models.CharField(max_length=100, blank=True, null=True)
    student_id = models.CharField(max_length=50, blank=True, null=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'User Profile'
        verbose_name_plural = 'User Profiles'
    
    def __str__(self):
        return f"{self.user.username} - {self.get_role_display()}"
    
    def is_admin(self):
        """Check if user is an admin."""
        return self.role == self.ADMIN
    
    def is_organizer(self):
        """Check if user is an organizer."""
        return self.role == self.ORGANIZER
    
    def is_participant(self):
        """Check if user is a participant."""
        return self.role == self.PARTICIPANT
    
    def can_create_event(self):
        """Check if user can create events (Organizer only, not Admin)."""
        return self.role == self.ORGANIZER


# Signal to create UserProfile when User is created
@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    """Create a UserProfile when a new User is created."""
    if created:
        UserProfile.objects.create(user=instance)


@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    """Save the UserProfile when User is saved."""
    if hasattr(instance, 'profile'):
        instance.profile.save()
