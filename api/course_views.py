from django.db import transaction, IntegrityError
from django.db.models import Q
from django.shortcuts import get_object_or_404
from django.views.decorators.cache import never_cache

from rest_framework.decorators import (
    api_view,
    permission_classes,
    parser_classes,
)

from rest_framework.parsers import (
    JSONParser,
    MultiPartParser,
    FormParser,
)

from rest_framework.pagination import PageNumberPagination
from rest_framework.response import Response

from courses.models import Course

from .permissions import IsAdmin

from .course_serializers import (
    CourseSerializer,
    CourseWriteSerializer,
)


# Course List and Creation

@never_cache
@api_view(['GET', 'POST'])
@permission_classes([IsAdmin])
@parser_classes([JSONParser, MultiPartParser, FormParser])
def course_list_create_api(request):

    if request.method == 'POST':

        serializer = CourseWriteSerializer(
            data=request.data,
            context={'request': request},
        )

        serializer.is_valid(raise_exception=True)

        try:

            with transaction.atomic():

                course = serializer.save()

        except IntegrityError:

            return Response(
                {
                    'message': 'Course code already exists or conflicts with an existing record.'
                },
                status=409,
            )

        return Response(
            {
                'message': 'Course created successfully.',
                'course': CourseSerializer(
                    course,
                    context={'request': request},
                ).data,
            },
            status=201,
        )

    courses = Course.objects.all().order_by(
        '-created_at',
        '-id',
    )

    search = request.query_params.get(
        'search', ''
    ).strip()

    course_status = request.query_params.get(
        'status', ''
    ).strip()

    # Search

    if search:

        courses = courses.filter(
            Q(course_code__icontains=search) |
            Q(course_name__icontains=search) |
            Q(description__icontains=search)
        )

    # Status Filter

    if course_status:

        if course_status not in ['active', 'inactive']:

            return Response(
                {'message': 'Invalid course status.'},
                status=400,
            )

        courses = courses.filter(
            status=course_status
        )

    # Pagination

    paginator = PageNumberPagination()
    paginator.page_size = 10

    page = paginator.paginate_queryset(
        courses,
        request,
    )

    serializer = CourseSerializer(
        page,
        many=True,
        context={'request': request},
    )

    return paginator.get_paginated_response(
        serializer.data
    )


# Course Detail and Update

@never_cache
@api_view(['GET', 'PUT', 'PATCH'])
@permission_classes([IsAdmin])
@parser_classes([JSONParser, MultiPartParser, FormParser])
def course_detail_api(request, id):

    if request.method == 'GET':

        course = get_object_or_404(
            Course,
            id=id,
        )

        serializer = CourseSerializer(
            course,
            context={'request': request},
        )

        return Response(serializer.data)

    try:

        with transaction.atomic():

            course = get_object_or_404(
                Course.objects.select_for_update(),
                id=id,
            )

            serializer = CourseWriteSerializer(
                course,
                data=request.data,
                partial=request.method == 'PATCH',
                context={'request': request},
            )

            serializer.is_valid(
                raise_exception=True
            )

            course = serializer.save()

    except IntegrityError:

        return Response(
            {
                'message': 'Course details conflict with an existing record.'
            },
            status=409,
        )

    return Response(
        {
            'message': 'Course updated successfully.',
            'course': CourseSerializer(
                course,
                context={'request': request},
            ).data,
        }
    )


# Course Status Management

@never_cache
@api_view(['PATCH'])
@permission_classes([IsAdmin])
def course_status_api(request, id):

    new_status = request.data.get('status')

    if new_status not in ['active', 'inactive']:

        return Response(
            {
                'message': 'Status must be active or inactive.'
            },
            status=400,
        )

    with transaction.atomic():

        course = get_object_or_404(
            Course.objects.select_for_update(),
            id=id,
        )

        if course.status != new_status:

            course.status = new_status

            course.save(
                update_fields=[
                    'status',
                    'updated_at',
                ]
            )

    return Response(
        {
            'message': 'Course status updated successfully.',
            'course': CourseSerializer(
                course,
                context={'request': request},
            ).data,
        }
    )
