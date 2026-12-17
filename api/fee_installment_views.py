from django.db import transaction, IntegrityError
from django.db.models import Max
from django.shortcuts import get_object_or_404
from django.utils import timezone
from django.views.decorators.cache import never_cache

from rest_framework.decorators import (
    api_view,
    permission_classes,
)
from rest_framework.response import Response

from fees.models import FeeAccount, FeeInstallment
from fees.forms import FeeInstallmentForm

from fees.utils import (
    installment_snapshot,
    create_fee_audit_log,
    get_installment_summary,
)

from .permissions import IsAdmin

from .fee_serializers import (
    FeeAccountSerializer,
    FeeInstallmentSerializer,
)


# Installment List and Create API

@never_cache
@api_view(['GET', 'POST'])
@permission_classes([IsAdmin])
def fee_installment_list_create_api(request, id):

    if request.method == 'GET':

        fee_account = get_object_or_404(
            FeeAccount.objects.select_related(
                'enrollment__student__user',
                'enrollment__course',
            ),
            id=id
        )

        installments = fee_account.installments.all()

        summary = get_installment_summary(
            fee_account
        )

        payments_exist = fee_account.payments.filter(
            status='completed'
        ).exists()

        last_number = installments.aggregate(
            maximum=Max('installment_number')
        )['maximum'] or 0

        return Response({

            'fee_account': FeeAccountSerializer(
                fee_account
            ).data,

            'installments': FeeInstallmentSerializer(
                installments,
                many=True
            ).data,

            'summary': summary,

            'payments_exist': payments_exist,

            'can_add_installment': (
                not payments_exist
                and summary['unscheduled_amount'] > 0
            ),

            'next_installment_number': last_number + 1,

            'today': timezone.localdate(),

        })

    try:

        with transaction.atomic():

            fee_account = get_object_or_404(
                FeeAccount.objects.select_for_update(),
                id=id
            )

            form_data = {

                'installment_number': request.data.get(
                    'installment_number'
                ),

                'amount': request.data.get(
                    'amount'
                ),

                'due_date': request.data.get(
                    'due_date'
                ),

                'remarks': request.data.get(
                    'remarks', ''
                ),

            }

            form = FeeInstallmentForm(
                form_data,
                fee_account=fee_account
            )

            if not form.is_valid():

                return Response(
                    form.errors.get_json_data(),
                    status=400
                )

            installment = form.save(commit=False)

            installment.fee_account = fee_account

            installment.save()

            create_fee_audit_log(
                fee_account=fee_account,
                action='installment_added',
                user=request.user,
                updated_data=installment_snapshot(
                    installment
                ),
                reason='New installment configured'
            )

            return Response({

                'message': (
                    'Installment added successfully.'
                ),

                'installment': FeeInstallmentSerializer(
                    installment
                ).data,

                'summary': get_installment_summary(
                    fee_account
                ),

            }, status=201)

    except IntegrityError:

        return Response({

            'message': (
                'Unable to add installment because '
                'of a database conflict.'
            )

        }, status=409)


# Installment Detail and Update API

@never_cache
@api_view(['GET', 'PATCH'])
@permission_classes([IsAdmin])
def fee_installment_detail_api(request, installment_id):

    if request.method == 'GET':

        installment = get_object_or_404(
            FeeInstallment.objects.select_related(
                'fee_account__enrollment__student__user',
                'fee_account__enrollment__course',
            ),
            id=installment_id
        )

        fee_account = installment.fee_account

        payments_exist = fee_account.payments.filter(
            status='completed'
        ).exists()

        return Response({

            'installment': FeeInstallmentSerializer(
                installment
            ).data,

            'fee_account': FeeAccountSerializer(
                fee_account
            ).data,

            'summary': get_installment_summary(
                fee_account
            ),

            'can_edit': not payments_exist,

        })

    try:

        with transaction.atomic():

            existing_installment = get_object_or_404(
                FeeInstallment,
                id=installment_id
            )

            fee_account = get_object_or_404(
                FeeAccount.objects.select_for_update(),
                id=existing_installment.fee_account_id
            )

            installment = get_object_or_404(
                FeeInstallment.objects.select_for_update(),
                id=installment_id,
                fee_account=fee_account
            )

            previous_data = installment_snapshot(
                installment
            )

            form_data = {

                'installment_number': request.data.get(
                    'installment_number',
                    installment.installment_number
                ),

                'amount': request.data.get(
                    'amount',
                    installment.amount
                ),

                'due_date': request.data.get(
                    'due_date',
                    installment.due_date
                ),

                'remarks': request.data.get(
                    'remarks',
                    installment.remarks
                ),

            }

            form = FeeInstallmentForm(
                form_data,
                instance=installment,
                fee_account=fee_account
            )

            if not form.is_valid():

                return Response(
                    form.errors.get_json_data(),
                    status=400
                )

            updated_installment = form.save(
                commit=False
            )

            updated_data = installment_snapshot(
                updated_installment
            )

            if previous_data == updated_data:

                return Response({

                    'message': 'No changes were made.',

                    'installment': FeeInstallmentSerializer(
                        updated_installment
                    ).data,

                    'summary': get_installment_summary(
                        fee_account
                    ),

                })

            updated_installment.save()

            create_fee_audit_log(
                fee_account=fee_account,
                action='installment_updated',
                user=request.user,
                previous_data=previous_data,
                updated_data=updated_data,
                reason='Installment schedule updated'
            )

            return Response({

                'message': (
                    'Installment updated successfully.'
                ),

                'installment': FeeInstallmentSerializer(
                    updated_installment
                ).data,

                'summary': get_installment_summary(
                    fee_account
                ),

            })

    except IntegrityError:

        return Response({

            'message': (
                'Unable to update installment because '
                'of a database conflict.'
            )

        }, status=409)