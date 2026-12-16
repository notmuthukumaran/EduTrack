from django.db import transaction, IntegrityError
from django.shortcuts import get_object_or_404
from django.views.decorators.cache import never_cache

from rest_framework.decorators import (
    api_view,
    permission_classes,
)

from rest_framework.response import Response

from courses.models import Course, CourseTrainer
from trainers.models import Trainer

from .permissions import IsAdmin

from .course_serializers import (
    CourseSerializer,
    CourseTrainerSerializer,
    CourseTrainerWriteSerializer,
    AvailableTrainerSerializer,
)


# Assigned Trainer List and Creation

@never_cache
@api_view(['GET', 'POST'])
@permission_classes([IsAdmin])
def course_trainer_list_create_api(request, course_id):

    if request.method == 'POST':

        serializer = CourseTrainerWriteSerializer(
            data=request.data
        )

        serializer.is_valid(raise_exception=True)

        try:

            with transaction.atomic():

                course = get_object_or_404(
                    Course.objects.select_for_update(),
                    id=course_id,
                )

                if course.status != 'active':

                    return Response(
                        {
                            'message': 'Cannot assign trainers to an inactive course.'
                        },
                        status=400,
                    )

                trainer = get_object_or_404(
                    Trainer.objects.select_for_update(),
                    id=serializer.validated_data['trainer'].id,
                )

                if (
                    trainer.status != 'active'
                    or not trainer.user.is_active
                ):

                    return Response(
                        {
                            'message': 'Trainer is inactive.'
                        },
                        status=400,
                    )

                assignment, created = (
                    CourseTrainer.objects.get_or_create(
                        course=course,
                        trainer=trainer,
                        defaults={'is_active': True},
                    )
                )

                if not created:

                    if assignment.is_active:

                        return Response(
                            {
                                'message': 'Trainer is already assigned to this course.'
                            },
                            status=409,
                        )

                    assignment.is_active = True

                    assignment.save(
                        update_fields=['is_active']
                    )

        except IntegrityError:

            return Response(
                {
                    'message': 'Trainer assignment conflicts with an existing record.'
                },
                status=409,
            )

        return Response(
            {
                'message': (
                    'Trainer assigned successfully.'
                    if created
                    else 'Trainer assignment reactivated successfully.'
                ),

                'assignment': CourseTrainerSerializer(
                    assignment
                ).data,
            },
            status=201 if created else 200,
        )

    course = get_object_or_404(
        Course,
        id=course_id,
    )

    assignments = CourseTrainer.objects.filter(
        course=course
    ).select_related(
        'course',
        'trainer',
        'trainer__user',
    ).order_by(
        '-is_active',
        '-assigned_at',
        '-id',
    )

    return Response(
        {
            'course': CourseSerializer(
                course,
                context={'request': request},
            ).data,

            'total_trainers': assignments.count(),

            'active_trainers': assignments.filter(
                is_active=True,
                trainer__status='active',
                trainer__user__is_active=True,
            ).count(),

            'assignments': CourseTrainerSerializer(
                assignments,
                many=True,
            ).data,
        }
    )


# Available Trainers

@never_cache
@api_view(['GET'])
@permission_classes([IsAdmin])
def available_course_trainers_api(request, course_id):

    course = get_object_or_404(
        Course,
        id=course_id,
    )

    if course.status != 'active':

        return Response([])

    assigned_trainer_ids = CourseTrainer.objects.filter(
        course=course,
        is_active=True,
    ).values_list(
        'trainer_id',
        flat=True,
    )

    trainers = Trainer.objects.filter(
        status='active',
        user__is_active=True,
    ).exclude(
        id__in=assigned_trainer_ids
    ).select_related(
        'user'
    ).order_by(
        'user__first_name',
        'user__last_name',
        'id',
    )

    return Response(
        AvailableTrainerSerializer(
            trainers,
            many=True,
        ).data
    )


# Assignment Activation and Deactivation

@never_cache
@api_view(['PATCH'])
@permission_classes([IsAdmin])
def course_trainer_status_api(
    request,
    course_id,
    assignment_id,
):

    is_active = request.data.get('is_active')

    if not isinstance(is_active, bool):

        return Response(
            {
                'message': 'is_active must be true or false.'
            },
            status=400,
        )

    with transaction.atomic():

        course = get_object_or_404(
            Course.objects.select_for_update(),
            id=course_id,
        )

        assignment = get_object_or_404(
            CourseTrainer.objects.select_for_update(),
            id=assignment_id,
            course=course,
        )

        if is_active:

            trainer = get_object_or_404(
                Trainer.objects.select_for_update(),
                id=assignment.trainer_id,
            )

            if course.status != 'active':

                return Response(
                    {
                        'message': 'Course is inactive.'
                    },
                    status=400,
                )

            if (
                trainer.status != 'active'
                or not trainer.user.is_active
            ):

                return Response(
                    {
                        'message': 'Trainer is inactive.'
                    },
                    status=400,
                )

        assignment.is_active = is_active

        assignment.save(
            update_fields=['is_active']
        )

    return Response(
        {
            'message': (
                'Trainer assignment activated successfully.'
                if is_active
                else 'Trainer assignment removed successfully.'
            ),

            'assignment': CourseTrainerSerializer(
                assignment
            ).data,
        }
    )