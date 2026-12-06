from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponseForbidden
from django.db import transaction

from .models import Student
from .forms import StudentUserForm, StudentForm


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
                user.save()

                student = student_form.save(commit=False)
                student.user = user
                student.save()

            messages.success(
                request,
                'Student created successfully'
            )

            return redirect('student_list')

        else:
            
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


@login_required
def student_list(request):

    if request.user.role != 'admin':
        return HttpResponseForbidden()

    students = Student.objects.select_related(
        'user'
    ).order_by('student_id')

    return render(request, 'students/student_list.html', {
        'students': students,
    })