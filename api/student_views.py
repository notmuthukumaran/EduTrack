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

from students.models import Student

from .permissions import IsAdmin, IsStudent

from .student_serializers import (
    StudentSerializer,
    StudentWriteSerializer,
)


User = get_user_model()


# Student List and Create API

@never_cache
@api_view(['GET', 'POST'])
@permission_classes([IsAdmin])
def student_list_create_api(request):

    if request.method == 'POST':

        serializer = StudentWriteSerializer(
            data=request.data
        )

        serializer.is_valid(raise_exception=True)

        try:

            student = serializer.save()

        except IntegrityError:

            return Response({
                'message': 'Student ID or account details already exist.'
            }, status=409)

        return Response({

            'message': 'Student created successfully.',

            'student': StudentSerializer(student).data,

        }, status=201)


    students = Student.objects.select_related(
        'user'
    ).order_by('-created_at', '-id')


    # Search

    search = request.query_params.get(
        'search', ''
    ).strip()

    if search:

        students = students.filter(

            Q(student_id__icontains=search) |

            Q(user__first_name__icontains=search) |

            Q(user__last_name__icontains=search) |

            Q(user__username__icontains=search) |

            Q(user__email__icontains=search) |

            Q(phone__icontains=search)

        )


    # Status Filter

    status_filter = request.query_params.get(
        'status', ''
    )

    if status_filter:

        if status_filter not in [
            'active',
            'inactive',
            'completed',
            'discontinued',
        ]:

            return Response({
                'message': 'Invalid student status.'
            }, status=400)

        students = students.filter(
            status=status_filter
        )


    # Pagination

    paginator = PageNumberPagination()

    paginator.page_size = 10

    page = paginator.paginate_queryset(
        students,
        request
    )

    serializer = StudentSerializer(
        page,
        many=True
    )

    return paginator.get_paginated_response(
        serializer.data
    )


# Student Detail and Update API

@never_cache
@api_view(['GET', 'PUT', 'PATCH'])
@permission_classes([IsAdmin])
def student_detail_api(request, id):

    student = get_object_or_404(

        Student.objects.select_related('user'),

        pk=id

    )


    if request.method == 'GET':

        return Response(
            StudentSerializer(student).data
        )


    serializer = StudentWriteSerializer(

        student,

        data=request.data,

        partial=request.method == 'PATCH'

    )

    serializer.is_valid(raise_exception=True)

    try:

        student = serializer.save()

    except IntegrityError:

        return Response({
            'message': 'Student ID or account details already exist.'
        }, status=409)


    return Response({

        'message': 'Student updated successfully.',

        'student': StudentSerializer(student).data,

    })


# Student Status Update API

@never_cache
@api_view(['PATCH'])
@permission_classes([IsAdmin])
def student_status_api(request, id):

    new_status = request.data.get('status')

    allowed_statuses = [
        'active',
        'inactive',
        'completed',
        'discontinued',
    ]

    if new_status not in allowed_statuses:

        return Response({

            'message': 'Invalid student status.',

            'allowed_statuses': allowed_statuses,

        }, status=400)


    with transaction.atomic():

        student = get_object_or_404(

            Student.objects.select_for_update(),

            pk=id

        )

        user = User.objects.select_for_update().get(
            pk=student.user_id
        )

        student.status = new_status

        student.save(
            update_fields=['status', 'updated_at']
        )

        user.is_active = new_status == 'active'

        if not user.is_active:

            user.active_session_key = None

        user.save(
            update_fields=[
                'is_active',
                'active_session_key',
            ]
        )


    return Response({

        'message': 'Student status updated successfully.',

        'student': StudentSerializer(student).data,

    })


# Student Personal Profile API

@never_cache
@api_view(['GET'])
@permission_classes([IsStudent])
def student_profile_api(request):

    student = get_object_or_404(

        Student.objects.select_related('user'),

        user=request.user,

        status='active'

    )

    return Response(
        StudentSerializer(student).data
    )