from django.db import models
from django.conf import settings


class Trainer(models.Model):

    GENDER_CHOICES = (
        ('male', 'Male'),
        ('female', 'Female'),
        ('other', 'Other'),
    )

    STATUS_CHOICES = (
        ('active', 'Active'),
        ('inactive', 'Inactive'),
    )

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='trainer_profile',
        limit_choices_to={'role': 'trainer'}
    )

    trainer_id = models.CharField(
        max_length=20,
        unique=True
    )

    phone = models.CharField(max_length=15)

    date_of_birth = models.DateField()

    gender = models.CharField(
        max_length=10,
        choices=GENDER_CHOICES
    )

    address = models.TextField()

    qualification = models.CharField(max_length=100)

    specialization = models.CharField(max_length=150)

    experience = models.PositiveIntegerField(default=0)

    joining_date = models.DateField()

    status = models.CharField(
        max_length=10,
        choices=STATUS_CHOICES,
        default='active'
    )

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.trainer_id} - {self.user.get_full_name() or self.user.username}"