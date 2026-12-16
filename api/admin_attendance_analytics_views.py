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

from .permissions import IsAdmin


class AttendanceAnalyticsPagination(PageNumberPagination):

    page_size = 10


@never_cache
@api_view(['GET'])
@permission_classes([IsAdmin])
def admin_attendance_analytics_api(request):

    today = timezone.localdate()

    month = request.query_params.get(
        'month',
        today.strftime('%Y-%m')
    )

    search = request.query_params.get(
        'search',
        ''
    ).strip()

    student_status = request.query_params.get(
        'student_status',
        ''
    ).strip()


    # Validate month

    if not re.fullmatch(r'[0-9]{4}-[0-9]{2}', month):

        return Response({

            'message': 'Invalid month. Use YYYY-MM format.'

        }, status=400)

    try:

        year, month_number = map(
            int,
            month.split('-')
        )

        start_date = date(
            year,
            month_number,
            1
        )

        last_day = monthrange(
            year,
            month_number
        )[1]

        end_date = date(
            year,
            month_number,
            last_day
        )

    except (ValueError, OverflowError):

        return Response({

            'message': 'Invalid month selected.'

        }, status=400)


    if start_date > today:

        return Response({

            'message': 'Future months are not allowed.'

        }, status=400)


    # Validate student status

    allowed_statuses = [

        '',

        'active',

        'inactive',

        'completed',

        'discontinued'

    ]

    if student_status not in allowed_statuses:

        return Response({

            'message': 'Invalid student status.'

        }, status=400)


    # Retrieve students

    students = Student.objects.select_related(
        'user'
    ).filter(
        joining_date__lte=end_date
    )


    # Search students

    if search:

        students = students.filter(

            Q(student_id__icontains=search) |

            Q(user__first_name__icontains=search) |

            Q(user__last_name__icontains=search) |

            Q(user__username__icontains=search)

        )


    # Filter student status

    if student_status:

        students = students.filter(
            status=student_status
        )


    # Monthly attendance records

    records = Attendance.objects.filter(

        student__in=students,

        date__range=(start_date, end_date)

    )


    # Overall monthly summary

    summary = records.aggregate(

        total_records=Count('id'),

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


    summary['total_students'] = students.count()

    summary['students_with_attendance'] = records.values(
        'student_id'
    ).distinct().count()

    summary['students_without_attendance'] = (

        summary['total_students'] -

        summary['students_with_attendance']

    )


    # Overall attendance percentage

    total_records = summary['total_records']

    summary['attendance_percentage'] = (

        round(

            (
                summary['present_days'] /
                total_records
            ) * 100,

            2

        )

        if total_records > 0

        else None

    )


    # Individual student attendance statistics

    month_filter = Q(

        attendance_records__date__range=(

            start_date,

            end_date

        )

    )


    students = students.annotate(

        total_days=Count(

            'attendance_records',

            filter=month_filter

        ),

        present_days=Count(

            'attendance_records',

            filter=month_filter & Q(

                attendance_records__status='present'

            )

        ),

        absent_days=Count(

            'attendance_records',

            filter=month_filter & Q(

                attendance_records__status='absent'

            )

        ),

        leave_days=Count(

            'attendance_records',

            filter=month_filter & Q(

                attendance_records__status='leave'

            )

        ),

        morning_sessions=Count(

            'attendance_records',

            filter=month_filter & Q(

                attendance_records__status='present',

                attendance_records__morning_session=True

            )

        ),

        afternoon_sessions=Count(

            'attendance_records',

            filter=month_filter & Q(

                attendance_records__status='present',

                attendance_records__afternoon_session=True

            )

        ),

        pending_lunch_returns=Count(

            'attendance_records',

            filter=month_filter & Q(

                attendance_records__status='present',

                attendance_records__lunch_out__isnull=False,

                attendance_records__lunch_in__isnull=True

            )

        ),

        completed_attendance_days=Count(

            'attendance_records',

            filter=month_filter & Q(

                attendance_records__status='present',

                attendance_records__check_in__isnull=False,

                attendance_records__check_out__isnull=False

            )

        )

    ).order_by(

        'student_id',

        'id'

    )


    # Daily attendance trend

    daily_records = records.values(

        'date'

    ).annotate(

        present=Count(

            'id',

            filter=Q(status='present')

        ),

        absent=Count(

            'id',

            filter=Q(status='absent')

        ),

        leave=Count(

            'id',

            filter=Q(status='leave')

        )

    ).order_by('date')


    daily_trend = [

        {

            'date': item['date'].isoformat(),

            'present': item['present'],

            'absent': item['absent'],

            'leave': item['leave']

        }

        for item in daily_records

    ]


    # Attendance distribution chart

    attendance_distribution = [

        {

            'name': 'Present',

            'value': summary['present_days']

        },

        {

            'name': 'Absent',

            'value': summary['absent_days']

        },

        {

            'name': 'Leave',

            'value': summary['leave_days']

        }

    ]


    # Session attendance chart

    session_distribution = [

        {

            'name': 'Morning',

            'value': summary['morning_sessions']

        },

        {

            'name': 'Afternoon',

            'value': summary['afternoon_sessions']

        }

    ]


    # Lunch attendance chart

    lunch_distribution = [

        {

            'name': 'Returned',

            'value': summary['lunch_return_days']

        },

        {

            'name': 'Return Pending',

            'value': summary['pending_lunch_returns']

        },

        {

            'name': 'No Lunch Out Recorded',

            'value': (

                summary['present_days'] -

                summary['lunch_out_days']

            )

        }

    ]


    # Paginate individual student analytics

    paginator = AttendanceAnalyticsPagination()

    page = paginator.paginate_queryset(

        students,

        request

    )


    results = []


    for student in page:

        attendance_percentage = (

            round(

                (
                    student.present_days /
                    student.total_days
                ) * 100,

                2

            )

            if student.total_days > 0

            else None

        )


        results.append({

            'id': student.id,

            'student_id': student.student_id,

            'full_name': (

                student.user.get_full_name()

                or student.user.username

            ),

            'status': student.status,

            'total_days': student.total_days,

            'present_days': student.present_days,

            'absent_days': student.absent_days,

            'leave_days': student.leave_days,

            'morning_sessions': student.morning_sessions,

            'afternoon_sessions': student.afternoon_sessions,

            'pending_lunch_returns': student.pending_lunch_returns,

            'completed_attendance_days': student.completed_attendance_days,

            'attendance_percentage': attendance_percentage

        })


    # Final API response

    response = paginator.get_paginated_response(
        results
    )

    response.data['month'] = month

    response.data['summary'] = summary

    response.data['charts'] = {

        'attendance_distribution': attendance_distribution,

        'daily_trend': daily_trend,

        'session_distribution': session_distribution,

        'lunch_distribution': lunch_distribution

    }

    return response