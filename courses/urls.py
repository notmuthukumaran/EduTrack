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

]