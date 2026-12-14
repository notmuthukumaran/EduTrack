from decimal import Decimal

from django.db.models import Sum
from django.utils import timezone
from django.views.decorators.cache import never_cache

from rest_framework.decorators import (
    api_view,
    permission_classes,
)
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from students.models import Student
from trainers.models import Trainer

from courses.models import (
    Course,
    CourseTrainer,
    Enrollment,
    CourseTopic,
)

from attendance.models import Attendance

from fees.models import FeeAccount, FeePayment

from leaves.models import LeaveApplication

from learning.models import (
    PracticalTask,
    StudentPresentation,
    StudentTopicProgress,
)


# Calculate Percentage

def percentage(completed, total):

    if total == 0:
        return 0

    return round((completed / total) * 100, 2)


# Admin Dashboard

def get_admin_dashboard():

    today = timezone.localdate()

    students = Student.objects.all()

    attendance = Attendance.objects.filter(
        date=today
    )

    fee_accounts = FeeAccount.objects.all()

    original_fee = fee_accounts.aggregate(
        total=Sum('original_fee')
    )['total'] or Decimal('0.00')

    discount = fee_accounts.aggregate(
        total=Sum('discount')
    )['total'] or Decimal('0.00')

    payments = FeePayment.objects.filter(
        status='completed'
    )

    total_collected = payments.aggregate(
        total=Sum('amount')
    )['total'] or Decimal('0.00')

    monthly_collection = payments.filter(
        payment_date__year=today.year,
        payment_date__month=today.month
    ).aggregate(
        total=Sum('amount')
    )['total'] or Decimal('0.00')

    outstanding = original_fee - discount - total_collected

    return {

        'total_students': students.count(),

        'active_students': students.filter(
            status='active'
        ).count(),

        'active_trainers': Trainer.objects.filter(
            status='active',
            user__is_active=True
        ).count(),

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

        'total_collected': str(total_collected),

        'monthly_collection': str(monthly_collection),

        'outstanding_fees': str(outstanding),

        'pending_leaves': LeaveApplication.objects.filter(
            status='pending'
        ).count(),

        'pending_task_reviews': PracticalTask.objects.filter(
            status='submitted'
        ).count(),

        'upcoming_presentations': StudentPresentation.objects.filter(
            status__in=['scheduled', 'rescheduled'],
            scheduled_date__gte=today
        ).count(),

    }


# Trainer Dashboard

def get_trainer_dashboard(user):

    today = timezone.localdate()

    courses = CourseTrainer.objects.filter(
        trainer__user=user,
        trainer__status='active',
        is_active=True,
        course__status='active'
    ).values_list(
        'course_id',
        flat=True
    )

    enrollments = Enrollment.objects.filter(
        course_id__in=courses,
        status='active',
        student__status='active',
        student__user__is_active=True
    )

    tasks = PracticalTask.objects.filter(
        enrollment__in=enrollments
    )

    presentations = StudentPresentation.objects.filter(
        enrollment__in=enrollments
    ).exclude(
        status='cancelled'
    )

    return {

        'assigned_courses': courses.distinct().count(),

        'assigned_students': enrollments.values(
            'student_id'
        ).distinct().count(),

        'total_tasks': tasks.count(),

        'completed_tasks': tasks.filter(
            status='completed'
        ).count(),

        'pending_task_reviews': tasks.filter(
            status='submitted'
        ).count(),

        'total_presentations': presentations.count(),

        'completed_presentations': presentations.filter(
            status='completed'
        ).count(),

        'upcoming_presentations': presentations.filter(
            status__in=['scheduled', 'rescheduled'],
            scheduled_date__gte=today
        ).count(),

    }


# Student Dashboard

def get_student_dashboard(user):

    today = timezone.localdate()

    student = Student.objects.filter(
        user=user,
        status='active'
    ).first()

    if student is None:
        return None

    enrollments = Enrollment.objects.filter(
        student=student,
        status__in=['active', 'completed']
    )

    attendance = Attendance.objects.filter(
        student=student,
        date__lte=today
    )

    present_days = attendance.filter(
        status='present'
    ).count()

    absent_days = attendance.filter(
        status='absent'
    ).count()

    leave_days = attendance.filter(
        status='leave'
    ).count()

    total_attendance = attendance.count()

    fee_accounts = FeeAccount.objects.filter(
        enrollment__student=student
    )

    original_fee = fee_accounts.aggregate(
        total=Sum('original_fee')
    )['total'] or Decimal('0.00')

    discount = fee_accounts.aggregate(
        total=Sum('discount')
    )['total'] or Decimal('0.00')

    paid_amount = FeePayment.objects.filter(
        fee_account__in=fee_accounts,
        status='completed'
    ).aggregate(
        total=Sum('amount')
    )['total'] or Decimal('0.00')

    tasks = PracticalTask.objects.filter(
        enrollment__in=enrollments
    )

    presentations = StudentPresentation.objects.filter(
        enrollment__in=enrollments
    ).exclude(
        status='cancelled'
    )

    total_topics = CourseTopic.objects.filter(
        course_id__in=enrollments.values_list(
            'course_id',
            flat=True
        )
    ).count()

    completed_topics = StudentTopicProgress.objects.filter(
        enrollment__in=enrollments,
        status='completed'
    ).count()

    return {

        'enrolled_courses': enrollments.count(),

        'active_courses': enrollments.filter(
            status='active'
        ).count(),

        'present_days': present_days,

        'absent_days': absent_days,

        'leave_days': leave_days,

        'total_attendance': total_attendance,

        'attendance_percentage': percentage(
            present_days,
            total_attendance
        ),

        'total_fee': str(original_fee - discount),

        'paid_amount': str(paid_amount),

        'pending_fees': str(
            original_fee - discount - paid_amount
        ),

        'total_topics': total_topics,

        'completed_topics': completed_topics,

        'topic_progress': percentage(
            completed_topics,
            total_topics
        ),

        'total_tasks': tasks.count(),

        'completed_tasks': tasks.filter(
            status='completed'
        ).count(),

        'pending_tasks': tasks.filter(
            status__in=['assigned', 'revision_required']
        ).count(),

        'total_presentations': presentations.count(),

        'completed_presentations': presentations.filter(
            status='completed'
        ).count(),

        'upcoming_presentations': presentations.filter(
            status__in=['scheduled', 'rescheduled'],
            scheduled_date__gte=today
        ).count(),

        'pending_leaves': LeaveApplication.objects.filter(
            student=student,
            status='pending'
        ).count(),

    }


# Main Dashboard API

@never_cache
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def dashboard_api(request):

    user = request.user

    if not user.is_active:

        return Response({
            'message': 'Account is inactive.'
        }, status=403)

    if user.role == 'admin':

        data = get_admin_dashboard()

    elif user.role == 'trainer':

        if not Trainer.objects.filter(
            user=user,
            status='active'
        ).exists():

            return Response({
                'message': 'Active trainer profile not found.'
            }, status=403)

        data = get_trainer_dashboard(user)

    elif user.role == 'student':

        data = get_student_dashboard(user)

        if data is None:

            return Response({
                'message': 'Active student profile not found.'
            }, status=403)

    else:

        return Response({
            'message': 'Invalid user role.'
        }, status=403)

    return Response({

        'role': user.role,

        'date': timezone.localdate().isoformat(),

        'statistics': data,

    })