from django.urls import path
from . import views


urlpatterns = [

    path(
        'student/',
        views.student_attendance,
        name='student_attendance'
    ),

    path(
        'verify-location/',
        views.verify_student_location,
        name='verify_student_location'
    ),

]