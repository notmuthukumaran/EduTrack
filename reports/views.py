from django.contrib.auth.decorators import login_required
from institute_settings.models import InstituteSettings
from django.http import HttpResponseForbidden
from django.shortcuts import render
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_GET
from django.core.paginator import Paginator
from calendar import month_name
from .utils import get_financial_reports
from .utils import (
    get_attendance_leave_reports,
    calculate_percentage,
)
from .utils import get_student_performance_reports
from django.shortcuts import get_object_or_404
from django.db.models import Q
from django.http import HttpResponseBadRequest

from .export_utils import (
    export_csv,
    export_pdf,
    student_performance_export_data,
    attendance_leave_export_data,
    financial_export_data,
    course_performance_export_data,
    trainer_performance_export_data,
    consolidated_student_export_data,
)
from .utils import get_consolidated_student_report
from .utils import (
    get_course_performance_reports,
    get_trainer_performance_reports,
)
from students.models import Student
from trainers.models import Trainer
from courses.models import Course, Enrollment
from attendance.models import Attendance
from fees.models import FeePayment
from leaves.models import LeaveApplication
from learning.models import StudentPresentation, PracticalTask

from django.db.models import Sum
from django.utils import timezone
from decimal import Decimal


@login_required
@never_cache
@require_GET
def reports_dashboard(request):

    if request.user.role != 'admin':

        return HttpResponseForbidden('Access denied.')

    today = timezone.localdate()

    # Student statistics

    total_students = Student.objects.count()

    active_students = Student.objects.filter(
        status='active'
    ).count()

    completed_students = Student.objects.filter(
        status='completed'
    ).count()


    # Trainer statistics

    total_trainers = Trainer.objects.count()

    active_trainers = Trainer.objects.filter(
        status='active'
    ).count()


    # Course statistics

    total_courses = Course.objects.count()

    active_courses = Course.objects.filter(
        status='active'
    ).count()

    active_enrollments = Enrollment.objects.filter(
        status='active'
    ).count()


    # Today's attendance statistics

    today_attendance = Attendance.objects.filter(
        date=today
    )

    present_today = today_attendance.filter(
        status='present'
    ).count()

    absent_today = today_attendance.filter(
        status='absent'
    ).count()

    leave_today = today_attendance.filter(
        status='leave'
    ).count()


    # Financial statistics

    completed_payments = FeePayment.objects.filter(
        status='completed'
    )

    total_collected = completed_payments.aggregate(
        total=Sum('amount')
    )['total'] or Decimal('0.00')

    monthly_collected = completed_payments.filter(
        payment_date__year=today.year,
        payment_date__month=today.month
    ).aggregate(
        total=Sum('amount')
    )['total'] or Decimal('0.00')

    today_collected = completed_payments.filter(
        payment_date=today
    ).aggregate(
        total=Sum('amount')
    )['total'] or Decimal('0.00')


    # Leave statistics

    pending_leaves = LeaveApplication.objects.filter(
        status='pending'
    ).count()

    approved_leaves = LeaveApplication.objects.filter(
        status='approved'
    ).count()


    # Practical task statistics

    total_tasks = PracticalTask.objects.count()

    completed_tasks = PracticalTask.objects.filter(
        status='completed'
    ).count()

    pending_task_reviews = PracticalTask.objects.filter(
        status='submitted'
    ).count()


    # Presentation statistics

    total_presentations = StudentPresentation.objects.count()

    completed_presentations = StudentPresentation.objects.filter(
        status='completed'
    ).count()

    upcoming_presentations = StudentPresentation.objects.filter(
        status__in=['scheduled', 'rescheduled'],
        scheduled_date__gte=today
    ).count()


    context = {

        'today': today,

        'total_students': total_students,
        'active_students': active_students,
        'completed_students': completed_students,

        'total_trainers': total_trainers,
        'active_trainers': active_trainers,

        'total_courses': total_courses,
        'active_courses': active_courses,
        'active_enrollments': active_enrollments,

        'present_today': present_today,
        'absent_today': absent_today,
        'leave_today': leave_today,

        'total_collected': total_collected,
        'monthly_collected': monthly_collected,
        'today_collected': today_collected,

        'pending_leaves': pending_leaves,
        'approved_leaves': approved_leaves,

        'total_tasks': total_tasks,
        'completed_tasks': completed_tasks,
        'pending_task_reviews': pending_task_reviews,

        'total_presentations': total_presentations,
        'completed_presentations': completed_presentations,
        'upcoming_presentations': upcoming_presentations,

    }

    return render(
        request,
        'reports/reports_dashboard.html',
        context
    )
@login_required
@never_cache
@require_GET
def student_performance_report(request):

    if request.user.role != 'admin':

        return HttpResponseForbidden('Access denied.')

    search = request.GET.get('search', '').strip()

    course_id = request.GET.get('course', '')

    status = request.GET.get('status', '')

    progress_level = request.GET.get('progress_level', '')

    reports = get_student_performance_reports(
        search=search,
        course_id=course_id,
        status=status
    )

    if progress_level in [
        'Excellent',
        'Good',
        'Average',
        'Needs Improvement',
        'No Activity'
    ]:

        reports = [
            report for report in reports
            if report['progress_level'] == progress_level
        ]

    total_records = len(reports)

    total_students = len({
        report['student'].id
        for report in reports
    })

    active_reports = [
        report for report in reports
        if report['progress_level'] != 'No Activity'
    ]

    average_progress = (
        round(
            sum(
                report['overall_progress']
                for report in active_reports
            ) / len(active_reports),
            2
        )
        if active_reports else 0
    )

    excellent_count = sum(
        report['progress_level'] == 'Excellent'
        for report in reports
    )

    good_count = sum(
        report['progress_level'] == 'Good'
        for report in reports
    )

    average_count = sum(
        report['progress_level'] == 'Average'
        for report in reports
    )

    improvement_count = sum(
        report['progress_level'] == 'Needs Improvement'
        for report in reports
    )

    no_activity_count = sum(
        report['progress_level'] == 'No Activity'
        for report in reports
    )

    paginator = Paginator(reports, 10)

    page_obj = paginator.get_page(
        request.GET.get('page')
    )

    filters = request.GET.copy()

    filters.pop('page', None)

    context = {

        'page_obj': page_obj,

        'courses': Course.objects.all().order_by(
            'course_name'
        ),

        'search': search,

        'course_id': course_id,

        'status': status,

        'progress_level': progress_level,

        'total_records': total_records,

        'total_students': total_students,

        'average_progress': average_progress,

        'excellent_count': excellent_count,

        'good_count': good_count,

        'average_count': average_count,

        'improvement_count': improvement_count,

        'no_activity_count': no_activity_count,

        'filter_query': filters.urlencode(),

    }

    return render(
        request,
        'reports/student_performance_report.html',
        context
    )
@login_required
@never_cache
@require_GET
def attendance_leave_report(request):

    if request.user.role != 'admin':

        return HttpResponseForbidden('Access denied.')

    today = timezone.localdate()

    search = request.GET.get('search', '').strip()

    course_id = request.GET.get('course', '')

    try:

        year = int(
            request.GET.get('year', today.year)
        )

    except (ValueError, TypeError):

        year = today.year

    try:

        month = int(
            request.GET.get('month', today.month)
        )

    except (ValueError, TypeError):

        month = today.month

    if year < 2000 or year > today.year:

        year = today.year

    if month < 1 or month > 12:

        month = today.month

    reports = get_attendance_leave_reports(
        year=year,
        month=month,
        search=search,
        course_id=course_id
    )

    total_students = len(reports)

    total_present = sum(
        report['present_days']
        for report in reports
    )

    total_absent = sum(
        report['absent_days']
        for report in reports
    )

    total_recorded_leave = sum(
        report['recorded_leave_days']
        for report in reports
    )

    total_approved_leave = sum(
        report['approved_leave_days']
        for report in reports
    )

    total_pending_leaves = sum(
        report['pending_leaves']
        for report in reports
    )

    total_morning_sessions = sum(
        report['morning_sessions']
        for report in reports
    )

    total_afternoon_sessions = sum(
        report['afternoon_sessions']
        for report in reports
    )

    total_recorded_days = (
        total_present
        + total_absent
        + total_recorded_leave
    )

    overall_attendance = calculate_percentage(
        total_present,
        total_recorded_days
    )

    paginator = Paginator(reports, 10)

    page_obj = paginator.get_page(
        request.GET.get('page')
    )

    filters = request.GET.copy()

    filters.pop('page', None)

    context = {

        'page_obj': page_obj,

        'courses': Course.objects.all().order_by(
            'course_name'
        ),

        'search': search,

        'course_id': course_id,

        'year': year,

        'month': month,

        'selected_month_name': month_name[month],

        'years': range(
            today.year,
            1999,
            -1
        ),

        'months': [
            (number, month_name[number])
            for number in range(1, 13)
        ],

        'total_students': total_students,

        'total_present': total_present,

        'total_absent': total_absent,

        'total_recorded_leave': total_recorded_leave,

        'total_approved_leave': total_approved_leave,

        'total_pending_leaves': total_pending_leaves,

        'total_morning_sessions': total_morning_sessions,

        'total_afternoon_sessions': total_afternoon_sessions,

        'total_recorded_days': total_recorded_days,

        'overall_attendance': overall_attendance,

        'filter_query': filters.urlencode(),

    }

    return render(
        request,
        'reports/attendance_leave_report.html',
        context
    )
@login_required
@never_cache
@require_GET
def financial_report(request):

    if request.user.role != 'admin':

        return HttpResponseForbidden('Access denied.')

    today = timezone.localdate()

    search = request.GET.get('search', '').strip()

    course_id = request.GET.get('course', '')

    payment_status = request.GET.get(
        'payment_status',
        ''
    )

    try:

        year = int(
            request.GET.get('year', today.year)
        )

    except (ValueError, TypeError):

        year = today.year

    try:

        month = int(
            request.GET.get('month', 0)
        )

    except (ValueError, TypeError):

        month = 0

    if year < 2000 or year > today.year:

        year = today.year

    if month < 0 or month > 12:

        month = 0

    data = get_financial_reports(
        year=year,
        month=month,
        search=search,
        course_id=course_id
    )

    reports = data['reports']

    if payment_status in [
        'Fully Paid',
        'Partially Paid',
        'Unpaid'
    ]:

        reports = [
            report for report in reports
            if report['payment_status'] == payment_status
        ]

    paginator = Paginator(reports, 10)

    page_obj = paginator.get_page(
        request.GET.get('page')
    )

    filters = request.GET.copy()

    filters.pop('page', None)

    monthly_chart_data = [
        float(amount)
        for amount in data['monthly_collections']
    ]

    method_chart_labels = [
        method['label']
        for method in data['payment_methods']
    ]

    method_chart_values = [
        float(method['total'])
        for method in data['payment_methods']
    ]

    context = {

        **data,

        'page_obj': page_obj,

        'search': search,

        'course_id': course_id,

        'payment_status': payment_status,

        'year': year,

        'month': month,

        'courses': Course.objects.all().order_by(
            'course_name'
        ),

        'years': range(
            today.year,
            1999,
            -1
        ),

        'months': [
            (number, month_name[number])
            for number in range(1, 13)
        ],

        'selected_period': (
            f'{month_name[month]} {year}'
            if month else str(year)
        ),

        'monthly_chart_data': monthly_chart_data,

        'method_chart_labels': method_chart_labels,

        'method_chart_values': method_chart_values,

        'filter_query': filters.urlencode(),

    }

    return render(
        request,
        'reports/financial_report.html',
        context
    )
@login_required
@never_cache
@require_GET
def course_performance_report(request):

    if request.user.role != 'admin':

        return HttpResponseForbidden('Access denied.')

    search = request.GET.get('search', '').strip()

    status = request.GET.get('status', '')

    reports = get_course_performance_reports(
        search=search,
        status=status
    )

    paginator = Paginator(reports, 10)

    page_obj = paginator.get_page(
        request.GET.get('page')
    )

    filters = request.GET.copy()

    filters.pop('page', None)

    context = {

        'page_obj': page_obj,

        'search': search,

        'status': status,

        'total_courses': len(reports),

        'total_enrollments': sum(
            report['total_enrollments']
            for report in reports
        ),

        'total_active_enrollments': sum(
            report['active_enrollments']
            for report in reports
        ),

        'total_completed_enrollments': sum(
            report['completed_enrollments']
            for report in reports
        ),

        'total_discontinued_enrollments': sum(
            report['discontinued_enrollments']
            for report in reports
        ),

        'chart_labels': [
            report['course'].course_name
            for report in reports
        ],

        'chart_topic_progress': [
            report['topic_progress']
            for report in reports
        ],

        'chart_task_progress': [
            report['task_completion']
            for report in reports
        ],

        'chart_presentation_progress': [
            report['presentation_completion']
            for report in reports
        ],

        'filter_query': filters.urlencode(),

    }

    return render(
        request,
        'reports/course_performance_report.html',
        context
    )
@login_required
@never_cache
@require_GET
def trainer_performance_report(request):

    if request.user.role != 'admin':

        return HttpResponseForbidden('Access denied.')

    search = request.GET.get('search', '').strip()

    status = request.GET.get('status', '')

    reports = get_trainer_performance_reports(
        search=search,
        status=status
    )

    paginator = Paginator(reports, 10)

    page_obj = paginator.get_page(
        request.GET.get('page')
    )

    filters = request.GET.copy()

    filters.pop('page', None)

    context = {

        'page_obj': page_obj,

        'search': search,

        'status': status,

        'total_trainers': len(reports),

        'total_tasks_assigned': sum(
            report['total_tasks_assigned']
            for report in reports
        ),

        'total_reviews': sum(
            report['total_reviews']
            for report in reports
        ),

        'total_pending_reviews': sum(
            report['pending_reviews']
            for report in reports
        ),

        'total_evaluations': sum(
            report['total_evaluations']
            for report in reports
        ),

        'chart_labels': [
            report['trainer'].user.get_full_name()
            or report['trainer'].user.username
            for report in reports
        ],

        'chart_tasks': [
            report['total_tasks_assigned']
            for report in reports
        ],

        'chart_reviews': [
            report['total_reviews']
            for report in reports
        ],

        'chart_evaluations': [
            report['total_evaluations']
            for report in reports
        ],

        'filter_query': filters.urlencode(),

    }

    return render(
        request,
        'reports/trainer_performance_report.html',
        context
    )
@login_required
@never_cache
@require_GET
def consolidated_student_list(request):

    if request.user.role != 'admin':

        return HttpResponseForbidden('Access denied.')

    search = request.GET.get('search', '').strip()

    status = request.GET.get('status', '')

    students = Student.objects.select_related(
        'user'
    ).all()

    if search:

        students = students.filter(
            Q(student_id__icontains=search)
            |
            Q(user__first_name__icontains=search)
            |
            Q(user__last_name__icontains=search)
            |
            Q(user__username__icontains=search)
        )

    if status in [
        'active',
        'inactive',
        'completed',
        'discontinued'
    ]:

        students = students.filter(status=status)

    students = students.order_by('student_id')

    paginator = Paginator(students, 10)

    page_obj = paginator.get_page(
        request.GET.get('page')
    )

    filters = request.GET.copy()

    filters.pop('page', None)

    context = {

        'page_obj': page_obj,

        'search': search,

        'status': status,

        'total_students': students.count(),

        'filter_query': filters.urlencode(),

    }

    return render(
        request,
        'reports/consolidated_student_list.html',
        context
    )
@login_required
@never_cache
@require_GET
def consolidated_student_report(request, id):

    if request.user.role != 'admin':

        return HttpResponseForbidden('Access denied.')

    student = get_object_or_404(
        Student.objects.select_related('user'),
        id=id
    )

    context = get_consolidated_student_report(student)

    context['report_date'] = timezone.localdate()

    return render(
        request,
        'reports/consolidated_student_report.html',
        context
    )
@login_required
@never_cache
@require_GET
def export_report(request, report_type, file_format):

    if request.user.role != 'admin':

        return HttpResponseForbidden('Access denied.')

    if file_format not in ['csv', 'pdf']:

        return HttpResponseBadRequest(
            'Invalid export format.'
        )

    today = timezone.localdate()

    search = request.GET.get('search', '').strip()

    course_id = request.GET.get('course', '')

    status = request.GET.get('status', '')

    progress_level = request.GET.get(
        'progress_level', ''
    )

    payment_status = request.GET.get(
        'payment_status', ''
    )

    try:

        year = int(
            request.GET.get('year', today.year)
        )

    except (ValueError, TypeError):

        year = today.year

    default_month = (
        0 if report_type == 'financial'
        else today.month
    )

    try:

        month = int(
            request.GET.get('month', default_month)
        )

    except (ValueError, TypeError):

        month = default_month

    if year < 2000 or year > today.year:

        year = today.year

    minimum_month = (
        0 if report_type == 'financial' else 1
    )

    if month < minimum_month or month > 12:

        month = default_month


    if report_type == 'student-performance':

        title = 'Student Performance Report'

        headers, rows = student_performance_export_data(
            search=search,
            course_id=course_id,
            status=status,
            progress_level=progress_level
        )


    elif report_type == 'attendance-leave':

        title = (
            f'Attendance and Leave Report - '
            f'{month:02d}/{year}'
        )

        headers, rows = attendance_leave_export_data(
            year=year,
            month=month,
            search=search,
            course_id=course_id
        )


    elif report_type == 'financial':

        title = 'Financial Report - All-time Balances'

        headers, rows = financial_export_data(
            year=year,
            month=month,
            search=search,
            course_id=course_id,
            payment_status=payment_status
        )


    elif report_type == 'course-performance':

        title = 'Course Performance Report'

        headers, rows = course_performance_export_data(
            search=search,
            status=status
        )


    elif report_type == 'trainer-performance':

        title = 'Trainer Performance Report'

        headers, rows = trainer_performance_export_data(
            search=search,
            status=status
        )


    else:

        return HttpResponseBadRequest(
            'Invalid report type.'
        )


    filename = f'{report_type}-{today.isoformat()}'

    if report_type == 'attendance-leave':

        filename = (
            f'{report_type}-{year}-{month:02d}'
        )

    if file_format == 'csv':

        return export_csv(
            filename,
            headers,
            rows
        )

    sections = [

        {
            'title': title,
            'headers': headers,
            'rows': rows,
        },

    ]

    return export_pdf(
        filename,
        title,
        sections
    )
@login_required
@never_cache
@require_GET
def export_consolidated_student(
    request,
    id,
    file_format
):

    if request.user.role != 'admin':

        return HttpResponseForbidden('Access denied.')

    if file_format not in ['csv', 'pdf']:

        return HttpResponseBadRequest(
            'Invalid export format.'
        )

    student = get_object_or_404(
        Student.objects.select_related('user'),
        id=id
    )

    sections = consolidated_student_export_data(
        student
    )

    filename = (
        f'student-report-{student.id}-'
        f'{timezone.localdate().isoformat()}'
    )

    if file_format == 'csv':

        rows = []

        for section in sections:

            rows.append([section['title']])

            rows.append(section['headers'])

            rows.extend(section['rows'])

            rows.append([])

        return export_csv(
            filename,
            [f'{InstituteSettings.get_settings().institute_name} - Consolidated Student Report'],
            rows
        )

    return export_pdf(
        filename,
        'Consolidated Student Report',
        sections
    )