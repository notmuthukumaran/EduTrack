from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import Q
from django.shortcuts import get_object_or_404
from django.utils import timezone
from django.views.decorators.cache import never_cache

from rest_framework.decorators import (
    api_view,
    permission_classes,
)

from rest_framework.permissions import IsAuthenticated
from rest_framework.pagination import PageNumberPagination
from rest_framework.response import Response

from courses.models import Course

from notifications.models import (
    Announcement,
    AnnouncementRecipient,
    Notification,
)

from notifications.forms import AnnouncementForm

from notifications.announcement_utils import (
    get_announcement_recipients,
    publish_announcement_now,
)

from .permissions import IsAdmin

from .announcement_serializers import (
    AdminAnnouncementSerializer,
    AnnouncementRecipientSerializer,
    ReceivedAnnouncementSerializer,
)


User = get_user_model()


def choice_list(choices):

    return [
        {"value": value, "label": label}
        for value, label in choices
    ]


def paginate(request, queryset, serializer):

    paginator = PageNumberPagination()

    paginator.page_size = 10

    page = paginator.paginate_queryset(
        queryset,
        request,
    )

    return {
        "count": paginator.page.paginator.count,
        "next": paginator.get_next_link(),
        "previous": paginator.get_previous_link(),
        "results": serializer(page, many=True).data,
    }


def form_error(form):

    return Response({

        "message": "Please correct the form errors.",

        "errors": form.errors.get_json_data(),

    }, status=400)


def visible_records(user):

    now = timezone.now()

    return AnnouncementRecipient.objects.filter(

        recipient=user,

        announcement__status="published",

        announcement__published_at__lte=now,

    ).filter(

        Q(announcement__expires_at__isnull=True)
        | Q(announcement__expires_at__gt=now)

    ).select_related(

        "announcement",
        "announcement__course",
        "announcement__created_by",

    )


@never_cache
@api_view(["GET"])
@permission_classes([IsAdmin])
def announcement_list_api(request):

    now = timezone.now()

    announcements = Announcement.objects.select_related(

        "course",
        "created_by",

    ).prefetch_related("selected_users")

    active_published = announcements.filter(

        status="published"

    ).filter(

        Q(expires_at__isnull=True)
        | Q(expires_at__gt=now)

    )

    summary = {

        "total": announcements.count(),

        "draft": announcements.filter(
            status="draft"
        ).count(),

        "scheduled": announcements.filter(
            status="scheduled"
        ).count(),

        "published": active_published.count(),

        "archived": announcements.filter(
            status="archived"
        ).count(),

        "expired": announcements.filter(
            status="published",
            expires_at__lte=now,
        ).count(),

    }

    search = request.query_params.get(
        "search", ""
    ).strip()[:200]

    status = request.query_params.get("status", "")

    audience = request.query_params.get("audience", "")

    priority = request.query_params.get("priority", "")

    if search:

        announcements = announcements.filter(

            Q(title__icontains=search)
            | Q(message__icontains=search)

        )

    if status == "expired":

        announcements = announcements.filter(

            status="published",
            expires_at__lte=now,

        )

    elif status == "published":

        announcements = announcements.filter(

            status="published"

        ).filter(

            Q(expires_at__isnull=True)
            | Q(expires_at__gt=now)

        )

    elif status in ["draft", "scheduled", "archived"]:

        announcements = announcements.filter(
            status=status
        )

    if audience in dict(Announcement.AUDIENCE_CHOICES):

        announcements = announcements.filter(
            audience=audience
        )

    if priority in dict(Announcement.PRIORITY_CHOICES):

        announcements = announcements.filter(
            priority=priority
        )

    data = paginate(

        request,

        announcements.order_by("-created_at", "-id"),

        AdminAnnouncementSerializer,

    )

    data.update({

        "summary": summary,

        "audience_choices": choice_list(
            Announcement.AUDIENCE_CHOICES
        ),

        "priority_choices": choice_list(
            Announcement.PRIORITY_CHOICES
        ),

        "status_choices": choice_list(
            Announcement.STATUS_CHOICES
        ) + [
            {"value": "expired", "label": "Expired"}
        ],

    })

    return Response(data)


@never_cache
@api_view(["GET"])
@permission_classes([IsAdmin])
def announcement_options_api(request):

    courses = Course.objects.filter(
        status="active"
    ).order_by("course_name")

    users = User.objects.filter(

        is_active=True,

        role__in=["admin", "student", "trainer"],

    ).order_by("first_name", "username")

    return Response({

        "courses": list(
            courses.values(
                "id",
                "course_code",
                "course_name",
            )
        ),

        "users": [

            {
                "id": user.id,

                "name": (
                    user.get_full_name()
                    or user.username
                ),

                "role": user.role,
            }

            for user in users

        ],

        "audience_choices": choice_list(
            Announcement.AUDIENCE_CHOICES
        ),

        "priority_choices": choice_list(
            Announcement.PRIORITY_CHOICES
        ),

    })


@never_cache
@api_view(["POST"])
@permission_classes([IsAdmin])
def announcement_create_api(request):

    form = AnnouncementForm(request.data)

    if not form.is_valid():

        return form_error(form)

    with transaction.atomic():

        announcement = form.save(commit=False)

        announcement.created_by = request.user

        announcement.status = "draft"

        announcement.save()

        form.save_m2m()

    return Response({

        "message": "Announcement draft created successfully.",

        "announcement": AdminAnnouncementSerializer(
            announcement
        ).data,

    }, status=201)


@never_cache
@api_view(["GET", "PUT"])
@permission_classes([IsAdmin])
def announcement_detail_api(request, id):

    if request.method == "PUT":

        with transaction.atomic():

            announcement = get_object_or_404(

                Announcement.objects.select_for_update(),

                id=id,

            )

            if announcement.status != "draft":

                return Response({

                    "message": "Only draft announcements can be edited."

                }, status=409)

            form = AnnouncementForm(

                request.data,

                instance=announcement,

            )

            if not form.is_valid():

                return form_error(form)

            announcement = form.save()

        return Response({

            "message": "Announcement updated successfully.",

            "announcement": AdminAnnouncementSerializer(
                announcement
            ).data,

        })

    announcement = get_object_or_404(

        Announcement.objects.select_related(
            "course",
            "created_by",
        ).prefetch_related("selected_users"),

        id=id,

    )

    recipients = announcement.recipients.select_related(
        "recipient"
    )

    total = recipients.count()

    read_count = recipients.filter(
        is_read=True
    ).count()

    return Response({

        "announcement": AdminAnnouncementSerializer(
            announcement
        ).data,

        "recipients": AnnouncementRecipientSerializer(
            recipients,
            many=True,
        ).data,

        "summary": {

            "total_recipients": total,

            "read_count": read_count,

            "unread_count": total - read_count,

            "read_percentage": (
                round(read_count / total * 100, 2)
                if total else 0
            ),

        },

    })


@never_cache
@api_view(["POST"])
@permission_classes([IsAdmin])
def announcement_action_api(request, id):

    action = request.data.get("action")

    if action not in [

        "publish",
        "schedule",
        "cancel_schedule",
        "archive",

    ]:

        return Response({

            "message": "Invalid announcement action."

        }, status=400)

    try:

        with transaction.atomic():

            announcement = get_object_or_404(

                Announcement.objects.select_for_update(),

                id=id,

            )

            now = timezone.now()

            if action == "publish":

                count = publish_announcement_now(

                    announcement_id=id,

                    actor=request.user,

                )

                message = (

                    f"Announcement published to {count} users."

                    if count

                    else "Announcement is already published."

                )

            elif action == "schedule":

                if announcement.status != "draft":

                    raise ValidationError(
                        "Only drafts can be scheduled."
                    )

                if (

                    not announcement.publish_at

                    or announcement.publish_at <= now

                ):

                    raise ValidationError(
                        "Enter a future publishing time."
                    )

                if (

                    announcement.expires_at

                    and announcement.expires_at <= announcement.publish_at

                ):

                    raise ValidationError(
                        "Expiry must be after publishing time."
                    )

                if not get_announcement_recipients(
                    announcement
                ).exists():

                    raise ValidationError(
                        "No active recipients are available."
                    )

                announcement.status = "scheduled"

                announcement.save(
                    update_fields=["status", "updated_at"]
                )

                message = "Announcement scheduled successfully."

            elif action == "cancel_schedule":

                if announcement.status != "scheduled":

                    raise ValidationError(
                        "This announcement is not scheduled."
                    )

                announcement.status = "draft"

                announcement.publish_at = None

                announcement.save(

                    update_fields=[
                        "status",
                        "publish_at",
                        "updated_at",
                    ]

                )

                message = "Schedule cancelled. Moved to drafts."

            else:

                announcement.status = "archived"

                announcement.save(

                    update_fields=[
                        "status",
                        "updated_at",
                    ]

                )

                Notification.objects.filter(

                    category="announcement",

                    event_key=f"announcement:{id}",

                    is_read=False,

                ).update(

                    is_read=True,

                    read_at=now,

                )

                message = "Announcement archived successfully."

            announcement.refresh_from_db()

    except ValidationError as error:

        return Response({

            "message": " ".join(error.messages)

        }, status=400)

    return Response({

        "message": message,

        "announcement": AdminAnnouncementSerializer(
            announcement
        ).data,

    })


@never_cache
@api_view(["GET"])
@permission_classes([IsAuthenticated])
def my_announcements_api(request):

    records = visible_records(request.user)

    total = records.count()

    unread = records.filter(
        is_read=False
    ).count()

    search = request.query_params.get(
        "search", ""
    ).strip()[:200]

    status = request.query_params.get("status", "")

    priority = request.query_params.get("priority", "")

    if search:

        records = records.filter(

            Q(announcement__title__icontains=search)
            | Q(announcement__message__icontains=search)

        )

    if status == "read":

        records = records.filter(is_read=True)

    elif status == "unread":

        records = records.filter(is_read=False)

    if priority in dict(Announcement.PRIORITY_CHOICES):

        records = records.filter(
            announcement__priority=priority
        )

    data = paginate(

        request,

        records.order_by(
            "-announcement__published_at",
            "-id",
        ),

        ReceivedAnnouncementSerializer,

    )

    data["summary"] = {

        "total": total,

        "read": total - unread,

        "unread": unread,

    }

    data["priority_choices"] = choice_list(
        Announcement.PRIORITY_CHOICES
    )

    return Response(data)


@never_cache
@api_view(["GET", "POST"])
@permission_classes([IsAuthenticated])
def my_announcement_detail_api(request, id):

    if request.method == "POST":

        with transaction.atomic():

            announcement = get_object_or_404(

                Announcement.objects.select_for_update(),

                id=id,

            )

            if not announcement.is_visible:

                return Response({

                    "message": "Announcement is unavailable or expired."

                }, status=404)

            record = get_object_or_404(

                AnnouncementRecipient.objects.select_for_update(),

                announcement=announcement,

                recipient=request.user,

            )

            now = timezone.now()

            if not record.is_read:

                record.is_read = True

                record.read_at = now

                record.save(

                    update_fields=[
                        "is_read",
                        "read_at",
                    ]

                )

            Notification.objects.filter(

                recipient=request.user,

                category="announcement",

                event_key=f"announcement:{id}",

                is_read=False,

            ).update(

                is_read=True,

                read_at=now,

            )

        return Response({

            "message": "Announcement marked as read.",

            "record": ReceivedAnnouncementSerializer(
                record
            ).data,

        })

    record = get_object_or_404(

        visible_records(request.user),

        announcement_id=id,

    )

    return Response({

        "record": ReceivedAnnouncementSerializer(
            record
        ).data,

    })