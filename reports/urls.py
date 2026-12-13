from django.urls import path

from . import views


urlpatterns = [

    path(
        '',
        views.reports_dashboard,
        name='reports_dashboard'
    ),

    path(
        'student-performance/',
        views.student_performance_report,
        name='student_performance_report'
    ),

    path(
        'attendance-leave/',
        views.attendance_leave_report,
        name='attendance_leave_report'
    ),

    path(
        'financial/',
        views.financial_report,
        name='financial_report'
    ),

    path(
        'course-performance/',
        views.course_performance_report,
        name='course_performance_report'
    ),

    path(
        'trainer-performance/',
        views.trainer_performance_report,
        name='trainer_performance_report'
    ),

    path(
        'students/',
        views.consolidated_student_list,
        name='consolidated_student_list'
    ),

    path(
        'students/<int:id>/',
        views.consolidated_student_report,
        name='consolidated_student_report'
    ),

    path(
        'export/<str:report_type>/<str:file_format>/',
        views.export_report,
        name='export_report'
    ),

    path(
        'students/<int:id>/export/<str:file_format>/',
        views.export_consolidated_student,
        name='export_consolidated_student'
    ),

]