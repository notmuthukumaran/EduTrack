from django.urls import path
from . import views


urlpatterns = [

    path(
        'student/apply/',
        views.apply_leave,
        name='apply_leave'
    ),

    path(
        'student/history/',
        views.student_leave_history,
        name='student_leave_history'
    ),

    path(
        'student/view/<int:id>/',
        views.student_leave_detail,
        name='student_leave_detail'
    ),

    path(
        'student/cancel/<int:id>/',
        views.student_cancel_leave,
        name='student_cancel_leave'
    ),

    path(
        'manage/',
        views.admin_leave_list,
        name='admin_leave_list'
    ),

    path(
        'manage/view/<int:id>/',
        views.admin_leave_detail,
        name='admin_leave_detail'
    ),

    path(
        'manage/review/<int:id>/',
        views.review_leave,
        name='review_leave'
    ),

    path(
        'manage/cancel/<int:id>/',
        views.admin_cancel_leave,
        name='admin_cancel_leave'
    ),

    path(
        'manage/audit-history/<int:id>/',
        views.admin_leave_audit_history,
        name='admin_leave_audit_history'
    ),
    path(
    'manage/analytics/',
    views.leave_analytics,
    name='leave_analytics'
),

path(
    'manage/analytics/export/',
    views.export_leave_analytics,
    name='export_leave_analytics'
),

]