from django.urls import path
from . import views


urlpatterns = [

    path('', views.trainer_list, name='trainer_list'),

    path('add/', views.add_trainer, name='add_trainer'),

]