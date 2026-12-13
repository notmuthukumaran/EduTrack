from django.core.management.base import BaseCommand
from django.core.exceptions import ValidationError
from django.utils import timezone

from notifications.models import Announcement, Notification

from notifications.announcement_utils import (
    publish_announcement_now
)


class Command(BaseCommand):

    help = 'Publish scheduled announcements and clear expired notifications'

    def handle(self, *args, **options):

        now = timezone.now()

        expired_count = Announcement.objects.filter(
            status='scheduled',
            expires_at__lte=now
        ).update(
            status='archived',
            updated_at=now
        )

        expired_ids = Announcement.objects.filter(
            expires_at__lte=now
        ).values_list(
            'id',
            flat=True
        )

        expired_keys = [
            f'announcement:{id}'
            for id in expired_ids
        ]

        cleared_count = Notification.objects.filter(
            category='announcement',
            event_key__in=expired_keys,
            is_read=False
        ).update(
            is_read=True,
            read_at=now
        )

        announcement_ids = list(
            Announcement.objects.filter(
                status='scheduled',
                publish_at__lte=now
            ).order_by(
                'publish_at',
                'id'
            ).values_list(
                'id',
                flat=True
            )
        )

        published_count = 0

        for announcement_id in announcement_ids:

            try:

                count = publish_announcement_now(
                    announcement_id
                )

                if count:

                    published_count += 1

                    self.stdout.write(
                        self.style.SUCCESS(
                            f'Announcement {announcement_id}: '
                            f'Delivered to {count} users.'
                        )
                    )

            except ValidationError as error:

                self.stderr.write(
                    f'Announcement {announcement_id}: '
                    f'{" ".join(error.messages)}'
                )

        self.stdout.write(
            self.style.SUCCESS(
                f'Published: {published_count} | '
                f'Expired schedules archived: {expired_count} | '
                f'Expired notifications cleared: {cleared_count}'
            )
        )