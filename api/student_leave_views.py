from django.db import transaction, IntegrityError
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

from leaves.models import LeaveApplication

from leaves.forms import (
    LeaveApplicationForm,
    LeaveCancellationForm,
)

from leaves.utils import (
    leave_snapshot,
    create_leave_audit_log,
)

from notifications.utils import notify_admins

from .permissions import IsStudent

from .leave_serializers import (
    StudentLeaveSerializer,
    LeaveSummarySerializer,
)


# ==================================================
# STUDENT LEAVE LIST AND APPLICATION
# ==================================================

@never_cache
@api_view(['GET', 'POST'])
@permission_classes([IsStudent])
def student_leave_list_create_api(request):

    student = get_object_or_404(
        Student,
        user=request.user,
        status='active'
    )

    # ==============================================
    # SUBMIT LEAVE APPLICATION
    # ==============================================

    if request.method == 'POST':

        try:

            with transaction.atomic():

                student = get_object_or_404(
                    Student.objects.select_for_update(),
                    id=student.id,
                    status='active'
                )

                form = LeaveApplicationForm(
                    request.data,
                    student=student
                )

                if not form.is_valid():

                    return Response(
                        {
                            'message': 'Please correct the errors.',
                            'errors': form.errors.get_json_data()
                        },
                        status=400
                    )

                leave = form.save(commit=False)

                leave.student = student
                leave.status = 'pending'

                leave.save()

                create_leave_audit_log(
                    leave_application=leave,
                    action='applied',
                    user=request.user,
                    updated_data=leave_snapshot(leave),
                    remarks='Student submitted leave application'
                )

                notify_admins(
                    title='New Leave Application',

                    message=(
                        f'{student.user.get_full_name() or student.user.username} '
                        f'({student.student_id}) '
                        f'has submitted a leave application.'
                    ),

                    event_key=f'leave:{leave.id}:applied',

                    category='leave',

                    priority='important',

                    sender=request.user,

                    target_url=f'/admin/leaves/{leave.id}'
                )

                return Response(
                    {
                        'message': 'Leave application submitted successfully.',
                        'leave': StudentLeaveSerializer(leave).data
                    },
                    status=201
                )

        except IntegrityError:

            return Response(
                {
                    'message': (
                        'Unable to submit leave. '
                        'An overlapping application may already exist.'
                    )
                },
                status=409
            )

    # ==============================================
    # STUDENT LEAVE HISTORY
    # ==============================================

    leaves = LeaveApplication.objects.filter(
        student=student
    )

    selected_status = request.query_params.get(
        'status', ''
    )

    selected_type = request.query_params.get(
        'leave_type', ''
    )

    selected_year = request.query_params.get(
        'year', ''
    )

    years = [
        item.year
        for item in leaves.dates(
            'start_date',
            'year',
            order='DESC'
        )
    ]

    # Year filter

    if selected_year:

        try:

            year = int(selected_year)

            if not 1900 <= year <= 9998:
                raise ValueError

            leaves = leaves.filter(
                start_date__year=year
            )

        except (ValueError, TypeError):

            return Response(
                {'message': 'Invalid year.'},
                status=400
            )

    # Summary before status and type filters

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

    approved_days = sum(
        leave.total_days
        for leave in leaves.filter(
            status='approved'
        )
    )

    # Status filter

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

    # Leave type filter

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

        'student': {

            'id': student.id,

            'student_id': student.student_id,

            'full_name': (
                student.user.get_full_name()
                or student.user.username
            ),

        },

        'summary': LeaveSummarySerializer(
            summary
        ).data,

        'approved_days': approved_days,

        'count': paginator.page.paginator.count,

        'next': paginator.get_next_link(),

        'previous': paginator.get_previous_link(),

        'results': StudentLeaveSerializer(
            page,
            many=True
        ).data,

        'leave_types': [

            {'value': value, 'label': label}

            for value, label
            in LeaveApplication.LEAVE_TYPES

        ],

        'status_choices': [

            {'value': value, 'label': label}

            for value, label
            in LeaveApplication.STATUS_CHOICES

        ],

        'available_years': years,

        'filters': {

            'status': selected_status,

            'leave_type': selected_type,

            'year': selected_year,

        },

        'today': timezone.localdate(),

    })


# ==================================================
# STUDENT LEAVE DETAILS
# ==================================================

@never_cache
@api_view(['GET'])
@permission_classes([IsStudent])
def student_leave_detail_api(request, id):

    student = get_object_or_404(
        Student,
        user=request.user,
        status='active'
    )

    leave = get_object_or_404(
        LeaveApplication,
        id=id,
        student=student
    )

    return Response({

        'leave': StudentLeaveSerializer(
            leave
        ).data,

        'today': timezone.localdate(),

    })


# ==================================================
# STUDENT LEAVE CANCELLATION
# ==================================================

@never_cache
@api_view(['POST'])
@permission_classes([IsStudent])
def student_cancel_leave_api(request, id):

    with transaction.atomic():

        student = get_object_or_404(
            Student.objects.select_for_update(),
            user=request.user,
            status='active'
        )

        leave = get_object_or_404(
            LeaveApplication.objects.select_for_update(),
            id=id,
            student=student
        )

        if leave.status != 'pending':

            return Response(
                {
                    'message': (
                        'Only pending leave applications '
                        'can be cancelled.'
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
                'updated_at'
            ]
        )

        create_leave_audit_log(
            leave_application=leave,
            action='cancelled',
            user=request.user,
            previous_data=previous_data,
            updated_data=leave_snapshot(leave),
            remarks=leave.cancellation_reason
        )

        notify_admins(

            title='Leave Application Cancelled',

            message=(
                f'{student.user.get_full_name() or student.user.username} '
                f'({student.student_id}) cancelled '
                f'leave application LV-{leave.id}.'
            ),

            event_key=f'leave:{leave.id}:cancelled',

            category='leave',

            priority='normal',

            sender=request.user,

            target_url=f'/admin/leaves/{leave.id}'
        )

        return Response({

            'message': 'Leave application cancelled successfully.',

            'leave': StudentLeaveSerializer(
                leave
            ).data,

        })