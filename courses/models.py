from django.core.exceptions import ValidationError
from django.core.validators import FileExtensionValidator
from django.db import models
from django.utils import timezone


def validate_course_image_size(image_file):
    """Ensure uploaded course thumbnail does not exceed 2 MB."""
    max_size_bytes = 2 * 1024 * 1024
    if image_file and image_file.size > max_size_bytes:
        raise ValidationError('Course image size must not exceed 2 MB.')


class Course(models.Model):
    """Represents an NPTEL course available for student registration."""

    class Category(models.TextChoices):
        CS = 'Computer Science', 'Computer Science & Engineering'
        AI_DS = 'AI & Data Science', 'Artificial Intelligence & Data Science'
        ECE = 'Electronics & Comm.', 'Electronics & Communication'
        EE = 'Electrical Engg.', 'Electrical Engineering'
        ME = 'Mechanical Engg.', 'Mechanical Engineering'
        CE = 'Civil Engg.', 'Civil Engineering'
        MATH_SCI = 'Mathematics & Sciences', 'Mathematics & Sciences'
        MGMT_HUM = 'Management & Humanities', 'Management & Humanities'

    class Duration(models.TextChoices):
        FOUR_WEEKS = '4 Weeks', '4 Weeks'
        EIGHT_WEEKS = '8 Weeks', '8 Weeks'
        TWELVE_WEEKS = '12 Weeks', '12 Weeks'

    class Status(models.TextChoices):
        OPEN = 'OPEN', 'Open for Enrollment'
        UPCOMING = 'UPCOMING', 'Upcoming'
        ONGOING = 'ONGOING', 'Ongoing'
        CLOSED = 'CLOSED', 'Closed'

    course_code = models.CharField(
        max_length=30,
        unique=True,
        db_index=True,
        help_text='Unique NPTEL course code (e.g., NOC26-CS101).',
    )
    title = models.CharField(max_length=200, db_index=True)
    instructor = models.CharField(max_length=150, db_index=True)
    category = models.CharField(
        max_length=50,
        choices=Category.choices,
        db_index=True,
    )
    description = models.TextField()
    prerequisites = models.TextField(
        blank=True,
        default='',
        help_text='Optional eligibility criteria or recommended background.',
    )
    duration = models.CharField(
        max_length=20,
        choices=Duration.choices,
        db_index=True,
    )
    start_date = models.DateField(db_index=True)
    end_date = models.DateField()
    enrollment_deadline = models.DateField(db_index=True)
    image = models.ImageField(
        upload_to='course_images/',
        blank=True,
        null=True,
        validators=[
            FileExtensionValidator(allowed_extensions=['jpg', 'jpeg', 'png', 'webp']),
            validate_course_image_size,
        ],
    )
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.OPEN,
        db_index=True,
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['start_date', 'title']
        verbose_name = 'Course'
        verbose_name_plural = 'Courses'
        indexes = [
            models.Index(fields=['status', 'enrollment_deadline']),
            models.Index(fields=['category', 'duration']),
        ]

    def __str__(self):
        return f'{self.course_code} - {self.title}'

    def clean(self):
        """Validate logical ordering of start, end, and enrollment deadline dates."""
        super().clean()
        errors = {}
        if self.start_date and self.end_date and self.end_date < self.start_date:
            errors['end_date'] = 'End date must be on or after the start date.'
        if self.enrollment_deadline and self.end_date and self.enrollment_deadline > self.end_date:
            errors['enrollment_deadline'] = 'Enrollment deadline cannot be after the course end date.'
        if errors:
            raise ValidationError(errors)

    @property
    def is_enrollment_open(self):
        """Return True only if course is OPEN and deadline has not passed."""
        return (
            self.status == self.Status.OPEN
            and self.enrollment_deadline >= timezone.localdate()
        )

    @property
    def status_badge_class(self):
        mapping = {
            self.Status.OPEN: 'success',
            self.Status.UPCOMING: 'info',
            self.Status.ONGOING: 'primary',
            self.Status.CLOSED: 'secondary',
        }
        return mapping.get(self.status, 'secondary')
