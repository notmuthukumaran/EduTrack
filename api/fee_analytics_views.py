from django.db.models import Min
from django.utils import timezone
from django.views.decorators.cache import never_cache
import csv

from django.http import HttpResponse
from rest_framework import status
from rest_framework.decorators import (
    api_view,
    permission_classes,
)
from rest_framework.response import Response

from courses.models import Course
from fees.models import FeePayment
from fees.utils import get_fee_analytics

from .permissions import IsAdmin
from .fee_analytics_serializers import (
    FeeAnalyticsSerializer,
)


@never_cache
@api_view(['GET'])
@permission_classes([IsAdmin])
def fee_analytics_api(request):

    current_year = timezone.localdate().year


    # Year filter

    year_value = request.query_params.get(
        'year',
        str(current_year)
    )

    try:

        year = int(year_value)

    except (ValueError, TypeError):

        return Response(

            {
                'message': 'Invalid year.'
            },

            status=status.HTTP_400_BAD_REQUEST

        )


    if year < 1900 or year > current_year:

        return Response(

            {
                'message': 'Year is outside the allowed range.'
            },

            status=status.HTTP_400_BAD_REQUEST

        )


    # Course filter

    course_value = request.query_params.get(
        'course_id',
        ''
    )

    course_id = None


    if course_value:

        try:

            course_id = int(course_value)

        except (ValueError, TypeError):

            return Response(

                {
                    'message': 'Invalid course ID.'
                },

                status=status.HTTP_400_BAD_REQUEST

            )


        if not Course.objects.filter(
            id=course_id
        ).exists():

            return Response(

                {
                    'message': 'Course not found.'
                },

                status=status.HTTP_404_NOT_FOUND

            )


    # Existing financial calculations

    analytics = get_fee_analytics(

        year=year,

        course_id=course_id,

    )


    serializer = FeeAnalyticsSerializer(
        analytics
    )


    # Available years

    earliest_payment = FeePayment.objects.filter(

        status='completed'

    ).aggregate(

        earliest=Min('payment_date')

    )['earliest']


    earliest_year = (

        earliest_payment.year

        if earliest_payment

        else current_year

    )


    start_year = max(
        1900,
        min(earliest_year, year, current_year)
    )


    available_years = list(

        range(

            current_year,

            start_year - 1,

            -1

        )

    )


    # Available courses

    courses = Course.objects.all().order_by(

        'course_name'

    ).values(

        'id',

        'course_code',

        'course_name',

        'status',

    )


    # Final response

    return Response({

        'filters': {

            'year': year,

            'course_id': course_id,

        },

        'available_years': available_years,

        'available_courses': list(courses),

        'analytics': serializer.data,

        'report_scope': {

            'financial_summary': 'all_time',

            'monthly_report': 'selected_year',

            'payment_method_report': 'selected_year',

            'course_report': 'all_time',

            'yearly_collection': 'selected_year',

        },

        'currency': 'INR',

        'generated_at': timezone.now().isoformat(),

    })
def safe_csv_text(value):

    text = str(value or '')

    if text.lstrip().startswith(
        ('=', '+', '-', '@')
    ) or text.startswith(('\t', '\r', '\n')):

        return "'" + text

    return text


@never_cache
@api_view(['GET'])
@permission_classes([IsAdmin])
def export_fee_analytics_api(request):

    current_year = timezone.localdate().year

    year_value = request.query_params.get(
        'year',
        str(current_year)
    )

    course_value = request.query_params.get(
        'course_id',
        ''
    )


    # Validate year

    try:

        year = int(year_value)

    except (ValueError, TypeError):

        return Response(
            {'message': 'Invalid year.'},
            status=status.HTTP_400_BAD_REQUEST
        )


    if year < 1900 or year > current_year:

        return Response(
            {'message': 'Invalid year range.'},
            status=status.HTTP_400_BAD_REQUEST
        )


    # Validate course

    course_id = None

    course_name = 'All Courses'


    if course_value:

        try:

            course_id = int(course_value)

        except (ValueError, TypeError):

            return Response(
                {'message': 'Invalid course ID.'},
                status=status.HTTP_400_BAD_REQUEST
            )


        course = Course.objects.filter(
            id=course_id
        ).first()


        if not course:

            return Response(
                {'message': 'Course not found.'},
                status=status.HTTP_404_NOT_FOUND
            )


        course_name = course.course_name


    # Financial calculations

    analytics = get_fee_analytics(

        year=year,

        course_id=course_id,

    )


    # CSV response

    response = HttpResponse(

        content_type='text/csv; charset=utf-8'

    )


    course_suffix = (

        f'course_{course_id}'

        if course_id

        else 'all_courses'

    )


    filename = (
        f'EduTrack_Financial_Report_'
        f'{year}_{course_suffix}.csv'
    )


    response['Content-Disposition'] = (
        f'attachment; filename="{filename}"'
    )


    # Excel UTF-8 compatibility

    response.write('\ufeff')

    writer = csv.writer(response)


    # Report information

    writer.writerow([
        'EDUTRACK FINANCIAL ANALYTICS REPORT'
    ])

    writer.writerow([
        'Generated On',
        timezone.localtime().strftime(
            '%d-%m-%Y %I:%M %p'
        )
    ])

    writer.writerow([
        'Collection Year',
        year
    ])

    writer.writerow([
        'Course',
        safe_csv_text(course_name)
    ])

    writer.writerow([
        'Currency',
        'INR'
    ])

    writer.writerow([])


    # Lifetime financial summary

    writer.writerow([
        'LIFETIME FINANCIAL SUMMARY'
    ])

    writer.writerow([
        'Description',
        'Amount (INR)'
    ])

    writer.writerow([
        'Original Fees',
        analytics['total_original']
    ])

    writer.writerow([
        'Total Discounts',
        analytics['total_discount']
    ])

    writer.writerow([
        'Total Payable',
        analytics['total_payable']
    ])

    writer.writerow([
        'Total Collected',
        analytics['total_collected']
    ])

    writer.writerow([
        'Outstanding Balance',
        analytics['total_outstanding']
    ])

    writer.writerow([
        'Collection Percentage',
        f"{analytics['collection_percentage']:.2f}%"
    ])

    writer.writerow([])


    # Selected year collection

    writer.writerow([
        'SELECTED YEAR COLLECTION'
    ])

    writer.writerow([
        'Year',
        'Collected Amount (INR)'
    ])

    writer.writerow([
        year,
        analytics['yearly_collection']
    ])

    writer.writerow([])


    # Monthly financial report

    writer.writerow([
        'MONTHLY COLLECTION REPORT'
    ])

    writer.writerow([
        'Month',
        'Collected Amount (INR)'
    ])


    for item in analytics['monthly_report']:

        writer.writerow([

            safe_csv_text(item['month']),

            item['amount'],

        ])


    writer.writerow([])


    # Payment method report

    writer.writerow([
        'PAYMENT METHOD REPORT'
    ])

    writer.writerow([
        'Payment Method',
        'Collected Amount (INR)'
    ])


    for item in analytics['payment_method_report']:

        writer.writerow([

            safe_csv_text(item['method']),

            item['amount'],

        ])


    writer.writerow([])


    # Course financial report

    writer.writerow([
        'COURSE-WISE LIFETIME FINANCIAL REPORT'
    ])


    writer.writerow([

        'Course Code',

        'Course Name',

        'Fee Accounts',

        'Original Fees (INR)',

        'Discount (INR)',

        'Payable (INR)',

        'Collected (INR)',

        'Outstanding (INR)',

    ])


    for item in analytics['course_report']:

        writer.writerow([

            safe_csv_text(item['course_code']),

            safe_csv_text(item['course_name']),

            item['account_count'],

            item['original_fee'],

            item['discount'],

            item['payable'],

            item['collected'],

            item['outstanding'],

        ])


    writer.writerow([])

    writer.writerow([
        'REPORT NOTES'
    ])

    writer.writerow([
        'Cancelled payments are excluded from collections.'
    ])

    writer.writerow([
        'Financial summary and course reports show lifetime values.'
    ])

    writer.writerow([
        'Monthly and payment method reports use the selected year.'
    ])

    writer.writerow([
        'All amounts are expressed in Indian Rupees.'
    ])


    return response