from django.urls import path
from . import views


urlpatterns = [

    path(
        'manage/',
        views.learning_material_list,
        name='learning_material_list'
    ),

    path(
        'manage/add/',
        views.add_learning_material,
        name='add_learning_material'
    ),

    path(
        'manage/edit/<int:id>/',
        views.edit_learning_material,
        name='edit_learning_material'
    ),

    path(
        'manage/status/<int:id>/',
        views.change_learning_material_status,
        name='change_learning_material_status'
    ),

    path(
        'student/materials/',
        views.student_learning_materials,
        name='student_learning_materials'
    ),
    path(
    'progress/manage/',
    views.learning_progress_list,
    name='learning_progress_list'
),

path(
    'progress/manage/<int:enrollment_id>/',
    views.learning_progress_detail,
    name='learning_progress_detail'
),

path(
    'progress/update/<int:enrollment_id>/<int:topic_id>/',
    views.update_topic_progress,
    name='update_topic_progress'
),

path(
    'student/progress/',
    views.student_learning_progress,
    name='student_learning_progress'
),

path(
    'student/progress/<int:enrollment_id>/',
    views.student_course_progress,
    name='student_course_progress'
),

]