from django.urls import path
from . import views


urlpatterns = [

    path('', views.trainer_list, name='trainer_list'),

    path('add/', views.add_trainer, name='add_trainer'),

    path('view/<int:id>/', views.trainer_detail,
         name='trainer_detail'),

    path('edit/<int:id>/', views.edit_trainer,
         name='edit_trainer'),

    path('deactivate/<int:id>/', views.deactivate_trainer,
         name='deactivate_trainer'),

    path('activate/<int:id>/', views.activate_trainer,
         name='activate_trainer'),

    path('profile/', views.trainer_profile,
         name='trainer_profile'),

]