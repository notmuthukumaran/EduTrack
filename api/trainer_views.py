import logging

from django.contrib.auth import get_user_model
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

from trainers.models import Trainer

from .permissions import IsAdmin, IsTrainer

from .trainer_serializers import (
    TrainerSerializer,
    TrainerWriteSerializer,
)


User = get_user_model()

logger = logging.getLogger(__name__)


# Database Integrity Error Handler

def handle_trainer_integrity_error(error):

    cause = error.__cause__

    sqlstate = (
        getattr(cause, 'sqlstate', None)
        or getattr(cause, 'pgcode', None)
    )

    # PostgreSQL Unique Constraint Violation

    if sqlstate == '23505':

        return Response({

            'message':
                'Trainer ID or account details already exist.'

        }, status=409)


    # Log Unexpected Database Integrity Errors

    logger.error(
        'Trainer database integrity error. SQLSTATE: %s',
        sqlstate
    )

    return Response({

        'message':
            'Unable to save trainer due to a database error.'

    }, status=500)


# Trainer List and Create API

@never_cache
@api_view(['GET', 'POST'])
@permission_classes([IsAdmin])
def trainer_list_create_api(request):

    if request.method == 'POST':

        serializer = TrainerWriteSerializer(
            data=request.data
        )

        serializer.is_valid(raise_exception=True)

        try:

            trainer = serializer.save()

        except IntegrityError as error:

            return handle_trainer_integrity_error(error)

        return Response({

            'message': 'Trainer created successfully.',

            'trainer': TrainerSerializer(trainer).data,

        }, status=201)


    trainers = Trainer.objects.select_related(
        'user'
    ).order_by('-created_at', '-id')


    # Search

    search = request.query_params.get(
        'search', ''
    ).strip()

    if search:

        trainers = trainers.filter(

            Q(trainer_id__icontains=search) |

            Q(user__first_name__icontains=search) |

            Q(user__last_name__icontains=search) |

            Q(user__username__icontains=search) |

            Q(user__email__icontains=search) |

            Q(phone__icontains=search) |

            Q(specialization__icontains=search)

        )


    # Status Filter

    status_filter = request.query_params.get(
        'status', ''
    )

    if status_filter:

        if status_filter not in [
            'active',
            'inactive',
        ]:

            return Response({

                'message': 'Invalid trainer status.'

            }, status=400)

        trainers = trainers.filter(
            status=status_filter
        )


    # Pagination

    paginator = PageNumberPagination()

    paginator.page_size = 10

    page = paginator.paginate_queryset(
        trainers,
        request
    )

    serializer = TrainerSerializer(
        page,
        many=True
    )

    return paginator.get_paginated_response(
        serializer.data
    )


# Trainer Detail and Update API

@never_cache
@api_view(['GET', 'PUT', 'PATCH'])
@permission_classes([IsAdmin])
def trainer_detail_api(request, id):

    trainer = get_object_or_404(

        Trainer.objects.select_related('user'),

        pk=id

    )

    if request.method == 'GET':

        return Response(
            TrainerSerializer(trainer).data
        )


    serializer = TrainerWriteSerializer(

        trainer,

        data=request.data,

        partial=request.method == 'PATCH'

    )

    serializer.is_valid(raise_exception=True)

    try:

        trainer = serializer.save()

    except IntegrityError as error:

        return handle_trainer_integrity_error(error)


    return Response({

        'message': 'Trainer updated successfully.',

        'trainer': TrainerSerializer(trainer).data,

    })


# Trainer Status Update API

@never_cache
@api_view(['PATCH'])
@permission_classes([IsAdmin])
def trainer_status_api(request, id):

    new_status = request.data.get('status')

    allowed_statuses = [
        'active',
        'inactive',
    ]

    if new_status not in allowed_statuses:

        return Response({

            'message': 'Invalid trainer status.',

            'allowed_statuses': allowed_statuses,

        }, status=400)


    with transaction.atomic():

        trainer = get_object_or_404(

            Trainer.objects.select_for_update(),

            pk=id

        )

        user = User.objects.select_for_update().get(
            pk=trainer.user_id
        )

        trainer.status = new_status

        trainer.save(
            update_fields=['status', 'updated_at']
        )

        user.is_active = new_status == 'active'

        user.save(
            update_fields=['is_active']
        )


    return Response({

        'message': 'Trainer status updated successfully.',

        'trainer': TrainerSerializer(trainer).data,

    })


# Trainer Personal Profile API

@never_cache
@api_view(['GET'])
@permission_classes([IsTrainer])
def trainer_profile_api(request):

    trainer = get_object_or_404(

        Trainer.objects.select_related('user'),

        user=request.user,

        status='active'

    )

    return Response(
        TrainerSerializer(trainer).data
    )