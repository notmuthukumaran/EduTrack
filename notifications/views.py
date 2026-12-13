from django.shortcuts import (
    render,
    get_object_or_404
)

from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from .models import (
    Notification,
    Announcement,
    AnnouncementRecipient,
)
from .announcement_utils import (
    get_announcement_recipients,
    publish_announcement_now,
)
from django.http import JsonResponse
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db import transaction
from django.db.models import Q
from django.http import HttpResponseForbidden
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone
from django.views.decorators.cache import never_cache
from django.views.decorators.http import (
    require_GET,
    require_POST,
    require_http_methods,
)

from .models import Announcement
from .forms import AnnouncementForm
from django.views.decorators.http import (
    require_GET,
    require_POST
)

from django.views.decorators.cache import never_cache

from django.core.paginator import Paginator

from .models import Notification

from .utils import (
    get_unread_count,
    mark_notification_read,
    mark_all_notifications_read
)


# Notification History
@login_required
@never_cache
@require_GET
def notification_list(request):

    notifications = Notification.objects.filter(

        recipient=request.user

    )

    selected_status = request.GET.get(
        'status', ''
    )

    selected_category = request.GET.get(
        'category', ''
    )

    if selected_status == 'unread':

        notifications = notifications.filter(
            is_read=False
        )

    elif selected_status == 'read':

        notifications = notifications.filter(
            is_read=True
        )

    else:

        selected_status = ''

    if selected_category in dict(
        Notification.CATEGORY_CHOICES
    ):

        notifications = notifications.filter(
            category=selected_category
        )

    else:

        selected_category = ''

    paginator = Paginator(
        notifications,
        15
    )

    page_obj = paginator.get_page(
        request.GET.get('page')
    )

    context = {

        'page_obj': page_obj,

        'unread_count': get_unread_count(
            request.user
        ),

        'selected_status': selected_status,

        'selected_category': selected_category,

        'categories': Notification.CATEGORY_CHOICES,

    }

    return render(

        request,
        'notifications/notification_list.html',
        context

    )


# Notification Polling API
@login_required
@never_cache
@require_GET
def notification_feed(request):

    notifications = Notification.objects.filter(

        recipient=request.user,
        is_read=False

    ).order_by(

        '-created_at',
        '-id'

    )[:20]

    notification_data = []

    for notification in notifications:

        notification_data.append({

            'id': notification.id,

            'title': notification.title,

            'message': notification.message,

            'category': notification.category,

            'priority': notification.priority,

            'target_url': notification.target_url,

            'is_read': notification.is_read,

            'created_at': (
                notification.created_at.isoformat()
            ),

        })

    return JsonResponse({

        'success': True,

        'unread_count': get_unread_count(
            request.user
        ),

        'notifications': notification_data,

    })


# Mark Individual Notification as Read
@login_required
@never_cache
@require_POST
def notification_mark_read(request, id):

    notification = get_object_or_404(

        Notification,

        id=id,

        recipient=request.user

    )

    mark_notification_read(notification)

    return JsonResponse({

        'success': True,

        'message': 'Notification marked as read.',

        'unread_count': get_unread_count(
            request.user
        ),

        'target_url': notification.target_url,

    })


# Mark All Notifications as Read
@login_required
@never_cache
@require_POST
def notification_mark_all_read(request):

    updated_count = mark_all_notifications_read(
        request.user
    )

    return JsonResponse({

        'success': True,

        'message': 'All notifications marked as read.',

        'updated_count': updated_count,

        'unread_count': get_unread_count(
            request.user
        ),

    })
@login_required
@never_cache
@require_GET
def announcement_list(request):

    if request.user.role != 'admin':

        return HttpResponseForbidden('Access denied.')

    announcements = Announcement.objects.select_related(
        'created_by',
        'course'
    )

    now = timezone.now()

    summary = {
        'total': announcements.count(),

        'draft': announcements.filter(
            status='draft'
        ).count(),

        'scheduled': announcements.filter(
            status='scheduled'
        ).count(),

        'published': announcements.filter(
            status='published'
        ).filter(
            Q(expires_at__isnull=True)
            | Q(expires_at__gt=now)
        ).count(),

        'archived': announcements.filter(
            status='archived'
        ).count(),

        'expired': announcements.filter(
            status='published',
            expires_at__lte=now
        ).count(),
    }

    search = request.GET.get('search', '').strip()

    status = request.GET.get('status', '')

    audience = request.GET.get('audience', '')

    priority = request.GET.get('priority', '')

    if search:

        announcements = announcements.filter(
            Q(title__icontains=search)
            | Q(message__icontains=search)
        )

    if status == 'expired':

        announcements = announcements.filter(
            status='published',
            expires_at__lte=now
        )

    elif status == 'published':

        announcements = announcements.filter(
            status='published'
        ).filter(
            Q(expires_at__isnull=True)
            | Q(expires_at__gt=now)
        )

    elif status in ['draft', 'scheduled', 'archived']:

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

    announcements = announcements.order_by(
        '-created_at',
        '-id'
    )

    paginator = Paginator(announcements, 10)

    page_obj = paginator.get_page(
        request.GET.get('page')
    )

    filters = request.GET.copy()

    filters.pop('page', None)

    return render(
        request,
        'notifications/announcement_list.html',
        {
            'page_obj': page_obj,
            'summary': summary,
            'search': search,
            'status': status,
            'audience': audience,
            'priority': priority,
            'audience_choices': Announcement.AUDIENCE_CHOICES,
            'priority_choices': Announcement.PRIORITY_CHOICES,
            'filter_query': filters.urlencode(),
        }
    )
@login_required
@never_cache
@require_http_methods(['GET', 'POST'])
def create_announcement(request):

    if request.user.role != 'admin':

        return HttpResponseForbidden('Access denied.')

    if request.method == 'POST':

        form = AnnouncementForm(request.POST)

        if form.is_valid():

            with transaction.atomic():

                announcement = form.save(commit=False)

                announcement.created_by = request.user

                announcement.status = 'draft'

                announcement.save()

                form.save_m2m()

            messages.success(
                request,
                'Announcement draft created successfully.'
            )

            return redirect(
                'announcement_detail',
                id=announcement.id
            )

    else:

        form = AnnouncementForm()

    return render(
        request,
        'notifications/announcement_form.html',
        {
            'form': form,
            'page_title': 'Create Announcement',
        }
    )
@login_required
@never_cache
@require_GET
def announcement_detail(request, id):

    if request.user.role != 'admin':

        return HttpResponseForbidden('Access denied.')

    announcement = get_object_or_404(
        Announcement.objects.select_related(
            'course',
            'created_by'
        ),
        id=id
    )

    recipients = announcement.recipients.select_related(
        'recipient'
    )

    total_recipients = recipients.count()

    read_count = recipients.filter(
        is_read=True
    ).count()

    unread_count = total_recipients - read_count

    read_percentage = (
        round(read_count / total_recipients * 100, 2)
        if total_recipients
        else 0
    )

    return render(
        request,
        'notifications/announcement_detail.html',
        {
            'announcement': announcement,
            'recipients': recipients,
            'total_recipients': total_recipients,
            'read_count': read_count,
            'unread_count': unread_count,
            'read_percentage': read_percentage,
        }
    )
@login_required
@never_cache
@require_http_methods(['GET', 'POST'])
def edit_announcement(request, id):

    if request.user.role != 'admin':

        return HttpResponseForbidden('Access denied.')

    announcement = get_object_or_404(
        Announcement,
        id=id
    )

    if announcement.status != 'draft':

        messages.error(
            request,
            'Only draft announcements can be edited.'
        )

        return redirect(
            'announcement_detail',
            id=id
        )

    if request.method == 'POST':

        with transaction.atomic():

            announcement = get_object_or_404(
                Announcement.objects.select_for_update(),
                id=id
            )

            if announcement.status != 'draft':

                messages.error(
                    request,
                    'Announcement status has changed.'
                )

                return redirect(
                    'announcement_detail',
                    id=id
                )

            form = AnnouncementForm(
                request.POST,
                instance=announcement
            )

            if form.is_valid():

                form.save()

                messages.success(
                    request,
                    'Announcement updated successfully.'
                )

                return redirect(
                    'announcement_detail',
                    id=id
                )

    else:

        form = AnnouncementForm(
            instance=announcement
        )

    return render(
        request,
        'notifications/announcement_form.html',
        {
            'form': form,
            'announcement': announcement,
            'page_title': 'Edit Announcement',
        }
    )
@login_required
@never_cache
@require_POST
def archive_announcement(request, id):

    if request.user.role != 'admin':

        return HttpResponseForbidden('Access denied.')

    with transaction.atomic():

        announcement = get_object_or_404(
            Announcement.objects.select_for_update(),
            id=id
        )

        if announcement.status == 'archived':

            messages.info(
                request,
                'Announcement is already archived.'
            )

        else:

            announcement.status = 'archived'

            announcement.save(
                update_fields=[
                    'status',
                    'updated_at'
                ]
            )

            Notification.objects.filter(
                category='announcement',
                event_key=f'announcement:{announcement.id}',
                is_read=False
            ).update(
                is_read=True,
                read_at=timezone.now()
            )

            messages.success(
                request,
                'Announcement archived successfully.'
            )

    return redirect(
        'announcement_detail',
        id=id
    )
@login_required
@never_cache
@require_POST
def publish_announcement(request, id):

    if request.user.role != 'admin':

        return HttpResponseForbidden('Access denied.')

    announcement = get_object_or_404(
        Announcement,
        id=id
    )

    try:

        count = publish_announcement_now(
            announcement_id=announcement.id,
            actor=request.user
        )

        if count:

            messages.success(
                request,
                f'Announcement published to {count} users.'
            )

        else:

            messages.info(
                request,
                'Announcement is already published.'
            )

    except ValidationError as error:

        messages.error(
            request,
            ' '.join(error.messages)
        )

    return redirect(
        'announcement_detail',
        id=id
    )
@login_required
@never_cache
@require_POST
def schedule_announcement(request, id):

    if request.user.role != 'admin':

        return HttpResponseForbidden('Access denied.')

    with transaction.atomic():

        announcement = get_object_or_404(
            Announcement.objects.select_for_update(),
            id=id
        )

        now = timezone.now()

        if announcement.status != 'draft':

            messages.error(
                request,
                'Only draft announcements can be scheduled.'
            )

        elif not announcement.publish_at:

            messages.error(
                request,
                'Please enter a scheduled publishing time.'
            )

        elif announcement.publish_at <= now:

            messages.error(
                request,
                'Publishing time must be in the future.'
            )

        elif (
            announcement.expires_at
            and announcement.expires_at <= announcement.publish_at
        ):

            messages.error(
                request,
                'Expiry must be after publishing time.'
            )

        elif not get_announcement_recipients(
            announcement
        ).exists():

            messages.error(
                request,
                'No active recipients are available.'
            )

        else:

            announcement.status = 'scheduled'

            announcement.save(
                update_fields=[
                    'status',
                    'updated_at',
                ]
            )

            messages.success(
                request,
                'Announcement scheduled successfully.'
            )

    return redirect(
        'announcement_detail',
        id=id
    )
@login_required
@never_cache
@require_POST
def cancel_scheduled_announcement(request, id):

    if request.user.role != 'admin':

        return HttpResponseForbidden('Access denied.')

    with transaction.atomic():

        announcement = get_object_or_404(
            Announcement.objects.select_for_update(),
            id=id
        )

        if announcement.status != 'scheduled':

            messages.error(
                request,
                'This announcement is not scheduled.'
            )

        else:

            announcement.status = 'draft'

            announcement.publish_at = None

            announcement.save(
                update_fields=[
                    'status',
                    'publish_at',
                    'updated_at',
                ]
            )

            messages.success(
                request,
                'Schedule cancelled. Announcement moved to drafts.'
            )

    return redirect(
        'announcement_detail',
        id=id
    )
@login_required
@never_cache
@require_GET
def my_announcements(request):

    now = timezone.now()

    records = AnnouncementRecipient.objects.filter(
        recipient=request.user,
        announcement__status='published',
        announcement__published_at__lte=now
    ).filter(
        Q(announcement__expires_at__isnull=True)
        |
        Q(announcement__expires_at__gt=now)
    ).select_related(
        'announcement',
        'announcement__created_by',
        'announcement__course'
    )

    total_count = records.count()

    unread_count = records.filter(
        is_read=False
    ).count()

    read_count = records.filter(
        is_read=True
    ).count()

    search = request.GET.get('search', '').strip()

    status = request.GET.get('status', '')

    priority = request.GET.get('priority', '')

    if search:

        records = records.filter(
            Q(announcement__title__icontains=search)
            |
            Q(announcement__message__icontains=search)
        )

    if status == 'read':

        records = records.filter(is_read=True)

    elif status == 'unread':

        records = records.filter(is_read=False)

    if priority in ['normal', 'important', 'urgent']:

        records = records.filter(
            announcement__priority=priority
        )

    records = records.order_by(
        '-announcement__published_at',
        '-id'
    )

    paginator = Paginator(records, 10)

    page_obj = paginator.get_page(
        request.GET.get('page')
    )

    filters = request.GET.copy()

    filters.pop('page', None)

    context = {
        'page_obj': page_obj,
        'total_count': total_count,
        'read_count': read_count,
        'unread_count': unread_count,
        'search': search,
        'status': status,
        'priority': priority,
        'filter_query': filters.urlencode(),
    }

    return render(
        request,
        'notifications/my_announcements.html',
        context
    )
@login_required
@never_cache
@require_http_methods(['GET', 'POST'])
def my_announcement_detail(request, id):

    now = timezone.now()

    records = AnnouncementRecipient.objects.filter(
        recipient=request.user,
        announcement_id=id,
        announcement__status='published',
        announcement__published_at__lte=now
    ).filter(
        Q(announcement__expires_at__isnull=True)
        |
        Q(announcement__expires_at__gt=now)
    )

    record = records.select_related(
        'announcement',
        'announcement__created_by',
        'announcement__course'
    ).first()

    if record is None:

        messages.warning(
            request,
            'This announcement is unavailable or has expired.'
        )

        return redirect('my_announcements')
    if request.method == 'POST':

        with transaction.atomic():

            announcement = get_object_or_404(
                Announcement.objects.select_for_update(),
                id=id
            )

            if not announcement.is_visible:

                messages.error(
                    request,
                    'This announcement is no longer available.'
                )

                return redirect('my_announcements')

            record = get_object_or_404(
                AnnouncementRecipient.objects.select_for_update(),
                announcement=announcement,
                recipient=request.user
            )

            read_time = timezone.now()

            if not record.is_read:

                record.is_read = True

                record.read_at = read_time

                record.save(
                    update_fields=[
                        'is_read',
                        'read_at'
                    ]
                )

            Notification.objects.filter(
                recipient=request.user,
                event_key=f'announcement:{announcement.id}',
                category='announcement',
                is_read=False
            ).update(
                is_read=True,
                read_at=read_time
            )

        return redirect(
            'my_announcement_detail',
            id=id
        )

    return render(
        request,
        'notifications/my_announcement_detail.html',
        {
            'record': record,
            'announcement': record.announcement,
        }
    )