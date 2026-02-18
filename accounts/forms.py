"""
Forms for the Accounts app.
User registration and profile forms.
"""

from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.core.validators import RegexValidator
from django.core.exceptions import ValidationError
import re
from .models import UserProfile


# Phone number validator
phone_validator = RegexValidator(
    regex=r'^\+?1?\d{9,15}$',
    message="Phone number must be 9-15 digits. Can start with + for country code."
)


class UserRegistrationForm(UserCreationForm):
    """
    Custom user registration form with additional fields and validations.
    """
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'Email Address'
        }),
        help_text='Enter a valid email address'
    )
    
    first_name = forms.CharField(
        max_length=100,
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'First Name'
        }),
        help_text='Only letters allowed'
    )
    
    last_name = forms.CharField(
        max_length=100,
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Last Name'
        }),
        help_text='Only letters allowed'
    )
    
    role = forms.ChoiceField(
        choices=[('participant', 'Participant'), ('organizer', 'Organizer')],
        widget=forms.Select(attrs={'class': 'form-control'}),
        help_text='Choose your role: Participant to attend events, or Organizer to create events'
    )
    
    phone = forms.CharField(
        max_length=15,
        required=False,
        validators=[phone_validator],
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Phone Number (e.g., +919876543210)'
        }),
        help_text='Enter 10 digits or include country code'
    )
    
    department = forms.CharField(
        max_length=100,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Department'
        })
    )
    
    student_id = forms.CharField(
        max_length=50,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Student/Employee ID'
        })
    )
    
    class Meta:
        model = User
        fields = ['username', 'email', 'first_name', 'last_name', 'password1', 'password2']
        widgets = {
            'username': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Username'
            }),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Add Bootstrap classes to password fields
        self.fields['password1'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'Password'
        })
        self.fields['password2'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'Confirm Password'
        })
        # Update password help text
        self.fields['password1'].help_text = 'Password must be at least 8 characters with 1 uppercase, 1 lowercase, 1 number, and 1 special character'
    
    def clean_email(self):
        """Validate email is unique and properly formatted."""
        email = self.cleaned_data.get('email', '').lower().strip()
        
        if not email:
            raise ValidationError('Email is required.')
        
        # Check for valid email format
        email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(email_pattern, email):
            raise ValidationError('Please enter a valid email address.')
        
        # Check if email already exists
        if User.objects.filter(email__iexact=email).exists():
            raise ValidationError('This email is already registered. Please use a different email or login.')
        
        return email
    
    def clean_username(self):
        """Validate username."""
        username = self.cleaned_data.get('username', '').strip()
        
        if not username:
            raise ValidationError('Username is required.')
        
        if len(username) < 3:
            raise ValidationError('Username must be at least 3 characters long.')
        
        if len(username) > 30:
            raise ValidationError('Username cannot exceed 30 characters.')
        
        # Only allow letters, numbers, and underscores
        if not re.match(r'^[a-zA-Z0-9_]+$', username):
            raise ValidationError('Username can only contain letters, numbers, and underscores.')
        
        # Check if username already exists (case-insensitive)
        if User.objects.filter(username__iexact=username).exists():
            raise ValidationError('This username is already taken.')
        
        return username
    
    def clean_first_name(self):
        """Validate first name contains only letters."""
        first_name = self.cleaned_data.get('first_name', '').strip()
        
        if not first_name:
            raise ValidationError('First name is required.')
        
        if len(first_name) < 2:
            raise ValidationError('First name must be at least 2 characters.')
        
        if not re.match(r'^[a-zA-Z\s]+$', first_name):
            raise ValidationError('First name can only contain letters.')
        
        return first_name.title()
    
    def clean_last_name(self):
        """Validate last name contains only letters."""
        last_name = self.cleaned_data.get('last_name', '').strip()
        
        if not last_name:
            raise ValidationError('Last name is required.')
        
        if len(last_name) < 2:
            raise ValidationError('Last name must be at least 2 characters.')
        
        if not re.match(r'^[a-zA-Z\s]+$', last_name):
            raise ValidationError('Last name can only contain letters.')
        
        return last_name.title()
    
    def clean_phone(self):
        """Validate phone number format."""
        phone = self.cleaned_data.get('phone', '').strip()
        
        if phone:
            # Remove spaces, dashes, and parentheses
            phone = re.sub(r'[\s\-\(\)]', '', phone)
            
            # Check if it's a valid phone format
            if not re.match(r'^\+?\d{10,15}$', phone):
                raise ValidationError('Please enter a valid phone number (10-15 digits).')
        
        return phone
    
    def clean_password1(self):
        """Validate password strength."""
        password = self.cleaned_data.get('password1', '')
        
        if not password:
            raise ValidationError('Password is required.')
        
        errors = []
        
        if len(password) < 8:
            errors.append('Password must be at least 8 characters long.')
        
        if not re.search(r'[A-Z]', password):
            errors.append('Password must contain at least one uppercase letter.')
        
        if not re.search(r'[a-z]', password):
            errors.append('Password must contain at least one lowercase letter.')
        
        if not re.search(r'\d', password):
            errors.append('Password must contain at least one number.')
        
        if not re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
            errors.append('Password must contain at least one special character (!@#$%^&*(),.?":{}|<>).')
        
        if errors:
            raise ValidationError(errors)
        
        return password
    
    def save(self, commit=True):
        """Save user and create profile with additional fields."""
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        user.first_name = self.cleaned_data['first_name']
        user.last_name = self.cleaned_data['last_name']
        
        if commit:
            user.save()
            # Update user profile with selected role
            user.profile.role = self.cleaned_data['role']
            user.profile.phone = self.cleaned_data.get('phone', '')
            user.profile.department = self.cleaned_data.get('department', '')
            user.profile.student_id = self.cleaned_data.get('student_id', '')
            user.profile.save()
        
        return user


class UserLoginForm(AuthenticationForm):
    """
    Custom login form with Bootstrap styling.
    """
    username = forms.CharField(
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Username'
        })
    )
    
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Password'
        })
    )


class UserProfileForm(forms.ModelForm):
    """
    Form for updating user profile information.
    """
    class Meta:
        model = UserProfile
        fields = ['phone', 'department', 'student_id']
        widgets = {
            'phone': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Phone Number (e.g., +919876543210)'
            }),
            'department': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Department'
            }),
            'student_id': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Student/Employee ID'
            }),
        }
    
    def clean_phone(self):
        """Validate phone number format."""
        phone = self.cleaned_data.get('phone', '').strip()
        
        if phone:
            # Remove spaces, dashes, and parentheses
            phone = re.sub(r'[\s\-\(\)]', '', phone)
            
            # Check if it's a valid phone format
            if not re.match(r'^\+?\d{10,15}$', phone):
                raise ValidationError('Please enter a valid phone number (10-15 digits).')
        
        return phone


class UserUpdateForm(forms.ModelForm):
    """
    Form for updating basic user information.
    """
    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'email']
        widgets = {
            'first_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'First Name'
            }),
            'last_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Last Name'
            }),
            'email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'Email Address'
            }),
        }
    
    def clean_first_name(self):
        """Validate first name contains only letters."""
        first_name = self.cleaned_data.get('first_name', '').strip()
        
        if not first_name:
            raise ValidationError('First name is required.')
        
        if len(first_name) < 2:
            raise ValidationError('First name must be at least 2 characters.')
        
        if not re.match(r'^[a-zA-Z\s]+$', first_name):
            raise ValidationError('First name can only contain letters.')
        
        return first_name.title()
    
    def clean_last_name(self):
        """Validate last name contains only letters."""
        last_name = self.cleaned_data.get('last_name', '').strip()
        
        if not last_name:
            raise ValidationError('Last name is required.')
        
        if len(last_name) < 2:
            raise ValidationError('Last name must be at least 2 characters.')
        
        if not re.match(r'^[a-zA-Z\s]+$', last_name):
            raise ValidationError('Last name can only contain letters.')
        
        return last_name.title()
    
    def clean_email(self):
        """Validate email format and uniqueness."""
        email = self.cleaned_data.get('email', '').lower().strip()
        
        if not email:
            raise ValidationError('Email is required.')
        
        # Check for valid email format
        email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(email_pattern, email):
            raise ValidationError('Please enter a valid email address.')
        
        # Check if email already exists (excluding current user)
        if User.objects.filter(email__iexact=email).exclude(pk=self.instance.pk).exists():
            raise ValidationError('This email is already in use by another account.')
        
        return email
