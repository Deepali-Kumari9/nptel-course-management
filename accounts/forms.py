import re
from django import forms
from django.contrib.auth import authenticate
from django.contrib.auth.forms import PasswordChangeForm
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.db import transaction

from .models import Student


def _split_full_name(full_name: str):
    parts = full_name.strip().split(maxsplit=1)
    first_name = parts[0] if parts else ''
    last_name = parts[1] if len(parts) > 1 else ''
    return first_name, last_name


class StudentRegistrationForm(forms.Form):
    """Form for registering a new student account with server-side validation."""

    full_name = forms.CharField(
        max_length=150,
        widget=forms.TextInput(
            attrs={'class': 'form-control', 'placeholder': 'e.g., Aarav Sharma'}
        ),
    )
    registration_number = forms.CharField(
        max_length=30,
        widget=forms.TextInput(
            attrs={'class': 'form-control', 'placeholder': 'e.g., 24CSE1045'}
        ),
    )
    email = forms.EmailField(
        widget=forms.EmailInput(
            attrs={'class': 'form-control', 'placeholder': 'student@university.edu'}
        ),
    )
    phone = forms.CharField(
        max_length=15,
        widget=forms.TextInput(
            attrs={'class': 'form-control', 'placeholder': 'e.g., 9876543210'}
        ),
    )
    department = forms.ChoiceField(
        choices=[('', 'Select Department')] + list(Student.Department.choices),
        widget=forms.Select(attrs={'class': 'form-select'}),
    )
    academic_year = forms.ChoiceField(
        choices=[('', 'Select Academic Year')] + list(Student.AcademicYear.choices),
        widget=forms.Select(attrs={'class': 'form-select'}),
    )
    password = forms.CharField(
        widget=forms.PasswordInput(
            attrs={'class': 'form-control', 'placeholder': 'Minimum 8 characters'}
        ),
    )
    confirm_password = forms.CharField(
        widget=forms.PasswordInput(
            attrs={'class': 'form-control', 'placeholder': 'Re-enter password'}
        ),
    )

    def clean_full_name(self):
        name = self.cleaned_data['full_name'].strip()
        if len(name) < 2:
            raise ValidationError('Please enter your full name (at least 2 characters).')
        return name

    def clean_registration_number(self):
        reg_no = self.cleaned_data['registration_number'].strip().upper()
        if not re.match(r'^[A-Z0-9\-_/]{4,30}$', reg_no):
            raise ValidationError(
                'Registration number must be 4–30 characters using letters, digits, -, _, or /.'
            )
        if (
            Student.objects.filter(registration_number__iexact=reg_no).exists()
            or User.objects.filter(username__iexact=reg_no).exists()
        ):
            raise ValidationError('This registration number is already registered.')
        return reg_no

    def clean_email(self):
        email = self.cleaned_data['email'].strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise ValidationError('An account with this email address already exists.')
        return email

    def clean_phone(self):
        phone = re.sub(r'[\s\-()]', '', self.cleaned_data['phone'].strip())
        if not re.match(r'^\+?[0-9]{10,15}$', phone):
            raise ValidationError(
                'Enter a valid phone number containing 10 to 15 digits (optional + prefix).'
            )
        return phone

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get('password')
        confirm_password = cleaned_data.get('confirm_password')

        if password and confirm_password and password != confirm_password:
            self.add_error('confirm_password', 'Passwords do not match.')

        if password:
            full_name = cleaned_data.get('full_name', '')
            first_name, last_name = _split_full_name(full_name)
            temp_user = User(
                username=cleaned_data.get('registration_number', ''),
                email=cleaned_data.get('email', ''),
                first_name=first_name,
                last_name=last_name,
            )
            try:
                validate_password(password, user=temp_user)
            except ValidationError as exc:
                self.add_error('password', exc)

        return cleaned_data

    @transaction.atomic
    def save(self):
        first_name, last_name = _split_full_name(self.cleaned_data['full_name'])
        user = User.objects.create_user(
            username=self.cleaned_data['registration_number'],
            email=self.cleaned_data['email'],
            password=self.cleaned_data['password'],
            first_name=first_name,
            last_name=last_name,
        )
        student = Student.objects.create(
            user=user,
            registration_number=self.cleaned_data['registration_number'],
            phone=self.cleaned_data['phone'],
            department=self.cleaned_data['department'],
            academic_year=self.cleaned_data['academic_year'],
        )
        return student


class StudentLoginForm(forms.Form):
    """Authenticates students via Email Address or Registration Number."""

    identifier = forms.CharField(
        label='Email Address or Registration Number',
        widget=forms.TextInput(
            attrs={
                'class': 'form-control',
                'placeholder': 'Enter email or registration number',
                'autofocus': True,
            }
        ),
    )
    password = forms.CharField(
        widget=forms.PasswordInput(
            attrs={'class': 'form-control', 'placeholder': 'Enter your password'}
        ),
    )

    def __init__(self, request=None, *args, **kwargs):
        self.request = request
        self.user_cache = None
        super().__init__(*args, **kwargs)

    def clean(self):
        cleaned_data = super().clean()
        identifier = (cleaned_data.get('identifier') or '').strip()
        password = cleaned_data.get('password')

        if identifier and password:
            matched_user = (
                User.objects.filter(email__iexact=identifier).first()
                or User.objects.filter(student_profile__registration_number__iexact=identifier).first()
                or User.objects.filter(username__iexact=identifier).first()
            )
            if not matched_user:
                raise ValidationError('Invalid email/registration number or password.')

            user = authenticate(
                self.request,
                username=matched_user.username,
                password=password,
            )
            if user is None:
                raise ValidationError('Invalid email/registration number or password.')
            if not user.is_active:
                raise ValidationError('This account has been deactivated. Contact the administrator.')
            if not hasattr(user, 'student_profile'):
                if user.is_staff or user.is_superuser:
                    raise ValidationError(
                        'Administrator accounts must sign in through the Administrator Login page.'
                    )
                raise ValidationError('No student profile is associated with this account.')

            self.user_cache = user

        return cleaned_data

    def get_user(self):
        return self.user_cache


class AdminLoginForm(forms.Form):
    """Authenticates administrators (staff/superuser) via username or email."""

    username = forms.CharField(
        label='Administrator Username or Email',
        widget=forms.TextInput(
            attrs={
                'class': 'form-control',
                'placeholder': 'Enter admin username or email',
                'autofocus': True,
            }
        ),
    )
    password = forms.CharField(
        widget=forms.PasswordInput(
            attrs={'class': 'form-control', 'placeholder': 'Enter admin password'}
        ),
    )

    def __init__(self, request=None, *args, **kwargs):
        self.request = request
        self.user_cache = None
        super().__init__(*args, **kwargs)

    def clean(self):
        cleaned_data = super().clean()
        username_or_email = (cleaned_data.get('username') or '').strip()
        password = cleaned_data.get('password')

        if username_or_email and password:
            matched_user = (
                User.objects.filter(username__iexact=username_or_email).first()
                or User.objects.filter(email__iexact=username_or_email).first()
            )
            if not matched_user:
                raise ValidationError('Invalid administrator credentials.')

            user = authenticate(
                self.request,
                username=matched_user.username,
                password=password,
            )
            if user is None:
                raise ValidationError('Invalid administrator credentials.')
            if not user.is_active:
                raise ValidationError('This administrator account is inactive.')
            if not (user.is_staff or user.is_superuser):
                raise ValidationError(
                    'Access denied. This account does not have administrator privileges.'
                )

            self.user_cache = user

        return cleaned_data

    def get_user(self):
        return self.user_cache


class StudentProfileUpdateForm(forms.ModelForm):
    """Allows students to update permitted personal and academic profile details."""

    full_name = forms.CharField(
        max_length=150,
        widget=forms.TextInput(attrs={'class': 'form-control'}),
    )
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={'class': 'form-control'}),
    )

    class Meta:
        model = Student
        fields = ['phone', 'department', 'academic_year']
        widgets = {
            'phone': forms.TextInput(attrs={'class': 'form-control'}),
            'department': forms.Select(attrs={'class': 'form-select'}),
            'academic_year': forms.Select(attrs={'class': 'form-select'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.pk:
            self.fields['full_name'].initial = self.instance.full_name
            self.fields['email'].initial = self.instance.user.email

    def clean_full_name(self):
        name = self.cleaned_data['full_name'].strip()
        if len(name) < 2:
            raise ValidationError('Full name must be at least 2 characters.')
        return name

    def clean_email(self):
        email = self.cleaned_data['email'].strip().lower()
        if (
            User.objects.filter(email__iexact=email)
            .exclude(pk=self.instance.user.pk)
            .exists()
        ):
            raise ValidationError('Another account already uses this email address.')
        return email

    def clean_phone(self):
        phone = re.sub(r'[\s\-()]', '', self.cleaned_data['phone'].strip())
        if not re.match(r'^\+?[0-9]{10,15}$', phone):
            raise ValidationError(
                'Enter a valid phone number containing 10 to 15 digits (optional + prefix).'
            )
        return phone

    @transaction.atomic
    def save(self, commit=True):
        student = super().save(commit=False)
        first_name, last_name = _split_full_name(self.cleaned_data['full_name'])
        user = student.user
        user.first_name = first_name
        user.last_name = last_name
        user.email = self.cleaned_data['email']
        if commit:
            user.save()
            student.save()
        return student


class StudentPasswordChangeForm(PasswordChangeForm):
    """Bootstrap-styled password change form for students."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.update({'class': 'form-control'})
