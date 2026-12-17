from django.db import transaction, IntegrityError
from django.db.models import Q
from django.shortcuts import get_object_or_404
from django.views.decorators.cache import never_cache

from rest_framework.decorators import (
    api_view,
    permission_classes,
)
from rest_framework.response import Response
from rest_framework.pagination import PageNumberPagination

from courses.models import Enrollment
from fees.models import FeeAccount
from fees.forms import FeeAccountForm

from fees.utils import (
    fee_account_snapshot,
    create_fee_audit_log,
)

from .permissions import IsAdmin

from .fee_serializers import (
    FeeEnrollmentSerializer,
    FeeAccountSerializer,
)


# Enrollment Fee List API

@never_cache
@api_view(['GET'])
@permission_classes([IsAdmin])
def fee_enrollment_list_api(request):

    search = request.query_params.get(
        'search', ''
    ).strip()

    fee_status = request.query_params.get(
        'fee_status', ''
    )

    if fee_status not in [
        '',
        'configured',
        'not_configured',
    ]:

        return Response(
            {'message': 'Invalid fee status.'},
            status=400
        )

    enrollments = Enrollment.objects.select_related(
        'student',
        'student__user',
        'course',
        'fee_account',
    ).all()

    if search:

        enrollments = enrollments.filter(
            Q(student__student_id__icontains=search) |
            Q(student__user__first_name__icontains=search) |
            Q(student__user__last_name__icontains=search) |
            Q(course__course_name__icontains=search) |
            Q(course__course_code__icontains=search)
        )

    summary = {
        'total_enrollments': enrollments.count(),

        'configured_count': enrollments.filter(
            fee_account__isnull=False
        ).count(),

        'not_configured_count': enrollments.filter(
            fee_account__isnull=True
        ).count(),
    }

    if fee_status == 'configured':

        enrollments = enrollments.filter(
            fee_account__isnull=False
        )

    elif fee_status == 'not_configured':

        enrollments = enrollments.filter(
            fee_account__isnull=True
        )

    enrollments = enrollments.order_by(
        '-enrollment_date',
        '-id'
    )

    paginator = PageNumberPagination()

    paginator.page_size = 10

    page = paginator.paginate_queryset(
        enrollments,
        request
    )

    serializer = FeeEnrollmentSerializer(
        page,
        many=True
    )

    response = paginator.get_paginated_response(
        serializer.data
    )

    response.data['summary'] = summary

    return response


# Configure Fee Account API

@never_cache
@api_view(['GET', 'POST'])
@permission_classes([IsAdmin])
def configure_fee_api(request, enrollment_id):

    if request.method == 'GET':

        enrollment = get_object_or_404(
            Enrollment.objects.select_related(
                'student__user',
                'course',
                'fee_account',
            ),
            id=enrollment_id
        )

        return Response(
            FeeEnrollmentSerializer(enrollment).data
        )

    try:

        with transaction.atomic():

            enrollment = get_object_or_404(
                Enrollment.objects.select_for_update(),
                id=enrollment_id
            )

            existing_account = FeeAccount.objects.filter(
                enrollment=enrollment
            ).first()

            if existing_account:

                return Response(
                    {
                        'message': 'Fee account already exists.',
                        'fee_account_id': existing_account.id,
                    },
                    status=409
                )

            form_data = {
                'discount': request.data.get(
                    'discount', '0.00'
                ),

                'discount_reason': request.data.get(
                    'discount_reason', ''
                ),

                'remarks': request.data.get(
                    'remarks', ''
                ),
            }

            form = FeeAccountForm(
                form_data,
                enrollment=enrollment
            )

            if not form.is_valid():

                return Response(
                    form.errors.get_json_data(),
                    status=400
                )

            fee_account = form.save(commit=False)

            fee_account.enrollment = enrollment

            fee_account.original_fee = (
                enrollment.agreed_fee
            )

            fee_account.save()

            create_fee_audit_log(
                fee_account=fee_account,
                action='created',
                user=request.user,
                updated_data=fee_account_snapshot(
                    fee_account
                ),
                reason='Initial fee configuration'
            )

            return Response(
                {
                    'message': 'Fee account created successfully.',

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
                    'Unable to create fee account '
                    'because of a database conflict.'
                )
            },
            status=409
        )


# Fee Account Detail and Update API

@never_cache
@api_view(['GET', 'PATCH'])
@permission_classes([IsAdmin])
def fee_account_detail_api(request, id):

    if request.method == 'GET':

        fee_account = get_object_or_404(
            FeeAccount.objects.select_related(
                'enrollment__student__user',
                'enrollment__course',
            ),
            id=id
        )

        return Response(
            FeeAccountSerializer(fee_account).data
        )

    try:

        with transaction.atomic():

            fee_account = get_object_or_404(
                FeeAccount.objects.select_for_update(),
                id=id
            )

            previous_data = fee_account_snapshot(
                fee_account
            )

            form_data = {
                'discount': request.data.get(
                    'discount',
                    fee_account.discount
                ),

                'discount_reason': request.data.get(
                    'discount_reason',
                    fee_account.discount_reason
                ),

                'remarks': request.data.get(
                    'remarks',
                    fee_account.remarks
                ),
            }

            form = FeeAccountForm(
                form_data,
                instance=fee_account,
                enrollment=fee_account.enrollment
            )

            if not form.is_valid():

                return Response(
                    form.errors.get_json_data(),
                    status=400
                )

            updated_account = form.save(commit=False)

            updated_data = fee_account_snapshot(
                updated_account
            )

            if previous_data == updated_data:

                return Response(
                    {
                        'message': 'No changes were made.',

                        'fee_account': FeeAccountSerializer(
                            updated_account
                        ).data,
                    }
                )

            updated_account.save()

            create_fee_audit_log(
                fee_account=updated_account,
                action='updated',
                user=request.user,
                previous_data=previous_data,
                updated_data=updated_data,
                reason='Fee configuration updated'
            )

            return Response(
                {
                    'message': 'Fee account updated successfully.',

                    'fee_account': FeeAccountSerializer(
                        updated_account
                    ).data,
                }
            )

    except IntegrityError:

        return Response(
            {
                'message': (
                    'Unable to update fee account '
                    'because of a database conflict.'
                )
            },
            status=409
        )