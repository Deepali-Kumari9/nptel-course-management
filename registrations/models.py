import secrets
import string
from django.db import models
from django.utils import timezone


def generate_registration_reference():
    """Generate a unique registration reference like NPTEL-2026-A8K3P9."""
    year = timezone.localdate().year
    alphabet = string.ascii_uppercase + string.digits
    token = ''.join(secrets.choice(alphabet) for _ in range(6))
    return f'NPTEL-{year}-{token}'


class Registration(models.Model):
    """Links a Student to an enrolled Course with a unique reference number."""

    class Status(models.TextChoices):
        CONFIRMED = 'CONFIRMED', 'Confirmed'
        PENDING = 'PENDING', 'Pending'
        COMPLETED = 'COMPLETED', 'Completed'
        CANCELLED = 'CANCELLED', 'Cancelled'

    registration_reference = models.CharField(
        max_length=32,
        unique=True,
        editable=False,
        db_index=True,
    )
    student = models.ForeignKey(
        'accounts.Student',
        on_delete=models.CASCADE,
        related_name='registrations',
    )
    course = models.ForeignKey(
        'courses.Course',
        on_delete=models.PROTECT,
        related_name='registrations',
    )
    registration_date = models.DateTimeField(
        default=timezone.now,
        db_index=True,
    )
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.CONFIRMED,
        db_index=True,
    )
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-registration_date']
        verbose_name = 'Registration'
        verbose_name_plural = 'Registrations'
        constraints = [
            models.UniqueConstraint(
                fields=['student', 'course'],
                name='unique_student_course_registration',
            ),
        ]
        indexes = [
            models.Index(fields=['student', 'status']),
            models.Index(fields=['course', 'status']),
        ]

    def __str__(self):
        return f'{self.registration_reference} ({self.student.registration_number} -> {self.course.course_code})'

    def save(self, *args, **kwargs):
        if not self.registration_reference:
            ref = generate_registration_reference()
            while Registration.objects.filter(registration_reference=ref).exists():
                ref = generate_registration_reference()
            self.registration_reference = ref
        super().save(*args, **kwargs)

    @property
    def can_cancel(self):
        """Allow cancellation for active registrations before enrollment deadline closes."""
        return (
            self.status in (self.Status.CONFIRMED, self.Status.PENDING)
            and self.course.status != self.course.Status.CLOSED
            and timezone.localdate() <= self.course.enrollment_deadline
        )

    @property
    def status_badge_class(self):
        mapping = {
            self.Status.CONFIRMED: 'success',
            self.Status.PENDING: 'warning',
            self.Status.COMPLETED: 'primary',
            self.Status.CANCELLED: 'danger',
        }
        return mapping.get(self.status, 'secondary')
