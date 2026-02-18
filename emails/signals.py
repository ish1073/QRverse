"""
Email signals for QRVerse.
Automatically sends emails on various events.
"""

from django.db.models.signals import post_save, pre_save
from django.dispatch import receiver
from django.contrib.auth.models import User
from events.models import Event, Registration
from attendance.models import Attendance
from .utils import (
    send_welcome_email,
    send_event_registration_email,
    send_attendance_confirmation_email,
    send_event_update_email,
)
import logging

logger = logging.getLogger(__name__)


@receiver(post_save, sender=User)
def user_registered_email(sender, instance, created, **kwargs):
    """Send welcome email when a new user registers."""
    print(f"[SIGNAL] User post_save triggered. Created: {created}, Email: {instance.email}")
    if created and instance.email:
        try:
            send_welcome_email(instance)
            logger.info(f"Welcome email sent to {instance.email}")
        except Exception as e:
            logger.error(f"Failed to send welcome email to {instance.email}: {e}")


@receiver(post_save, sender=Registration)
def event_registration_email(sender, instance, created, **kwargs):
    """Send confirmation email when user registers for an event."""
    print(f"[SIGNAL] Registration post_save triggered. Created: {created}, User email: {instance.user.email}")
    if created and instance.user.email:
        try:
            send_event_registration_email(instance.user, instance.event)
            logger.info(f"Event registration email sent to {instance.user.email} for {instance.event.title}")
        except Exception as e:
            logger.error(f"Failed to send event registration email: {e}")


@receiver(post_save, sender=Attendance)
def attendance_marked_email(sender, instance, created, **kwargs):
    """Send confirmation email when attendance is marked."""
    print(f"[SIGNAL] Attendance post_save triggered. Created: {created}, User email: {instance.user.email}")
    if created and instance.user.email:
        try:
            send_attendance_confirmation_email(instance.user, instance.event, instance)
            logger.info(f"Attendance confirmation email sent to {instance.user.email} for {instance.event.title}")
        except Exception as e:
            logger.error(f"Failed to send attendance confirmation email: {e}")


# Store original event status for comparison
_event_original_status = {}


@receiver(pre_save, sender=Event)
def event_pre_save(sender, instance, **kwargs):
    """Store original status before save."""
    if instance.pk:
        try:
            original = Event.objects.get(pk=instance.pk)
            _event_original_status[instance.pk] = original.status
        except Event.DoesNotExist:
            pass


@receiver(post_save, sender=Event)
def event_updated_email(sender, instance, created, **kwargs):
    """Send email when event is updated or cancelled."""
    if not created and instance.pk in _event_original_status:
        original_status = _event_original_status.pop(instance.pk, None)
        
        # Get all registered participants
        registrations = Registration.objects.filter(event=instance).select_related('user')
        recipients = [reg.user for reg in registrations if reg.user.email]
        
        if recipients:
            # Check if event was cancelled
            if original_status != Event.CANCELLED and instance.status == Event.CANCELLED:
                try:
                    count = send_event_update_email(instance, recipients, 'cancelled')
                    logger.info(f"Event cancellation emails sent to {count} recipients for {instance.title}")
                except Exception as e:
                    logger.error(f"Failed to send event cancellation emails: {e}")
