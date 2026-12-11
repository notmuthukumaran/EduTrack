from .models import LeaveAuditLog


def leave_snapshot(leave):

    return {

        'student_id': leave.student_id,

        'leave_type': leave.leave_type,

        'start_date': leave.start_date.isoformat(),

        'end_date': leave.end_date.isoformat(),

        'total_days': leave.total_days,

        'reason': leave.reason,

        'status': leave.status,

        'reviewed_by': leave.reviewed_by_id,

        'reviewed_at': (
            leave.reviewed_at.isoformat()
            if leave.reviewed_at else None
        ),

        'admin_remarks': leave.admin_remarks,

        'cancelled_by': leave.cancelled_by_id,

        'cancelled_at': (
            leave.cancelled_at.isoformat()
            if leave.cancelled_at else None
        ),

        'cancellation_reason': leave.cancellation_reason,

    }


def create_leave_audit_log(

    leave_application,

    action,

    user,

    previous_data=None,

    updated_data=None,

    remarks=''

):

    return LeaveAuditLog.objects.create(

        leave_application=leave_application,

        action=action,

        performed_by=user,

        previous_data=previous_data or {},

        updated_data=updated_data or {},

        remarks=remarks

    )