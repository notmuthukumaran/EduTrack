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
    path(
    '<int:id>/installments/',
    views.installment_list,
    name='installment_list'
),

path(
    '<int:id>/installments/add/',
    views.add_installment,
    name='add_installment'
),

path(
    'installments/edit/<int:id>/',
    views.edit_installment,
    name='edit_installment'
),
path(
    '<int:id>/payments/add/',
    views.record_payment,
    name='record_payment'
),

path(
    '<int:id>/payments/',
    views.payment_history,
    name='payment_history'
),
path(
    'payments/cancel/<int:id>/',
    views.cancel_payment,
    name='cancel_payment'
),

path(
    '<int:id>/audit-history/',
    views.fee_audit_history,
    name='fee_audit_history'
),
path(
    'payments/receipt/<int:id>/',
    views.fee_receipt,
    name='fee_receipt'
),
path(
    'student/my-fees/',
    views.student_fees,
    name='student_fees'
),

path(
    'student/view/<int:id>/',
    views.student_fee_detail,
    name='student_fee_detail'
),
path(
    'pending/',
    views.pending_fees,
    name='pending_fees'
),

path(
    '<int:id>/installment-tracking/',
    views.admin_installment_tracking,
    name='admin_installment_tracking'
),
path(
    'analytics/',
    views.fee_analytics,
    name='fee_analytics'
),

path(
    'analytics/export/',
    views.export_fee_analytics,
    name='export_fee_analytics'
),
]