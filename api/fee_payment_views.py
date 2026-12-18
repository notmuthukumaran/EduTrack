import uuid

from django.db import transaction, IntegrityError
from django.shortcuts import get_object_or_404
from django.utils import timezone
from django.views.decorators.cache import never_cache

from rest_framework.decorators import (
    api_view,
    permission_classes,
)
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.pagination import PageNumberPagination

from fees.models import (
    FeeAccount,
    FeePayment,
    FeeAuditLog,
)

from fees.forms import (
    FeePaymentForm,
    PaymentCancellationForm,
)

from fees.utils import (
    fee_account_snapshot,
    payment_snapshot,
    create_fee_audit_log,
    get_installment_summary,
    prepare_audit_rows,
    get_receipt_branding,
)

from .permissions import IsAdmin

from .fee_serializers import (
    FeeAccountSerializer,
    FeePaymentSerializer,
    FeeAuditLogSerializer,
)


# Payment History and Record Payment API

@never_cache
@api_view(['GET', 'POST'])
@permission_classes([IsAdmin])
def fee_payment_list_create_api(request, id):

    if request.method == 'GET':

        fee_account = get_object_or_404(
            FeeAccount.objects.select_related(
                'enrollment__student__user',
                'enrollment__course',
            ),
            id=id
        )

        payments = fee_account.payments.select_related(
            'received_by',
            'cancelled_by',
        ).all()

        payment_method = request.query_params.get(
            'payment_method', ''
        )

        payment_status = request.query_params.get(
            'payment_status', ''
        )

        if payment_method:

            if payment_method not in dict(
                FeePayment.PAYMENT_METHODS
            ):

                return Response(
                    {'message': 'Invalid payment method.'},
                    status=400
                )

            payments = payments.filter(
                payment_method=payment_method
            )

        if payment_status:

            if payment_status not in dict(
                FeePayment.STATUS_CHOICES
            ):

                return Response(
                    {'message': 'Invalid payment status.'},
                    status=400
                )

            payments = payments.filter(
                status=payment_status
            )

        payments = payments.order_by(
            '-payment_date',
            '-created_at',
            '-id'
        )

        paginator = PageNumberPagination()

        paginator.page_size = 10

        page = paginator.paginate_queryset(
            payments,
            request
        )

        response = paginator.get_paginated_response(
            FeePaymentSerializer(
                page,
                many=True
            ).data
        )

        response.data['fee_account'] = (
            FeeAccountSerializer(fee_account).data
        )

        response.data['payment_methods'] = [
            {'value': value, 'label': label}
            for value, label in FeePayment.PAYMENT_METHODS
        ]

        response.data['payment_statuses'] = [
            {'value': value, 'label': label}
            for value, label in FeePayment.STATUS_CHOICES
        ]

        summary = get_installment_summary(
            fee_account
        )

        response.data['can_record_payment'] = (
            fee_account.balance_amount > 0
            and (
                not fee_account.installments.exists()
                or summary['schedule_complete']
            )
        )

        response.data['today'] = timezone.localdate()

        return response

    # Validate submission token

    try:

        submission_token = uuid.UUID(
            str(request.data.get('submission_token', ''))
        )

    except (ValueError, TypeError, AttributeError):

        return Response(
            {'message': 'Invalid payment submission token.'},
            status=400
        )

    try:

        with transaction.atomic():

            fee_account = get_object_or_404(
                FeeAccount.objects.select_for_update(),
                id=id
            )

            if FeePayment.objects.filter(
                submission_token=submission_token
            ).exists():

                return Response(
                    {
                        'message': (
                            'This payment submission '
                            'has already been processed.'
                        )
                    },
                    status=409
                )

            if fee_account.balance_amount <= 0:

                return Response(
                    {
                        'message': (
                            'No outstanding fees available.'
                        )
                    },
                    status=400
                )

            if fee_account.installments.exists():

                summary = get_installment_summary(
                    fee_account
                )

                if not summary['schedule_complete']:

                    return Response(
                        {
                            'message': (
                                'Complete the installment '
                                'schedule before recording payments.'
                            )
                        },
                        status=400
                    )

            form_data = {

                'submission_token': str(
                    submission_token
                ),

                'amount': request.data.get(
                    'amount'
                ),

                'payment_date': request.data.get(
                    'payment_date'
                ),

                'payment_method': request.data.get(
                    'payment_method'
                ),

                'transaction_reference': request.data.get(
                    'transaction_reference', ''
                ),

                'remarks': request.data.get(
                    'remarks', ''
                ),

            }

            form = FeePaymentForm(
                form_data,
                fee_account=fee_account
            )

            if not form.is_valid():

                return Response(
                    form.errors.get_json_data(),
                    status=400
                )

            previous_data = fee_account_snapshot(
                fee_account
            )

            payment = form.save(commit=False)

            payment.fee_account = fee_account

            payment.received_by = request.user

            payment.status = 'completed'

            payment.submission_token = submission_token

            try:

                with transaction.atomic():

                    payment.save()

            except IntegrityError:

                if FeePayment.objects.filter(
                    submission_token=submission_token
                ).exists():

                    return Response(
                        {
                            'message': (
                                'This payment has '
                                'already been recorded.'
                            )
                        },
                        status=409
                    )

                raise

            create_fee_audit_log(
                fee_account=fee_account,
                action='payment_added',
                user=request.user,
                previous_data=previous_data,
                updated_data={
                    'payment': payment_snapshot(
                        payment
                    ),
                    'fee_account': fee_account_snapshot(
                        fee_account
                    ),
                },
                reason='Student fee payment recorded'
            )

            return Response(
                {
                    'message': 'Payment recorded successfully.',

                    'payment': FeePaymentSerializer(
                        payment
                    ).data,

                    'fee_account': FeeAccountSerializer(
                        fee_account
                    ).data,
                },
                status=201
            )

    except IntegrityError:

        return Response(
            {
                'message': (
                    'Unable to record payment because '
                    'of a database conflict.'
                )
            },
            status=409
        )


# Payment Cancellation API

@never_cache
@api_view(['GET', 'POST'])
@permission_classes([IsAdmin])
def cancel_fee_payment_api(request, payment_id):

    if request.method == 'GET':

        payment = get_object_or_404(
            FeePayment.objects.select_related(
                'fee_account__enrollment__student__user',
                'fee_account__enrollment__course',
                'received_by',
                'cancelled_by',
            ),
            id=payment_id
        )

        fee_account = payment.fee_account

        can_cancel = payment.status == 'completed'

        return Response({

            'payment': FeePaymentSerializer(
                payment
            ).data,

            'fee_account': FeeAccountSerializer(
                fee_account
            ).data,

            'can_cancel': can_cancel,

            'balance_after_cancellation': str(
                fee_account.balance_amount
                + payment.amount
                if can_cancel
                else fee_account.balance_amount
            ),

        })

    try:

        with transaction.atomic():

            existing_payment = get_object_or_404(
                FeePayment,
                id=payment_id
            )

            fee_account = get_object_or_404(
                FeeAccount.objects.select_for_update(),
                id=existing_payment.fee_account_id
            )

            payment = get_object_or_404(
                FeePayment.objects.select_for_update(),
                id=payment_id,
                fee_account=fee_account
            )

            if payment.status != 'completed':

                return Response(
                    {
                        'message': (
                            'This payment is already cancelled.'
                        )
                    },
                    status=409
                )

            form = PaymentCancellationForm({
                'reason': request.data.get('reason', '')
            })

            if not form.is_valid():

                return Response(
                    form.errors.get_json_data(),
                    status=400
                )

            previous_data = {

                'payment': payment_snapshot(
                    payment
                ),

                'fee_account': fee_account_snapshot(
                    fee_account
                ),

            }

            payment.status = 'cancelled'

            payment.cancelled_by = request.user

            payment.cancelled_at = timezone.now()

            payment.cancellation_reason = (
                form.cleaned_data['reason']
            )

            payment.save(
                update_fields=[
                    'status',
                    'cancelled_by',
                    'cancelled_at',
                    'cancellation_reason',
                ]
            )

            updated_data = {

                'payment': payment_snapshot(
                    payment
                ),

                'fee_account': fee_account_snapshot(
                    fee_account
                ),

            }

            create_fee_audit_log(
                fee_account=fee_account,
                action='payment_cancelled',
                user=request.user,
                previous_data=previous_data,
                updated_data=updated_data,
                reason=payment.cancellation_reason
            )

            return Response({

                'message': (
                    'Payment cancelled successfully. '
                    'Fee balance updated.'
                ),

                'payment': FeePaymentSerializer(
                    payment
                ).data,

                'fee_account': FeeAccountSerializer(
                    fee_account
                ).data,

            })

    except IntegrityError:

        return Response(
            {
                'message': (
                    'Unable to cancel payment because '
                    'of a database conflict.'
                )
            },
            status=409
        )


# Payment Receipt API

@never_cache
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def fee_receipt_api(request, payment_id):

    payments = FeePayment.objects.select_related(
        'fee_account__enrollment__student__user',
        'fee_account__enrollment__course',
        'received_by',
        'cancelled_by',
    )

    if not request.user.is_active:

        return Response(
            {'message': 'Account is inactive.'},
            status=403
        )

    if request.user.role == 'admin':

        payment = get_object_or_404(
            payments,
            id=payment_id
        )

    elif request.user.role == 'student':

        payment = get_object_or_404(
            payments,
            id=payment_id,
            fee_account__enrollment__student__user=request.user,
            fee_account__enrollment__student__status='active'
        )

    else:

        return Response(
            {'message': 'Permission denied.'},
            status=403
        )

    fee_account = payment.fee_account

    student = fee_account.enrollment.student

    course = fee_account.enrollment.course

    if request.user.role == 'admin':

        payment_data = FeePaymentSerializer(
            payment
        ).data

        account_data = FeeAccountSerializer(
            fee_account
        ).data

    else:

        payment_data = {

            'id': payment.id,

            'receipt_number': payment.receipt_number,

            'amount': str(payment.amount),

            'payment_date': payment.payment_date,

            'payment_method': payment.payment_method,

            'payment_method_display': (
                payment.get_payment_method_display()
            ),

            'transaction_reference': (
                payment.transaction_reference
            ),

            'status': payment.status,

            'status_display': (
                payment.get_status_display()
            ),

            'cancelled_at': payment.cancelled_at,

        }

        account_data = {

            'id': fee_account.id,

            'original_fee': str(
                fee_account.original_fee
            ),

            'discount': str(
                fee_account.discount
            ),

            'total_fee': str(
                fee_account.total_fee
            ),

            'paid_amount': str(
                fee_account.paid_amount
            ),

            'balance_amount': str(
                fee_account.balance_amount
            ),

            'payment_status': (
                fee_account.payment_status
            ),

        }

    branding = get_receipt_branding(request)

    return Response({

        'institute_name': branding['institute_name'],
        'branding': branding,

        'payment': payment_data,

        'fee_account': account_data,

        'student': {

            'id': student.id,

            'student_id': student.student_id,

            'full_name': (
                student.user.get_full_name()
                or student.user.username
            ),

        },

        'course': {

            'id': course.id,

            'course_code': course.course_code,

            'course_name': course.course_name,

        },

        'is_cancelled': payment.status == 'cancelled',

        'balance_type': 'current',

    })


# Financial Audit History API

@never_cache
@api_view(['GET'])
@permission_classes([IsAdmin])
def fee_audit_history_api(request, id):

    fee_account = get_object_or_404(
        FeeAccount.objects.select_related(
            'enrollment__student__user',
            'enrollment__course',
        ),
        id=id
    )

    selected_action = request.query_params.get(
        'action', ''
    )

    audit_logs = fee_account.audit_logs.select_related(
        'performed_by'
    ).all()

    if selected_action:

        if selected_action not in dict(
            FeeAuditLog.ACTION_CHOICES
        ):

            return Response(
                {'message': 'Invalid audit action.'},
                status=400
            )

        audit_logs = audit_logs.filter(
            action=selected_action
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

    results = []

    for log in page:

        data = dict(
            FeeAuditLogSerializer(log).data
        )

        data['formatted_rows'] = prepare_audit_rows(
            log.previous_data,
            log.updated_data
        )

        results.append(data)

    response = paginator.get_paginated_response(
        results
    )

    response.data['fee_account'] = (
        FeeAccountSerializer(fee_account).data
    )

    response.data['action_choices'] = [

        {'value': value, 'label': label}

        for value, label in FeeAuditLog.ACTION_CHOICES

    ]

    return response