"""
Forms for the Feedback app.
"""

from django import forms
from .models import Feedback


class FeedbackForm(forms.ModelForm):
    """
    Form for submitting event feedback.
    """
    
    rating = forms.ChoiceField(
        choices=Feedback.RATING_CHOICES,
        widget=forms.RadioSelect(attrs={
            'class': 'form-check-input'
        }),
        label='How would you rate this event?'
    )
    
    comment = forms.CharField(
        required=False,
        max_length=500,
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 4,
            'placeholder': 'Share your thoughts about the event... (optional)',
            'style': 'background: var(--qrv-bg-dark); color: var(--qrv-text-white); border: 1px solid var(--qrv-border);'
        }),
        label='Your Feedback'
    )
    
    class Meta:
        model = Feedback
        fields = ['rating', 'comment']
