import re

from datetime import date
from calendar import monthrange

from django.db.models import Count, Q
from django.utils import timezone
from django.views.decorators.cache import never_cache

from rest_framework.decorators import (
    api_view,
    permission_classes
)

from rest_framework.response import Response
from rest_framework.pagination import PageNumberPagination

from students.models import Student
from attendance.models import Attendance

from .permissions import IsStudent
from .attendance_serializers import AttendanceSerializer


class AttendanceHistoryPagination(PageNumberPagination):

    page_size = 10


@never_cache
@api_view(['GET'])
@permission_classes([IsStudent])
def student_attendance_history_api(request):

    student = Student.objects.filter(

        user=request.user,

        status='active'

    ).first()

    if not student:

        return Response({

            'message': 'Active student profile not found.'

        }, status=403)


    # Get filter values

    today = timezone.localdate()

    month = request.query_params.get(

        'month',

        today.strftime('%Y-%m')

    )

    attendance_status = request.query_params.get(

        'status',

        ''

    ).strip()


    # Validate month

    if not re.fullmatch(r'[0-9]{4}-[0-9]{2}', month):

        return Response({

            'message': 'Invalid month. Use YYYY-MM format.'

        }, status=400)


    try:

        year, month_number = map(int, month.split('-'))

        start_date = date(year, month_number, 1)

        last_day = monthrange(year, month_number)[1]

        end_date = date(year, month_number, last_day)

    except (ValueError, OverflowError):

        return Response({

            'message': 'Invalid month selected.'

        }, status=400)


    if start_date > today:

        return Response({

            'message': 'Future months are not allowed.'

        }, status=400)


    # Validate attendance status

    allowed_statuses = [

        '',

        'present',

        'absent',

        'leave'

    ]

    if attendance_status not in allowed_statuses:

        return Response({

            'message': 'Invalid attendance status.'

        }, status=400)


    # Retrieve only the logged-in student's records

    records = Attendance.objects.filter(

        student=student,

        date__range=(start_date, end_date)

    ).select_related(

        'student',

        'student__user'

    )


    # Monthly attendance summary

    summary = records.aggregate(

        total_days=Count('id'),

        present_days=Count(

            'id',

            filter=Q(status='present')

        ),

        absent_days=Count(

            'id',

            filter=Q(status='absent')

        ),

        leave_days=Count(

            'id',

            filter=Q(status='leave')

        ),

        morning_sessions=Count(

            'id',

            filter=Q(

                status='present',

                morning_session=True

            )

        ),

        afternoon_sessions=Count(

            'id',

            filter=Q(

                status='present',

                afternoon_session=True

            )

        ),

        lunch_out_days=Count(

            'id',

            filter=Q(

                status='present',

                lunch_out__isnull=False

            )

        ),

        lunch_return_days=Count(

            'id',

            filter=Q(

                status='present',

                lunch_out__isnull=False,

                lunch_in__isnull=False

            )

        ),

        pending_lunch_returns=Count(

            'id',

            filter=Q(

                status='present',

                lunch_out__isnull=False,

                lunch_in__isnull=True

            )

        ),

        completed_attendance_days=Count(

            'id',

            filter=Q(

                status='present',

                check_in__isnull=False,

                check_out__isnull=False

            )

        )

    )


    # Calculate attendance percentage

    total_days = summary['total_days']

    present_days = summary['present_days']

    summary['attendance_percentage'] = (

        round((present_days / total_days) * 100, 2)

        if total_days > 0

        else None

    )


    # Apply status filter after calculating summary

    if attendance_status:

        records = records.filter(

            status=attendance_status

        )


    records = records.order_by('-date', '-id')


    # Pagination

    paginator = AttendanceHistoryPagination()

    page = paginator.paginate_queryset(

        records,

        request

    )

    serializer = AttendanceSerializer(

        page,

        many=True

    )


    response = paginator.get_paginated_response(

        serializer.data

    )


    response.data['student'] = {

        'id': student.id,

        'student_id': student.student_id,

        'full_name': (

            student.user.get_full_name()

            or student.user.username

        )

    }

    response.data['month'] = month

    response.data['summary'] = summary

    return response