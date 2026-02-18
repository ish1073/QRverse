"""
Forms for the Email System.
"""

from django import forms


class SystemEmailForm(forms.Form):
    """Form for admin to send system-wide emails."""
    
    RECIPIENT_CHOICES = [
        ('all', 'All Users'),
        ('participants', 'All Participants'),
        ('organizers', 'All Organizers'),
    ]
    
    recipients = forms.ChoiceField(
        choices=RECIPIENT_CHOICES,
        widget=forms.Select(attrs={
            'class': 'form-select',
            'style': 'background: var(--qrv-bg-card); color: var(--qrv-text-white); border: 1px solid var(--qrv-border);'
        })
    )
    subject = forms.CharField(
        max_length=200,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Email Subject',
            'style': 'background: var(--qrv-bg-card); color: var(--qrv-text-white); border: 1px solid var(--qrv-border);'
        })
    )
    message = forms.CharField(
        max_length=2000,
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 8,
            'placeholder': 'Your message to users...',
            'style': 'background: var(--qrv-bg-card); color: var(--qrv-text-white); border: 1px solid var(--qrv-border);'
        })
    )


class EventEmailForm(forms.Form):
    """Form for organizers to send emails to event participants."""
    
    subject = forms.CharField(
        max_length=200,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Email Subject',
            'style': 'background: var(--qrv-bg-card); color: var(--qrv-text-white); border: 1px solid var(--qrv-border);'
        })
    )
    message = forms.CharField(
        max_length=2000,
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 8,
            'placeholder': 'Your message to participants...',
            'style': 'background: var(--qrv-bg-card); color: var(--qrv-text-white); border: 1px solid var(--qrv-border);'
        })
    )
