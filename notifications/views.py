from django.shortcuts import (
    render,
    get_object_or_404
)

from django.contrib.auth.decorators import login_required

from django.http import JsonResponse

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