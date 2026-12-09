from django.db import models
from django.utils import timezone
from students.models import Student
from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator


class Attendance(models.Model):

    STATUS_CHOICES = (
        ('present', 'Present'),
        ('absent', 'Absent'),
        ('leave', 'Leave'),
    )

    student = models.ForeignKey(
        Student,
        on_delete=models.PROTECT,
        related_name='attendance_records'
    )

    date = models.DateField(
        default=timezone.localdate
    )

    check_in = models.DateTimeField(
        null=True,
        blank=True
    )

    check_out = models.DateTimeField(
        null=True,
        blank=True
    )

    check_in_latitude = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        null=True,
        blank=True
    )

    check_in_longitude = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        null=True,
        blank=True
    )

    check_out_latitude = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        null=True,
        blank=True
    )

    check_out_longitude = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        null=True,
        blank=True
    )

    lunch_out = models.DateTimeField(
        null=True,
        blank=True
    )

    lunch_in = models.DateTimeField(
        null=True,
        blank=True
    )

    morning_session = models.BooleanField(
        default=False
    )

    afternoon_session = models.BooleanField(
        default=False
    )

    status = models.CharField(
        max_length=10,
        choices=STATUS_CHOICES,
        default='present'
    )

    remarks = models.TextField(
        blank=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    class Meta:

        ordering = ['-date', 'student__student_id']

        constraints = [

            models.UniqueConstraint(
                fields=['student', 'date'],
                name='unique_daily_student_attendance'
            ),

            models.CheckConstraint(
                condition=(
                    models.Q(check_out__isnull=True)
                    |
                    (
                        models.Q(check_in__isnull=False)
                        & models.Q(check_out__gte=models.F('check_in'))
                    )
                ),
                name='valid_attendance_checkout'
            ),

            models.CheckConstraint(
                condition=(
                    models.Q(lunch_in__isnull=True)
                    |
                    (
                        models.Q(lunch_out__isnull=False)
                        & models.Q(lunch_in__gte=models.F('lunch_out'))
                    )
                ),
                name='valid_attendance_lunch_return'
            ),

        ]

    def __str__(self):

        return f"{self.student.student_id} - {self.date}"
class InstituteLocation(models.Model):

    institute_name = models.CharField(
        max_length=150
    )

    latitude = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        validators=[
            MinValueValidator(-90),
            MaxValueValidator(90)
        ]
    )

    longitude = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        validators=[
            MinValueValidator(-180),
            MaxValueValidator(180)
        ]
    )

    radius = models.PositiveIntegerField(
        default=100,
        validators=[
            MinValueValidator(10),
            MaxValueValidator(1000)
        ],
        help_text='Allowed attendance radius in meters'
    )

    is_active = models.BooleanField(
        default=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    class Meta:

        constraints = [
            models.UniqueConstraint(
                fields=['is_active'],
                condition=models.Q(is_active=True),
                name='unique_active_institute_location'
            )
        ]

    def __str__(self):

        return self.institute_name
class AttendanceCorrection(models.Model):

    attendance = models.ForeignKey(
        Attendance,
        on_delete=models.PROTECT,
        related_name='corrections'
    )

    corrected_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='attendance_corrections'
    )

    previous_data = models.JSONField(default=dict)

    updated_data = models.JSONField(default=dict)

    reason = models.TextField()

    corrected_at = models.DateTimeField(
        auto_now_add=True
    )

    class Meta:

        ordering = ['-corrected_at']

    def __str__(self):

        return f"{self.attendance} - {self.corrected_at}"