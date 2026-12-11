from django.urls import path
from . import views


urlpatterns = [

    # Student Leave Management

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

    # Admin Leave Management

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

]