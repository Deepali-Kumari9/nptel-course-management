from django.conf import settings
from django.core.validators import RegexValidator
from django.db import models


class Student(models.Model):
    """Stores academic profile details linked to a Django User account."""

    class Department(models.TextChoices):
        CSE = 'CSE', 'Computer Science & Engineering'
        IT = 'IT', 'Information Technology'
        AI_DS = 'AI_DS', 'Artificial Intelligence & Data Science'
        ECE = 'ECE', 'Electronics & Communication Engineering'
        EEE = 'EEE', 'Electrical & Electronics Engineering'
        ME = 'ME', 'Mechanical Engineering'
        CE = 'CE', 'Civil Engineering'
        BT = 'BT', 'Biotechnology'
        OTHER = 'OTHER', 'Other'

    class AcademicYear(models.TextChoices):
        FIRST = '1st Year', '1st Year'
        SECOND = '2nd Year', '2nd Year'
        THIRD = '3rd Year', '3rd Year'
        FOURTH = '4th Year', '4th Year'
        PG = 'Postgraduate', 'Postgraduate / Research'

    phone_validator = RegexValidator(
        regex=r'^\+?[0-9]{10,15}$',
        message='Enter a valid phone number containing 10 to 15 digits (optional + prefix).',
    )

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='student_profile',
    )
    registration_number = models.CharField(
        max_length=30,
        unique=True,
        db_index=True,
        help_text='Unique university/college registration or roll number.',
    )
    phone = models.CharField(
        max_length=15,
        validators=[phone_validator],
    )
    department = models.CharField(
        max_length=20,
        choices=Department.choices,
        db_index=True,
    )
    academic_year = models.CharField(
        max_length=20,
        choices=AcademicYear.choices,
        db_index=True,
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['registration_number']
        verbose_name = 'Student'
        verbose_name_plural = 'Students'

    def __str__(self):
        return f'{self.full_name} ({self.registration_number})'

    @property
    def full_name(self):
        name = self.user.get_full_name().strip()
        return name if name else self.user.username
