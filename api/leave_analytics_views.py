import csv
import calendar

from django.http import HttpResponse
from django.utils import timezone
from django.views.decorators.cache import never_cache

from rest_framework.decorators import (
    api_view,
    permission_classes,
)
from rest_framework.response import Response

from leaves.models import LeaveApplication
from leaves.utils import get_leave_analytics

from .permissions import IsAdmin


# ==================================================
# REPORT FILTERS
# ==================================================

def get_report_filters(request):

    today = timezone.localdate()

    try:

        year = int(
            request.query_params.get('year', today.year)
        )

        month = int(
            request.query_params.get('month', 0)
        )

        if not 1900 <= year <= 9998:
            raise ValueError

        if not 0 <= month <= 12:
            raise ValueError

    except (ValueError, TypeError):

        return None

    search = request.query_params.get(
        'search', ''
    ).strip()

    return year, month, search


# ==================================================
# LEAVE ANALYTICS API
# ==================================================

@never_cache
@api_view(['GET'])
@permission_classes([IsAdmin])
def leave_analytics_api(request):

    filters = get_report_filters(request)

    if filters is None:

        return Response(
            {'message': 'Invalid year or month.'},
            status=400
        )

    year, month, search = filters

    analytics = get_leave_analytics(
        year,
        month,
        search
    )

    current_year = timezone.localdate().year

    years = set(
        range(current_year - 5, current_year + 2)
    )

    years.add(year)

    for start_date, end_date in (
        LeaveApplication.objects.values_list(
            'start_date',
            'end_date'
        )
    ):

        years.update(
            range(
                start_date.year,
                end_date.year + 1
            )
        )

    return Response({

        'analytics': analytics,

        'filters': {
            'year': year,
            'month': month,
            'search': search,
        },

        'available_years': sorted(
            years,
            reverse=True
        ),

        'available_months': [

            {
                'value': number,
                'label': calendar.month_name[number]
            }

            for number in range(1, 13)

        ],

        'today': timezone.localdate(),

    })


# ==================================================
# CSV SECURITY
# ==================================================

def safe_csv_text(value):

    value = str(value)

    if value.lstrip().startswith(
        ('=', '+', '-', '@')
    ) or value.startswith(
        ('\t', '\r', '\n')
    ):

        return "'" + value

    return value


# ==================================================
# LEAVE ANALYTICS CSV EXPORT
# ==================================================

@never_cache
@api_view(['GET'])
@permission_classes([IsAdmin])
def export_leave_analytics_api(request):

    filters = get_report_filters(request)

    if filters is None:

        return Response(
            {'message': 'Invalid year or month.'},
            status=400
        )

    year, month, search = filters

    analytics = get_leave_analytics(
        year,
        month,
        search
    )

    summary = analytics['summary']

    response = HttpResponse(
        content_type='text/csv; charset=utf-8'
    )

    response['Content-Disposition'] = (
        f'attachment; '
        f'filename="EduTrack_Leave_Report_{year}_{month}.csv"'
    )

    response.write('\ufeff')

    writer = csv.writer(response)

    writer.writerow([
        'EduTrack - Leave Analytics Report'
    ])

    writer.writerow([
        'Generated Date',
        timezone.localdate()
    ])

    writer.writerow([
        'Period Start',
        analytics['period_start']
    ])

    writer.writerow([
        'Period End',
        analytics['period_end']
    ])

    writer.writerow([
        'Student Search',
        safe_csv_text(search)
    ])

    writer.writerow([])

    writer.writerow(['Leave Summary'])

    writer.writerow([
        'Total Applications',
        summary['total']
    ])

    writer.writerow([
        'Pending',
        summary['pending']
    ])

    writer.writerow([
        'Approved',
        summary['approved']
    ])

    writer.writerow([
        'Rejected',
        summary['rejected']
    ])

    writer.writerow([
        'Cancelled',
        summary['cancelled']
    ])

    writer.writerow([
        'Approved Calendar Leave Days',
        analytics['approved_days']
    ])

    writer.writerow([
        'Approval Percentage',
        analytics['approval_percentage']
    ])

    writer.writerow([])

    writer.writerow(['Student-wise Leave Report'])

    writer.writerow([

        'Student ID',

        'Student Name',

        'Total Applications',

        'Pending',

        'Approved',

        'Rejected',

        'Cancelled',

        'Approved Calendar Leave Days',

    ])

    for student in analytics['student_report']:

        writer.writerow([

            safe_csv_text(student['student_id']),

            safe_csv_text(student['student_name']),

            student['total'],

            student['pending'],

            student['approved'],

            student['rejected'],

            student['cancelled'],

            student['approved_days'],

        ])

    writer.writerow([])

    writer.writerow(['Leave Type Distribution'])

    writer.writerow([
        'Leave Type',
        'Applications'
    ])

    for record in analytics['leave_type_report']:

        writer.writerow([

            safe_csv_text(record['type']),

            record['count'],

        ])

    writer.writerow([])

    writer.writerow([
        'Monthly Applications - Full Selected Year'
    ])

    writer.writerow([

        'Month',

        'Total',

        'Approved',

        'Rejected',

    ])

    for record in analytics['monthly_report']:

        writer.writerow([

            record['month'],

            record['total'],

            record['approved'],

            record['rejected'],

        ])

    return response