from django.db import models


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