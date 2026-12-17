from decimal import Decimal

from django.views.decorators.cache import never_cache

from rest_framework.decorators import (
    api_view,
    permission_classes,
)
from django.shortcuts import get_object_or_404
from django.utils import timezone

from rest_framework.pagination import PageNumberPagination

from fees.utils import (
    get_installment_payment_details,
    get_fee_due_summary,
    get_installment_summary,
)

from rest_framework.response import Response

from rest_framework import status

from fees.models import FeeAccount

from .permissions import IsStudent

from .student_fee_serializers import (
    StudentFeeAccountSerializer,
    StudentFeePaymentSerializer,
    StudentInstallmentSerializer,
    StudentFeeDueSummarySerializer,
    StudentInstallmentSummarySerializer,
)


@never_cache
@api_view(['GET'])
@permission_classes([IsStudent])
def student_fee_list_api(request):

    student = getattr(
        request.user,
        'student_profile',
        None
    )

    if not student or student.status != 'active':

        return Response(

            {
                'message': 'Active student profile required.'
            },

            status=status.HTTP_403_FORBIDDEN

        )


    fee_accounts = FeeAccount.objects.filter(

        enrollment__student=student

    ).select_related(

        'enrollment',

        'enrollment__course',

    ).order_by(

        '-enrollment__enrollment_date',

        '-id',

    )


    total_original_fee = Decimal('0.00')

    total_discount = Decimal('0.00')

    total_payable = Decimal('0.00')

    total_paid = Decimal('0.00')

    total_outstanding = Decimal('0.00')

    paid_accounts = 0

    partially_paid_accounts = 0

    unpaid_accounts = 0


    for account in fee_accounts:

        total_original_fee += account.original_fee

        total_discount += account.discount

        total_payable += account.total_fee

        total_paid += account.paid_amount

        total_outstanding += account.balance_amount


        if account.payment_status == 'Paid':

            paid_accounts += 1


        elif account.payment_status == 'Partially Paid':

            partially_paid_accounts += 1


        else:

            unpaid_accounts += 1


    payment_percentage = (

        round(
            (total_paid / total_payable) * 100,
            2
        )

        if total_payable > 0

        else Decimal('100.00')
        if fee_accounts
        else Decimal('0.00')

    )


    serializer = StudentFeeAccountSerializer(

        fee_accounts,

        many=True

    )


    return Response({

        'student': {

            'id': student.id,

            'student_id': student.student_id,

            'full_name': (
                request.user.get_full_name()
                or request.user.username
            ),

        },

        'summary': {

            'total_fee_accounts': len(fee_accounts),

            'total_original_fee': str(total_original_fee),

            'total_discount': str(total_discount),

            'total_payable': str(total_payable),

            'total_paid': str(total_paid),

            'total_outstanding': str(total_outstanding),

            'payment_percentage': float(payment_percentage),

            'paid_accounts': paid_accounts,

            'partially_paid_accounts': partially_paid_accounts,

            'unpaid_accounts': unpaid_accounts,

        },

        'fee_accounts': serializer.data,

    })
@never_cache
@api_view(['GET'])
@permission_classes([IsStudent])
def student_fee_detail_api(request, id):

    student = getattr(
        request.user,
        'student_profile',
        None
    )

    if not student or student.status != 'active':

        return Response(

            {
                'message': 'Active student profile required.'
            },

            status=status.HTTP_403_FORBIDDEN

        )


    # Ownership validation

    fee_account = get_object_or_404(

        FeeAccount.objects.select_related(

            'enrollment',

            'enrollment__course',

        ),

        id=id,

        enrollment__student=student,

    )


    # Installment payment allocation

    installment_details = get_installment_payment_details(
        fee_account
    )


    # Installment schedule summary

    installment_summary = get_installment_summary(
        fee_account
    )


    # Overdue and upcoming fee summary

    due_summary = get_fee_due_summary(
        fee_account
    )


    # Payment history

    payments = fee_account.payments.all().order_by(

        '-payment_date',

        '-created_at',

        '-id',

    )


    # Payment status filter

    payment_status = request.query_params.get(
        'status',
        ''
    )


    if payment_status not in [
        '',
        'completed',
        'cancelled',
    ]:

        return Response(

            {
                'message': 'Invalid payment status.'
            },

            status=status.HTTP_400_BAD_REQUEST

        )


    if payment_status:

        payments = payments.filter(
            status=payment_status
        )


    # Pagination

    paginator = PageNumberPagination()

    paginator.page_size = 10

    page = paginator.paginate_queryset(

        payments,

        request

    )


    payment_serializer = StudentFeePaymentSerializer(

        page,

        many=True

    )


    # Fee account information

    account_serializer = StudentFeeAccountSerializer(
        fee_account
    )


    # Installment information

    installment_serializer = StudentInstallmentSerializer(

        installment_details,

        many=True

    )


    installment_summary_serializer = (
        StudentInstallmentSummarySerializer(
            installment_summary
        )
    )


    due_summary_serializer = (
        StudentFeeDueSummarySerializer(
            due_summary
        )
    )


    # Final response

    return Response({

        'student': {

            'id': student.id,

            'student_id': student.student_id,

            'full_name': (
                request.user.get_full_name()
                or request.user.username
            ),

        },

        'fee_account': account_serializer.data,

        'installments': installment_serializer.data,

        'installment_summary':
            installment_summary_serializer.data,

        'due_summary': due_summary_serializer.data,

        'today': timezone.localdate().isoformat(),

        'payments': {

            'count': paginator.page.paginator.count,

            'next': paginator.get_next_link(),

            'previous': paginator.get_previous_link(),

            'results': payment_serializer.data,

        },

        'payment_statuses': [

            {
                'value': 'completed',
                'label': 'Completed',
            },

            {
                'value': 'cancelled',
                'label': 'Cancelled',
            },

        ],

    })