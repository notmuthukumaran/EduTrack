from django.contrib import admin

from .models import (
    FeeAccount,
    FeeInstallment,
    FeePayment,
    FeeAuditLog
)


class ReadOnlyFeeAdmin(admin.ModelAdmin):

    def has_add_permission(self, request):

        return False

    def has_change_permission(self, request, obj=None):

        return False

    def has_delete_permission(self, request, obj=None):

        return False


@admin.register(FeeAccount)
class FeeAccountAdmin(ReadOnlyFeeAdmin):

    list_display = (

        'enrollment',

        'original_fee',

        'discount',

        'total_fee',

        'paid_amount',

        'balance_amount',

        'payment_status',

    )

    search_fields = (

        'enrollment__student__student_id',

        'enrollment__student__user__first_name',

        'enrollment__student__user__last_name',

        'enrollment__course__course_name',

    )


@admin.register(FeeInstallment)
class FeeInstallmentAdmin(ReadOnlyFeeAdmin):

    list_display = (

        'fee_account',

        'installment_number',

        'amount',

        'due_date',

    )

    list_filter = (

        'due_date',

    )

    ordering = [

        'due_date',

        'installment_number'

    ]


@admin.register(FeePayment)
class FeePaymentAdmin(ReadOnlyFeeAdmin):

    list_display = (

        'receipt_number',

        'fee_account',

        'amount',

        'payment_method',

        'payment_date',

        'status',

        'received_by',

    )

    search_fields = (

        'receipt_number',

        'transaction_reference',

        'fee_account__enrollment__student__student_id',

    )

    list_filter = (

        'payment_method',

        'status',

        'payment_date',

    )

    date_hierarchy = 'payment_date'


@admin.register(FeeAuditLog)
class FeeAuditLogAdmin(ReadOnlyFeeAdmin):

    list_display = (

        'fee_account',

        'action',

        'performed_by',

        'created_at',

    )

    list_filter = (

        'action',

        'created_at',

    )

    search_fields = (

        'fee_account__enrollment__student__student_id',

        'performed_by__username',

        'reason',

    )