from django.contrib import admin
from django.urls import path, include, re_path
from django.conf import settings
from django.conf.urls.static import static

from institute_settings.private_views import (
    private_media_view,
)

from .frontend_views import react_frontend


# ==================================================
# Backend URLs
# ==================================================

urlpatterns = [

    path(
        'api/',
        include('api.urls')
    ),

    path(
        'private-media/<path:file_path>',
        private_media_view,
        name='private_media'
    ),

]


# ==================================================
# React Production URLs
# ==================================================

if settings.SERVE_REACT:

    urlpatterns += [

        path(
            'django-admin/',
            admin.site.urls
        ),

        path(
            '',
            react_frontend,
            name='frontend_home'
        ),

        path(
            'login/',
            react_frontend,
            name='login'
        ),

        re_path(

            r'^(?P<route>(?:admin|trainer|student)(?:/.*)?)$',

            react_frontend,

            name='frontend_portal'

        ),

    ]


# ==================================================
# Legacy Django Development URLs
# ==================================================

else:

    urlpatterns += [

        path('admin/', admin.site.urls),

        path('', include('accounts.urls')),

        path('students/', include('students.urls')),

        path('trainers/', include('trainers.urls')),

        path('courses/', include('courses.urls')),

        path('attendance/', include('attendance.urls')),

        path('fees/', include('fees.urls')),

        path('leaves/', include('leaves.urls')),

        path('notifications/', include('notifications.urls')),

        path('learning/', include('learning.urls')),

        path('reports/', include('reports.urls')),

    ]


# ==================================================
# Development Media Files
# ==================================================

if settings.DEBUG:

    urlpatterns += static(

        settings.MEDIA_URL,

        document_root=settings.MEDIA_ROOT

    )