from django.db import models
from trainers.models import Trainer
from students.models import Student


class Course(models.Model):

    STATUS_CHOICES = (
        ('active', 'Active'),
        ('inactive', 'Inactive'),
    )

    course_code = models.CharField(
        max_length=20,
        unique=True
    )

    course_name = models.CharField(
        max_length=150
    )

    description = models.TextField(
        blank=True
    )
    poster = models.ImageField(
    upload_to='course_posters/',
    blank=True,
    null=True
)

    duration_months = models.PositiveIntegerField()

    course_fee = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    status = models.CharField(
        max_length=10,
        choices=STATUS_CHOICES,
        default='active'
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    def __str__(self):
        return f"{self.course_code} - {self.course_name}"
class CourseTopic(models.Model):

    course = models.ForeignKey(
        Course,
        on_delete=models.PROTECT,
        related_name='topics'
    )

    topic_name = models.CharField(
        max_length=150
    )

    description = models.TextField(
        blank=True
    )

    order = models.PositiveIntegerField(
        default=1
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    class Meta:

        ordering = ['order', 'id']

        constraints = [
            models.UniqueConstraint(
                fields=['course', 'topic_name'],
                name='unique_course_topic'
            )
        ]

    def __str__(self):
        return f"{self.course.course_name} - {self.topic_name}"
class CourseTrainer(models.Model):

    course = models.ForeignKey(
        Course,
        on_delete=models.PROTECT,
        related_name='trainer_assignments'
    )

    trainer = models.ForeignKey(
        Trainer,
        on_delete=models.PROTECT,
        related_name='course_assignments'
    )

    assigned_at = models.DateTimeField(
        auto_now_add=True
    )

    is_active = models.BooleanField(
        default=True
    )

    class Meta:

        constraints = [
            models.UniqueConstraint(
                fields=['course', 'trainer'],
                name='unique_course_trainer'
            )
        ]

    def __str__(self):
        return f"{self.course.course_name} - {self.trainer}"
class Enrollment(models.Model):

    STATUS_CHOICES = (
        ('active', 'Active'),
        ('completed', 'Completed'),
        ('discontinued', 'Discontinued'),
    )

    student = models.ForeignKey(
        Student,
        on_delete=models.PROTECT,
        related_name='enrollments'
    )

    course = models.ForeignKey(
        Course,
        on_delete=models.PROTECT,
        related_name='enrollments'
    )

    enrollment_date = models.DateField()

    agreed_fee = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    status = models.CharField(
        max_length=15,
        choices=STATUS_CHOICES,
        default='active'
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    class Meta:

        constraints = [
            models.UniqueConstraint(
                fields=['student', 'course'],
                name='unique_student_course'
            ),

            models.CheckConstraint(
                condition=models.Q(agreed_fee__gte=0),
                name='enrollment_fee_non_negative'
            )
        ]

    def __str__(self):
        return f"{self.student} - {self.course.course_name}"    