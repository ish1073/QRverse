"""
Forms for the Notifications app.
"""

from django import forms


class EventNotificationForm(forms.Form):
    """
    Form for organizers to send notifications to event participants.
    """
    subject = forms.CharField(
        max_length=100,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Notification subject (e.g., "Important Update")',
            'style': 'background: var(--qrv-bg-dark); color: var(--qrv-text-white); border: 1px solid var(--qrv-border);'
        }),
        label='Subject'
    )
    
    message = forms.CharField(
        max_length=500,
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 4,
            'placeholder': 'Write your message to participants...',
            'style': 'background: var(--qrv-bg-dark); color: var(--qrv-text-white); border: 1px solid var(--qrv-border);'
        }),
        label='Message'
    )
