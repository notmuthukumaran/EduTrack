from django.db import transaction, IntegrityError
from django.db.models import Q
from django.shortcuts import get_object_or_404
from django.views.decorators.cache import never_cache

from rest_framework.decorators import (
    api_view,
    permission_classes,
)

from rest_framework.pagination import PageNumberPagination
from rest_framework.response import Response

from courses.models import Course, Enrollment
from students.models import Student

from .permissions import IsAdmin

from .course_serializers import (
    CourseSerializer,
    EnrollmentSerializer,
    EnrollmentCreateSerializer,
    EnrollmentUpdateSerializer,
    AvailableStudentSerializer,
)


# Enrollment List and Creation

@never_cache
@api_view(['GET', 'POST'])
@permission_classes([IsAdmin])
def course_enrollment_list_create_api(
    request,
    course_id,
):

    if request.method == 'POST':

        try:

            with transaction.atomic():

                course = get_object_or_404(
                    Course.objects.select_for_update(),
                    id=course_id,
                )

                serializer = EnrollmentCreateSerializer(
                    data=request.data,
                    context={'course': course},
                )

                serializer.is_valid(
                    raise_exception=True
                )

                student = get_object_or_404(
                    Student.objects.select_for_update(),
                    id=serializer.validated_data['student'].id,
                )

                if (
                    student.status != 'active'
                    or not student.user.is_active
                ):

                    return Response(
                        {
                            'message': 'Student is inactive.'
                        },
                        status=400,
                    )

                enrollment = serializer.save(
                    student=student
                )

        except IntegrityError:

            return Response(
                {
                    'message': (
                        'Enrollment conflicts with an existing record.'
                    )
                },
                status=409,
            )

        return Response(
            {
                'message': 'Student enrolled successfully.',

                'enrollment': EnrollmentSerializer(
                    enrollment
                ).data,
            },
            status=201,
        )

    course = get_object_or_404(
        Course,
        id=course_id,
    )

    enrollments = Enrollment.objects.filter(
        course=course
    ).select_related(
        'student',
        'student__user',
        'course',
        'fee_account',
    ).order_by(
        '-enrollment_date',
        '-id',
    )

    search = request.query_params.get(
        'search', ''
    ).strip()

    enrollment_status = request.query_params.get(
        'status', ''
    ).strip()

    if search:

        enrollments = enrollments.filter(
            Q(student__student_id__icontains=search) |
            Q(student__user__first_name__icontains=search) |
            Q(student__user__last_name__icontains=search) |
            Q(student__user__email__icontains=search)
        )

    if enrollment_status:

        if enrollment_status not in [
            'active',
            'completed',
            'discontinued',
        ]:

            return Response(
                {
                    'message': 'Invalid enrollment status.'
                },
                status=400,
            )

        enrollments = enrollments.filter(
            status=enrollment_status
        )

    paginator = PageNumberPagination()

    paginator.page_size = 10

    page = paginator.paginate_queryset(
        enrollments,
        request,
    )

    serializer = EnrollmentSerializer(
        page,
        many=True,
    )

    response = paginator.get_paginated_response(
        serializer.data
    )

    response.data['course'] = CourseSerializer(
        course,
        context={'request': request},
    ).data

    return response


# Available Students

@never_cache
@api_view(['GET'])
@permission_classes([IsAdmin])
def available_course_students_api(
    request,
    course_id,
):

    course = get_object_or_404(
        Course,
        id=course_id,
    )

    if course.status != 'active':

        return Response([])

    enrolled_student_ids = Enrollment.objects.filter(
        course=course
    ).values_list(
        'student_id',
        flat=True,
    )

    students = Student.objects.filter(
        status='active',
        user__is_active=True,
    ).exclude(
        id__in=enrolled_student_ids
    ).select_related(
        'user'
    ).order_by(
        'user__first_name',
        'user__last_name',
        'id',
    )

    return Response(
        AvailableStudentSerializer(
            students,
            many=True,
        ).data
    )


# Enrollment Detail and Update

@never_cache
@api_view(['GET', 'PATCH'])
@permission_classes([IsAdmin])
def course_enrollment_detail_api(
    request,
    course_id,
    enrollment_id,
):

    if request.method == 'GET':

        enrollment = get_object_or_404(
            Enrollment.objects.select_related(
                'student',
                'student__user',
                'course',
                'fee_account',
            ),
            id=enrollment_id,
            course_id=course_id,
        )

        return Response(
            EnrollmentSerializer(
                enrollment
            ).data
        )

    try:

        with transaction.atomic():

            course = get_object_or_404(
                Course.objects.select_for_update(),
                id=course_id,
            )

            enrollment = get_object_or_404(
                Enrollment.objects.select_for_update(),
                id=enrollment_id,
                course=course,
            )

            student = get_object_or_404(
                Student.objects.select_for_update(),
                id=enrollment.student_id,
            )

            enrollment.student = student

            serializer = EnrollmentUpdateSerializer(
                enrollment,
                data=request.data,
                partial=True,
            )

            serializer.is_valid(
                raise_exception=True
            )

            enrollment = serializer.save()

    except IntegrityError:

        return Response(
            {
                'message': (
                    'Enrollment update conflicts with an existing record.'
                )
            },
            status=409,
        )

    return Response(
        {
            'message': 'Enrollment updated successfully.',

            'enrollment': EnrollmentSerializer(
                enrollment
            ).data,
        }
    )