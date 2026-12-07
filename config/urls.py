from django.contrib import admin
from django.urls import path, include


urlpatterns = [

    path('admin/', admin.site.urls),

    path('students/', include('students.urls')),

    path('trainers/', include('trainers.urls')),

    path('courses/', include('courses.urls')),

    path('', include('accounts.urls')),

]