from calendar import month_name
from django.views.decorators.cache import never_cache

from reports.views import (
    export_report,
    export_consolidated_student,
)
from django.core.paginator import Paginator
from django.db.models import Q, Model
from django.shortcuts import get_object_or_404
from django.utils import timezone

from rest_framework.decorators import (
    api_view,
    permission_classes,
)
from rest_framework.response import Response

from .permissions import IsAdmin

from students.models import Student
from trainers.models import Trainer
from courses.models import Course, Enrollment
from attendance.models import Attendance
from fees.models import FeePayment
from leaves.models import LeaveApplication
from learning.models import PracticalTask, StudentPresentation

from django.db.models import Sum
from decimal import Decimal

from reports.utils import (
    calculate_percentage,
    get_student_performance_reports,
    get_attendance_leave_reports,
    get_financial_reports,
    get_course_performance_reports,
    get_trainer_performance_reports,
    get_consolidated_student_report,
)


def person_data(person):

    return {
        'id': person.id,
        'code': (
            person.student_id
            if isinstance(person, Student)
            else person.trainer_id
        ),
        'name': (
            person.user.get_full_name()
            or person.user.username
        ),
        'status': person.status,
    }


def course_data(course):

    return {
        'id': course.id,
        'course_code': course.course_code,
        'course_name': course.course_name,
        'status': course.status,
    }


def report_row(row):

    result = {}

    for key, value in row.items():

        if isinstance(value, (Student, Trainer)):

            result[key] = person_data(value)

        elif isinstance(value, Course):

            result[key] = course_data(value)

        elif isinstance(value, Enrollment):

            result[key] = {
                'id': value.id,
                'status': value.status,
                'enrollment_date': value.enrollment_date,
                'course': course_data(value.course),
            }

        elif isinstance(value, Model):

            result[key] = value.pk

        elif isinstance(value, list):

            result[key] = [
                report_row(item)
                if isinstance(item, dict)
                else item
                for item in value
            ]

        else:

            result[key] = value

    return result


def get_filters(request, financial=False):

    today = timezone.localdate()

    search = request.GET.get('search', '').strip()[:200]

    course_id = request.GET.get('course', '')

    if not (
        course_id.isascii()
        and course_id.isdigit()
        and len(course_id) <= 18
        and int(course_id) > 0
    ):
        course_id = None

    try:

        year = int(
            request.GET.get('year', today.year)
        )

    except (ValueError, TypeError):

        year = today.year

    if not 2000 <= year <= today.year:

        year = today.year

    default_month = 0 if financial else today.month

    try:

        month = int(
            request.GET.get('month', default_month)
        )

    except (ValueError, TypeError):

        month = default_month

    minimum_month = 0 if financial else 1

    if not minimum_month <= month <= 12:

        month = default_month

    return {
        'search': search,
        'course_id': course_id,
        'status': request.GET.get('status', ''),
        'progress_level': request.GET.get(
            'progress_level', ''
        ),
        'payment_status': request.GET.get(
            'payment_status', ''
        ),
        'year': year,
        'month': month,
    }


def paginated_report(request, reports, summary, filters):

    paginator = Paginator(reports, 10)

    page = paginator.get_page(
        request.GET.get('page')
    )

    return Response({
        'count': paginator.count,
        'page': page.number,
        'total_pages': paginator.num_pages,
        'page_size': 10,
        'results': [
            report_row(row)
            for row in page.object_list
        ],
        'summary': summary,
        'filters': filters,
        'courses': [
            course_data(course)
            for course in Course.objects.order_by(
                'course_name'
            )
        ],
        'years': list(
            range(
                timezone.localdate().year,
                1999,
                -1
            )
        ),
        'months': [
            {
                'value': number,
                'label': month_name[number],
            }
            for number in range(1, 13)
        ],
    })


@api_view(['GET'])
@permission_classes([IsAdmin])
def reports_dashboard_api(request):

    today = timezone.localdate()

    attendance = Attendance.objects.filter(
        date=today
    )

    payments = FeePayment.objects.filter(
        status='completed'
    )

    def collected(queryset):

        return queryset.aggregate(
            total=Sum('amount')
        )['total'] or Decimal('0.00')

    return Response({

        'today': today,

        'total_students': Student.objects.count(),

        'active_students': Student.objects.filter(
            status='active'
        ).count(),

        'completed_students': Student.objects.filter(
            status='completed'
        ).count(),

        'total_trainers': Trainer.objects.count(),

        'active_trainers': Trainer.objects.filter(
            status='active'
        ).count(),

        'total_courses': Course.objects.count(),

        'active_courses': Course.objects.filter(
            status='active'
        ).count(),

        'active_enrollments': Enrollment.objects.filter(
            status='active'
        ).count(),

        'present_today': attendance.filter(
            status='present'
        ).count(),

        'absent_today': attendance.filter(
            status='absent'
        ).count(),

        'leave_today': attendance.filter(
            status='leave'
        ).count(),

        'total_collected': collected(payments),

        'monthly_collected': collected(
            payments.filter(
                payment_date__year=today.year,
                payment_date__month=today.month
            )
        ),

        'today_collected': collected(
            payments.filter(payment_date=today)
        ),

        'pending_leaves': LeaveApplication.objects.filter(
            status='pending'
        ).count(),

        'approved_leaves': LeaveApplication.objects.filter(
            status='approved'
        ).count(),

        'total_tasks': PracticalTask.objects.count(),

        'completed_tasks': PracticalTask.objects.filter(
            status='completed'
        ).count(),

        'pending_task_reviews': PracticalTask.objects.filter(
            status='submitted'
        ).count(),

        'total_presentations': (
            StudentPresentation.objects.count()
        ),

        'completed_presentations': (
            StudentPresentation.objects.filter(
                status='completed'
            ).count()
        ),

        'upcoming_presentations': (
            StudentPresentation.objects.filter(
                status__in=['scheduled', 'rescheduled'],
                scheduled_date__gte=today
            ).count()
        ),

    })


@api_view(['GET'])
@permission_classes([IsAdmin])
def student_performance_api(request):

    filters = get_filters(request)

    reports = get_student_performance_reports(
        search=filters['search'],
        course_id=filters['course_id'],
        status=filters['status'],
    )

    levels = [
        'Excellent',
        'Good',
        'Average',
        'Needs Improvement',
        'No Activity',
    ]

    if filters['progress_level'] in levels:

        reports = [
            row for row in reports
            if row['progress_level']
            == filters['progress_level']
        ]

    active_reports = [
        row for row in reports
        if row['progress_level'] != 'No Activity'
    ]

    summary = {

        'total_records': len(reports),

        'total_students': len({
            row['student'].id
            for row in reports
        }),

        'average_progress': (
            round(
                sum(
                    row['overall_progress']
                    for row in active_reports
                ) / len(active_reports),
                2
            )
            if active_reports else 0
        ),

        'excellent_count': sum(
            row['progress_level'] == 'Excellent'
            for row in reports
        ),

        'good_count': sum(
            row['progress_level'] == 'Good'
            for row in reports
        ),

        'average_count': sum(
            row['progress_level'] == 'Average'
            for row in reports
        ),

        'improvement_count': sum(
            row['progress_level'] == 'Needs Improvement'
            for row in reports
        ),

        'no_activity_count': sum(
            row['progress_level'] == 'No Activity'
            for row in reports
        ),

    }

    return paginated_report(
        request, reports, summary, filters
    )


@api_view(['GET'])
@permission_classes([IsAdmin])
def attendance_leave_report_api(request):

    filters = get_filters(request)

    reports = get_attendance_leave_reports(
        year=filters['year'],
        month=filters['month'],
        search=filters['search'],
        course_id=filters['course_id'],
    )

    summary = {
        'total_students': len(reports),
    }

    fields = {

        'total_present': 'present_days',
        'total_absent': 'absent_days',
        'total_recorded_leave': 'recorded_leave_days',
        'total_approved_leave': 'approved_leave_days',
        'total_pending_leaves': 'pending_leaves',
        'total_morning_sessions': 'morning_sessions',
        'total_afternoon_sessions': 'afternoon_sessions',
        'total_recorded_days': 'total_recorded_days',

    }

    for key, field in fields.items():

        summary[key] = sum(
            row[field] for row in reports
        )

    summary['overall_attendance'] = calculate_percentage(
        summary['total_present'],
        summary['total_recorded_days']
    )

    return paginated_report(
        request, reports, summary, filters
    )


@api_view(['GET'])
@permission_classes([IsAdmin])
def financial_report_api(request):

    filters = get_filters(
        request,
        financial=True
    )

    data = get_financial_reports(
        year=filters['year'],
        month=filters['month'],
        search=filters['search'],
        course_id=filters['course_id'],
    )

    reports = data.pop('reports')

    if filters['payment_status'] in [
        'Fully Paid',
        'Partially Paid',
        'Unpaid',
    ]:

        reports = [
            row for row in reports
            if row['payment_status']
            == filters['payment_status']
        ]

    data['filtered_accounts'] = len(reports)

    return paginated_report(
        request, reports, data, filters
    )


@api_view(['GET'])
@permission_classes([IsAdmin])
def course_performance_api(request):

    filters = get_filters(request)

    reports = get_course_performance_reports(
        search=filters['search'],
        status=filters['status'],
    )

    summary = {

        'total_courses': len(reports),

        'total_enrollments': sum(
            row['total_enrollments']
            for row in reports
        ),

        'total_active_enrollments': sum(
            row['active_enrollments']
            for row in reports
        ),

        'total_completed_enrollments': sum(
            row['completed_enrollments']
            for row in reports
        ),

        'total_discontinued_enrollments': sum(
            row['discontinued_enrollments']
            for row in reports
        ),

        'chart_data': [
            {
                'name': row['course'].course_name,
                'topics': row['topic_progress'],
                'tasks': row['task_completion'],
                'presentations': (
                    row['presentation_completion']
                ),
            }
            for row in reports
        ],

    }

    return paginated_report(
        request, reports, summary, filters
    )


@api_view(['GET'])
@permission_classes([IsAdmin])
def trainer_performance_api(request):

    filters = get_filters(request)

    reports = get_trainer_performance_reports(
        search=filters['search'],
        status=filters['status'],
    )

    summary = {

        'total_trainers': len(reports),

        'total_tasks_assigned': sum(
            row['total_tasks_assigned']
            for row in reports
        ),

        'total_reviews': sum(
            row['total_reviews']
            for row in reports
        ),

        'total_pending_reviews': sum(
            row['pending_reviews']
            for row in reports
        ),

        'total_evaluations': sum(
            row['total_evaluations']
            for row in reports
        ),

        'chart_data': [
            {
                'name': person_data(
                    row['trainer']
                )['name'],
                'tasks': row['total_tasks_assigned'],
                'reviews': row['total_reviews'],
                'evaluations': row['total_evaluations'],
            }
            for row in reports
        ],

    }

    return paginated_report(
        request, reports, summary, filters
    )


@api_view(['GET'])
@permission_classes([IsAdmin])
def consolidated_student_list_api(request):

    filters = get_filters(request)

    students = Student.objects.select_related(
        'user'
    ).all()

    search = filters['search']

    if search:

        students = students.filter(
            Q(student_id__icontains=search)
            | Q(user__first_name__icontains=search)
            | Q(user__last_name__icontains=search)
            | Q(user__username__icontains=search)
        )

    if filters['status'] in [
        'active',
        'inactive',
        'completed',
        'discontinued',
    ]:

        students = students.filter(
            status=filters['status']
        )

    students = students.order_by('student_id')

    reports = [
        {'student': student}
        for student in students
    ]

    return paginated_report(
        request,
        reports,
        {'total_students': len(reports)},
        filters
    )


@api_view(['GET'])
@permission_classes([IsAdmin])
def consolidated_student_report_api(request, id):

    student = get_object_or_404(
        Student.objects.select_related('user'),
        id=id
    )

    data = get_consolidated_student_report(student)

    data['student'] = person_data(student)

    data['enrollments'] = [
        {
            'id': enrollment.id,
            'course': course_data(enrollment.course),
            'status': enrollment.status,
            'enrollment_date': enrollment.enrollment_date,
        }
        for enrollment in data['enrollments']
    ]

    data['recent_attendance'] = list(
        data['recent_attendance'].values(
            'id',
            'date',
            'status',
            'check_in',
            'check_out',
            'morning_session',
            'afternoon_session',
        )
    )

    data['leaves'] = list(
        data['leaves'].values(
            'id',
            'start_date',
            'end_date',
            'status',
        )
    )

    data['fee_reports'] = [
        report_row(row)
        for row in data['fee_reports']
    ]

    data['payments'] = list(
        data['payments'].values(
            'id',
            'amount',
            'payment_date',
            'payment_method',
            'status',
            'fee_account__enrollment__course__course_name',
        )
    )

    learning_reports = []

    for row in data['learning_reports']:

        result = report_row(row)

        result['topic_details'] = [
            {
                'id': topic['topic'].id,
                'topic_name': topic['topic'].topic_name,
                'status': topic['status'],
                'remarks': topic['remarks'],
            }
            for topic in row['topic_details']
        ]

        learning_reports.append(result)

    data['learning_reports'] = learning_reports

    data['tasks'] = list(
        data['tasks'].values(
            'id',
            'title',
            'status',
            'due_date',
            'enrollment__course__course_name',
        )
    )

    data['presentations'] = list(
        data['presentations'].values(
            'id',
            'title',
            'status',
            'scheduled_date',
            'score',
            'trainer_feedback',
            'enrollment__course__course_name',
        )
    )

    data['report_date'] = timezone.localdate()

    return Response(data)
@never_cache
@api_view(['GET'])
@permission_classes([IsAdmin])
def export_report_api(request, report_type, file_format):

    return export_report(
        request._request,
        report_type,
        file_format
    )


@never_cache
@api_view(['GET'])
@permission_classes([IsAdmin])
def export_consolidated_student_api(request, id, file_format):

    return export_consolidated_student(
        request._request,
        id,
        file_format
    )