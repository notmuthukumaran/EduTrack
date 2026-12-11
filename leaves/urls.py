from django.urls import path

from . import views


urlpatterns = [

    path(
        'student/apply/',
        views.apply_leave,
        name='apply_leave'
    ),

]