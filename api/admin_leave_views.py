from django.db import transaction
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404
from django.utils import timezone
from django.views.decorators.cache import never_cache

from rest_framework.decorators import (
    api_view,
    permission_classes,
)
from rest_framework.response import Response
from rest_framework.pagination import PageNumberPagination

from students.models import Student
from attendance.models import Attendance

from leaves.models import (
    LeaveApplication,
    LeaveAuditLog,
)

from leaves.forms import (
    LeaveReviewForm,
    LeaveCancellationForm,
)

from leaves.utils import (
    leave_snapshot,
    create_leave_audit_log,
)

from leaves.attendance_utils import (
    sync_approved_leave_attendance,
    reverse_leave_attendance,
)

from notifications.utils import create_notification

from .permissions import IsAdmin

from .leave_serializers import (
    LeaveApplicationSerializer,
    LeaveAuditLogSerializer,
    LeaveSummarySerializer,
)


# ==================================================
# ADMIN LEAVE LIST
# ==================================================

@never_cache
@api_view(['GET'])
@permission_classes([IsAdmin])
def admin_leave_list_api(request):

    leaves = LeaveApplication.objects.select_related(
        'student',
        'student__user',
        'reviewed_by',
        'cancelled_by'
    )

    search = request.query_params.get(
        'search', ''
    ).strip()

    selected_status = request.query_params.get(
        'status', ''
    )

    selected_type = request.query_params.get(
        'leave_type', ''
    )

    if search:

        leaves = leaves.filter(

            Q(student__student_id__icontains=search) |

            Q(student__user__first_name__icontains=search) |

            Q(student__user__last_name__icontains=search)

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
        ),

    )

    if selected_status:

        if selected_status not in dict(
            LeaveApplication.STATUS_CHOICES
        ):

            return Response(
                {'message': 'Invalid leave status.'},
                status=400
            )

        leaves = leaves.filter(
            status=selected_status
        )

    if selected_type:

        if selected_type not in dict(
            LeaveApplication.LEAVE_TYPES
        ):

            return Response(
                {'message': 'Invalid leave type.'},
                status=400
            )

        leaves = leaves.filter(
            leave_type=selected_type
        )

    leaves = leaves.order_by(
        '-applied_at',
        '-id'
    )

    paginator = PageNumberPagination()

    paginator.page_size = 10

    page = paginator.paginate_queryset(
        leaves,
        request
    )

    return Response({

        'summary': LeaveSummarySerializer(
            summary
        ).data,

        'count': paginator.page.paginator.count,

        'next': paginator.get_next_link(),

        'previous': paginator.get_previous_link(),

        'results': LeaveApplicationSerializer(
            page,
            many=True
        ).data,

        'status_choices': [

            {'value': value, 'label': label}

            for value, label
            in LeaveApplication.STATUS_CHOICES

        ],

        'leave_types': [

            {'value': value, 'label': label}

            for value, label
            in LeaveApplication.LEAVE_TYPES

        ],

        'filters': {

            'search': search,

            'status': selected_status,

            'leave_type': selected_type,

        },

        'today': timezone.localdate(),

    })


# ==================================================
# ADMIN LEAVE DETAILS
# ==================================================

@never_cache
@api_view(['GET'])
@permission_classes([IsAdmin])
def admin_leave_detail_api(request, id):

    leave = get_object_or_404(

        LeaveApplication.objects.select_related(
            'student',
            'student__user',
            'reviewed_by',
            'cancelled_by'
        ),

        id=id
    )

    return Response({

        'leave': LeaveApplicationSerializer(
            leave
        ).data,

        'today': timezone.localdate(),

    })


# ==================================================
# ADMIN APPROVAL AND REJECTION
# ==================================================

@never_cache
@api_view(['POST'])
@permission_classes([IsAdmin])
def admin_review_leave_api(request, id):

    with transaction.atomic():

        application = get_object_or_404(
            LeaveApplication,
            id=id
        )

        student = get_object_or_404(
            Student.objects.select_for_update(),
            id=application.student_id
        )

        leave = get_object_or_404(
            LeaveApplication.objects.select_for_update(),
            id=id,
            student=student
        )

        # Prevent duplicate review

        if leave.status != 'pending':

            return Response(
                {
                    'message': (
                        'This leave application '
                        'has already been processed.'
                    )
                },
                status=409
            )

        form = LeaveReviewForm(request.data)

        if not form.is_valid():

            return Response(
                {
                    'message': 'Please correct the errors.',
                    'errors': form.errors.get_json_data()
                },
                status=400
            )

        decision = form.cleaned_data['decision']

        admin_remarks = form.cleaned_data[
            'admin_remarks'
        ]

        # Approval validation

        if decision == 'approved':

            if student.status != 'active':

                return Response(
                    {
                        'message': (
                            'Leave cannot be approved '
                            'for an inactive student.'
                        )
                    },
                    status=400
                )

            overlapping_leave = (
                LeaveApplication.objects.filter(

                    student=student,

                    status='approved',

                    start_date__lte=leave.end_date,

                    end_date__gte=leave.start_date

                )
                .exclude(id=leave.id)
                .exists()
            )

            if overlapping_leave:

                return Response(
                    {
                        'message': (
                            'An approved leave already '
                            'exists for these dates.'
                        )
                    },
                    status=409
                )

            # Check existing attendance

            attendance_conflict = (
                Attendance.objects.filter(

                    student=student,

                    date__range=(
                        leave.start_date,
                        leave.end_date
                    )

                ).filter(

                    Q(status='present') |

                    Q(check_in__isnull=False) |

                    Q(check_out__isnull=False) |

                    Q(lunch_out__isnull=False) |

                    Q(lunch_in__isnull=False) |

                    Q(morning_session=True) |

                    Q(afternoon_session=True)

                ).exists()
            )

            if attendance_conflict:

                return Response(
                    {
                        'message': (
                            'Leave cannot be approved because '
                            'attendance has already been recorded '
                            'within the selected dates.'
                        )
                    },
                    status=409
                )

        previous_data = leave_snapshot(leave)

        leave.status = decision

        leave.reviewed_by = request.user

        leave.reviewed_at = timezone.now()

        leave.admin_remarks = admin_remarks

        leave.save(

            update_fields=[

                'status',

                'reviewed_by',

                'reviewed_at',

                'admin_remarks',

                'updated_at',

            ]

        )

        # Attendance synchronization

        updated_count = 0

        if decision == 'approved':

            updated_count = sync_approved_leave_attendance(
                leave=leave,
                user=request.user
            )

        # Audit history

        create_leave_audit_log(

            leave_application=leave,

            action=decision,

            user=request.user,

            previous_data=previous_data,

            updated_data=leave_snapshot(leave),

            remarks=admin_remarks

        )

        # Student notification

        start_date = leave.start_date.strftime(
            '%d %b %Y'
        )

        end_date = leave.end_date.strftime(
            '%d %b %Y'
        )

        notification_message = (

            f'Your leave application LV-{leave.id} '

            f'from {start_date} to {end_date} '

            f'has been {decision}.'

        )

        if decision == 'rejected':

            notification_message += (
                ' View details for administrator remarks.'
            )

        create_notification(

            recipient=student.user,

            sender=request.user,

            title=f'Leave {decision.title()}',

            message=notification_message,

            event_key=f'leave:{leave.id}:{decision}',

            category='leave',

            priority='important',

            target_url=f'/student/leaves/{leave.id}'

        )

        return Response({

            'message': (
                f'Leave application {decision} successfully.'
            ),

            'leave': LeaveApplicationSerializer(
                leave
            ).data,

            'attendance_updated_count': updated_count,

        })


# ==================================================
# ADMIN LEAVE CANCELLATION
# ==================================================

@never_cache
@api_view(['POST'])
@permission_classes([IsAdmin])
def admin_cancel_leave_api(request, id):

    with transaction.atomic():

        application = get_object_or_404(
            LeaveApplication,
            id=id
        )

        student = get_object_or_404(
            Student.objects.select_for_update(),
            id=application.student_id
        )

        leave = get_object_or_404(
            LeaveApplication.objects.select_for_update(),
            id=id,
            student=student
        )

        if leave.status not in [
            'pending',
            'approved'
        ]:

            return Response(
                {
                    'message': (
                        'This leave application '
                        'cannot be cancelled.'
                    )
                },
                status=409
            )

        if (

            leave.status == 'approved'

            and leave.start_date < timezone.localdate()

        ):

            return Response(
                {
                    'message': (
                        'Approved leave that has already '
                        'started on a past date cannot be cancelled.'
                    )
                },
                status=409
            )

        form = LeaveCancellationForm(
            request.data
        )

        if not form.is_valid():

            return Response(
                {
                    'message': 'Please correct the errors.',
                    'errors': form.errors.get_json_data()
                },
                status=400
            )

        previous_data = leave_snapshot(leave)

        was_approved = leave.status == 'approved'

        leave.status = 'cancelled'

        leave.cancelled_by = request.user

        leave.cancelled_at = timezone.now()

        leave.cancellation_reason = (
            form.cleaned_data['cancellation_reason']
        )

        leave.save(

            update_fields=[

                'status',

                'cancelled_by',

                'cancelled_at',

                'cancellation_reason',

                'updated_at',

            ]

        )

        # Restore attendance when eligible

        reversed_count = 0

        if was_approved:

            reversed_count = reverse_leave_attendance(
                leave,
                request.user
            )

        # Audit history

        create_leave_audit_log(

            leave_application=leave,

            action='cancelled',

            user=request.user,

            previous_data=previous_data,

            updated_data=leave_snapshot(leave),

            remarks=leave.cancellation_reason

        )

        # Student notification

        create_notification(

            recipient=student.user,

            sender=request.user,

            title='Leave Application Cancelled',

            message=(

                f'Your leave application LV-{leave.id} '

                f'has been cancelled by the administrator.'

            ),

            event_key=f'leave:{leave.id}:cancelled',

            category='leave',

            priority='important',

            target_url=f'/student/leaves/{leave.id}'

        )

        return Response({

            'message': (
                'Leave application cancelled successfully.'
            ),

            'leave': LeaveApplicationSerializer(
                leave
            ).data,

            'attendance_restored_count': reversed_count,

        })


# ==================================================
# ADMIN LEAVE AUDIT HISTORY
# ==================================================

@never_cache
@api_view(['GET'])
@permission_classes([IsAdmin])
def admin_leave_audit_api(request, id):

    leave = get_object_or_404(

        LeaveApplication.objects.select_related(

            'student',

            'student__user',

            'reviewed_by',

            'cancelled_by'

        ),

        id=id
    )

    audit_logs = LeaveAuditLog.objects.filter(

        leave_application=leave

    ).select_related(

        'performed_by'

    )

    action = request.query_params.get(
        'action', ''
    )

    if action:

        if action not in dict(
            LeaveAuditLog.ACTION_CHOICES
        ):

            return Response(
                {'message': 'Invalid audit action.'},
                status=400
            )

        audit_logs = audit_logs.filter(
            action=action
        )

    audit_logs = audit_logs.order_by(
        '-created_at',
        '-id'
    )

    paginator = PageNumberPagination()

    paginator.page_size = 10

    page = paginator.paginate_queryset(
        audit_logs,
        request
    )

    return Response({

        'leave': LeaveApplicationSerializer(
            leave
        ).data,

        'count': paginator.page.paginator.count,

        'next': paginator.get_next_link(),

        'previous': paginator.get_previous_link(),

        'results': LeaveAuditLogSerializer(
            page,
            many=True
        ).data,

        'action_choices': [

            {'value': value, 'label': label}

            for value, label
            in LeaveAuditLog.ACTION_CHOICES

        ],

    })