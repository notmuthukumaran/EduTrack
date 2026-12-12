from django.db import models
from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import URLValidator

from courses.models import Course, CourseTopic
from django.utils import timezone
from django.db.models import Q

from courses.models import Enrollment

class LearningMaterial(models.Model):

    MATERIAL_TYPES = (
        ('video', 'Video'),
        ('documentation', 'Documentation'),
        ('github', 'GitHub Repository'),
        ('article', 'Article'),
        ('notes', 'Notes'),
        ('practice', 'Practice Resource'),
        ('other', 'Other'),
    )

    course = models.ForeignKey(
        Course,
        on_delete=models.PROTECT,
        related_name='learning_materials'
    )

    topic = models.ForeignKey(
        CourseTopic,
        on_delete=models.PROTECT,
        related_name='learning_materials',
        null=True,
        blank=True
    )

    title = models.CharField(
        max_length=200
    )

    description = models.TextField(
        blank=True
    )

    material_type = models.CharField(
        max_length=20,
        choices=MATERIAL_TYPES,
        default='other'
    )

    resource_url = models.URLField(
        max_length=1000,
        validators=[
            URLValidator(schemes=['http', 'https'])
        ]
    )

    added_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='added_learning_materials'
    )

    is_active = models.BooleanField(
        default=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    def clean(self):

        super().clean()

        if self.topic_id and self.course_id:

            if self.topic.course_id != self.course_id:

                raise ValidationError({
                    'topic': (
                        'Selected topic does not belong '
                        'to the selected course.'
                    )
                })

    class Meta:

        ordering = ['-created_at', '-id']

        constraints = [

            models.UniqueConstraint(
                fields=['course', 'topic', 'resource_url'],
                nulls_distinct=False,
                name='unique_learning_material_url'
            ),

        ]

        indexes = [

            models.Index(
                fields=['course', 'is_active']
            ),

            models.Index(
                fields=['topic', 'is_active']
            ),

        ]

    def __str__(self):

        return self.title
class StudentTopicProgress(models.Model):

    STATUS_CHOICES = (
        ('not_started', 'Not Started'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
    )

    enrollment = models.ForeignKey(
        Enrollment,
        on_delete=models.PROTECT,
        related_name='topic_progress'
    )

    topic = models.ForeignKey(
        CourseTopic,
        on_delete=models.PROTECT,
        related_name='student_progress'
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='not_started'
    )

    trainer_remarks = models.TextField(
        blank=True
    )

    updated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='updated_topic_progress'
    )

    started_at = models.DateTimeField(
        null=True,
        blank=True
    )

    completed_at = models.DateTimeField(
        null=True,
        blank=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    def clean(self):

        super().clean()

        if self.enrollment_id and self.topic_id:

            if self.enrollment.course_id != self.topic.course_id:

                raise ValidationError({
                    'topic': 'Topic must belong to the enrolled course.'
                })

    class Meta:

        ordering = ['topic__order', 'id']

        constraints = [

            models.UniqueConstraint(
                fields=['enrollment', 'topic'],
                name='unique_student_topic_progress'
            ),

            models.CheckConstraint(
                condition=Q(
                    status__in=[
                        'not_started',
                        'in_progress',
                        'completed',
                    ]
                ),
                name='valid_topic_progress_status'
            ),

            models.CheckConstraint(
                condition=(
                    Q(
                        status='not_started',
                        started_at__isnull=True,
                        completed_at__isnull=True
                    )
                    | Q(
                        status='in_progress',
                        started_at__isnull=False,
                        completed_at__isnull=True
                    )
                    | Q(
                        status='completed',
                        started_at__isnull=False,
                        completed_at__isnull=False
                    )
                ),
                name='valid_topic_progress_dates'
            ),

        ]

        indexes = [

            models.Index(
                fields=['enrollment', 'status']
            ),

        ]

    def __str__(self):

        return (
            f'{self.enrollment.student.student_id} - '
            f'{self.topic.topic_name} - '
            f'{self.status}'
        )