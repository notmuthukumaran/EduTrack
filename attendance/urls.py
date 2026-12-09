from django.urls import path
from . import views


urlpatterns = [

    path(
        'student/',
        views.student_attendance,
        name='student_attendance'
    ),

    path(
        'verify-location/',
        views.verify_student_location,
        name='verify_student_location'
    ),

    path(
        'qr/',
        views.attendance_qr,
        name='attendance_qr'
    ),

    path(
        'qr/generate/',
        views.get_attendance_qr,
        name='get_attendance_qr'
    ),
    path(
    'check-in/',
    views.attendance_check_in,
    name='attendance_check_in'
    ),
    path(
    'check-out/',
    views.attendance_check_out,
    name='attendance_check_out'
    ),
    path(
    'lunch-out/',
    views.lunch_out,
    name='lunch_out'
    ),

    path(
    'lunch-return/',
    views.lunch_return,
    name='lunch_return'
    ),
    path(
    'manage/',
    views.admin_attendance_list,
    name='admin_attendance_list'
    ),
    path(
    'manage/add/',
    views.admin_add_attendance,
    name='admin_add_attendance'
),

path(
    'manage/edit/<int:id>/',
    views.admin_edit_attendance,
    name='admin_edit_attendance'
),

path(
    'manage/history/<int:id>/',
    views.admin_attendance_history,
    name='admin_attendance_history'
),
path(
    'student/history/',
    views.student_attendance_history,
    name='student_attendance_history'
),
path(
    'manage/analytics/',
    views.admin_attendance_analytics,
    name='admin_attendance_analytics'
),

]