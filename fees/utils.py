from .models import FeeAuditLog
from decimal import Decimal
from django.db.models import Sum

def fee_account_snapshot(fee_account):

    return {

        'enrollment_id': fee_account.enrollment_id,

        'original_fee': str(fee_account.original_fee),

        'discount': str(fee_account.discount),

        'discount_reason': fee_account.discount_reason,

        'total_fee': str(fee_account.total_fee),

        'paid_amount': str(fee_account.paid_amount),

        'balance_amount': str(fee_account.balance_amount),

        'remarks': fee_account.remarks,

    }


def create_fee_audit_log(
    fee_account,
    action,
    user,
    previous_data=None,
    updated_data=None,
    reason=''
):

    return FeeAuditLog.objects.create(

        fee_account=fee_account,

        action=action,

        performed_by=user,

        previous_data=previous_data or {},

        updated_data=updated_data or {},

        reason=reason

    )
def installment_snapshot(installment):

    return {

        'installment_number':
            installment.installment_number,

        'amount':
            str(installment.amount),

        'due_date':
            installment.due_date.isoformat(),

        'remarks':
            installment.remarks,

    }


def get_installment_summary(fee_account):

    scheduled_amount = fee_account.installments.aggregate(
        total=Sum('amount')
    )['total'] or Decimal('0.00')

    unscheduled_amount = (
        fee_account.total_fee - scheduled_amount
    )

    return {

        'scheduled_amount': scheduled_amount,

        'unscheduled_amount': unscheduled_amount,

        'schedule_complete': unscheduled_amount == 0,

    }
def payment_snapshot(payment):

    return {

        'receipt_number':
            payment.receipt_number,

        'amount':
            str(payment.amount),

        'payment_date':
            payment.payment_date.isoformat(),

        'payment_method':
            payment.payment_method,

        'transaction_reference':
            payment.transaction_reference,

        'status':
            payment.status,

        'received_by':
            payment.received_by_id,

        'remarks':
            payment.remarks,

    }