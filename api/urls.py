from django.urls import path
from .dashboard import dashboard_api
from . import views
from .fee_analytics_views import (
    fee_analytics_api,
    export_fee_analytics_api,
)
from .password_audit_views import password_audit_history_api

from .password_views import (
    change_password_api,
    reset_student_password_api,
    reset_trainer_password_api,
)
from . import report_views
from .settings_views import (
    institute_branding_api,
    institute_settings_api,
    institute_location_api,
)
from .announcement_views import (
    announcement_list_api,
    announcement_options_api,
    announcement_create_api,
    announcement_detail_api,
    announcement_action_api,
    my_announcements_api,
    my_announcement_detail_api,
)
from .notification_views import (
    notification_list_api,
    notification_preview_api,
    mark_notification_read_api,
    mark_all_notifications_read_api,
)
from .learning_analytics_views import (
    learning_analytics_api,
    export_learning_analytics_api,
    learning_audit_history_api,
)
from .learning_task_views import (
    practical_task_list_api,
    practical_task_options_api,
    assign_practical_task_api,
    practical_task_detail_api,
    submit_practical_task_api,
    review_practical_task_api,
)

from .learning_presentation_views import (
    presentation_list_api,
    schedule_presentation_api,
    presentation_detail_api,
    submit_presentation_api,
    evaluate_presentation_api,
    change_presentation_status_api,
)
from .learning_views import (
    learning_material_list_api,
    learning_material_options_api,
    create_learning_material_api,
    learning_material_detail_api,
    change_learning_material_status_api,
    learning_progress_list_api,
    learning_progress_detail_api,
    update_topic_progress_api,
    learning_dashboard_api,
)
from .leave_analytics_views import (
    leave_analytics_api,
    export_leave_analytics_api,
)
from .admin_leave_views import (
    admin_leave_list_api,
    admin_leave_detail_api,
    admin_review_leave_api,
    admin_cancel_leave_api,
    admin_leave_audit_api,
)
from .student_leave_views import (
    student_leave_list_create_api,
    student_leave_detail_api,
    student_cancel_leave_api,
)
from .fee_pending_views import (
    pending_fees_api,
    admin_installment_tracking_api,
)
from .attendance_views import (
    attendance_config_api,
    verify_attendance_gps_api,
    attendance_location_api,
    attendance_qr_api,
    verify_attendance_qr_api,
)
from .student_fee_views import (
    student_fee_list_api,
    student_fee_detail_api,
)
from .fee_payment_views import (
    fee_payment_list_create_api,
    cancel_fee_payment_api,
    fee_receipt_api,
    fee_audit_history_api,
)
from .fee_installment_views import (
    fee_installment_list_create_api,
    fee_installment_detail_api,
)
from .fee_account_views import (
    fee_enrollment_list_api,
    configure_fee_api,
    fee_account_detail_api,
)
from .admin_attendance_analytics_views import (
    admin_attendance_analytics_api
)
from .attendance_history_views import (
    student_attendance_history_api
)
from .admin_attendance_views import (
    admin_attendance_list_create_api,
    admin_attendance_detail_api,
    admin_attendance_corrections_api,
    available_attendance_students_api,
)
from .attendance_views import (
    attendance_lunch_out_api,
    attendance_lunch_return_api,
)
from .attendance_views import (
    student_today_attendance_api,
    attendance_check_in_api,
    attendance_check_out_api,
)
from .portal_course_views import (
    student_courses_api,
    student_course_detail_api,
    trainer_courses_api,
    trainer_course_detail_api,
)
from .enrollment_views import (
    course_enrollment_list_create_api,
    available_course_students_api,
    course_enrollment_detail_api,
)
from .course_trainer_views import (
    course_trainer_list_create_api,
    available_course_trainers_api,
    course_trainer_status_api,
)
from .topic_views import (
    course_topic_list_create_api,
    course_topic_detail_api,
    course_syllabus_api,
)
from .course_views import (
    course_list_create_api,
    course_detail_api,
    course_status_api,
)
from .trainer_views import (
    trainer_list_create_api,
    trainer_detail_api,
    trainer_status_api,
    trainer_profile_api,
)
from .student_views import (
    student_list_create_api,
    student_detail_api,
    student_status_api,
    student_profile_api,
)


urlpatterns = [

    path(
        '',
        views.api_status,
        name='api_status'
    ),

    path(
        'auth/csrf/',
        views.csrf_token_api,
        name='api_csrf'
    ),

    path(
        'auth/login/',
        views.login_api,
        name='api_login'
    ),

    path(
        'auth/logout/',
        views.logout_api,
        name='api_logout'
    ),

    path(
        'auth/me/',
        views.current_user_api,
        name='api_current_user'
    ),

    path(
        'auth/admin/',
        views.admin_access_api,
        name='api_admin_access'
    ),

    path(
        'auth/trainer/',
        views.trainer_access_api,
        name='api_trainer_access'
    ),

    path(
        'auth/student/',
        views.student_access_api,
        name='api_student_access'
    ),
    path(
    'dashboard/',
    dashboard_api,
    name='api_dashboard'

),
    # Student Management APIs

path(
    'students/',
    student_list_create_api,
    name='api_student_list_create'
),

path(
    'students/profile/',
    student_profile_api,
    name='api_student_profile'
),

path(
    'students/<int:id>/',
    student_detail_api,
    name='api_student_detail'
),

path(
    'students/<int:id>/status/',
    student_status_api,
    name='api_student_status'
),
# Trainer Management APIs

path(
    'trainers/',
    trainer_list_create_api,
    name='api_trainer_list_create'
),

path(
    'trainers/profile/',
    trainer_profile_api,
    name='api_trainer_profile'
),

path(
    'trainers/<int:id>/',
    trainer_detail_api,
    name='api_trainer_detail'
),

path(
    'trainers/<int:id>/status/',
    trainer_status_api,
    name='api_trainer_status'
),
# Course Management APIs

path(
    'courses/',
    course_list_create_api,
    name='api_course_list_create',
),

path(
    'courses/<int:id>/',
    course_detail_api,
    name='api_course_detail',
),

path(
    'courses/<int:id>/status/',
    course_status_api,
    name='api_course_status',
),
# Course Topic and Syllabus APIs

path(
    'courses/<int:course_id>/topics/',
    course_topic_list_create_api,
    name='api_course_topics',
),

path(
    'courses/<int:course_id>/topics/<int:topic_id>/',
    course_topic_detail_api,
    name='api_course_topic_detail',
),

path(
    'courses/<int:course_id>/syllabus/',
    course_syllabus_api,
    name='api_course_syllabus',
),
# Course Trainer Assignment APIs

path(
    'courses/<int:course_id>/trainers/',
    course_trainer_list_create_api,
    name='api_course_trainers',
),

path(
    'courses/<int:course_id>/trainers/available/',
    available_course_trainers_api,
    name='api_available_course_trainers',
),

path(
    'courses/<int:course_id>/trainers/<int:assignment_id>/status/',
    course_trainer_status_api,
    name='api_course_trainer_status',
),
# Student Enrollment APIs

path(
    'courses/<int:course_id>/enrollments/',
    course_enrollment_list_create_api,
    name='api_course_enrollments',
),

path(
    'courses/<int:course_id>/students/available/',
    available_course_students_api,
    name='api_available_course_students',
),

path(
    'courses/<int:course_id>/enrollments/<int:enrollment_id>/',
    course_enrollment_detail_api,
    name='api_course_enrollment_detail',
),
# Student Course Portal

path(
    'student/courses/',
    student_courses_api,
    name='api_student_courses',
),

path(
    'student/courses/<int:course_id>/',
    student_course_detail_api,
    name='api_student_course_detail',
),

# Trainer Course Portal

path(
    'trainer/courses/',
    trainer_courses_api,
    name='api_trainer_courses',
),

path(
    'trainer/courses/<int:course_id>/',
    trainer_course_detail_api,
    name='api_trainer_course_detail',
),
# Attendance Verification APIs

path(
    'attendance/config/',
    attendance_config_api,
    name='api_attendance_config'
),

path(
    'attendance/verify-gps/',
    verify_attendance_gps_api,
    name='api_attendance_verify_gps'
),

path(
    'attendance/location/',
    attendance_location_api,
    name='api_attendance_location'
),

path(
    'attendance/qr/',
    attendance_qr_api,
    name='api_attendance_qr'
),

path(
    'attendance/verify-qr/',
    verify_attendance_qr_api,
    name='api_attendance_verify_qr'
),
# Student Attendance APIs

path(
    'attendance/today/',
    student_today_attendance_api,
    name='api_student_today_attendance'
),

path(
    'attendance/check-in/',
    attendance_check_in_api,
    name='api_attendance_check_in'
),

path(
    'attendance/check-out/',
    attendance_check_out_api,
    name='api_attendance_check_out'
),
# Lunch Attendance APIs

path(
    'attendance/lunch-out/',
    attendance_lunch_out_api,
    name='api_attendance_lunch_out'
),

path(
    'attendance/lunch-return/',
    attendance_lunch_return_api,
    name='api_attendance_lunch_return'
),
# Admin Attendance Management APIs

path(
    'attendance/manage/',
    admin_attendance_list_create_api,
    name='api_admin_attendance_list_create'
),

path(
    'attendance/manage/students/available/',
    available_attendance_students_api,
    name='api_available_attendance_students'
),

path(
    'attendance/manage/<int:id>/',
    admin_attendance_detail_api,
    name='api_admin_attendance_detail'
),

path(
    'attendance/manage/<int:id>/corrections/',
    admin_attendance_corrections_api,
    name='api_admin_attendance_corrections'
),
path(
    'attendance/history/',
    student_attendance_history_api,
    name='api_student_attendance_history'
),
path(
    'attendance/analytics/',
    admin_attendance_analytics_api,
    name='api_admin_attendance_analytics'
),
# Fee Account Management

path(
    'fees/enrollments/',
    fee_enrollment_list_api,
    name='api_fee_enrollment_list'
),

path(
    'fees/enrollments/<int:enrollment_id>/configure/',
    configure_fee_api,
    name='api_configure_fee'
),

path(
    'fees/accounts/<int:id>/',
    fee_account_detail_api,
    name='api_fee_account_detail'
),
# Fee Installment Management

path(
    'fees/accounts/<int:id>/installments/',
    fee_installment_list_create_api,
    name='api_fee_installment_list_create'
),

path(
    'fees/installments/<int:installment_id>/',
    fee_installment_detail_api,
    name='api_fee_installment_detail'
),
# Fee Payment Management

path(
    'fees/accounts/<int:id>/payments/',
    fee_payment_list_create_api,
    name='api_fee_payment_list_create'
),

path(
    'fees/payments/<int:payment_id>/cancel/',
    cancel_fee_payment_api,
    name='api_cancel_fee_payment'
),

path(
    'fees/payments/<int:payment_id>/receipt/',
    fee_receipt_api,
    name='api_fee_receipt'
),

path(
    'fees/accounts/<int:id>/audit/',
    fee_audit_history_api,
    name='api_fee_audit_history'
),
path(
    'student/fees/',
    student_fee_list_api,
    name='student_fee_list_api'
),
path(
    'student/fees/<int:id>/',
    student_fee_detail_api,
    name='student_fee_detail_api'
),
path(
    'fees/analytics/',
    fee_analytics_api,
    name='fee_analytics_api'
),
path(
    'fees/pending/',
    pending_fees_api,
    name='pending_fees_api'
),

path(
    'fees/accounts/<int:id>/tracking/',
    admin_installment_tracking_api,
    name='admin_installment_tracking_api'
),
path(
    'fees/analytics/export/',
    export_fee_analytics_api,
    name='export_fee_analytics_api'
),
# Student Leave Management

path(
    'student/leaves/',
    student_leave_list_create_api,
    name='student_leave_list_create_api'
),

path(
    'student/leaves/<int:id>/',
    student_leave_detail_api,
    name='student_leave_detail_api'
),

path(
    'student/leaves/<int:id>/cancel/',
    student_cancel_leave_api,
    name='student_cancel_leave_api'
),
# Admin Leave Management

path(
    'leaves/',
    admin_leave_list_api,
    name='admin_leave_list_api'
),

path(
    'leaves/<int:id>/',
    admin_leave_detail_api,
    name='admin_leave_detail_api'
),

path(
    'leaves/<int:id>/review/',
    admin_review_leave_api,
    name='admin_review_leave_api'
),

path(
    'leaves/<int:id>/cancel/',
    admin_cancel_leave_api,
    name='admin_cancel_leave_api'
),

path(
    'leaves/<int:id>/audit/',
    admin_leave_audit_api,
    name='admin_leave_audit_api'
),
# Leave Analytics

path(
    'leaves/analytics/',
    leave_analytics_api,
    name='leave_analytics_api'
),

path(
    'leaves/analytics/export/',
    export_leave_analytics_api,
    name='export_leave_analytics_api'
),
# ==================================================
# LEARNING MANAGEMENT
# ==================================================

path(
    'learning/dashboard/',
    learning_dashboard_api,
    name='learning_dashboard_api'
),

path(
    'learning/materials/',
    learning_material_list_api,
    name='learning_material_list_api'
),

path(
    'learning/materials/options/',
    learning_material_options_api,
    name='learning_material_options_api'
),

path(
    'learning/materials/create/',
    create_learning_material_api,
    name='create_learning_material_api'
),

path(
    'learning/materials/<int:id>/',
    learning_material_detail_api,
    name='learning_material_detail_api'
),

path(
    'learning/materials/<int:id>/status/',
    change_learning_material_status_api,
    name='change_learning_material_status_api'
),

# Topic Progress

path(
    'learning/progress/',
    learning_progress_list_api,
    name='learning_progress_list_api'
),

path(
    'learning/progress/<int:enrollment_id>/',
    learning_progress_detail_api,
    name='learning_progress_detail_api'
),

path(
    'learning/progress/<int:enrollment_id>/topics/<int:topic_id>/',
    update_topic_progress_api,
    name='update_topic_progress_api'
),
# ==================================================
# PRACTICAL TASK MANAGEMENT
# ==================================================

path(
    'learning/tasks/',
    practical_task_list_api,
    name='practical_task_list_api'
),

path(
    'learning/tasks/options/',
    practical_task_options_api,
    name='practical_task_options_api'
),

path(
    'learning/tasks/assign/<int:enrollment_id>/',
    assign_practical_task_api,
    name='assign_practical_task_api'
),

path(
    'learning/tasks/<int:id>/',
    practical_task_detail_api,
    name='practical_task_detail_api'
),

path(
    'learning/tasks/<int:id>/submit/',
    submit_practical_task_api,
    name='submit_practical_task_api'
),

path(
    'learning/tasks/<int:id>/review/',
    review_practical_task_api,
    name='review_practical_task_api'
),

# ==================================================
# PRESENTATION MANAGEMENT
# ==================================================

path(
    'learning/presentations/',
    presentation_list_api,
    name='presentation_list_api'
),

path(
    'learning/presentations/schedule/<int:enrollment_id>/',
    schedule_presentation_api,
    name='schedule_presentation_api'
),

path(
    'learning/presentations/<int:id>/',
    presentation_detail_api,
    name='presentation_detail_api'
),

path(
    'learning/presentations/<int:id>/submit/',
    submit_presentation_api,
    name='submit_presentation_api'
),

path(
    'learning/presentations/<int:id>/evaluate/',
    evaluate_presentation_api,
    name='evaluate_presentation_api'
),

path(
    'learning/presentations/<int:id>/status/',
    change_presentation_status_api,
    name='change_presentation_status_api'
),
path(
    "learning/analytics/",
    learning_analytics_api,
    name="api_learning_analytics",
),

path(
    "learning/analytics/export/",
    export_learning_analytics_api,
    name="api_export_learning_analytics",
),

path(
    "learning/audit-history/",
    learning_audit_history_api,
    name="api_learning_audit_history",
),
path(
    "notifications/",
    notification_list_api,
    name="api_notification_list",
),

path(
    "notifications/preview/",
    notification_preview_api,
    name="api_notification_preview",
),

path(
    "notifications/<int:id>/read/",
    mark_notification_read_api,
    name="api_notification_read",
),

path(
    "notifications/read-all/",
    mark_all_notifications_read_api,
    name="api_notification_read_all",
),
# Announcement Management

path(
    "announcements/",
    announcement_list_api,
    name="api_announcement_list",
),

path(
    "announcements/options/",
    announcement_options_api,
    name="api_announcement_options",
),

path(
    "announcements/create/",
    announcement_create_api,
    name="api_announcement_create",
),

path(
    "announcements/<int:id>/",
    announcement_detail_api,
    name="api_announcement_detail",
),

path(
    "announcements/<int:id>/action/",
    announcement_action_api,
    name="api_announcement_action",
),

# Received Announcements

path(
    "announcements/mine/",
    my_announcements_api,
    name="api_my_announcements",
),

path(
    "announcements/mine/<int:id>/",
    my_announcement_detail_api,
    name="api_my_announcement_detail",
),
# Reports Management

path(
    'reports/dashboard/',
    report_views.reports_dashboard_api,
),

path(
    'reports/student-performance/',
    report_views.student_performance_api,
),

path(
    'reports/attendance-leave/',
    report_views.attendance_leave_report_api,
),

path(
    'reports/financial/',
    report_views.financial_report_api,
),

path(
    'reports/course-performance/',
    report_views.course_performance_api,
),

path(
    'reports/trainer-performance/',
    report_views.trainer_performance_api,
),

path(
    'reports/students/',
    report_views.consolidated_student_list_api,
),

path(
    'reports/students/<int:id>/',
    report_views.consolidated_student_report_api,
),
path(
    'reports/export/<str:report_type>/<str:file_format>/',
    report_views.export_report_api,
),

path(
    'reports/students/<int:id>/export/<str:file_format>/',
    report_views.export_consolidated_student_api,
),
# Institute Settings

path(
    'settings/branding/',
    institute_branding_api,
    name='api_institute_branding'
),

path(
    'settings/institute/',
    institute_settings_api,
    name='api_institute_settings'
),

path(
    'settings/location/',
    institute_location_api,
    name='api_institute_location'
),
    # Password Management APIs

    path(
        'auth/change-password/',
        change_password_api,
        name='api_change_password'
    ),
    # Password Audit History

path(
    'auth/password-audit/',
    password_audit_history_api,
    name='api_password_audit_history'
),

    path(
        'students/<int:id>/reset-password/',
        reset_student_password_api,
        name='api_reset_student_password'
    ),

    path(
        'trainers/<int:id>/reset-password/',
        reset_trainer_password_api,
        name='api_reset_trainer_password'
    ),
        # Password Audit History

    path(
        'auth/password-audit/',
        password_audit_history_api,
        name='api_password_audit_history'
    ),
]