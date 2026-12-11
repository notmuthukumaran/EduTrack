from .models import LeaveAuditLog
import calendar

from datetime import date
from django.db.models import Q, Count
from django.utils import timezone

from students.models import Student
from .models import LeaveApplication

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
def get_leave_analytics_filters(request):

    today = timezone.localdate()

    try:

        year = int(
            request.GET.get('year', today.year)
        )

        if not 1900 <= year <= 9998:

            year = today.year

    except (ValueError, TypeError):

        year = today.year

    try:

        month = int(
            request.GET.get('month', 0)
        )

        if not 0 <= month <= 12:

            month = 0

    except (ValueError, TypeError):

        month = 0

    search = request.GET.get(
        'search', ''
    ).strip()

    return year, month, search


def get_leave_analytics(year, month=0, search=''):

    students = Student.objects.select_related(
        'user'
    ).all()

    if search:

        students = students.filter(

            Q(student_id__icontains=search) |

            Q(user__first_name__icontains=search) |

            Q(user__last_name__icontains=search)

        )

    students = students.order_by('student_id')

    if month:

        period_start = date(year, month, 1)

        period_end = date(
            year,
            month,
            calendar.monthrange(year, month)[1]
        )

    else:

        period_start = date(year, 1, 1)

        period_end = date(year, 12, 31)

    leaves = LeaveApplication.objects.filter(

        student__in=students,

        start_date__lte=period_end,

        end_date__gte=period_start

    )

    summary = leaves.aggregate(

        total=Count('id'),

        pending=Count(
            'id',
            filter=Q(status='pending')
        ),

        approved=Count(
            'id',
            filter=Q(status='approved')
        ),

        rejected=Count(
            'id',
            filter=Q(status='rejected')
        ),

        cancelled=Count(
            'id',
            filter=Q(status='cancelled')
        )

    )

    approved_days = 0

    approved_leaves = leaves.filter(
        status='approved'
    )

    for leave in approved_leaves:

        start = max(
            leave.start_date,
            period_start
        )

        end = min(
            leave.end_date,
            period_end
        )

        approved_days += (
            end - start
        ).days + 1

    reviewed_count = (
        summary['approved'] +
        summary['rejected']
    )

    approval_percentage = (

        round(
            summary['approved'] /
            reviewed_count * 100,
            2
        )

        if reviewed_count else 0

    )

    leave_type_report = []

    for value, label in LeaveApplication.LEAVE_TYPES:

        leave_type_report.append({

            'type': label,

            'count': leaves.filter(
                leave_type=value
            ).count()

        })

    monthly_report = []

    yearly_applications = (
        LeaveApplication.objects.filter(

            student__in=students,

            applied_at__year=year

        )
    )

    for month_number in range(1, 13):

        monthly_leaves = yearly_applications.filter(
            applied_at__month=month_number
        )

        monthly_report.append({

            'month': calendar.month_abbr[
                month_number
            ],

            'total': monthly_leaves.count(),

            'approved': monthly_leaves.filter(
                status='approved'
            ).count(),

            'rejected': monthly_leaves.filter(
                status='rejected'
            ).count()

        })

    student_report = []

    for student in students:

        student_leaves = leaves.filter(
            student=student
        )

        student_approved_days = 0

        for leave in student_leaves.filter(
            status='approved'
        ):

            start = max(
                leave.start_date,
                period_start
            )

            end = min(
                leave.end_date,
                period_end
            )

            student_approved_days += (
                end - start
            ).days + 1

        student_report.append({

            'student_id': student.student_id,

            'student_name': (
                student.user.get_full_name()
                or student.user.username
            ),

            'total': student_leaves.count(),

            'pending': student_leaves.filter(
                status='pending'
            ).count(),

            'approved': student_leaves.filter(
                status='approved'
            ).count(),

            'rejected': student_leaves.filter(
                status='rejected'
            ).count(),

            'cancelled': student_leaves.filter(
                status='cancelled'
            ).count(),

            'approved_days': student_approved_days

        })

    return {

        'summary': summary,

        'approved_days': approved_days,

        'approval_percentage': approval_percentage,

        'leave_type_report': leave_type_report,

        'monthly_report': monthly_report,

        'student_report': student_report,

        'period_start': period_start,

        'period_end': period_end,

        'total_students': students.count()

    }