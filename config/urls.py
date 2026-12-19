
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

from institute_settings.private_views import (
    private_media_view,
)


urlpatterns = [

    path('admin/', admin.site.urls),

    path(
        'private-media/<path:file_path>',
        private_media_view,
        name='private_media'
    ),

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

    path('api/', include('api.urls')),

]


if settings.DEBUG:

    urlpatterns += static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT
    )
