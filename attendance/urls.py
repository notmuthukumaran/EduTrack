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

]