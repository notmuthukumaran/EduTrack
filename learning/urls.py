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

]