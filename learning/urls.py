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
path(
    'presentations/',
    views.presentation_list,
    name='presentation_list'
),

path(
    'presentations/schedule/<int:enrollment_id>/',
    views.schedule_presentation,
    name='schedule_presentation'
),

path(
    'presentations/view/<int:id>/',
    views.presentation_detail,
    name='presentation_detail'
),

path(
    'presentations/evaluate/<int:id>/',
    views.evaluate_presentation,
    name='evaluate_presentation'
),

path(
    'presentations/status/<int:id>/',
    views.change_presentation_status,
    name='change_presentation_status'
),
path(
    'dashboard/admin/',
    views.admin_learning_dashboard,
    name='admin_learning_dashboard'
),

path(
    'dashboard/trainer/',
    views.trainer_learning_dashboard,
    name='trainer_learning_dashboard'
),

path(
    'dashboard/student/',
    views.student_learning_dashboard,
    name='student_learning_dashboard'
),
path(
    'analytics/',
    views.learning_analytics,
    name='learning_analytics'
),

path(
    'analytics/export/',
    views.export_learning_analytics,
    name='export_learning_analytics'
),

path(
    'audit-history/',
    views.learning_audit_history,
    name='learning_audit_history'
),
path(
    'presentations/submit/<int:id>/',
    views.submit_presentation,
    name='submit_presentation'
),

]