from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden
from django.contrib import messages
from django.db import transaction
from django.utils import timezone
from django.views.decorators.cache import never_cache
from django.core.paginator import Paginator
from django.db.models import Count, Q
from .forms import LeaveReviewForm
from attendance.models import Attendance
from students.models import Student

from .models import LeaveApplication
from .forms import LeaveApplicationForm
from .utils import leave_snapshot, create_leave_audit_log


# Apply Leave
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

                create_leave_audit_log(
                    leave_application=leave,
                    action='applied',
                    user=request.user,
                    updated_data=leave_snapshot(leave),
                    remarks='Student submitted leave application'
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
                'end_date': timezone.localdate(),
            }
        )

    context = {
        'student': student,
        'form': form,
    }

    return render(
        request,
        'leaves/apply_leave.html',
        context
    )


# Student Leave History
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

    if selected_status in dict(
        LeaveApplication.STATUS_CHOICES
    ):

        leaves = leaves.filter(
            status=selected_status
        )

    else:
        selected_status = ''

    if selected_type in dict(
        LeaveApplication.LEAVE_TYPES
    ):

        leaves = leaves.filter(
            leave_type=selected_type
        )

    else:
        selected_type = ''

    leaves = leaves.order_by('-applied_at', '-id')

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


# Student Leave Details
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
# Admin Leave Management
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

    if search:

        leaves = leaves.filter(

            Q(student__student_id__icontains=search) |
            Q(student__user__first_name__icontains=search) |
            Q(student__user__last_name__icontains=search)

        )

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

    if selected_status in dict(
        LeaveApplication.STATUS_CHOICES
    ):

        leaves = leaves.filter(
            status=selected_status
        )

    else:
        selected_status = ''

    if selected_type in dict(
        LeaveApplication.LEAVE_TYPES
    ):

        leaves = leaves.filter(
            leave_type=selected_type
        )

    else:
        selected_type = ''

    leaves = leaves.order_by(
        '-applied_at',
        '-id'
    )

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
# Admin Leave Application Details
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
# Admin Leave Approval and Rejection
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

                    attendance_conflict = Attendance.objects.filter(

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

                previous_data = leave_snapshot(leave)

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

                create_leave_audit_log(

                    leave_application=leave,

                    action=decision,

                    user=request.user,

                    previous_data=previous_data,

                    updated_data=leave_snapshot(leave),

                    remarks=admin_remarks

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