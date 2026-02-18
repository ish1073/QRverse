from django.db.models.signals import post_save
from django.dispatch import receiver
from events.models import Event, Registration
from attendance.models import Attendance
from .models import Notification


@receiver(post_save, sender=Registration)
def notify_on_event_registration(sender, instance, created, **kwargs):
    """
    Notify user when they register for an event.
    """
    if created:
        message = f"You have successfully registered for '{instance.event.title}'."
        Notification.objects.create(
            user=instance.user,
            message=message,
            notification_type='event_registration',
            related_event=instance.event
        )


@receiver(post_save, sender=Event)
def notify_on_event_update(sender, instance, created, **kwargs):
    """
    Notify all registered participants when an event is updated.
    Does not notify on creation (only updates).
    """
    if not created and instance.registrations.exists():
        message = f"Event '{instance.title}' has been updated."
        
        for registration in instance.registrations.all():
            # Don't create duplicate notifications
            if not Notification.objects.filter(
                user=registration.user,
                related_event=instance,
                notification_type='event_updated'
            ).exists():
                Notification.objects.create(
                    user=registration.user,
                    message=message,
                    notification_type='event_updated',
                    related_event=instance
                )


@receiver(post_save, sender=Attendance)
def notify_on_attendance_marked(sender, instance, created, **kwargs):
    """
    Notify user when attendance is marked for them.
    """
    if created:
        message = f"Your attendance has been marked for event '{instance.event.title}'."
        Notification.objects.create(
            user=instance.user,
            message=message,
            notification_type='attendance_marked',
            related_event=instance.event
        )

