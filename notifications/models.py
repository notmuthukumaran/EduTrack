from django.db import models
from django.conf import settings


class Notification(models.Model):

    CATEGORY_CHOICES = (

        ('leave', 'Leave Management'),
        ('attendance', 'Attendance'),
        ('fees', 'Fees Management'),
        ('learning', 'Learning Materials'),
        ('progress', 'Student Progress'),
        ('presentation', 'Presentation'),
        ('announcement', 'Announcement'),
        ('system', 'System'),

    )

    PRIORITY_CHOICES = (

        ('normal', 'Normal'),
        ('important', 'Important'),
        ('urgent', 'Urgent'),

    )

    recipient = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='notifications'
    )

    sender = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='sent_notifications'
    )

    title = models.CharField(
        max_length=200
    )

    message = models.TextField()

    category = models.CharField(
        max_length=30,
        choices=CATEGORY_CHOICES,
        default='system'
    )

    priority = models.CharField(
        max_length=15,
        choices=PRIORITY_CHOICES,
        default='normal'
    )

    target_url = models.CharField(
        max_length=500,
        blank=True
    )

    event_key = models.CharField(
        max_length=200
    )

    is_read = models.BooleanField(
        default=False
    )

    read_at = models.DateTimeField(
        null=True,
        blank=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    class Meta:

        ordering = ['-created_at', '-id']

        constraints = [

            models.UniqueConstraint(
                fields=['recipient', 'event_key'],
                name='unique_recipient_notification_event'
            ),

            models.CheckConstraint(
                condition=(
                    models.Q(
                        is_read=False,
                        read_at__isnull=True
                    ) |
                    models.Q(
                        is_read=True,
                        read_at__isnull=False
                    )
                ),
                name='valid_notification_read_status'
            ),

        ]

        indexes = [

            models.Index(
                fields=[
                    'recipient',
                    'is_read',
                    '-created_at'
                ]
            ),

        ]

    def __str__(self):

        return f"{self.recipient.username} - {self.title}"