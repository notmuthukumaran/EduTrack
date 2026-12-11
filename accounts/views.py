from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponseForbidden
from django.views.decorators.http import require_http_methods, require_POST
from django.views.decorators.cache import never_cache
from django.core.paginator import Paginator
from django.db.models import Count, Q

from .models import User
from students.models import Student
from leaves.models import LeaveApplication


@require_http_methods(['GET', 'POST'])
@never_cache
def login_view(request):

    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':

        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:

            login(request, user)

            if user.role == 'student':

                if not request.session.session_key:
                    request.session.save()

                User.objects.filter(
                    pk=user.pk
                ).update(
                    active_session_key=request.session.session_key
                )

            return redirect('dashboard')

        else:

            messages.error(
                request,
                'Invalid username or password.'
            )

    return render(
        request,
        'accounts/login.html'
    )


@login_required
@require_POST
def logout_view(request):

    if request.user.role == 'student':

        User.objects.filter(
            pk=request.user.pk,
            active_session_key=request.session.session_key
        ).update(
            active_session_key=None
        )

    logout(request)

    return redirect('login')


@login_required
@never_cache
def dashboard(request):

    if request.user.role == 'admin':
        return redirect('admin_dashboard')

    elif request.user.role == 'trainer':
        return redirect('trainer_dashboard')

    elif request.user.role == 'student':
        return redirect('student_dashboard')

    return HttpResponseForbidden()


@login_required
@never_cache
def admin_dashboard(request):

    if request.user.role != 'admin':
        return HttpResponseForbidden()

    return render(
        request,
        'accounts/admin_dashboard.html'
    )


@login_required
@never_cache
def trainer_dashboard(request):

    if request.user.role != 'trainer':
        return HttpResponseForbidden()

    return render(
        request,
        'accounts/trainer_dashboard.html'
    )


@login_required
@never_cache
def student_dashboard(request):

    if request.user.role != 'student':
        return HttpResponseForbidden()

    return render(
        request,
        'accounts/student_dashboard.html'
    )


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

    years = sorted(
        {
            date.year
            for date in leaves.dates('start_date', 'year')
        },
        reverse=True
    )

    if selected_year:

        try:

            year = int(selected_year)

            if 1900 <= year <= 9999:

                leaves = leaves.filter(
                    start_date__year=year
                )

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

    leaves = leaves.order_by(
        '-applied_at',
        '-id'
    )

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