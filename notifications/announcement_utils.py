from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import Q
from django.urls import reverse
from django.utils import timezone

from courses.models import Enrollment, CourseTrainer

from .models import Announcement, AnnouncementRecipient
from .utils import create_notification


User = get_user_model()


def get_announcement_recipients(announcement):

    users = User.objects.filter(
        is_active=True,
        role__in=['admin', 'student', 'trainer']
    )

    if announcement.audience == 'all':

        return users

    if announcement.audience == 'students':

        return users.filter(role='student')

    if announcement.audience == 'trainers':

        return users.filter(role='trainer')

    if announcement.audience == 'individual':

        return users.filter(
            id__in=announcement.selected_users.values_list(
                'id', flat=True
            )
        )

    if announcement.audience == 'course':

        if announcement.course.status != 'active':

            return users.none()

        student_ids = Enrollment.objects.filter(
            course=announcement.course,
            status='active',
            student__status='active'
        ).values_list(
            'student__user_id',
            flat=True
        )

        trainer_ids = CourseTrainer.objects.filter(
            course=announcement.course,
            is_active=True,
            trainer__status='active'
        ).values_list(
            'trainer__user_id',
            flat=True
        )

        return users.filter(
            Q(role='student', id__in=student_ids)
            |
            Q(role='trainer', id__in=trainer_ids)
        ).distinct()

    return users.none()


@transaction.atomic
def publish_announcement_now(announcement_id, actor=None):

    announcement = Announcement.objects.select_for_update().get(
        id=announcement_id
    )

    if actor is not None:

        if not actor.is_active or actor.role != 'admin':

            raise ValidationError('Access denied.')

    if announcement.status == 'published':

        return 0

    if announcement.status not in ['draft', 'scheduled']:

        raise ValidationError(
            'This announcement cannot be published.'
        )

    now = timezone.now()

    if actor is None:

        if (
            announcement.status != 'scheduled'
            or announcement.publish_at is None
            or announcement.publish_at > now
        ):

            raise ValidationError(
                'Announcement is not due for publishing.'
            )

    if (
        announcement.expires_at
        and announcement.expires_at <= now
    ):

        raise ValidationError(
            'This announcement has already expired.'
        )

    recipients = list(
        get_announcement_recipients(announcement)
    )

    if not recipients:

        raise ValidationError(
            'No active recipients are available.'
        )

    announcement.status = 'published'

    announcement.publish_at = now

    announcement.published_at = now

    announcement.save(
        update_fields=[
            'status',
            'publish_at',
            'published_at',
            'updated_at',
        ]
    )

    delivered_count = 0

    for user in recipients:

        record, created = (
            AnnouncementRecipient.objects.get_or_create(
                announcement=announcement,
                recipient=user
            )
        )

        if created:

            create_notification(
                recipient=user,
                sender=actor or announcement.created_by,
                title='New Announcement',
                message='You have received a new announcement. Open it to view the details.',
                category='announcement',
                priority=announcement.priority,
                event_key=f'announcement:{announcement.id}',
                target_url=reverse(
                    'my_announcement_detail',
                    kwargs={'id': announcement.id}
                )
            )

            delivered_count += 1

    return delivered_count