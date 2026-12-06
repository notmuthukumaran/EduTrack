from django.urls import path
from . import views

urlpatterns = [

    path('', views.student_list, name='student_list'),

    path('add/', views.add_student, name='add_student'),

    path('view/<int:id>/', views.student_detail,
         name='student_detail'),

    path('edit/<int:id>/', views.edit_student,
         name='edit_student'),

    path('deactivate/<int:id>/', views.deactivate_student,
         name='deactivate_student'),

    path('activate/<int:id>/', views.activate_student,
         name='activate_student'),
    path('profile/', views.student_profile, name='student_profile'),
]