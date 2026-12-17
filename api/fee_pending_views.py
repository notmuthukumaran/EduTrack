from decimal import Decimal

from django.db.models import Q
from django.shortcuts import get_object_or_404
from django.utils import timezone
from django.views.decorators.cache import never_cache

from rest_framework import status
from rest_framework.decorators import (
    api_view,
    permission_classes,
)
from rest_framework.pagination import PageNumberPagination
from rest_framework.response import Response

from courses.models import Course
from fees.models import FeeAccount

from fees.utils import (
    get_fee_due_summary,
    get_installment_summary,
    get_installment_payment_details,
)

from .permissions import IsAdmin

from .fee_pending_serializers import (
    PendingFeeSerializer,
    PendingFeeSummarySerializer,
    AdminInstallmentTrackingSerializer,
)


DUE_STATUS_CHOICES = [

    {
        'value': 'Overdue',
        'label': 'Overdue',
    },

    {
        'value': 'Due Today',
        'label': 'Due Today',
    },

    {
        'value': 'Upcoming',
        'label': 'Upcoming — 7 Days',
    },

    {
        'value': 'Pending',
        'label': 'Pending',
    },

    {
        'value': 'No Schedule',
        'label': 'No Installment Schedule',
    },

]


class PendingFeePagination(PageNumberPagination):

    page_size = 10


# Pending Fees List

@never_cache
@api_view(['GET'])
@permission_classes([IsAdmin])
def pending_fees_api(request):

    search = request.query_params.get(
        'search',
        ''
    ).strip()

    due_status = request.query_params.get(
        'due_status',
        ''
    ).strip()

    course_value = request.query_params.get(
        'course_id',
        ''
    ).strip()


    # Validate status filter

    valid_statuses = [
        item['value']
        for item in DUE_STATUS_CHOICES
    ]

    if due_status and due_status not in valid_statuses:

        return Response(
            {
                'message': 'Invalid due status.'
            },
            status=status.HTTP_400_BAD_REQUEST
        )


    # Fee accounts

    accounts = FeeAccount.objects.select_related(

        'enrollment',

        'enrollment__student',

        'enrollment__student__user',

        'enrollment__course',

    ).order_by('id')


    # Search filter

    if search:

        accounts = accounts.filter(

            Q(
                enrollment__student__student_id__icontains=search
            )

            | Q(
                enrollment__student__user__first_name__icontains=search
            )

            | Q(
                enrollment__student__user__last_name__icontains=search
            )

            | Q(
                enrollment__course__course_name__icontains=search
            )

            | Q(
                enrollment__course__course_code__icontains=search
            )

        )


    # Course filter

    course_id = None

    if course_value:

        try:

            course_id = int(course_value)

        except (ValueError, TypeError):

            return Response(
                {
                    'message': 'Invalid course ID.'
                },
                status=status.HTTP_400_BAD_REQUEST
            )


        if not Course.objects.filter(
            id=course_id
        ).exists():

            return Response(
                {
                    'message': 'Course not found.'
                },
                status=status.HTTP_404_NOT_FOUND
            )


        accounts = accounts.filter(
            enrollment__course_id=course_id
        )


    # Financial totals

    total_pending_amount = Decimal('0.00')

    total_overdue_amount = Decimal('0.00')

    total_due_today_amount = Decimal('0.00')

    total_upcoming_amount = Decimal('0.00')

    pending_students = set()

    overdue_students = set()

    pending_accounts = 0

    results = []


    for account in accounts:

        balance = account.balance_amount


        # Exclude fully paid accounts

        if balance <= 0:

            continue


        due_summary = get_fee_due_summary(
            account
        )

        student_id = account.enrollment.student_id


        # Summary before due status filtering

        total_pending_amount += balance

        total_overdue_amount += due_summary[
            'overdue_amount'
        ]

        total_due_today_amount += due_summary[
            'due_today_amount'
        ]

        total_upcoming_amount += due_summary[
            'upcoming_amount'
        ]

        pending_students.add(student_id)

        pending_accounts += 1


        if due_summary['overdue_amount'] > 0:

            overdue_students.add(student_id)


        # Due status filter

        if due_status == 'Overdue':

            if due_summary['overdue_amount'] <= 0:

                continue


        elif due_status == 'Due Today':

            if due_summary['due_today_amount'] <= 0:

                continue


        elif due_status == 'Upcoming':

            if due_summary['upcoming_amount'] <= 0:

                continue


        elif due_status:

            if due_summary['status'] != due_status:

                continue


        results.append({

            'fee_account': account,

            'due_summary': due_summary,

        })


    # Priority sorting

    results.sort(

        key=lambda item: (

            -item['due_summary']['overdue_amount'],

            -item['due_summary']['due_today_amount'],

            -item['fee_account'].balance_amount,

            item['fee_account'].id,

        )

    )


    # Summary serializer

    summary = {

        'total_pending_amount': total_pending_amount,

        'total_overdue_amount': total_overdue_amount,

        'total_due_today_amount': total_due_today_amount,

        'total_upcoming_amount': total_upcoming_amount,

        'pending_students': len(pending_students),

        'overdue_students': len(overdue_students),

        'pending_accounts': pending_accounts,

    }


    # Pagination

    paginator = PendingFeePagination()

    page = paginator.paginate_queryset(
        results,
        request
    )


    # Course filter options

    courses = Course.objects.all().order_by(

        'course_name'

    ).values(

        'id',

        'course_code',

        'course_name',

    )


    return Response({

        'summary': PendingFeeSummarySerializer(
            summary
        ).data,

        'count': paginator.page.paginator.count,

        'next': paginator.get_next_link(),

        'previous': paginator.get_previous_link(),

        'results': PendingFeeSerializer(
            page,
            many=True
        ).data,

        'available_courses': list(courses),

        'due_status_choices': DUE_STATUS_CHOICES,

        'filters': {

            'search': search,

            'course_id': course_id,

            'due_status': due_status,

        },

        'today': timezone.localdate().isoformat(),

    })


# Individual Student Installment Tracking

@never_cache
@api_view(['GET'])
@permission_classes([IsAdmin])
def admin_installment_tracking_api(request, id):

    account = get_object_or_404(

        FeeAccount.objects.select_related(

            'enrollment',

            'enrollment__student',

            'enrollment__student__user',

            'enrollment__course',

        ),

        id=id,

    )


    data = {

        'fee_account': account,

        'installments': get_installment_payment_details(
            account
        ),

        'installment_summary': get_installment_summary(
            account
        ),

        'due_summary': get_fee_due_summary(
            account
        ),

    }


    serializer = AdminInstallmentTrackingSerializer(
        data
    )


    return Response({

        **serializer.data,

        'today': timezone.localdate().isoformat(),

    })