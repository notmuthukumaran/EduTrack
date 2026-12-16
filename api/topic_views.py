from django.db import transaction, IntegrityError
from django.shortcuts import get_object_or_404
from django.views.decorators.cache import never_cache

from rest_framework.decorators import (
    api_view,
    permission_classes,
)

from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from courses.models import (
    Course,
    CourseTopic,
    CourseTrainer,
    Enrollment,
)

from .permissions import IsAdmin

from .course_serializers import (
    CourseSerializer,
    CourseTopicSerializer,
    CourseTopicWriteSerializer,
)


# Admin Topic List and Creation

@never_cache
@api_view(['GET', 'POST'])
@permission_classes([IsAdmin])
def course_topic_list_create_api(request, course_id):

    if request.method == 'POST':

        try:

            with transaction.atomic():

                course = get_object_or_404(
                    Course.objects.select_for_update(),
                    id=course_id,
                )

                serializer = CourseTopicWriteSerializer(
                    data=request.data,
                    context={'course': course},
                )

                serializer.is_valid(
                    raise_exception=True
                )

                topic = serializer.save(
                    course=course
                )

        except IntegrityError:

            return Response(
                {
                    'message': 'Topic conflicts with an existing record.'
                },
                status=409,
            )

        return Response(
            {
                'message': 'Topic added successfully.',
                'topic': CourseTopicSerializer(topic).data,
            },
            status=201,
        )

    course = get_object_or_404(
        Course,
        id=course_id,
    )

    topics = CourseTopic.objects.filter(
        course=course
    ).order_by('order', 'id')

    return Response(
        {
            'course': CourseSerializer(
                course,
                context={'request': request},
            ).data,

            'total_topics': topics.count(),

            'topics': CourseTopicSerializer(
                topics,
                many=True,
            ).data,
        }
    )


# Admin Topic Detail and Update

@never_cache
@api_view(['GET', 'PUT', 'PATCH'])
@permission_classes([IsAdmin])
def course_topic_detail_api(
    request,
    course_id,
    topic_id,
):

    if request.method == 'GET':

        topic = get_object_or_404(
            CourseTopic.objects.select_related('course'),
            id=topic_id,
            course_id=course_id,
        )

        return Response(
            CourseTopicSerializer(topic).data
        )

    try:

        with transaction.atomic():

            course = get_object_or_404(
                Course.objects.select_for_update(),
                id=course_id,
            )

            topic = get_object_or_404(
                CourseTopic.objects.select_for_update(),
                id=topic_id,
                course=course,
            )

            serializer = CourseTopicWriteSerializer(
                topic,
                data=request.data,
                partial=request.method == 'PATCH',
                context={'course': course},
            )

            serializer.is_valid(
                raise_exception=True
            )

            topic = serializer.save()

    except IntegrityError:

        return Response(
            {
                'message': 'Topic conflicts with an existing record.'
            },
            status=409,
        )

    return Response(
        {
            'message': 'Topic updated successfully.',
            'topic': CourseTopicSerializer(topic).data,
        }
    )


# Role-Based Course Syllabus

@never_cache
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def course_syllabus_api(request, course_id):

    user = request.user

    if not user.is_active:

        return Response(
            {'message': 'Account is inactive.'},
            status=403,
        )

    if user.role == 'admin':

        courses = Course.objects.all()

    elif user.role == 'student':

        enrolled_course_ids = Enrollment.objects.filter(
            student__user=user,
            student__status='active',
            status__in=['active', 'completed'],
        ).values_list('course_id', flat=True)

        courses = Course.objects.filter(
            id__in=enrolled_course_ids,
            status='active',
        )

    elif user.role == 'trainer':

        assigned_course_ids = CourseTrainer.objects.filter(
            trainer__user=user,
            trainer__status='active',
            is_active=True,
        ).values_list('course_id', flat=True)

        courses = Course.objects.filter(
            id__in=assigned_course_ids,
            status='active',
        )

    else:

        return Response(
            {'message': 'Access denied.'},
            status=403,
        )

    course = get_object_or_404(
        courses,
        id=course_id,
    )

    topics = CourseTopic.objects.filter(
        course=course
    ).order_by('order', 'id')

    return Response(
        {
            'course': {
                'id': course.id,
                'course_code': course.course_code,
                'course_name': course.course_name,
                'description': course.description,
                'duration_months': course.duration_months,
                'poster_url': CourseSerializer(
                    course,
                    context={'request': request},
                ).data['poster_url'],
            },

            'total_topics': topics.count(),

            'topics': CourseTopicSerializer(
                topics,
                many=True,
            ).data,
        }
    )