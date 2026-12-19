from datetime import time
from .storage import PrivateMediaStorage
from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import (
    MinValueValidator,
    MaxValueValidator,
    FileExtensionValidator,
    RegexValidator,
)
from django.db import models

from .validators import validate_image_size


image_validators = [
    validate_image_size,
    FileExtensionValidator(
        allowed_extensions=['jpg', 'jpeg', 'png', 'webp']
    ),
]


class InstituteSettings(models.Model):

    ATTENDANCE_METHOD_CHOICES = [
        ('gps', 'GPS Only'),
        ('gps_qr', 'GPS + QR Code'),
    ]

    # Singleton Configuration

    singleton_id = models.PositiveSmallIntegerField(
        default=1,
        unique=True,
        editable=False
    )

    # Institute Branding

    institute_name = models.CharField(
        max_length=150,
        default='EduTrack'
    )

    tagline = models.CharField(
        max_length=250,
        blank=True
    )

    logo = models.ImageField(
        upload_to='institute/logos/',
        validators=image_validators,
        blank=True
    )

    cover_image = models.ImageField(
        upload_to='institute/covers/',
        validators=image_validators,
        blank=True
    )

    favicon = models.ImageField(
        upload_to='institute/favicons/',
        validators=image_validators,
        blank=True
    )

    primary_color = models.CharField(
        max_length=7,
        default='#2563EB',
        validators=[
            RegexValidator(
                regex=r'^#[0-9A-Fa-f]{6}$',
                message='Enter a valid HEX colour.'
            )
        ]
    )

    secondary_color = models.CharField(
        max_length=7,
        default='#0F172A',
        validators=[
            RegexValidator(
                regex=r'^#[0-9A-Fa-f]{6}$',
                message='Enter a valid HEX colour.'
            )
        ]
    )

    # Contact Information

    address = models.TextField(
        blank=True
    )

    phone = models.CharField(
        max_length=20,
        blank=True
    )

    alternate_phone = models.CharField(
        max_length=20,
        blank=True
    )

    email = models.EmailField(
        blank=True
    )

    website = models.URLField(
        blank=True
    )

    whatsapp_number = models.CharField(
        max_length=20,
        blank=True
    )

    google_maps_url = models.URLField(
        max_length=1000,
        blank=True
    )

    instagram_url = models.URLField(
        blank=True
    )

    linkedin_url = models.URLField(
        blank=True
    )

    # Attendance Configuration

    check_in_method = models.CharField(
        max_length=20,
        choices=ATTENDANCE_METHOD_CHOICES,
        default='gps'
    )

    check_out_method = models.CharField(
        max_length=20,
        choices=ATTENDANCE_METHOD_CHOICES,
        default='gps'
    )

    qr_refresh_interval = models.PositiveIntegerField(
        default=30,
        validators=[
            MinValueValidator(15),
            MaxValueValidator(120)
        ]
    )

    gps_accuracy_limit = models.PositiveIntegerField(
        default=50,
        validators=[
            MinValueValidator(10),
            MaxValueValidator(100)
        ]
    )

    # Institute Timings

    opening_time = models.TimeField(
        null=True,
        blank=True
    )

    closing_time = models.TimeField(
        null=True,
        blank=True
    )

    lunch_start_time = models.TimeField(
        default=time(13, 0)
    )

    lunch_end_time = models.TimeField(
        default=time(14, 0)
    )

    morning_session_name = models.CharField(
        max_length=50,
        default='Morning Session'
    )

    afternoon_session_name = models.CharField(
        max_length=50,
        default='Afternoon Session'
    )

    # Fee and Receipt Configuration

    receipt_prefix = models.CharField(
        max_length=10,
        default='EDU',
        validators=[
            RegexValidator(
                regex=r'^[A-Za-z0-9]+$',
                message='Use letters and numbers only.'
            )
        ]
    )

    authorized_signature = models.ImageField(
        upload_to='institute/signatures/',
        storage=PrivateMediaStorage(),
        validators=image_validators,
        blank=True
    )

    institute_seal = models.ImageField(
        upload_to='institute/seals/',
        storage=PrivateMediaStorage(),
        validators=image_validators,
        blank=True
    )

    receipt_footer = models.TextField(
        default='Thank you for your payment.',
        blank=True
    )

    payment_instructions = models.TextField(
        blank=True
    )

    payment_qr = models.ImageField(
        upload_to='institute/payment_qr/',
        validators=image_validators,
        blank=True
    )

    upi_id = models.CharField(
        max_length=100,
        blank=True
    )

    # Report Configuration

    report_header = models.CharField(
        max_length=200,
        blank=True
    )

    report_footer = models.TextField(
        blank=True
    )

    # Learning Configuration

    default_presentation_duration = models.PositiveIntegerField(
        default=10,
        validators=[
            MinValueValidator(1),
            MaxValueValidator(120)
        ]
    )

    allow_late_task_submission = models.BooleanField(
        default=True
    )

    allow_late_presentation_submission = models.BooleanField(
        default=True
    )

    # Audit Information

    updated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='updated_institute_settings'
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    class Meta:

        verbose_name = 'Institute Settings'

        verbose_name_plural = 'Institute Settings'

        constraints = [

            models.CheckConstraint(
                condition=models.Q(singleton_id=1),
                name='single_institute_settings_record'
            ),

            models.CheckConstraint(
                condition=models.Q(
                    lunch_end_time__gt=models.F(
                        'lunch_start_time'
                    )
                ),
                name='valid_institute_lunch_timings'
            ),

        ]

    def clean(self):

        super().clean()

        errors = {}

        if self.lunch_start_time and self.lunch_end_time:

            if self.lunch_end_time <= self.lunch_start_time:

                errors['lunch_end_time'] = (
                    'Lunch end time must be after lunch start time.'
                )

        if bool(self.opening_time) != bool(self.closing_time):

            errors['closing_time'] = (
                'Enter both opening and closing times.'
            )

        if self.opening_time and self.closing_time:

            if self.closing_time <= self.opening_time:

                errors['closing_time'] = (
                    'Closing time must be after opening time.'
                )

            if (
                self.lunch_start_time
                and self.lunch_start_time < self.opening_time
            ):

                errors['lunch_start_time'] = (
                    'Lunch cannot start before opening time.'
                )

            if (
                self.lunch_end_time
                and self.lunch_end_time > self.closing_time
            ):

                errors['lunch_end_time'] = (
                    'Lunch cannot end after closing time.'
                )

        if errors:

            raise ValidationError(errors)

    def save(self, *args, **kwargs):

        self.singleton_id = 1

        self.full_clean()

        super().save(*args, **kwargs)

    @classmethod
    def get_settings(cls):

        instance, created = cls.objects.get_or_create(
            singleton_id=1
        )

        return instance

    def __str__(self):

        return self.institute_name