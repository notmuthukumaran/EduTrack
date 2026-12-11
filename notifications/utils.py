from django.contrib.auth import get_user_model
from django.db import transaction
from django.utils import timezone

from .models import Notification


User = get_user_model()


def create_notification(

    recipient,
    title,
    message,
    event_key,
    category='system',
    priority='normal',
    sender=None,
    target_url=''

):

    if not recipient.is_active:

        return None

    if not event_key or not event_key.strip():

        raise ValueError(
            'Notification event key is required.'
        )

    if category not in dict(
        Notification.CATEGORY_CHOICES
    ):

        raise ValueError(
            'Invalid notification category.'
        )

    if priority not in dict(
        Notification.PRIORITY_CHOICES
    ):

        raise ValueError(
            'Invalid notification priority.'
        )

    if target_url:

        if (
            not target_url.startswith('/')
            or target_url.startswith('//')
            or '\\' in target_url
            or any(
                ord(character) < 32
                for character in target_url
            )
        ):

            raise ValueError(
                'Only internal notification URLs are allowed.'
            )

    notification, created = (
        Notification.objects.get_or_create(

            recipient=recipient,

            event_key=event_key,

            defaults={

                'sender': sender,
                'title': title,
                'message': message,
                'category': category,
                'priority': priority,
                'target_url': target_url,

            }

        )
    )

    return notification


@transaction.atomic
def notify_admins(

    title,
    message,
    event_key,
    category='system',
    priority='normal',
    sender=None,
    target_url=''

):

    admins = User.objects.filter(

        role='admin',
        is_active=True

    )

    notifications = []

    for admin in admins:

        notification = create_notification(

            recipient=admin,
            sender=sender,
            title=title,
            message=message,
            event_key=event_key,
            category=category,
            priority=priority,
            target_url=target_url

        )

        if notification:

            notifications.append(notification)

    return notifications


def get_unread_count(user):

    return Notification.objects.filter(

        recipient=user,
        is_read=False

    ).count()


def mark_notification_read(notification):

    Notification.objects.filter(

        id=notification.id,
        is_read=False

    ).update(

        is_read=True,
        read_at=timezone.now()

    )


def mark_all_notifications_read(user):

    return Notification.objects.filter(

        recipient=user,
        is_read=False

    ).update(

        is_read=True,
        read_at=timezone.now()

    )