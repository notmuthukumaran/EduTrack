from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponseForbidden

from .models import Course, CourseTopic
from .forms import CourseForm, CourseTopicForm
from django.shortcuts import get_object_or_404
from django.views.decorators.http import require_POST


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
# View Course
@login_required
def course_detail(request, id):

    if request.user.role != 'admin':
        return HttpResponseForbidden()

    course = get_object_or_404(Course, id=id)

    return render(request, 'courses/course_detail.html', {
        'course': course,
    })


# Edit Course
@login_required
def edit_course(request, id):

    if request.user.role != 'admin':
        return HttpResponseForbidden()

    course = get_object_or_404(Course, id=id)

    if request.method == 'POST':

        form = CourseForm(request.POST, instance=course)

        if form.is_valid():

            form.save()

            messages.success(
                request,
                'Course updated successfully'
            )

            return redirect('course_list')

    else:

        form = CourseForm(instance=course)

    return render(request, 'courses/edit_course.html', {
        'form': form,
        'course': course,
    })


# Deactivate Course
@login_required
@require_POST
def deactivate_course(request, id):

    if request.user.role != 'admin':
        return HttpResponseForbidden()

    course = get_object_or_404(Course, id=id)

    course.status = 'inactive'
    course.save()

    messages.success(
        request,
        'Course deactivated successfully'
    )

    return redirect('course_list')


# Activate Course
@login_required
@require_POST
def activate_course(request, id):

    if request.user.role != 'admin':
        return HttpResponseForbidden()

    course = get_object_or_404(Course, id=id)

    course.status = 'active'
    course.save()

    messages.success(
        request,
        'Course activated successfully'
    )

    return redirect('course_list')
# Course Topic List
@login_required
def topic_list(request, course_id):

    if request.user.role != 'admin':
        return HttpResponseForbidden()

    course = get_object_or_404(Course, id=course_id)

    topics = course.topics.all()

    return render(request, 'courses/topic_list.html', {
        'course': course,
        'topics': topics,
    })


# Add Topic
@login_required
def add_topic(request, course_id):

    if request.user.role != 'admin':
        return HttpResponseForbidden()

    course = get_object_or_404(Course, id=course_id)

    if request.method == 'POST':

        form = CourseTopicForm(
            request.POST,
            course=course
        )

        if form.is_valid():

            topic = form.save(commit=False)
            topic.course = course
            topic.save()

            messages.success(
                request,
                'Topic added successfully'
            )

            return redirect('topic_list', course_id=course.id)

    else:

        form = CourseTopicForm(
            course=course,
            initial={'order': course.topics.count() + 1}
        )

    return render(request, 'courses/add_topic.html', {
        'form': form,
        'course': course,
    })


# Edit Topic
@login_required
def edit_topic(request, id):

    if request.user.role != 'admin':
        return HttpResponseForbidden()

    topic = get_object_or_404(CourseTopic, id=id)

    course = topic.course

    if request.method == 'POST':

        form = CourseTopicForm(
            request.POST,
            instance=topic,
            course=course
        )

        if form.is_valid():

            form.save()

            messages.success(
                request,
                'Topic updated successfully'
            )

            return redirect('topic_list', course_id=course.id)

    else:

        form = CourseTopicForm(
            instance=topic,
            course=course
        )

    return render(request, 'courses/edit_topic.html', {
        'form': form,
        'course': course,
        'topic': topic,
    })