from django.db import transaction
from django.utils import timezone
from django.db.models import Q
from django.views.decorators.cache import never_cache

from rest_framework.decorators import (
    api_view,
    permission_classes,
)

from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.pagination import PageNumberPagination

from notifications.models import Notification

from .notification_serializers import NotificationSerializer


@never_cache
@api_view(["GET"])
@permission_classes([IsAuthenticated])
def notification_list_api(request):

    search = request.query_params.get(
        "search", ""
    ).strip()[:200]

    status = request.query_params.get(
        "status", ""
    ).strip()

    category = request.query_params.get(
        "category", ""
    ).strip()

    notifications = Notification.objects.filter(
        recipient=request.user
    ).select_related(
        "sender"
    ).order_by(
        "-created_at",
        "-id",
    )

    total = notifications.count()

    unread = notifications.filter(
        is_read=False
    ).count()

    if search:

        notifications = notifications.filter(

            Q(title__icontains=search)
            | Q(message__icontains=search)

        )

    if status == "unread":

        notifications = notifications.filter(
            is_read=False
        )

    elif status == "read":

        notifications = notifications.filter(
            is_read=True
        )

    if category:

        notifications = notifications.filter(
            category=category
        )

    paginator = PageNumberPagination()

    paginator.page_size = 10

    page = paginator.paginate_queryset(
        notifications,
        request,
    )

    categories = [

        {
            "value": value,
            "label": label,
        }

        for value, label in
        Notification._meta.get_field("category").choices

    ]

    return Response({

        "count": paginator.page.paginator.count,

        "next": paginator.get_next_link(),

        "previous": paginator.get_previous_link(),

        "summary": {

            "total": total,
            "unread": unread,
            "read": total - unread,

        },

        "categories": categories,

        "results": NotificationSerializer(
            page,
            many=True,
        ).data,

    })


@never_cache
@api_view(["GET"])
@permission_classes([IsAuthenticated])
def notification_preview_api(request):

    notifications = Notification.objects.filter(
        recipient=request.user
    ).select_related(
        "sender"
    ).order_by(
        "-created_at",
        "-id",
    )

    unread_count = notifications.filter(
        is_read=False
    ).count()

    return Response({

        "unread_count": unread_count,

        "latest_notifications": NotificationSerializer(
            notifications[:10],
            many=True,
        ).data,

    })


@never_cache
@api_view(["POST"])
@permission_classes([IsAuthenticated])
def mark_notification_read_api(request, id):

    with transaction.atomic():

        notification = (
            Notification.objects
            .select_for_update()
            .filter(
                id=id,
                recipient=request.user,
            )
            .first()
        )

        if notification is None:

            return Response({

                "message": "Notification not found."

            }, status=404)

        if not notification.is_read:

            notification.is_read = True

            notification.read_at = timezone.now()

            notification.save(
                update_fields=[
                    "is_read",
                    "read_at",
                ]
            )

    return Response({

        "message": "Notification marked as read.",

        "notification": NotificationSerializer(
            notification
        ).data,

    })


@never_cache
@api_view(["POST"])
@permission_classes([IsAuthenticated])
def mark_all_notifications_read_api(request):

    updated_count = Notification.objects.filter(

        recipient=request.user,

        is_read=False,

    ).update(

        is_read=True,

        read_at=timezone.now(),

    )

    return Response({

        "message": "All notifications marked as read.",

        "updated_count": updated_count,

        "unread_count": 0,

    })