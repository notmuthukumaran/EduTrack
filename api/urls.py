from django.urls import path
from .dashboard import dashboard_api
from . import views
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

]