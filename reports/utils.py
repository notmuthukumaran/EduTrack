from django.db.models import Avg, Q
from courses.models import Course, CourseTrainer
from trainers.models import Trainer
from courses.models import Enrollment, CourseTopic
from calendar import monthrange
from datetime import date
from decimal import Decimal
from django.db.models import Avg, Q

from courses.models import Course, CourseTrainer, Enrollment
from trainers.models import Trainer

from learning.models import (
    StudentTopicProgress,
    PracticalTask,
    TaskSubmission,
    StudentPresentation,
)
from django.db.models import Sum

from fees.models import FeeAccount, FeePayment
from django.utils import timezone

from students.models import Student
from attendance.models import Attendance
from leaves.models import LeaveApplication
from learning.models import (
    StudentTopicProgress,
    PracticalTask,
    TaskSubmission,
    StudentPresentation,
)


def calculate_percentage(completed, total):

    if total == 0:

        return 0

    return round((completed / total) * 100, 2)


def get_student_performance_reports(
    search='',
    course_id=None,
    status=''
):

    enrollments = Enrollment.objects.select_related(
        'student',
        'student__user',
        'course'
    ).all()

    if search:

        enrollments = enrollments.filter(
            Q(student__student_id__icontains=search)
            |
            Q(student__user__first_name__icontains=search)
            |
            Q(student__user__last_name__icontains=search)
            |
            Q(student__user__username__icontains=search)
        )

    if course_id and str(course_id).isdigit():

        enrollments = enrollments.filter(
            course_id=course_id
        )

    if status in ['active', 'completed', 'discontinued']:

        enrollments = enrollments.filter(
            status=status
        )

    enrollments = enrollments.order_by(
        'student__student_id',
        'course__course_name',
        'id'
    )

    reports = []

    for enrollment in enrollments:

        # Topic Progress

        total_topics = CourseTopic.objects.filter(
            course=enrollment.course
        ).count()

        completed_topics = StudentTopicProgress.objects.filter(
            enrollment=enrollment,
            topic__course=enrollment.course,
            status='completed'
        ).count()

        topic_percentage = calculate_percentage(
            completed_topics,
            total_topics
        )


        # Practical Tasks

        tasks = PracticalTask.objects.filter(
            enrollment=enrollment
        )

        total_tasks = tasks.count()

        completed_tasks = tasks.filter(
            status='completed'
        ).count()

        task_percentage = calculate_percentage(
            completed_tasks,
            total_tasks
        )

        average_task_score = TaskSubmission.objects.filter(
            task__enrollment=enrollment,
            task__status='completed',
            review_status='accepted'
        ).aggregate(
            average=Avg('score')
        )['average']


        # Presentations

        presentations = StudentPresentation.objects.filter(
            enrollment=enrollment
        ).exclude(
            status='cancelled'
        )

        total_presentations = presentations.count()

        completed_presentations = presentations.filter(
            status='completed'
        ).count()

        presentation_percentage = calculate_percentage(
            completed_presentations,
            total_presentations
        )

        average_presentation_score = presentations.filter(
            status='completed'
        ).aggregate(
            average=Avg('score')
        )['average']


        # Overall Learning Progress

        percentages = []

        if total_topics:

            percentages.append(topic_percentage)

        if total_tasks:

            percentages.append(task_percentage)

        if total_presentations:

            percentages.append(presentation_percentage)

        overall_progress = (
            round(sum(percentages) / len(percentages), 2)
            if percentages else 0
        )


        # Progress Classification

        if not percentages:

            progress_level = 'No Activity'

        elif overall_progress >= 90:

            progress_level = 'Excellent'

        elif overall_progress >= 75:

            progress_level = 'Good'

        elif overall_progress >= 50:

            progress_level = 'Average'

        else:

            progress_level = 'Needs Improvement'


        reports.append({

            'enrollment': enrollment,

            'student': enrollment.student,

            'course': enrollment.course,

            'total_topics': total_topics,

            'completed_topics': completed_topics,

            'topic_percentage': topic_percentage,

            'total_tasks': total_tasks,

            'completed_tasks': completed_tasks,

            'task_percentage': task_percentage,

            'average_task_score': average_task_score,

            'total_presentations': total_presentations,

            'completed_presentations': completed_presentations,

            'presentation_percentage': presentation_percentage,

            'average_presentation_score': average_presentation_score,

            'overall_progress': overall_progress,

            'progress_level': progress_level,

        })

    return reports
def get_attendance_leave_reports(
    year,
    month,
    search='',
    course_id=None
):

    start_date = date(year, month, 1)

    end_date = date(
        year,
        month,
        monthrange(year, month)[1]
    )

    today = timezone.localdate()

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

    if course_id and str(course_id).isdigit():

        students = students.filter(
            enrollments__course_id=course_id
        ).distinct()

    students = students.order_by('student_id')

    reports = []

    for student in students:

        attendance = Attendance.objects.filter(
            student=student,
            date__range=(start_date, end_date),
            date__lte=today
        )

        present_days = attendance.filter(
            status='present'
        ).count()

        absent_days = attendance.filter(
            status='absent'
        ).count()

        recorded_leave_days = attendance.filter(
            status='leave'
        ).count()

        morning_sessions = attendance.filter(
            status='present',
            morning_session=True
        ).count()

        afternoon_sessions = attendance.filter(
            status='present',
            afternoon_session=True
        ).count()

        total_recorded_days = (
            present_days
            + absent_days
            + recorded_leave_days
        )

        attendance_percentage = calculate_percentage(
            present_days,
            total_recorded_days
        )


        # Approved Leave Applications

        approved_leaves = LeaveApplication.objects.filter(
            student=student,
            status='approved',
            start_date__lte=end_date,
            end_date__gte=start_date
        )

        approved_leave_days = 0

        for leave in approved_leaves:

            actual_start = max(
                leave.start_date,
                start_date
            )

            actual_end = min(
                leave.end_date,
                end_date
            )

            approved_leave_days += (
                actual_end - actual_start
            ).days + 1


        pending_leaves = LeaveApplication.objects.filter(
            student=student,
            status='pending',
            start_date__lte=end_date,
            end_date__gte=start_date
        ).count()


        reports.append({

            'student': student,

            'present_days': present_days,

            'absent_days': absent_days,

            'recorded_leave_days': recorded_leave_days,

            'approved_leave_days': approved_leave_days,

            'pending_leaves': pending_leaves,

            'morning_sessions': morning_sessions,

            'afternoon_sessions': afternoon_sessions,

            'total_recorded_days': total_recorded_days,

            'attendance_percentage': attendance_percentage,

        })

    return reports
def get_financial_reports(
    year,
    month=0,
    search='',
    course_id=None
):

    accounts = FeeAccount.objects.select_related(
        'enrollment',
        'enrollment__student',
        'enrollment__student__user',
        'enrollment__course'
    ).all()

    if search:

        accounts = accounts.filter(
            Q(enrollment__student__student_id__icontains=search)
            |
            Q(enrollment__student__user__first_name__icontains=search)
            |
            Q(enrollment__student__user__last_name__icontains=search)
            |
            Q(enrollment__student__user__username__icontains=search)
        )

    if course_id and str(course_id).isdigit():

        accounts = accounts.filter(
            enrollment__course_id=course_id
        )

    accounts = accounts.order_by(
        'enrollment__student__student_id',
        'enrollment__course__course_name',
        'id'
    )

    zero = Decimal('0.00')

    total_original_fee = zero
    total_discount = zero
    total_payable = zero
    total_collected = zero
    total_outstanding = zero

    fully_paid_count = 0
    partially_paid_count = 0
    unpaid_count = 0

    reports = []

    for account in accounts:

        original_fee = account.original_fee

        discount = account.discount

        payable = original_fee - discount

        collected = FeePayment.objects.filter(
            fee_account=account,
            status='completed'
        ).aggregate(
            total=Sum('amount')
        )['total'] or zero

        outstanding = payable - collected

        if outstanding <= zero:

            payment_status = 'Fully Paid'

            fully_paid_count += 1

        elif collected > zero:

            payment_status = 'Partially Paid'

            partially_paid_count += 1

        else:

            payment_status = 'Unpaid'

            unpaid_count += 1

        total_original_fee += original_fee

        total_discount += discount

        total_payable += payable

        total_collected += collected

        total_outstanding += outstanding

        reports.append({

            'account': account,

            'student': account.enrollment.student,

            'course': account.enrollment.course,

            'original_fee': original_fee,

            'discount': discount,

            'payable': payable,

            'collected': collected,

            'outstanding': outstanding,

            'payment_status': payment_status,

        })


    # Selected period payments

    period_payments = FeePayment.objects.filter(
        fee_account__in=accounts,
        payment_date__year=year
    )

    if month:

        period_payments = period_payments.filter(
            payment_date__month=month
        )

    completed_payments = period_payments.filter(
        status='completed'
    )

    cancelled_payments = period_payments.filter(
        status='cancelled'
    )

    period_collection = completed_payments.aggregate(
        total=Sum('amount')
    )['total'] or zero

    cancelled_amount = cancelled_payments.aggregate(
        total=Sum('amount')
    )['total'] or zero


    # Payment method analysis

    payment_methods = list(
        completed_payments.values(
            'payment_method'
        ).annotate(
            total=Sum('amount')
        ).order_by(
            '-total'
        )
    )

    method_labels = {

        'cash': 'Cash',

        'upi': 'UPI',

        'bank_transfer': 'Bank Transfer',

        'card': 'Card',

        'cheque': 'Cheque',

        'other': 'Other',

    }

    for method in payment_methods:

        method['label'] = method_labels.get(
            method['payment_method'],
            method['payment_method']
        )


    # Monthly collection analysis

    yearly_payments = FeePayment.objects.filter(
        fee_account__in=accounts,
        status='completed',
        payment_date__year=year
    )

    monthly_collections = []

    for month_number in range(1, 13):

        amount = yearly_payments.filter(
            payment_date__month=month_number
        ).aggregate(
            total=Sum('amount')
        )['total'] or zero

        monthly_collections.append(amount)


    # Course-wise financial analysis

    course_reports = {}

    for report in reports:

        course = report['course']

        if course.id not in course_reports:

            course_reports[course.id] = {

                'course_name': course.course_name,

                'payable': zero,

                'collected': zero,

                'outstanding': zero,

            }

        course_reports[course.id]['payable'] += (
            report['payable']
        )

        course_reports[course.id]['collected'] += (
            report['collected']
        )

        course_reports[course.id]['outstanding'] += (
            report['outstanding']
        )


    return {

        'reports': reports,

        'total_accounts': len(reports),

        'total_original_fee': total_original_fee,

        'total_discount': total_discount,

        'total_payable': total_payable,

        'total_collected': total_collected,

        'total_outstanding': total_outstanding,

        'fully_paid_count': fully_paid_count,

        'partially_paid_count': partially_paid_count,

        'unpaid_count': unpaid_count,

        'period_collection': period_collection,

        'payment_count': completed_payments.count(),

        'cancelled_count': cancelled_payments.count(),

        'cancelled_amount': cancelled_amount,

        'payment_methods': payment_methods,

        'monthly_collections': monthly_collections,

        'course_reports': list(course_reports.values()),

        'collection_percentage': calculate_percentage(
            total_collected,
            total_payable
        ),

    }
def get_course_performance_reports(
    search='',
    status=''
):

    courses = Course.objects.all()

    if search:

        courses = courses.filter(
            Q(course_name__icontains=search)
            |
            Q(course_code__icontains=search)
        )

    if status in ['active', 'inactive']:

        courses = courses.filter(status=status)

    courses = courses.order_by('course_name')

    reports = []

    for course in courses:

        enrollments = Enrollment.objects.filter(
            course=course
        )

        total_enrollments = enrollments.count()

        active_enrollments = enrollments.filter(
            status='active'
        ).count()

        completed_enrollments = enrollments.filter(
            status='completed'
        ).count()

        discontinued_enrollments = enrollments.filter(
            status='discontinued'
        ).count()

        active_trainers = CourseTrainer.objects.filter(
            course=course,
            is_active=True,
            trainer__status='active',
            trainer__user__is_active=True
        ).count()

        total_topics = CourseTopic.objects.filter(
            course=course
        ).count()

        eligible_enrollments = enrollments.filter(
            status__in=['active', 'completed']
        )

        total_expected_topics = (
            total_topics * eligible_enrollments.count()
        )

        completed_topics = StudentTopicProgress.objects.filter(
            enrollment__in=eligible_enrollments,
            topic__course=course,
            status='completed'
        ).count()

        topic_progress = calculate_percentage(
            completed_topics,
            total_expected_topics
        )

        tasks = PracticalTask.objects.filter(
            enrollment__in=eligible_enrollments
        )

        total_tasks = tasks.count()

        completed_tasks = tasks.filter(
            status='completed'
        ).count()

        task_completion = calculate_percentage(
            completed_tasks,
            total_tasks
        )

        presentations = StudentPresentation.objects.filter(
            enrollment__in=eligible_enrollments
        ).exclude(
            status='cancelled'
        )

        total_presentations = presentations.count()

        completed_presentations = presentations.filter(
            status='completed'
        ).count()

        presentation_completion = calculate_percentage(
            completed_presentations,
            total_presentations
        )

        course_completion = calculate_percentage(
            completed_enrollments,
            total_enrollments
        )

        reports.append({

            'course': course,

            'total_enrollments': total_enrollments,

            'active_enrollments': active_enrollments,

            'completed_enrollments': completed_enrollments,

            'discontinued_enrollments': discontinued_enrollments,

            'active_trainers': active_trainers,

            'total_topics': total_topics,

            'total_expected_topics': total_expected_topics,

            'completed_topics': completed_topics,

            'topic_progress': topic_progress,

            'total_tasks': total_tasks,

            'completed_tasks': completed_tasks,

            'task_completion': task_completion,

            'total_presentations': total_presentations,

            'completed_presentations': completed_presentations,

            'presentation_completion': presentation_completion,

            'course_completion': course_completion,

        })

    return reports
def get_course_performance_reports(
    search='',
    status=''
):

    courses = Course.objects.all()

    if search:

        courses = courses.filter(
            Q(course_name__icontains=search)
            |
            Q(course_code__icontains=search)
        )

    if status in ['active', 'inactive']:

        courses = courses.filter(status=status)

    courses = courses.order_by('course_name')

    reports = []

    for course in courses:

        enrollments = Enrollment.objects.filter(
            course=course
        )

        total_enrollments = enrollments.count()

        active_enrollments = enrollments.filter(
            status='active'
        ).count()

        completed_enrollments = enrollments.filter(
            status='completed'
        ).count()

        discontinued_enrollments = enrollments.filter(
            status='discontinued'
        ).count()

        active_trainers = CourseTrainer.objects.filter(
            course=course,
            is_active=True,
            trainer__status='active',
            trainer__user__is_active=True
        ).count()

        total_topics = CourseTopic.objects.filter(
            course=course
        ).count()

        eligible_enrollments = enrollments.filter(
            status__in=['active', 'completed']
        )

        total_expected_topics = (
            total_topics * eligible_enrollments.count()
        )

        completed_topics = StudentTopicProgress.objects.filter(
            enrollment__in=eligible_enrollments,
            topic__course=course,
            status='completed'
        ).count()

        topic_progress = calculate_percentage(
            completed_topics,
            total_expected_topics
        )

        tasks = PracticalTask.objects.filter(
            enrollment__in=eligible_enrollments
        )

        total_tasks = tasks.count()

        completed_tasks = tasks.filter(
            status='completed'
        ).count()

        task_completion = calculate_percentage(
            completed_tasks,
            total_tasks
        )

        presentations = StudentPresentation.objects.filter(
            enrollment__in=eligible_enrollments
        ).exclude(
            status='cancelled'
        )

        total_presentations = presentations.count()

        completed_presentations = presentations.filter(
            status='completed'
        ).count()

        presentation_completion = calculate_percentage(
            completed_presentations,
            total_presentations
        )

        course_completion = calculate_percentage(
            completed_enrollments,
            total_enrollments
        )

        reports.append({

            'course': course,

            'total_enrollments': total_enrollments,

            'active_enrollments': active_enrollments,

            'completed_enrollments': completed_enrollments,

            'discontinued_enrollments': discontinued_enrollments,

            'active_trainers': active_trainers,

            'total_topics': total_topics,

            'total_expected_topics': total_expected_topics,

            'completed_topics': completed_topics,

            'topic_progress': topic_progress,

            'total_tasks': total_tasks,

            'completed_tasks': completed_tasks,

            'task_completion': task_completion,

            'total_presentations': total_presentations,

            'completed_presentations': completed_presentations,

            'presentation_completion': presentation_completion,

            'course_completion': course_completion,

        })

    return reports
def get_trainer_performance_reports(search='', status=''):

    trainers = Trainer.objects.select_related('user').all()

    if search:
        trainers = trainers.filter(
            Q(trainer_id__icontains=search)
            | Q(user__first_name__icontains=search)
            | Q(user__last_name__icontains=search)
            | Q(user__username__icontains=search)
            | Q(specialization__icontains=search)
        )

    if status in ['active', 'inactive']:
        trainers = trainers.filter(status=status)

    trainers = trainers.order_by('trainer_id')

    reports = []

    for trainer in trainers:

        assignments = CourseTrainer.objects.filter(
            trainer=trainer,
            is_active=True,
            course__status='active',
            trainer__status='active',
            trainer__user__is_active=True
        )

        course_ids = assignments.values_list(
            'course_id', flat=True
        )

        assigned_courses = assignments.count()

        assigned_students = Enrollment.objects.filter(
            course_id__in=course_ids,
            status='active',
            student__status='active',
            student__user__is_active=True
        ).values('student_id').distinct().count()

        tasks = PracticalTask.objects.filter(
            assigned_by=trainer.user
        )

        total_tasks_assigned = tasks.count()

        completed_tasks = tasks.filter(
            status='completed'
        ).count()

        pending_reviews = tasks.filter(
            status='submitted'
        ).count()

        task_completion = calculate_percentage(
            completed_tasks,
            total_tasks_assigned
        )

        reviewed_submissions = TaskSubmission.objects.filter(
            reviewed_by=trainer.user,
            review_status__in=['accepted', 'revision_required']
        )

        total_reviews = reviewed_submissions.count()

        accepted_reviews = reviewed_submissions.filter(
            review_status='accepted'
        ).count()

        revision_reviews = reviewed_submissions.filter(
            review_status='revision_required'
        ).count()

        presentations = StudentPresentation.objects.filter(
            assigned_by=trainer.user
        ).exclude(status='cancelled')

        total_presentations_assigned = presentations.count()

        completed_presentations = presentations.filter(
            status='completed'
        ).count()

        evaluated_presentations = StudentPresentation.objects.filter(
            evaluated_by=trainer.user,
            status='completed'
        )

        total_evaluations = evaluated_presentations.count()

        average_presentation_score = (
            evaluated_presentations.aggregate(
                average=Avg('score')
            )['average']
        )

        topic_updates = StudentTopicProgress.objects.filter(
            updated_by=trainer.user
        ).count()

        reports.append({
            'trainer': trainer,
            'assigned_courses': assigned_courses,
            'assigned_students': assigned_students,
            'total_tasks_assigned': total_tasks_assigned,
            'completed_tasks': completed_tasks,
            'pending_reviews': pending_reviews,
            'task_completion': task_completion,
            'total_reviews': total_reviews,
            'accepted_reviews': accepted_reviews,
            'revision_reviews': revision_reviews,
            'total_presentations_assigned': total_presentations_assigned,
            'completed_presentations': completed_presentations,
            'total_evaluations': total_evaluations,
            'average_presentation_score': average_presentation_score,
            'topic_updates': topic_updates,
        })

    return reports
def get_consolidated_student_report(student):

    zero = Decimal('0.00')

    # Course enrollments

    enrollments = Enrollment.objects.filter(
        student=student
    ).select_related('course').order_by(
        '-enrollment_date'
    )

    # Attendance

    attendance = Attendance.objects.filter(
        student=student,
        date__lte=timezone.localdate()
    ).order_by('-date')

    total_attendance = attendance.count()

    present_days = attendance.filter(
        status='present'
    ).count()

    absent_days = attendance.filter(
        status='absent'
    ).count()

    leave_days = attendance.filter(
        status='leave'
    ).count()

    morning_sessions = attendance.filter(
        status='present',
        morning_session=True
    ).count()

    afternoon_sessions = attendance.filter(
        status='present',
        afternoon_session=True
    ).count()

    attendance_percentage = calculate_percentage(
        present_days,
        total_attendance
    )

    # Leave applications

    leaves = LeaveApplication.objects.filter(
        student=student
    ).order_by('-start_date')

    approved_leaves = leaves.filter(
        status='approved'
    ).count()

    pending_leaves = leaves.filter(
        status='pending'
    ).count()

    rejected_leaves = leaves.filter(
        status='rejected'
    ).count()

    # Financial information

    fee_accounts = FeeAccount.objects.filter(
        enrollment__student=student
    ).select_related('enrollment__course')

    total_original_fee = zero
    total_discount = zero
    total_payable = zero
    total_collected = zero

    fee_reports = []

    for account in fee_accounts:

        payable = account.original_fee - account.discount

        collected = FeePayment.objects.filter(
            fee_account=account,
            status='completed'
        ).aggregate(
            total=Sum('amount')
        )['total'] or zero

        outstanding = payable - collected

        total_original_fee += account.original_fee

        total_discount += account.discount

        total_payable += payable

        total_collected += collected

        fee_reports.append({
            'account': account,
            'course': account.enrollment.course,
            'original_fee': account.original_fee,
            'discount': account.discount,
            'payable': payable,
            'collected': collected,
            'outstanding': outstanding,
        })

    total_outstanding = total_payable - total_collected

    payments = FeePayment.objects.filter(
        fee_account__enrollment__student=student
    ).select_related(
        'fee_account__enrollment__course'
    ).order_by('-payment_date', '-id')

    # Learning progress

    learning_reports = []

    for enrollment in enrollments:

        topics = CourseTopic.objects.filter(
            course=enrollment.course
        ).order_by('order', 'id')

        progress_records = StudentTopicProgress.objects.filter(
            enrollment=enrollment,
            topic__course=enrollment.course
        )

        progress_map = {
            record.topic_id: record
            for record in progress_records
        }

        topic_details = []

        for topic in topics:

            record = progress_map.get(topic.id)

            topic_details.append({
                'topic': topic,
                'status': (
                    record.get_status_display()
                    if record else 'Not Started'
                ),
                'remarks': (
                    record.trainer_remarks
                    if record else ''
                ),
            })

        total_topics = len(topic_details)

        completed_topics = progress_records.filter(
            status='completed'
        ).count()

        learning_reports.append({
            'enrollment': enrollment,
            'course': enrollment.course,
            'total_topics': total_topics,
            'completed_topics': completed_topics,
            'progress_percentage': calculate_percentage(
                completed_topics,
                total_topics
            ),
            'topic_details': topic_details,
        })

    # Practical tasks

    tasks = PracticalTask.objects.filter(
        enrollment__student=student
    ).select_related(
        'enrollment__course',
        'topic'
    ).order_by('-assigned_at')

    total_tasks = tasks.count()

    completed_tasks = tasks.filter(
        status='completed'
    ).count()

    average_task_score = TaskSubmission.objects.filter(
        task__enrollment__student=student,
        task__status='completed',
        review_status='accepted'
    ).aggregate(
        average=Avg('score')
    )['average']

    # Presentations

    presentations = StudentPresentation.objects.filter(
        enrollment__student=student
    ).select_related(
        'enrollment__course',
        'topic'
    ).order_by('-scheduled_date')

    total_presentations = presentations.exclude(
        status='cancelled'
    ).count()

    completed_presentations = presentations.filter(
        status='completed'
    ).count()

    average_presentation_score = presentations.filter(
        status='completed'
    ).aggregate(
        average=Avg('score')
    )['average']

    return {

        'student': student,

        'enrollments': enrollments,

        'total_enrollments': enrollments.count(),

        'total_attendance': total_attendance,

        'present_days': present_days,

        'absent_days': absent_days,

        'leave_days': leave_days,

        'morning_sessions': morning_sessions,

        'afternoon_sessions': afternoon_sessions,

        'attendance_percentage': attendance_percentage,

        'recent_attendance': attendance[:10],

        'leaves': leaves,

        'approved_leaves': approved_leaves,

        'pending_leaves': pending_leaves,

        'rejected_leaves': rejected_leaves,

        'fee_reports': fee_reports,

        'total_original_fee': total_original_fee,

        'total_discount': total_discount,

        'total_payable': total_payable,

        'total_collected': total_collected,

        'total_outstanding': total_outstanding,

        'payments': payments,

        'learning_reports': learning_reports,

        'tasks': tasks,

        'total_tasks': total_tasks,

        'completed_tasks': completed_tasks,

        'average_task_score': average_task_score,

        'presentations': presentations,

        'total_presentations': total_presentations,

        'completed_presentations': completed_presentations,

        'average_presentation_score': average_presentation_score,

    }
