from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponseForbidden

from .models import Course
from .forms import CourseForm


# Add Course
@login_required
def add_course(request):

    if request.user.role != 'admin':
        return HttpResponseForbidden()

    if request.method == 'POST':

        form = CourseForm(request.POST)

        if form.is_valid():

            form.save()

            messages.success(
                request,
                'Course created successfully'
            )

            return redirect('course_list')

    else:

        form = CourseForm()

    return render(request, 'courses/add_course.html', {
        'form': form,
    })


# Course List
@login_required
def course_list(request):

    if request.user.role != 'admin':
        return HttpResponseForbidden()

    courses = Course.objects.all().order_by('course_code')

    return render(request, 'courses/course_list.html', {
        'courses': courses,
        'total_courses': Course.objects.count(),
        'active_courses': Course.objects.filter(
            status='active'
        ).count(),
        'inactive_courses': Course.objects.filter(
            status='inactive'
        ).count(),
    })