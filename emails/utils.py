"""
Email utility functions for QRVerse.
Handles sending various types of emails.
"""

from django.core.mail import send_mail, send_mass_mail, EmailMultiAlternatives
from django.template.loader import render_to_string
from django.utils.html import strip_tags
from django.conf import settings
import logging

logger = logging.getLogger(__name__)


def send_email(subject, template_name, context, recipient_list, fail_silently=True):
    """
    Send a single HTML email using a template.
    
    Args:
        subject: Email subject
        template_name: Path to HTML template
        context: Context dict for template
        recipient_list: List of email addresses
        fail_silently: Whether to suppress errors
    
    Returns:
        Number of emails sent successfully
    """
    try:
        print(f"[EMAIL] Sending email to: {recipient_list}")
        print(f"[EMAIL] Subject: {subject}")
        
        html_message = render_to_string(template_name, context)
        plain_message = strip_tags(html_message)
        
        result = send_mail(
            subject=subject,
            message=plain_message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=recipient_list,
            html_message=html_message,
            fail_silently=fail_silently
        )
        print(f"[EMAIL] Result: {result} emails sent")
        return result
    except Exception as e:
        print(f"[EMAIL] Error: {e}")
        logger.error(f"Failed to send email: {e}")
        if not fail_silently:
            raise
        return 0


def send_welcome_email(user):
    """Send welcome email on user registration."""
    context = {
        'user': user,
        'site_name': 'QRVerse',
        'login_url': settings.SITE_URL + '/accounts/login/',
    }
    
    return send_email(
        subject='Welcome to QRVerse! 🎉',
        template_name='emails/welcome.html',
        context=context,
        recipient_list=[user.email]
    )


def send_event_registration_email(user, event):
    """Send email when user registers for an event."""
    context = {
        'user': user,
        'event': event,
        'site_name': 'QRVerse',
        'event_url': f"{settings.SITE_URL}/events/{event.pk}/",
    }
    
    return send_email(
        subject=f'Registration Confirmed: {event.title}',
        template_name='emails/event_registration.html',
        context=context,
        recipient_list=[user.email]
    )


def send_attendance_confirmation_email(user, event, attendance):
    """Send email when attendance is marked."""
    context = {
        'user': user,
        'event': event,
        'attendance': attendance,
        'site_name': 'QRVerse',
    }
    
    return send_email(
        subject=f'Attendance Confirmed: {event.title} ✓',
        template_name='emails/attendance_confirmation.html',
        context=context,
        recipient_list=[user.email]
    )


def send_event_update_email(event, recipients, update_type='updated'):
    """
    Send email when event is updated or cancelled.
    
    Args:
        event: Event object
        recipients: List of User objects
        update_type: 'updated' or 'cancelled'
    """
    if update_type == 'cancelled':
        subject = f'Event Cancelled: {event.title}'
        template_name = 'emails/event_cancelled.html'
    else:
        subject = f'Event Updated: {event.title}'
        template_name = 'emails/event_updated.html'
    
    context = {
        'event': event,
        'site_name': 'QRVerse',
        'event_url': f"{settings.SITE_URL}/events/{event.pk}/",
    }
    
    sent_count = 0
    for user in recipients:
        context['user'] = user
        sent_count += send_email(
            subject=subject,
            template_name=template_name,
            context=context,
            recipient_list=[user.email]
        )
    
    return sent_count


def send_bulk_email(subject, message, recipients, sender=None):
    """
    Send bulk email to multiple recipients.
    
    Args:
        subject: Email subject
        message: Email message (plain text or HTML)
        recipients: List of User objects or email addresses
        sender: User object who is sending (for context)
    
    Returns:
        Number of emails sent successfully
    """
    context = {
        'subject': subject,
        'message': message,
        'sender': sender,
        'site_name': 'QRVerse',
    }
    
    sent_count = 0
    for recipient in recipients:
        if hasattr(recipient, 'email'):
            email = recipient.email
            context['user'] = recipient
        else:
            email = recipient
            context['user'] = None
        
        if email:
            sent_count += send_email(
                subject=subject,
                template_name='emails/bulk_message.html',
                context=context,
                recipient_list=[email]
            )
    
    return sent_count


def send_organizer_event_email(event, subject, message, recipients):
    """
    Send email from organizer to event participants.
    
    Args:
        event: Event object
        subject: Email subject
        message: Email message
        recipients: List of User objects
    
    Returns:
        Number of emails sent successfully
    """
    context = {
        'event': event,
        'subject': subject,
        'message': message,
        'organizer': event.organizer,
        'site_name': 'QRVerse',
        'event_url': f"{settings.SITE_URL}/events/{event.pk}/",
    }
    
    sent_count = 0
    for user in recipients:
        context['user'] = user
        sent_count += send_email(
            subject=f'[{event.title}] {subject}',
            template_name='emails/organizer_message.html',
            context=context,
            recipient_list=[user.email]
        )
    
    return sent_count
