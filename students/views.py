from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponseForbidden
from django.db import transaction
from django.db.models import Q
from django.core.paginator import Paginator
from django.views.decorators.http import require_POST

from .models import Student
from .forms import (
    StudentUserForm,
    StudentForm,
    StudentUserUpdateForm,
)


# Add Student
@login_required
def add_student(request):

    if request.user.role != 'admin':
        return HttpResponseForbidden()

    if request.method == 'POST':

        user_form = StudentUserForm(request.POST)
        student_form = StudentForm(request.POST)

        user_valid = user_form.is_valid()
        student_valid = student_form.is_valid()

        if user_valid and student_valid:

            with transaction.atomic():

                user = user_form.save(commit=False)
                user.role = 'student'

                student = student_form.save(commit=False)

                user.is_active = student.status == 'active'
                user.save()

                student.user = user
                student.save()

            messages.success(
                request,
                'Student created successfully'
            )

            return redirect('student_list')

        messages.error(
            request,
            'Please correct the errors below.'
        )

    else:
        user_form = StudentUserForm()
        student_form = StudentForm()

    return render(request, 'students/add_student.html', {
        'user_form': user_form,
        'student_form': student_form,
    })


# Student List, Search, Filter and Pagination
@login_required
def student_list(request):

    if request.user.role != 'admin':
        return HttpResponseForbidden()

    search = request.GET.get('search', '').strip()
    status = request.GET.get('status', '')

    students = Student.objects.select_related(
        'user'
    ).order_by('student_id')

    if search:
        students = students.filter(
            Q(student_id__icontains=search) |
            Q(user__first_name__icontains=search) |
            Q(user__last_name__icontains=search) |
            Q(user__username__icontains=search) |
            Q(user__email__icontains=search) |
            Q(phone__icontains=search) |
            Q(qualification__icontains=search)
        )

    if status:
        students = students.filter(status=status)

    paginator = Paginator(students, 5)

    page_number = request.GET.get('page')

    page_obj = paginator.get_page(page_number)

    return render(request, 'students/student_list.html', {
        'students': page_obj,
        'page_obj': page_obj,
        'search': search,
        'status': status,
        'total_students': Student.objects.count(),
        'active_students': Student.objects.filter(
            status='active'
        ).count(),
        'inactive_students': Student.objects.filter(
            status='inactive'
        ).count(),
    })


# View Student Details
@login_required
def student_detail(request, id):

    if request.user.role != 'admin':
        return HttpResponseForbidden()

    student = get_object_or_404(Student, id=id)

    return render(request, 'students/student_detail.html', {
        'student': student,
    })


# Edit Student
@login_required
def edit_student(request, id):

    if request.user.role != 'admin':
        return HttpResponseForbidden()

    student = get_object_or_404(Student, id=id)

    if request.method == 'POST':

        user_form = StudentUserUpdateForm(
            request.POST,
            instance=student.user
        )

        student_form = StudentForm(
            request.POST,
            instance=student
        )

        user_valid = user_form.is_valid()
        student_valid = student_form.is_valid()

        if user_valid and student_valid:

            with transaction.atomic():

                user = user_form.save(commit=False)
                student = student_form.save(commit=False)

                user.is_active = student.status == 'active'

                user.save()
                student.save()

            messages.success(
                request,
                'Student updated successfully'
            )

            return redirect('student_list')

        messages.error(
            request,
            'Please correct the errors below.'
        )

    else:

        user_form = StudentUserUpdateForm(
            instance=student.user
        )

        student_form = StudentForm(
            instance=student
        )

    return render(request, 'students/edit_student.html', {
        'user_form': user_form,
        'student_form': student_form,
        'student': student,
    })


# Deactivate Student
@login_required
@require_POST
def deactivate_student(request, id):

    if request.user.role != 'admin':
        return HttpResponseForbidden()

    student = get_object_or_404(Student, id=id)

    with transaction.atomic():

        student.status = 'inactive'
        student.user.is_active = False

        student.save()
        student.user.save()

    messages.success(
        request,
        'Student deactivated successfully'
    )

    return redirect('student_list')


# Activate Student
@login_required
@require_POST
def activate_student(request, id):

    if request.user.role != 'admin':
        return HttpResponseForbidden()

    student = get_object_or_404(Student, id=id)

    with transaction.atomic():

        student.status = 'active'
        student.user.is_active = True

        student.save()
        student.user.save()

    messages.success(
        request,
        'Student activated successfully'
    )

    return redirect('student_list')
@login_required
def student_profile(request):

    if request.user.role != 'student':
        return HttpResponseForbidden()

    student = get_object_or_404(
        Student,
        user=request.user
    )

    return render(request, 'students/student_profile.html', {
        'student': student,
    })