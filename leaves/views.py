from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden
from django.contrib import messages
from django.db import transaction
from django.utils import timezone
from django.views.decorators.cache import never_cache
from django.core.paginator import Paginator
from django.db.models import Count, Q
from django.urls import reverse
from .attendance_utils import sync_approved_leave_attendance
from students.models import Student
from attendance.models import Attendance
from notifications.utils import notify_admins, create_notification

from .models import LeaveApplication
from .forms import LeaveApplicationForm, LeaveReviewForm
from .utils import leave_snapshot, create_leave_audit_log


# ==================================================
# STUDENT LEAVE APPLICATION
# ==================================================

@login_required
@never_cache
def apply_leave(request):

    if request.user.role != 'student':
        return HttpResponseForbidden()

    if request.method == 'POST':

        with transaction.atomic():

            student = get_object_or_404(
                Student.objects.select_for_update(),
                user=request.user,
                status='active'
            )

            form = LeaveApplicationForm(
                request.POST,
                student=student
            )

            if form.is_valid():

                leave = form.save(commit=False)

                leave.student = student
                leave.status = 'pending'

                leave.save()

                # Create audit log
                create_leave_audit_log(
                    leave_application=leave,
                    action='applied',
                    user=request.user,
                    updated_data=leave_snapshot(leave),
                    remarks='Student submitted leave application'
                )

                # Send notification to admin
                notify_admins(
                    title='New Leave Application',

                    message=(
                        f'{student.user.get_full_name()} '
                        f'({student.student_id}) '
                        f'has submitted a leave application.'
                    ),

                    event_key=f'leave:{leave.id}:applied',

                    category='leave',

                    priority='important',

                    sender=request.user,

                    target_url=reverse(
                        'admin_leave_detail',
                        args=[leave.id]
                    )
                )

                messages.success(
                    request,
                    'Leave application submitted successfully.'
                )

                return redirect('student_leave_history')

    else:

        student = get_object_or_404(
            Student,
            user=request.user,
            status='active'
        )

        form = LeaveApplicationForm(
            student=student,
            initial={
                'start_date': timezone.localdate(),
                'end_date': timezone.localdate()
            }
        )

    context = {
        'student': student,
        'form': form
    }

    return render(
        request,
        'leaves/apply_leave.html',
        context
    )


# ==================================================
# STUDENT LEAVE HISTORY
# ==================================================

@login_required
@never_cache
def student_leave_history(request):

    if request.user.role != 'student':
        return HttpResponseForbidden()

    student = get_object_or_404(
        Student,
        user=request.user,
        status='active'
    )

    leaves = LeaveApplication.objects.filter(
        student=student
    )

    selected_status = request.GET.get('status', '')
    selected_type = request.GET.get('leave_type', '')
    selected_year = request.GET.get('year', '')

    years = [
        date.year
        for date in leaves.dates(
            'start_date',
            'year',
            order='DESC'
        )
    ]

    # Year filter
    if selected_year:

        try:

            year = int(selected_year)

            if 1900 <= year <= 9999:

                leaves = leaves.filter(
                    start_date__year=year
                )

                selected_year = str(year)

            else:

                selected_year = ''

        except (ValueError, TypeError):

            selected_year = ''

    # Leave summary
    summary = leaves.aggregate(

        total=Count('id'),

        pending=Count(
            'id',
            filter=Q(status='pending')
        ),

        approved=Count(
            'id',
            filter=Q(status='approved')
        ),

        rejected=Count(
            'id',
            filter=Q(status='rejected')
        ),

        cancelled=Count(
            'id',
            filter=Q(status='cancelled')
        ),

    )

    approved_days = sum(
        leave.total_days
        for leave in leaves.filter(status='approved')
    )

    # Status filter
    if selected_status in dict(
        LeaveApplication.STATUS_CHOICES
    ):

        leaves = leaves.filter(
            status=selected_status
        )

    else:

        selected_status = ''

    # Leave type filter
    if selected_type in dict(
        LeaveApplication.LEAVE_TYPES
    ):

        leaves = leaves.filter(
            leave_type=selected_type
        )

    else:

        selected_type = ''

    # Ordering
    leaves = leaves.order_by(
        '-applied_at',
        '-id'
    )

    # Pagination
    paginator = Paginator(leaves, 10)

    page_obj = paginator.get_page(
        request.GET.get('page')
    )

    context = {

        'student': student,
        'page_obj': page_obj,
        'summary': summary,
        'approved_days': approved_days,
        'selected_status': selected_status,
        'selected_type': selected_type,
        'selected_year': selected_year,
        'status_choices': LeaveApplication.STATUS_CHOICES,
        'leave_types': LeaveApplication.LEAVE_TYPES,
        'years': years,

    }

    return render(
        request,
        'leaves/student_leave_history.html',
        context
    )


# ==================================================
# STUDENT LEAVE DETAILS
# ==================================================

@login_required
@never_cache
def student_leave_detail(request, id):

    if request.user.role != 'student':
        return HttpResponseForbidden()

    student = get_object_or_404(
        Student,
        user=request.user,
        status='active'
    )

    leave = get_object_or_404(
        LeaveApplication,
        id=id,
        student=student
    )

    context = {

        'student': student,
        'leave': leave,

    }

    return render(
        request,
        'leaves/student_leave_detail.html',
        context
    )


# ==================================================
# ADMIN LEAVE MANAGEMENT
# ==================================================

@login_required
@never_cache
def admin_leave_list(request):

    if request.user.role != 'admin':
        return HttpResponseForbidden()

    leaves = LeaveApplication.objects.select_related(
        'student',
        'student__user',
        'reviewed_by'
    )

    search = request.GET.get('search', '').strip()

    selected_status = request.GET.get('status', '')

    selected_type = request.GET.get('leave_type', '')

    # Search student
    if search:

        leaves = leaves.filter(

            Q(student__student_id__icontains=search) |
            Q(student__user__first_name__icontains=search) |
            Q(student__user__last_name__icontains=search)

        )

    # Leave summary
    summary = leaves.aggregate(

        total=Count('id'),

        pending=Count(
            'id',
            filter=Q(status='pending')
        ),

        approved=Count(
            'id',
            filter=Q(status='approved')
        ),

        rejected=Count(
            'id',
            filter=Q(status='rejected')
        ),

        cancelled=Count(
            'id',
            filter=Q(status='cancelled')
        ),

    )

    # Status filter
    if selected_status in dict(
        LeaveApplication.STATUS_CHOICES
    ):

        leaves = leaves.filter(
            status=selected_status
        )

    else:

        selected_status = ''

    # Leave type filter
    if selected_type in dict(
        LeaveApplication.LEAVE_TYPES
    ):

        leaves = leaves.filter(
            leave_type=selected_type
        )

    else:

        selected_type = ''

    # Ordering
    leaves = leaves.order_by(
        '-applied_at',
        '-id'
    )

    # Pagination
    paginator = Paginator(leaves, 10)

    page_obj = paginator.get_page(
        request.GET.get('page')
    )

    context = {

        'page_obj': page_obj,
        'summary': summary,
        'search': search,
        'selected_status': selected_status,
        'selected_type': selected_type,
        'status_choices': LeaveApplication.STATUS_CHOICES,
        'leave_types': LeaveApplication.LEAVE_TYPES,

    }

    return render(
        request,
        'leaves/admin_leave_list.html',
        context
    )


# ==================================================
# ADMIN LEAVE APPLICATION DETAILS
# ==================================================

@login_required
@never_cache
def admin_leave_detail(request, id):

    if request.user.role != 'admin':
        return HttpResponseForbidden()

    leave = get_object_or_404(

        LeaveApplication.objects.select_related(
            'student',
            'student__user',
            'reviewed_by',
            'cancelled_by'
        ),

        id=id

    )

    context = {

        'leave': leave,
        'student': leave.student,

    }

    return render(
        request,
        'leaves/admin_leave_detail.html',
        context
    )


# ==================================================
# ADMIN LEAVE APPROVAL AND REJECTION
# ==================================================

@login_required
@never_cache
def review_leave(request, id):

    if request.user.role != 'admin':
        return HttpResponseForbidden()

    if request.method == 'POST':

        with transaction.atomic():

            application = get_object_or_404(
                LeaveApplication,
                id=id
            )

            student = get_object_or_404(
                Student.objects.select_for_update(),
                id=application.student_id
            )

            leave = get_object_or_404(
                LeaveApplication.objects.select_for_update(),
                id=id,
                student=student
            )

            # Prevent duplicate review
            if leave.status != 'pending':

                messages.warning(
                    request,
                    'This leave application has already been processed.'
                )

                return redirect(
                    'admin_leave_detail',
                    id=id
                )

            form = LeaveReviewForm(request.POST)

            if form.is_valid():

                decision = form.cleaned_data['decision']

                admin_remarks = form.cleaned_data[
                    'admin_remarks'
                ]

                # Approval validation
                if decision == 'approved':

                    if student.status != 'active':

                        messages.error(
                            request,
                            'Leave cannot be approved for an inactive student.'
                        )

                        return redirect(
                            'admin_leave_detail',
                            id=id
                        )

                    # Check overlapping approved leave
                    overlapping_leave = (
                        LeaveApplication.objects.filter(
                            student=student,
                            status='approved',
                            start_date__lte=leave.end_date,
                            end_date__gte=leave.start_date
                        )
                        .exclude(id=leave.id)
                        .exists()
                    )

                    if overlapping_leave:

                        messages.error(
                            request,
                            'An approved leave already exists for these dates.'
                        )

                        return redirect(
                            'admin_leave_detail',
                            id=id
                        )

                    # Check attendance conflict
                    attendance_conflict = (
                        Attendance.objects.filter(
                            student=student,
                            date__range=(
                                leave.start_date,
                                leave.end_date
                            )
                        ).filter(

                            Q(status='present') |
                            Q(check_in__isnull=False) |
                            Q(check_out__isnull=False) |
                            Q(lunch_out__isnull=False) |
                            Q(lunch_in__isnull=False) |
                            Q(morning_session=True) |
                            Q(afternoon_session=True)

                        ).exists()
                    )

                    if attendance_conflict:

                        messages.error(
                            request,
                            'Leave cannot be approved because attendance '
                            'has already been recorded as present '
                            'within the selected dates.'
                        )

                        return redirect(
                            'admin_leave_detail',
                            id=id
                        )

                # Save previous application data
                previous_data = leave_snapshot(leave)

                # Update leave application
                leave.status = decision
                leave.reviewed_by = request.user
                leave.reviewed_at = timezone.now()
                leave.admin_remarks = admin_remarks

                leave.save(
                    update_fields=[
                        'status',
                        'reviewed_by',
                        'reviewed_at',
                        'admin_remarks',
                        'updated_at'
                    ]
                )
                # Synchronize approved leave with attendance
                if decision == 'approved':

                     sync_approved_leave_attendance(
                        leave=leave,
                        user=request.user
                    )

                # Create audit log
                create_leave_audit_log(
                    leave_application=leave,
                    action=decision,
                    user=request.user,
                    previous_data=previous_data,
                    updated_data=leave_snapshot(leave),
                    remarks=admin_remarks
                )

                # Format leave dates
                start_date = leave.start_date.strftime(
                    '%d %b %Y'
                )

                end_date = leave.end_date.strftime(
                    '%d %b %Y'
                )

                # Prepare student notification
                if decision == 'approved':

                    notification_title = 'Leave Approved'

                    notification_message = (
                        f'Your leave application LV-{leave.id} '
                        f'from {start_date} to {end_date} '
                        f'has been approved.'
                    )

                else:

                    notification_title = 'Leave Rejected'

                    notification_message = (
                        f'Your leave application LV-{leave.id} '
                        f'from {start_date} to {end_date} '
                        f'has been rejected. '
                        f'View details for administrator remarks.'
                    )

                # Send notification to student
                create_notification(

                    recipient=student.user,

                    sender=request.user,

                    title=notification_title,

                    message=notification_message,

                    event_key=f'leave:{leave.id}:{decision}',

                    category='leave',

                    priority='important',

                    target_url=reverse(
                        'student_leave_detail',
                        args=[leave.id]
                    )

                )

                messages.success(
                    request,
                    f'Leave application {decision} successfully.'
                )

                return redirect(
                    'admin_leave_detail',
                    id=id
                )

    else:

        leave = get_object_or_404(

            LeaveApplication.objects.select_related(
                'student',
                'student__user'
            ),

            id=id

        )

        if leave.status != 'pending':

            messages.warning(
                request,
                'Only pending applications can be reviewed.'
            )

            return redirect(
                'admin_leave_detail',
                id=id
            )

        form = LeaveReviewForm()

    context = {

        'leave': leave,

        'student': leave.student,

        'form': form,

    }

    return render(
        request,
        'leaves/review_leave.html',
        context
    )