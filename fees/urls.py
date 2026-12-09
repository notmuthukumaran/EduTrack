from django.urls import path
from . import views


urlpatterns = [

    path(
        '',
        views.fee_enrollment_list,
        name='fee_enrollment_list'
    ),

    path(
        'configure/<int:enrollment_id>/',
        views.configure_fee,
        name='configure_fee'
    ),

    path(
        'view/<int:id>/',
        views.fee_account_detail,
        name='fee_account_detail'
    ),

    path(
        'edit/<int:id>/',
        views.edit_fee_account,
        name='edit_fee_account'
    ),

]