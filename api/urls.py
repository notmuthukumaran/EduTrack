from django.urls import path
from .dashboard import dashboard_api
from . import views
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

]