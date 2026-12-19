from django.db import models
from django.contrib.auth.models import AbstractUser


class User(AbstractUser):

    ROLE_CHOICES = (
        ('admin', 'Admin'),
        ('trainer', 'Trainer'),
        ('student', 'Student'),
    )

    role = models.CharField(
        max_length=10,
        choices=ROLE_CHOICES,
        default='student'
    )

    active_session_key = models.CharField(
        max_length=40,
        blank=True,
        null=True,
        editable=False
    )

    must_change_password = models.BooleanField(
        default=False
    )

    def __str__(self):

        return self.username


class PasswordAuditLog(models.Model):

    ACTION_CHOICES = (
        ('changed', 'Password Changed'),
        ('reset', 'Password Reset'),
    )

    user = models.ForeignKey(
        User,
        on_delete=models.PROTECT,
        related_name='password_audit_logs'
    )

    performed_by = models.ForeignKey(
        User,
        on_delete=models.PROTECT,
        related_name='performed_password_actions'
    )

    action = models.CharField(
        max_length=10,
        choices=ACTION_CHOICES
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    class Meta:

        ordering = ['-created_at']

    def __str__(self):

        return f'{self.user.username} - {self.action}'
class PasswordVerificationAttempt(models.Model):

    ACTION_CHOICES = (
        ('change', 'Change Password'),
        ('reset', 'Reset Password'),
    )

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='password_verification_attempts'
    )

    action = models.CharField(
        max_length=10,
        choices=ACTION_CHOICES
    )

    failed_attempts = models.PositiveIntegerField(
        default=0
    )

    first_failed_at = models.DateTimeField(
        null=True,
        blank=True
    )

    locked_until = models.DateTimeField(
        null=True,
        blank=True
    )

    class Meta:

        constraints = [

            models.UniqueConstraint(
                fields=['user', 'action'],
                name='unique_password_verification_attempt'
            ),

        ]

    def __str__(self):

        return f'{self.user.username} - {self.action}'