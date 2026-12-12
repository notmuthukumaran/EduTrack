from django.db import models
from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import URLValidator

from courses.models import Course, CourseTopic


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