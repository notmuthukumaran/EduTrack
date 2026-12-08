from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponseForbidden

from .models import Course, CourseTopic
from .forms import CourseForm, CourseTopicForm
from django.shortcuts import get_object_or_404
from django.views.decorators.http import require_POST
from .models import CourseTrainer
from .forms import CourseTrainerForm
from django.db import IntegrityError, transaction
from .models import Enrollment
from .forms import EnrollmentForm, EnrollmentUpdateForm


# Add Course
@login_required
def add_course(request):

    if request.user.role != 'admin':
        return HttpResponseForbidden()

    if request.method == 'POST':

        form = CourseForm(
            request.POST,
            request.FILES
        )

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

        form = CourseForm(
            request.POST,
            request.FILES,
            instance=course
        )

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
# Assigned Trainers
@login_required
def course_trainers(request, course_id):

    if request.user.role != 'admin':
        return HttpResponseForbidden()

    course = get_object_or_404(Course, id=course_id)

    assignments = course.trainer_assignments.select_related(
        'trainer__user'
    ).order_by('trainer__trainer_id')

    return render(request, 'courses/course_trainers.html', {
        'course': course,
        'assignments': assignments,
    })


# Assign Trainer
@login_required
def assign_trainer(request, course_id):

    if request.user.role != 'admin':
        return HttpResponseForbidden()

    course = get_object_or_404(Course, id=course_id)

    if course.status != 'active':

        messages.error(
            request,
            'Cannot assign trainers to an inactive course.'
        )

        return redirect('course_trainers', course_id=course.id)

    if request.method == 'POST':

        form = CourseTrainerForm(
            request.POST,
            course=course
        )

        if form.is_valid():

            trainer = form.cleaned_data['trainer']

            assignment, created = CourseTrainer.objects.get_or_create(
                course=course,
                trainer=trainer
            )

            if not created:

                assignment.is_active = True
                assignment.save(update_fields=['is_active'])

            messages.success(
                request,
                'Trainer assigned successfully'
            )

            return redirect('course_trainers', course_id=course.id)

    else:

        form = CourseTrainerForm(course=course)

    return render(request, 'courses/assign_trainer.html', {
        'form': form,
        'course': course,
    })


# Remove Trainer Assignment
@login_required
@require_POST
def remove_trainer(request, id):

    if request.user.role != 'admin':
        return HttpResponseForbidden()

    assignment = get_object_or_404(
        CourseTrainer,
        id=id
    )

    assignment.is_active = False
    assignment.save(update_fields=['is_active'])

    messages.success(
        request,
        'Trainer assignment removed successfully'
    )

    return redirect(
        'course_trainers',
        course_id=assignment.course_id
    )
# Course Students
@login_required
def course_students(request, course_id):

    if request.user.role != 'admin':
        return HttpResponseForbidden()

    course = get_object_or_404(Course, id=course_id)

    enrollments = course.enrollments.select_related(
        'student__user'
    ).order_by('student__student_id')

    return render(request, 'courses/course_students.html', {
        'course': course,
        'enrollments': enrollments,
        'total_students': enrollments.count(),
        'active_students': enrollments.filter(
            status='active'
        ).count(),
        'completed_students': enrollments.filter(
            status='completed'
        ).count(),
        'discontinued_students': enrollments.filter(
            status='discontinued'
        ).count(),
    })


# Enroll Student
@login_required
def enroll_student(request, course_id):

    if request.user.role != 'admin':
        return HttpResponseForbidden()

    course = get_object_or_404(Course, id=course_id)

    if course.status != 'active':

        messages.error(
            request,
            'Cannot enroll students in an inactive course.'
        )

        return redirect(
            'course_students',
            course_id=course.id
        )

    if request.method == 'POST':

        form = EnrollmentForm(
            request.POST,
            course=course
        )

        if form.is_valid():

            try:

                with transaction.atomic():

                    enrollment = form.save(commit=False)
                    enrollment.course = course
                    enrollment.status = 'active'
                    enrollment.save()

            except IntegrityError:

                form.add_error(
                    None,
                    'Enrollment could not be saved. Check for duplicate enrollment.'
                )

            else:

                messages.success(
                    request,
                    'Student enrolled successfully'
                )

                return redirect(
                    'course_students',
                    course_id=course.id
                )

    else:

        form = EnrollmentForm(course=course)

    return render(request, 'courses/enroll_student.html', {
        'form': form,
        'course': course,
    })


# Edit Enrollment
@login_required
def edit_enrollment(request, id):

    if request.user.role != 'admin':
        return HttpResponseForbidden()

    enrollment = get_object_or_404(Enrollment, id=id)

    if request.method == 'POST':

        form = EnrollmentUpdateForm(
            request.POST,
            instance=enrollment
        )

        if form.is_valid():

            form.save()

            messages.success(
                request,
                'Enrollment updated successfully'
            )

            return redirect(
                'course_students',
                course_id=enrollment.course_id
            )

    else:

        form = EnrollmentUpdateForm(
            instance=enrollment
        )

    return render(request, 'courses/edit_enrollment.html', {
        'form': form,
        'enrollment': enrollment,
    })
# Student My Courses
@login_required
def student_courses(request):

    if request.user.role != 'student':
        return HttpResponseForbidden()

    enrollments = Enrollment.objects.filter(
        student__user=request.user
    ).select_related('course').order_by('course__course_name')

    return render(request, 'courses/student_courses.html', {
        'enrollments': enrollments,
    })


# Student Course Syllabus
@login_required
def student_course_syllabus(request, course_id):

    if request.user.role != 'student':
        return HttpResponseForbidden()

    enrollment = get_object_or_404(
        Enrollment,
        student__user=request.user,
        course_id=course_id,
        status__in=['active', 'completed']
    )

    course = enrollment.course
    topics = course.topics.all()

    return render(request, 'courses/student_course_syllabus.html', {
        'course': course,
        'topics': topics,
    })


# Trainer Assigned Courses
@login_required
def trainer_courses(request):

    if request.user.role != 'trainer':
        return HttpResponseForbidden()

    assignments = CourseTrainer.objects.filter(
        trainer__user=request.user,
        trainer__status='active',
        is_active=True,
        course__status='active'
    ).select_related('course').order_by('course__course_name')

    return render(request, 'courses/trainer_courses.html', {
        'assignments': assignments,
    })


# Trainer Course Syllabus
@login_required
def trainer_course_syllabus(request, course_id):

    if request.user.role != 'trainer':
        return HttpResponseForbidden()

    assignment = get_object_or_404(
        CourseTrainer,
        trainer__user=request.user,
        trainer__status='active',
        course_id=course_id,
        course__status='active',
        is_active=True
    )

    course = assignment.course
    topics = course.topics.all()

    return render(request, 'courses/trainer_course_syllabus.html', {
        'course': course,
        'topics': topics,
    })


# Trainer Course Students
@login_required
def trainer_course_students(request, course_id):

    if request.user.role != 'trainer':
        return HttpResponseForbidden()

    assignment = get_object_or_404(
        CourseTrainer,
        trainer__user=request.user,
        trainer__status='active',
        course_id=course_id,
        course__status='active',
        is_active=True
    )

    course = assignment.course

    enrollments = course.enrollments.filter(
        status='active',
        student__status='active',
        student__user__is_active=True
    ).select_related(
        'student__user'
    ).order_by('student__student_id')

    return render(request, 'courses/trainer_course_students.html', {
        'course': course,
        'enrollments': enrollments,
        'total_students': enrollments.count(),
    })