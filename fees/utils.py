from .models import FeeAuditLog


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