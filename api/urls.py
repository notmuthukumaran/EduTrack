from django.urls import path
from .dashboard import dashboard_api
from . import views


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

]