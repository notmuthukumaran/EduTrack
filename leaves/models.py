from django.db import models
from django.conf import settings
from django.utils import timezone
from django.db.models import Q, F

from students.models import Student
from django.contrib.postgres.constraints import ExclusionConstraint
from django.contrib.postgres.fields import DateRangeField
from django.contrib.postgres.fields.ranges import RangeOperators
from django.db.models import Func, Value

class LeaveApplication(models.Model):

    LEAVE_TYPES = (
        ('sick', 'Sick Leave'),
        ('personal', 'Personal Leave'),
        ('emergency', 'Emergency Leave'),
        ('other', 'Other'),
    )

    STATUS_CHOICES = (
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
        ('cancelled', 'Cancelled'),
    )

    student = models.ForeignKey(
        Student,
        on_delete=models.PROTECT,
        related_name='leave_applications'
    )

    leave_type = models.CharField(
        max_length=20,
        choices=LEAVE_TYPES
    )

    start_date = models.DateField()

    end_date = models.DateField()

    reason = models.TextField()

    status = models.CharField(
        max_length=15,
        choices=STATUS_CHOICES,
        default='pending'
    )

    applied_at = models.DateTimeField(
        auto_now_add=True
    )

    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='reviewed_leaves',
        null=True,
        blank=True
    )

    reviewed_at = models.DateTimeField(
        null=True,
        blank=True
    )

    admin_remarks = models.TextField(
        blank=True
    )

    cancelled_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='cancelled_leaves',
        null=True,
        blank=True
    )

    cancelled_at = models.DateTimeField(
        null=True,
        blank=True
    )

    cancellation_reason = models.TextField(
        blank=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    @property
    def total_days(self):

        return (self.end_date - self.start_date).days + 1

    class Meta:

        ordering = ['-applied_at']

        constraints = [

            models.CheckConstraint(
                condition=Q(end_date__gte=F('start_date')),
                name='valid_leave_date_range'
            ),

            models.CheckConstraint(
                condition=Q(
                    status__in=[
                        'pending',
                        'approved',
                        'rejected',
                        'cancelled'
                    ]
                ),
                name='valid_leave_status'
            ),

            models.CheckConstraint(
                condition=(
                    Q(
                        reviewed_by__isnull=True,
                        reviewed_at__isnull=True
                    ) |
                    Q(
                        reviewed_by__isnull=False,
                        reviewed_at__isnull=False
                    )
                ),
                name='valid_leave_review_details'
            ),

            models.CheckConstraint(
                condition=(
                    ~Q(status__in=['approved', 'rejected']) |
                    Q(
                        reviewed_by__isnull=False,
                        reviewed_at__isnull=False
                    )
                ),
                name='required_leave_review'
            ),

            models.CheckConstraint(
                condition=(
                    Q(
                        status='cancelled',
                        cancelled_by__isnull=False,
                        cancelled_at__isnull=False
                    ) & ~Q(cancellation_reason='')
                ) | (
                    ~Q(status='cancelled') &
                    Q(
                        cancelled_by__isnull=True,
                        cancelled_at__isnull=True,
                        cancellation_reason=''
                    )
                ),
                name='valid_leave_cancellation'
            ),
                        ExclusionConstraint(
                name='prevent_overlapping_active_leave',
                expressions=[
                    (
                        'student',
                        RangeOperators.EQUAL
                    ),
                    (
                        Func(
                            F('start_date'),
                            F('end_date'),
                            Value('[]'),
                            function='DATERANGE',
                            output_field=DateRangeField()
                        ),
                        RangeOperators.OVERLAPS
                    ),
                ],
                condition=Q(
                    status__in=['pending', 'approved']
                )
            ),

        ]

        indexes = [

            models.Index(
                fields=['student', 'status']
            ),

            models.Index(
                fields=['start_date', 'end_date']
            ),

        ]

    def __str__(self):

        return (
            f"{self.student.student_id} - "
            f"{self.start_date} to {self.end_date}"
        )


class LeaveAuditLog(models.Model):

    ACTION_CHOICES = (
        ('applied', 'Leave Applied'),
        ('approved', 'Leave Approved'),
        ('rejected', 'Leave Rejected'),
        ('cancelled', 'Leave Cancelled'),
    )

    leave_application = models.ForeignKey(
        LeaveApplication,
        on_delete=models.PROTECT,
        related_name='audit_logs'
    )

    action = models.CharField(
        max_length=20,
        choices=ACTION_CHOICES
    )

    performed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='leave_audit_logs'
    )

    previous_data = models.JSONField(
        default=dict,
        blank=True
    )

    updated_data = models.JSONField(
        default=dict,
        blank=True
    )

    remarks = models.TextField(
        blank=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    class Meta:

        ordering = ['-created_at']

    def __str__(self):

        return (
            f"{self.leave_application} - "
            f"{self.get_action_display()}"
        )