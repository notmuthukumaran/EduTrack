from django.urls import path
from . import views


urlpatterns = [

    path(
        '',
        views.notification_list,
        name='notification_list'
    ),

    path(
        'feed/',
        views.notification_feed,
        name='notification_feed'
    ),

    path(
        'read/<int:id>/',
        views.notification_mark_read,
        name='notification_mark_read'
    ),

    path(
        'read-all/',
        views.notification_mark_all_read,
        name='notification_mark_all_read'
    ),
    path(
    'announcements/manage/',
    views.announcement_list,
    name='announcement_list'
),

path(
    'announcements/create/',
    views.create_announcement,
    name='create_announcement'
),

path(
    'announcements/view/<int:id>/',
    views.announcement_detail,
    name='announcement_detail'
),

path(
    'announcements/edit/<int:id>/',
    views.edit_announcement,
    name='edit_announcement'
),

path(
    'announcements/archive/<int:id>/',
    views.archive_announcement,
    name='archive_announcement'
),
path(
    'announcements/publish/<int:id>/',
    views.publish_announcement,
    name='publish_announcement'
),

path(
    'announcements/schedule/<int:id>/',
    views.schedule_announcement,
    name='schedule_announcement'
),

path(
    'announcements/cancel-schedule/<int:id>/',
    views.cancel_scheduled_announcement,
    name='cancel_scheduled_announcement'
),
path(
    'announcements/my/',
    views.my_announcements,
    name='my_announcements'
),

path(
    'announcements/my/<int:id>/',
    views.my_announcement_detail,
    name='my_announcement_detail'
),

]