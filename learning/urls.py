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
path(
    'tasks/manage/',
    views.practical_task_list,
    name='practical_task_list'
),

path(
    'tasks/assign/<int:enrollment_id>/',
    views.assign_practical_task,
    name='assign_practical_task'
),

path(
    'tasks/manage/<int:id>/',
    views.practical_task_detail,
    name='practical_task_detail'
),

path(
    'tasks/review/<int:id>/',
    views.review_practical_task,
    name='review_practical_task'
),

path(
    'student/tasks/',
    views.student_practical_tasks,
    name='student_practical_tasks'
),

path(
    'student/tasks/<int:id>/',
    views.student_practical_task_detail,
    name='student_practical_task_detail'
),

path(
    'student/tasks/submit/<int:id>/',
    views.submit_practical_task,
    name='submit_practical_task'
),

]