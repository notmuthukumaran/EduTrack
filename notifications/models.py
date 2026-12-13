from django.db import models
from django.conf import settings
from django.conf import settings
from django.db import models
from django.db.models import Q, F
from django.utils import timezone

from courses.models import Course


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
class Announcement(models.Model):

    AUDIENCE_CHOICES = (
        ('all', 'Everyone'),
        ('students', 'All Students'),
        ('trainers', 'All Trainers'),
        ('course', 'Specific Course'),
        ('individual', 'Selected Users'),
    )

    PRIORITY_CHOICES = (
        ('normal', 'Normal'),
        ('important', 'Important'),
        ('urgent', 'Urgent'),
    )

    STATUS_CHOICES = (
        ('draft', 'Draft'),
        ('scheduled', 'Scheduled'),
        ('published', 'Published'),
        ('archived', 'Archived'),
    )

    title = models.CharField(
        max_length=200
    )

    message = models.TextField()

    audience = models.CharField(
        max_length=20,
        choices=AUDIENCE_CHOICES,
        default='all'
    )

    course = models.ForeignKey(
        Course,
        on_delete=models.PROTECT,
        related_name='announcements',
        null=True,
        blank=True
    )

    selected_users = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        related_name='targeted_announcements',
        blank=True
    )

    priority = models.CharField(
        max_length=15,
        choices=PRIORITY_CHOICES,
        default='normal'
    )

    status = models.CharField(
        max_length=15,
        choices=STATUS_CHOICES,
        default='draft'
    )

    publish_at = models.DateTimeField(
        null=True,
        blank=True
    )

    published_at = models.DateTimeField(
        null=True,
        blank=True
    )

    expires_at = models.DateTimeField(
        null=True,
        blank=True
    )

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='created_announcements'
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    @property
    def is_expired(self):

        return (
            self.expires_at is not None
            and self.expires_at <= timezone.now()
        )

    @property
    def is_visible(self):

        return (
            self.status == 'published'
            and self.published_at is not None
            and self.published_at <= timezone.now()
            and not self.is_expired
        )

    class Meta:

        ordering = ['-created_at', '-id']

        constraints = [

            models.CheckConstraint(
                condition=Q(
                    audience__in=[
                        'all',
                        'students',
                        'trainers',
                        'course',
                        'individual',
                    ]
                ),
                name='valid_announcement_audience'
            ),

            models.CheckConstraint(
                condition=Q(
                    status__in=[
                        'draft',
                        'scheduled',
                        'published',
                        'archived',
                    ]
                ),
                name='valid_announcement_status'
            ),

            models.CheckConstraint(
                condition=Q(
                    priority__in=[
                        'normal',
                        'important',
                        'urgent',
                    ]
                ),
                name='valid_announcement_priority'
            ),

            models.CheckConstraint(
                condition=(
                    Q(
                        audience='course',
                        course__isnull=False
                    )
                    |
                    (
                        ~Q(audience='course')
                        & Q(course__isnull=True)
                    )
                ),
                name='valid_announcement_course'
            ),

            models.CheckConstraint(
                condition=(
                    Q(expires_at__isnull=True)
                    | Q(publish_at__isnull=True)
                    | Q(expires_at__gt=F('publish_at'))
                ),
                name='valid_announcement_expiry'
            ),

            models.CheckConstraint(
                condition=(
                    ~Q(status='scheduled')
                    | Q(publish_at__isnull=False)
                ),
                name='scheduled_announcement_publish_time'
            ),

            models.CheckConstraint(
                condition=(
                    ~Q(status='published')
                    | Q(published_at__isnull=False)
                ),
                name='published_announcement_timestamp'
            ),

        ]

        indexes = [

            models.Index(
                fields=['status', 'publish_at']
            ),

            models.Index(
                fields=['status', 'expires_at']
            ),

            models.Index(
                fields=['audience', 'status']
            ),

        ]

    def __str__(self):

        return self.title
class AnnouncementRecipient(models.Model):

    announcement = models.ForeignKey(
        Announcement,
        on_delete=models.PROTECT,
        related_name='recipients'
    )

    recipient = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='received_announcements'
    )

    is_read = models.BooleanField(
        default=False
    )

    read_at = models.DateTimeField(
        null=True,
        blank=True
    )

    delivered_at = models.DateTimeField(
        auto_now_add=True
    )

    class Meta:

        ordering = ['-delivered_at', '-id']

        constraints = [

            models.UniqueConstraint(
                fields=['announcement', 'recipient'],
                name='unique_announcement_recipient'
            ),

            models.CheckConstraint(
                condition=(
                    Q(
                        is_read=False,
                        read_at__isnull=True
                    )
                    | Q(
                        is_read=True,
                        read_at__isnull=False
                    )
                ),
                name='valid_announcement_read_status'
            ),

        ]

        indexes = [

            models.Index(
                fields=['recipient', 'is_read']
            ),

        ]

    def __str__(self):

        return (
            f'{self.announcement.title} - '
            f'{self.recipient.username}'
        )