from django.urls import path
from . import views


urlpatterns = [

    path('', views.course_list, name='course_list'),

    path('add/', views.add_course, name='add_course'),

    path('view/<int:id>/', views.course_detail,
         name='course_detail'),

    path('edit/<int:id>/', views.edit_course,
         name='edit_course'),

    path('deactivate/<int:id>/', views.deactivate_course,
         name='deactivate_course'),

    path('activate/<int:id>/', views.activate_course,
         name='activate_course'),

    path('<int:course_id>/topics/', views.topic_list,
         name='topic_list'),

    path('<int:course_id>/topics/add/', views.add_topic,
         name='add_topic'),

    path('topics/edit/<int:id>/', views.edit_topic,
         name='edit_topic'),
    path(
    '<int:course_id>/trainers/',
    views.course_trainers,
    name='course_trainers'
),

path(
    '<int:course_id>/trainers/assign/',
    views.assign_trainer,
    name='assign_trainer'
),

path(
    'trainers/remove/<int:id>/',
    views.remove_trainer,
    name='remove_trainer'
),
path(
    '<int:course_id>/students/',
    views.course_students,
    name='course_students'
),

path(
    '<int:course_id>/students/enroll/',
    views.enroll_student,
    name='enroll_student'
),

path(
    'enrollments/edit/<int:id>/',
    views.edit_enrollment,
    name='edit_enrollment'
),
path(
    'student/my-courses/',
    views.student_courses,
    name='student_courses'
),

path(
    'student/<int:course_id>/syllabus/',
    views.student_course_syllabus,
    name='student_course_syllabus'
),

path(
    'trainer/my-courses/',
    views.trainer_courses,
    name='trainer_courses'
),

path(
    'trainer/<int:course_id>/syllabus/',
    views.trainer_course_syllabus,
    name='trainer_course_syllabus'
),

path(
    'trainer/<int:course_id>/students/',
    views.trainer_course_students,
    name='trainer_course_students'
),

]