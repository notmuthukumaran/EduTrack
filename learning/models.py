from django.db import models
from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import URLValidator

from courses.models import Course, CourseTopic
from django.utils import timezone
from django.db.models import Q
from django.db.models import Q, F
from django.utils import timezone
from django.core.validators import (
    URLValidator,
    MinValueValidator,
    MaxValueValidator,
)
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
class PracticalTask(models.Model):

    STATUS_CHOICES = (
        ('assigned', 'Assigned'),
        ('submitted', 'Submitted'),
        ('revision_required', 'Revision Required'),
        ('completed', 'Completed'),
    )

    enrollment = models.ForeignKey(
        Enrollment,
        on_delete=models.PROTECT,
        related_name='practical_tasks'
    )

    topic = models.ForeignKey(
        CourseTopic,
        on_delete=models.PROTECT,
        related_name='practical_tasks'
    )

    title = models.CharField(max_length=200)

    instructions = models.TextField()

    reference_url = models.URLField(
        max_length=1000,
        blank=True,
        validators=[
            URLValidator(schemes=['http', 'https'])
        ]
    )

    assigned_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='assigned_practical_tasks'
    )

    due_date = models.DateField()

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='assigned'
    )

    assigned_at = models.DateTimeField(
        auto_now_add=True
    )

    completed_at = models.DateTimeField(
        null=True,
        blank=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    @property
    def is_overdue(self):

        return (
            self.status in [
                'assigned',
                'revision_required',
            ]
            and self.due_date < timezone.localdate()
        )

    def clean(self):

        super().clean()

        if self.enrollment_id and self.topic_id:

            if self.enrollment.course_id != self.topic.course_id:

                raise ValidationError({
                    'topic': 'Topic must belong to the enrolled course.'
                })

    class Meta:

        ordering = ['-assigned_at', '-id']

        constraints = [

            models.CheckConstraint(
                condition=Q(
                    status__in=[
                        'assigned',
                        'submitted',
                        'revision_required',
                        'completed',
                    ]
                ),
                name='valid_practical_task_status'
            ),

            models.CheckConstraint(
                condition=(
                    Q(
                        status='completed',
                        completed_at__isnull=False
                    )
                    | (
                        ~Q(status='completed')
                        & Q(completed_at__isnull=True)
                    )
                ),
                name='valid_task_completion_date'
            ),

        ]

        indexes = [

            models.Index(
                fields=['enrollment', 'status']
            ),

            models.Index(
                fields=['due_date', 'status']
            ),

        ]

    def __str__(self):

        return (
            f'{self.enrollment.student.student_id} - '
            f'{self.title}'
        )


class TaskSubmission(models.Model):

    REVIEW_CHOICES = (
        ('pending', 'Pending Review'),
        ('accepted', 'Accepted'),
        ('revision_required', 'Revision Required'),
    )

    task = models.ForeignKey(
        PracticalTask,
        on_delete=models.PROTECT,
        related_name='submissions'
    )

    attempt_number = models.PositiveIntegerField(
        validators=[MinValueValidator(1)]
    )

    submission_text = models.TextField(
        blank=True
    )

    submission_url = models.URLField(
        max_length=1000,
        blank=True,
        validators=[
            URLValidator(schemes=['http', 'https'])
        ]
    )

    submitted_at = models.DateTimeField(
        auto_now_add=True
    )

    is_late = models.BooleanField(
        default=False
    )

    review_status = models.CharField(
        max_length=20,
        choices=REVIEW_CHOICES,
        default='pending'
    )

    trainer_feedback = models.TextField(
        blank=True
    )

    score = models.DecimalField(
        max_digits=4,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[
            MinValueValidator(0),
            MaxValueValidator(10),
        ]
    )

    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='reviewed_task_submissions',
        null=True,
        blank=True
    )

    reviewed_at = models.DateTimeField(
        null=True,
        blank=True
    )

    class Meta:

        ordering = ['-attempt_number']

        constraints = [

            models.UniqueConstraint(
                fields=['task', 'attempt_number'],
                name='unique_task_submission_attempt'
            ),

            models.UniqueConstraint(
                fields=['task'],
                condition=Q(review_status='pending'),
                name='unique_pending_task_submission'
            ),

            models.CheckConstraint(
                condition=Q(attempt_number__gte=1),
                name='valid_task_attempt_number'
            ),

            models.CheckConstraint(
                condition=(
                    ~Q(submission_text='')
                    | ~Q(submission_url='')
                ),
                name='required_task_submission_content'
            ),

            models.CheckConstraint(
                condition=(
                    Q(score__isnull=True)
                    | Q(score__gte=0, score__lte=10)
                ),
                name='valid_task_submission_score'
            ),

            models.CheckConstraint(
                condition=(
                    Q(
                        review_status='pending',
                        reviewed_by__isnull=True,
                        reviewed_at__isnull=True,
                        score__isnull=True,
                        trainer_feedback=''
                    )
                    | Q(
                        review_status__in=[
                            'accepted',
                            'revision_required',
                        ],
                        reviewed_by__isnull=False,
                        reviewed_at__isnull=False
                    )
                ),
                name='valid_task_review_details'
            ),

        ]

    def __str__(self):

        return (
            f'{self.task.title} - '
            f'Attempt {self.attempt_number}'
        )
class StudentPresentation(models.Model):

    STATUS_CHOICES = (
        ('scheduled', 'Scheduled'),
        ('completed', 'Completed'),
        ('rescheduled', 'Rescheduled'),
        ('not_presented', 'Not Presented'),
        ('cancelled', 'Cancelled'),
    )

    enrollment = models.ForeignKey(
        Enrollment,
        on_delete=models.PROTECT,
        related_name='presentations'
    )

    topic = models.ForeignKey(
        CourseTopic,
        on_delete=models.PROTECT,
        related_name='presentations'
    )

    title = models.CharField(max_length=200)

    instructions = models.TextField(
        blank=True
    )

    scheduled_date = models.DateField()

    expected_duration = models.PositiveIntegerField(
        default=10,
        validators=[
            MinValueValidator(1),
            MaxValueValidator(120),
        ]
    )

    actual_duration = models.PositiveIntegerField(
        null=True,
        blank=True,
        validators=[
            MinValueValidator(1),
            MaxValueValidator(180),
        ]
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='scheduled'
    )

    presentation_url = models.URLField(
        max_length=1000,
        blank=True,
        validators=[
            URLValidator(schemes=['http', 'https'])
        ]
    )

    trainer_feedback = models.TextField(
        blank=True
    )

    score = models.DecimalField(
        max_digits=4,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[
            MinValueValidator(0),
            MaxValueValidator(10),
        ]
    )

    assigned_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='assigned_presentations'
    )

    evaluated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='evaluated_presentations',
        null=True,
        blank=True
    )

    evaluated_at = models.DateTimeField(
        null=True,
        blank=True
    )

    presented_on = models.DateField(
        null=True,
        blank=True
    )

    status_remarks = models.TextField(
        blank=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    @property
    def is_overdue(self):

        return (
            self.status in ['scheduled', 'rescheduled']
            and self.scheduled_date < timezone.localdate()
        )

    def clean(self):

        super().clean()

        if self.enrollment_id and self.topic_id:

            if self.enrollment.course_id != self.topic.course_id:

                raise ValidationError({
                    'topic': 'Topic must belong to the enrolled course.'
                })

    class Meta:

        ordering = ['-scheduled_date', '-id']

        constraints = [

            models.CheckConstraint(
                condition=Q(
                    status__in=[
                        'scheduled',
                        'completed',
                        'rescheduled',
                        'not_presented',
                        'cancelled',
                    ]
                ),
                name='valid_presentation_status'
            ),

            models.CheckConstraint(
                condition=(
                    Q(score__isnull=True)
                    | Q(score__gte=0, score__lte=10)
                ),
                name='valid_presentation_score'
            ),

            models.CheckConstraint(
                condition=Q(
                    expected_duration__gte=1,
                    expected_duration__lte=120
                ),
                name='valid_expected_presentation_duration'
            ),

            models.CheckConstraint(
                condition=(
                    Q(actual_duration__isnull=True)
                    | Q(
                        actual_duration__gte=1,
                        actual_duration__lte=180
                    )
                ),
                name='valid_actual_presentation_duration'
            ),

            models.CheckConstraint(
                condition=(
                    (
                        Q(
                            status='completed',
                            actual_duration__isnull=False,
                            presented_on__isnull=False,
                            evaluated_by__isnull=False,
                            evaluated_at__isnull=False
                        )
                        & ~Q(trainer_feedback='')
                    )
                    | (
                        ~Q(status='completed')
                        & Q(
                            actual_duration__isnull=True,
                            presented_on__isnull=True,
                            score__isnull=True,
                            evaluated_by__isnull=True,
                            evaluated_at__isnull=True,
                            trainer_feedback='',
                            presentation_url=''
                        )
                    )
                ),
                name='valid_presentation_evaluation'
            ),

            models.UniqueConstraint(
                fields=[
                    'enrollment',
                    'topic',
                    'scheduled_date',
                ],
                condition=Q(
                    status__in=[
                        'scheduled',
                        'rescheduled',
                    ]
                ),
                name='unique_active_student_presentation'
            ),

        ]

        indexes = [

            models.Index(
                fields=['enrollment', 'status']
            ),

            models.Index(
                fields=['scheduled_date', 'status']
            ),

        ]

    def __str__(self):

        return (
            f'{self.enrollment.student.student_id} - '
            f'{self.title}'
        )
class ProgressAuditLog(models.Model):

    MODULE_CHOICES = (
        ('material', 'Learning Material'),
        ('progress', 'Topic Progress'),
        ('task', 'Practical Task'),
        ('presentation', 'Presentation'),
    )

    module = models.CharField(
        max_length=20,
        choices=MODULE_CHOICES
    )

    action = models.CharField(max_length=50)

    object_id = models.PositiveBigIntegerField()

    enrollment = models.ForeignKey(
        Enrollment,
        on_delete=models.PROTECT,
        related_name='learning_audit_logs',
        null=True,
        blank=True
    )

    performed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='learning_audit_logs'
    )

    previous_data = models.JSONField(default=dict)

    updated_data = models.JSONField(default=dict)

    remarks = models.TextField(blank=True)

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    class Meta:

        ordering = ['-created_at', '-id']

        indexes = [
            models.Index(
                fields=['module', 'object_id']
            ),
            models.Index(
                fields=['enrollment', 'created_at']
            ),
        ]

    def __str__(self):

        return f'{self.module} - {self.action}'
class PresentationSubmission(models.Model):

    presentation = models.ForeignKey(
        StudentPresentation,
        on_delete=models.PROTECT,
        related_name='submissions'
    )

    submitted_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='presentation_submissions'
    )

    presentation_url = models.URLField(
        max_length=1000
    )

    remarks = models.TextField(
        blank=True
    )

    attempt_number = models.PositiveIntegerField(
        default=1
    )

    is_late = models.BooleanField(
        default=False
    )

    submitted_at = models.DateTimeField(
        auto_now_add=True
    )

    class Meta:

        ordering = ['-attempt_number']

        constraints = [

            models.UniqueConstraint(
                fields=[
                    'presentation',
                    'attempt_number'
                ],
                name='unique_presentation_submission_attempt'
            ),

            models.CheckConstraint(
                condition=models.Q(
                    attempt_number__gte=1
                ),
                name='valid_presentation_submission_attempt'
            ),

        ]

    def __str__(self):

        return (
            f'{self.presentation.title} - '
            f'Attempt {self.attempt_number}'
        )