from institute_settings.models import InstituteSettings
from django.shortcuts import (
    render,
    redirect,
    get_object_or_404,
)
from django.urls import reverse
from django.template.defaultfilters import date as format_date
import csv
from .models import PresentationSubmission
from .forms import PresentationSubmissionForm

from django.http import HttpResponse

from .models import ProgressAuditLog

from .utils import get_learning_analytics
from .utils import (
    learning_snapshot,
    create_learning_audit,
    notify_learning_student,
    notify_course_trainers,
)
from django.contrib.auth.decorators import login_required
from django.views.decorators.cache import never_cache
from django.views.decorators.http import (
    require_GET,
    require_POST,
    require_http_methods,
)
from django.http import HttpResponseForbidden
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from django.db import transaction, IntegrityError
from django.db.models import Max
from .utils import get_learning_dashboard_data
from .models import PracticalTask, TaskSubmission

from .forms import (
    PracticalTaskForm,
    TaskSubmissionForm,
    TaskReviewForm,
)

from .utils import (
    get_manageable_tasks,
    get_student_tasks,
    get_editable_task_enrollments,
)
from .models import LearningMaterial
from .forms import LearningMaterialForm
from .utils import (
    get_manageable_courses,
    get_student_learning_courses,
)
from django.utils import timezone

from courses.models import Course, Enrollment, CourseTopic

from .models import StudentTopicProgress
from .forms import StudentTopicProgressForm

from .utils import (
    get_manageable_enrollments,
    get_student_enrollments,
    get_enrollment_progress,
)
from .models import StudentPresentation

from .forms import (
    StudentPresentationForm,
    PresentationEvaluationForm,
    PresentationStatusForm,
)

from .utils import (
    get_manageable_presentations,
    get_student_presentations,
    get_editable_presentations,
)


# Admin and trainer learning materials
@login_required
@never_cache
@require_GET
def learning_material_list(request):

    if request.user.role not in ['admin', 'trainer']:

        return HttpResponseForbidden(
            'Access denied.'
        )

    courses = get_manageable_courses(request.user)

    materials = LearningMaterial.objects.filter(
        course__in=courses
    ).select_related(
        'course',
        'topic',
        'added_by',
    )

    search = request.GET.get('search', '').strip()
    course_id = request.GET.get('course', '')
    material_type = request.GET.get('type', '')
    status = request.GET.get('status', '')

    if search:

        materials = materials.filter(
            Q(title__icontains=search)
            | Q(description__icontains=search)
            | Q(course__course_name__icontains=search)
            | Q(topic__topic_name__icontains=search)
        )

    if course_id.isascii() and course_id.isdigit() and len(course_id) <= 18:

        materials = materials.filter(
            course_id=course_id
        )

    if material_type in dict(
        LearningMaterial.MATERIAL_TYPES
    ):

        materials = materials.filter(
            material_type=material_type
        )

    total_materials = materials.count()

    active_count = materials.filter(
        is_active=True
    ).count()

    inactive_count = materials.filter(
        is_active=False
    ).count()

    if status == 'active':

        materials = materials.filter(
            is_active=True
        )

    elif status == 'inactive':

        materials = materials.filter(
            is_active=False
        )

    paginator = Paginator(
        materials.order_by('-created_at', '-id'),
        10
    )

    page_obj = paginator.get_page(
        request.GET.get('page')
    )

    query = request.GET.copy()
    query.pop('page', None)

    context = {
        'page_obj': page_obj,
        'courses': courses,
        'material_types': LearningMaterial.MATERIAL_TYPES,
        'search': search,
        'selected_course': course_id,
        'selected_type': material_type,
        'selected_status': status,
        'total_materials': total_materials,
        'active_count': active_count,
        'inactive_count': inactive_count,
        'filter_query': query.urlencode(),
    }

    return render(
        request,
        'learning/learning_material_list.html',
        context
    )


# Add learning material
@login_required
@never_cache
@require_http_methods(['GET', 'POST'])
def add_learning_material(request):

    if request.user.role not in ['admin', 'trainer']:

        return HttpResponseForbidden(
            'Access denied.'
        )

    if request.method == 'POST':

        form = LearningMaterialForm(
            request.POST,
            user=request.user
        )

        if form.is_valid():

            try:

                with transaction.atomic():

                    material = form.save(commit=False)
                    material.added_by = request.user
                    material.save()
                    create_learning_audit(
                        module='material', action='created',
                        instance=material, user=request.user
                    )

                messages.success(
                    request,
                    'Learning material added successfully.'
                )

                return redirect(
                    'learning_material_list'
                )

            except IntegrityError:

                form.add_error(
                    None,
                    'Unable to save. Check for duplicate resources.'
                )

    else:

        form = LearningMaterialForm(
            user=request.user
        )

    return render(
        request,
        'learning/learning_material_form.html',
        {
            'form': form,
            'page_title': 'Add Learning Material',
            'button_text': 'Add Material',
        }
    )


# Edit learning material
@login_required
@never_cache
@require_http_methods(['GET', 'POST'])
def edit_learning_material(request, id):

    if request.user.role not in ['admin', 'trainer']:

        return HttpResponseForbidden(
            'Access denied.'
        )

    courses = get_manageable_courses(request.user)

    material = get_object_or_404(
        LearningMaterial,
        id=id,
        course__in=courses
    )

    if request.method == 'POST':

        try:

            with transaction.atomic():

                material = get_object_or_404(
                    LearningMaterial.objects.select_for_update(),
                    id=id,
                    course__in=get_manageable_courses(
                        request.user
                    )
                )

                previous_data = learning_snapshot(material)

                form = LearningMaterialForm(
                    request.POST,
                    instance=material,
                    user=request.user
                )

                if form.is_valid():

                    material = form.save()
                    create_learning_audit(
                        module='material', action='updated',
                        instance=material, user=request.user,
                        previous_data=previous_data
                    )

                    messages.success(
                        request,
                        'Learning material updated successfully.'
                    )

                    return redirect(
                        'learning_material_list'
                    )

        except IntegrityError:

            form.add_error(
                None,
                'Unable to update. Check for duplicate resources.'
            )

    else:

        form = LearningMaterialForm(
            instance=material,
            user=request.user
        )

    return render(
        request,
        'learning/learning_material_form.html',
        {
            'form': form,
            'material': material,
            'page_title': 'Edit Learning Material',
            'button_text': 'Update Material',
        }
    )


# Activate or deactivate learning material
@login_required
@never_cache
@require_POST
def change_learning_material_status(request, id):

    if request.user.role not in ['admin', 'trainer']:

        return HttpResponseForbidden(
            'Access denied.'
        )

    action = request.POST.get('action')

    if action not in ['activate', 'deactivate']:

        messages.error(
            request,
            'Invalid action.'
        )

        return redirect('learning_material_list')

    with transaction.atomic():

        material = get_object_or_404(
            LearningMaterial.objects.select_for_update(),
            id=id,
            course__in=get_manageable_courses(
                request.user
            )
        )

        new_status = action == 'activate'
        if material.is_active != new_status:
            previous_data = learning_snapshot(material)
            material.is_active = new_status
            material.save(update_fields=['is_active', 'updated_at'])
            create_learning_audit(
                module='material', action=action,
                instance=material, user=request.user,
                previous_data=previous_data
            )

    messages.success(
        request,
        'Learning material status updated successfully.'
    )

    return redirect('learning_material_list')


# Student learning materials
@login_required
@never_cache
@require_GET
def student_learning_materials(request):

    if request.user.role != 'student':

        return HttpResponseForbidden(
            'Access denied.'
        )

    courses = get_student_learning_courses(
        request.user
    )

    materials = LearningMaterial.objects.filter(
        course__in=courses,
        is_active=True,
    ).select_related(
        'course',
        'topic',
        'added_by',
    )

    search = request.GET.get('search', '').strip()
    course_id = request.GET.get('course', '')
    material_type = request.GET.get('type', '')

    if search:

        materials = materials.filter(
            Q(title__icontains=search)
            | Q(description__icontains=search)
            | Q(topic__topic_name__icontains=search)
        )

    if course_id.isascii() and course_id.isdigit() and len(course_id) <= 18:

        materials = materials.filter(
            course_id=course_id
        )

    if material_type in dict(
        LearningMaterial.MATERIAL_TYPES
    ):

        materials = materials.filter(
            material_type=material_type
        )

    paginator = Paginator(
        materials.order_by('-created_at', '-id'),
        10
    )

    page_obj = paginator.get_page(
        request.GET.get('page')
    )

    query = request.GET.copy()
    query.pop('page', None)

    return render(
        request,
        'learning/student_learning_materials.html',
        {
            'page_obj': page_obj,
            'courses': courses,
            'material_types': LearningMaterial.MATERIAL_TYPES,
            'search': search,
            'selected_course': course_id,
            'selected_type': material_type,
            'total_materials': paginator.count,
            'filter_query': query.urlencode(),
        }
    )
@login_required
@never_cache
@require_GET
def learning_progress_list(request):

    if request.user.role not in ['admin', 'trainer']:

        return HttpResponseForbidden(
            'Access denied.'
        )

    enrollments = get_manageable_enrollments(
        request.user
    )

    search = request.GET.get('search', '').strip()
    course_id = request.GET.get('course', '')

    courses = get_manageable_courses(
        request.user
    )

    if search:

        enrollments = enrollments.filter(
            Q(student__student_id__icontains=search)
            | Q(student__user__first_name__icontains=search)
            | Q(student__user__last_name__icontains=search)
            | Q(course__course_name__icontains=search)
        )

    if course_id.isascii() and course_id.isdigit():

        if len(course_id) <= 18:

            enrollments = enrollments.filter(
                course_id=int(course_id)
            )

    enrollments = enrollments.order_by(
        'student__student_id',
        'course__course_name',
        'id',
    )

    paginator = Paginator(
        enrollments,
        10
    )

    page_obj = paginator.get_page(
        request.GET.get('page')
    )

    progress_rows = [

        get_enrollment_progress(enrollment)

        for enrollment in page_obj

    ]

    query = request.GET.copy()
    query.pop('page', None)

    return render(
        request,
        'learning/learning_progress_list.html',
        {
            'page_obj': page_obj,
            'progress_rows': progress_rows,
            'courses': courses,
            'search': search,
            'selected_course': course_id,
            'total_enrollments': paginator.count,
            'filter_query': query.urlencode(),
        }
    )
@login_required
@never_cache
@require_GET
def learning_progress_detail(request, enrollment_id):

    if request.user.role not in ['admin', 'trainer']:

        return HttpResponseForbidden(
            'Access denied.'
        )

    enrollment = get_object_or_404(
        get_manageable_enrollments(request.user),
        id=enrollment_id
    )

    progress = get_enrollment_progress(
        enrollment
    )

    can_update = (
        request.user.role == 'trainer'
        and enrollment.status == 'active'
        and enrollment.student.status == 'active'
        and enrollment.course.status == 'active'
    )

    return render(
        request,
        'learning/learning_progress_detail.html',
        {
            'enrollment': enrollment,
            'progress': progress,
            'can_update': can_update,
            'is_student': False,
        }
    )
@login_required
@never_cache
@require_http_methods(['GET', 'POST'])
def update_topic_progress(
    request,
    enrollment_id,
    topic_id
):

    if request.user.role != 'trainer':

        return HttpResponseForbidden(
            'Only trainers can update topic progress.'
        )

    enrollment = get_object_or_404(
        get_manageable_enrollments(
            request.user
        ).filter(status='active'),
        id=enrollment_id
    )

    topic = get_object_or_404(
        CourseTopic,
        id=topic_id,
        course_id=enrollment.course_id
    )

    if request.method == 'POST':

        form = StudentTopicProgressForm(
            request.POST
        )

        if form.is_valid():

            with transaction.atomic():

                enrollment = get_object_or_404(
                    get_manageable_enrollments(
                        request.user
                    ).filter(
                        status='active'
                    ).select_for_update(
                        of=('self',)
                    ),
                    id=enrollment_id
                )

                topic = get_object_or_404(
                    CourseTopic,
                    id=topic_id,
                    course_id=enrollment.course_id
                )

                progress = (
                    StudentTopicProgress.objects
                    .select_for_update()
                    .filter(
                        enrollment=enrollment,
                        topic=topic,
                    )
                    .first()
                )

                previous_data = learning_snapshot(progress) if progress is not None else {}

                if progress is None:

                    progress = StudentTopicProgress(
                        enrollment=enrollment,
                        topic=topic,
                    )

                status = form.cleaned_data['status']

                remarks = form.cleaned_data[
                    'trainer_remarks'
                ]

                now = timezone.now()

                if status == 'not_started':

                    progress.started_at = None
                    progress.completed_at = None

                elif status == 'in_progress':

                    if not progress.started_at:

                        progress.started_at = now

                    progress.completed_at = None

                elif status == 'completed':

                    if not progress.started_at:

                        progress.started_at = now

                    if not progress.completed_at:

                        progress.completed_at = now

                progress.status = status
                progress.trainer_remarks = remarks
                progress.updated_by = request.user

                progress.full_clean()
                progress.save()
                audit_log = create_learning_audit(
                    module='progress', action='updated',
                    instance=progress, user=request.user,
                    previous_data=previous_data,
                    remarks=progress.trainer_remarks
                )
                if previous_data.get('status', 'not_started') != progress.status:
                    notify_learning_student(
                        enrollment=enrollment, sender=request.user,
                        title='Learning Progress Updated',
                        message=(
                            f'Your progress for "{topic.topic_name}" '
                            f'has been updated to {progress.get_status_display()}.'
                        ),
                        event_key=f'progress:audit:{audit_log.id}',
                        target_url=reverse('student_course_progress', args=[enrollment.id]),
                        category='progress'
                    )

            messages.success(
                request,
                'Topic progress updated successfully.'
            )

            return redirect(
                'learning_progress_detail',
                enrollment_id=enrollment.id
            )

    else:

        progress = StudentTopicProgress.objects.filter(
            enrollment=enrollment,
            topic=topic,
        ).first()

        form = StudentTopicProgressForm(
            initial={
                'status': (
                    progress.status
                    if progress
                    else 'not_started'
                ),
                'trainer_remarks': (
                    progress.trainer_remarks
                    if progress
                    else ''
                ),
            }
        )

    return render(
        request,
        'learning/update_topic_progress.html',
        {
            'form': form,
            'enrollment': enrollment,
            'topic': topic,
        }
    )
@login_required
@never_cache
@require_GET
def student_learning_progress(request):

    if request.user.role != 'student':

        return HttpResponseForbidden(
            'Access denied.'
        )

    enrollments = get_student_enrollments(
        request.user
    ).order_by(
        'course__course_name',
        'id'
    )

    progress_rows = [

        get_enrollment_progress(enrollment)

        for enrollment in enrollments

    ]

    return render(
        request,
        'learning/student_learning_progress.html',
        {
            'progress_rows': progress_rows,
        }
    )
@login_required
@never_cache
@require_GET
def student_course_progress(
    request,
    enrollment_id
):

    if request.user.role != 'student':

        return HttpResponseForbidden(
            'Access denied.'
        )

    enrollment = get_object_or_404(
        get_student_enrollments(request.user),
        id=enrollment_id
    )

    progress = get_enrollment_progress(
        enrollment
    )

    return render(
        request,
        'learning/learning_progress_detail.html',
        {
            'enrollment': enrollment,
            'progress': progress,
            'can_update': False,
            'is_student': True,
        }
    )
@login_required
@never_cache
@require_GET
def practical_task_list(request):

    if request.user.role not in ['admin', 'trainer']:

        return HttpResponseForbidden('Access denied.')

    tasks = get_manageable_tasks(request.user)

    search = request.GET.get('search', '').strip()
    status = request.GET.get('status', '')

    if search:

        tasks = tasks.filter(
            Q(title__icontains=search)
            | Q(topic__topic_name__icontains=search)
            | Q(enrollment__student__student_id__icontains=search)
            | Q(enrollment__student__user__first_name__icontains=search)
            | Q(enrollment__student__user__last_name__icontains=search)
            | Q(enrollment__course__course_name__icontains=search)
        )

    summary = {
        'total': tasks.count(),
        'assigned': tasks.filter(status='assigned').count(),
        'submitted': tasks.filter(status='submitted').count(),
        'revision': tasks.filter(
            status='revision_required'
        ).count(),
        'completed': tasks.filter(status='completed').count(),
        'overdue': tasks.filter(
            status__in=['assigned', 'revision_required'],
            due_date__lt=timezone.localdate(),
        ).count(),
    }

    if status in dict(PracticalTask.STATUS_CHOICES):

        tasks = tasks.filter(status=status)

    elif status == 'overdue':

        tasks = tasks.filter(
            status__in=['assigned', 'revision_required'],
            due_date__lt=timezone.localdate(),
        )

    paginator = Paginator(
        tasks.order_by('-assigned_at', '-id'),
        10
    )

    page_obj = paginator.get_page(
        request.GET.get('page')
    )

    query = request.GET.copy()
    query.pop('page', None)

    return render(
        request,
        'learning/practical_task_list.html',
        {
            'page_obj': page_obj,
            'summary': summary,
            'search': search,
            'selected_status': status,
            'status_choices': PracticalTask.STATUS_CHOICES,
            'filter_query': query.urlencode(),
            'is_student': False,
        }
    )
@login_required
@never_cache
@require_http_methods(['GET', 'POST'])
def assign_practical_task(request, enrollment_id):

    if request.user.role != 'trainer':

        return HttpResponseForbidden(
            'Only trainers can assign tasks.'
        )

    enrollment = get_object_or_404(
        get_editable_task_enrollments(request.user),
        id=enrollment_id
    )

    if request.method == 'POST':

        with transaction.atomic():

            enrollment = get_object_or_404(
                get_editable_task_enrollments(
                    request.user
                ).select_for_update(of=('self',)),
                id=enrollment_id
            )

            form = PracticalTaskForm(
                request.POST,
                enrollment=enrollment
            )

            if form.is_valid():

                task = form.save(commit=False)

                task.enrollment = enrollment
                task.assigned_by = request.user
                task.status = 'assigned'

                task.save()
                create_learning_audit(
                    module='task',
                    action='assigned',
                    instance=task,
                    user=request.user
                )

                notify_learning_student(
                    enrollment=task.enrollment,
                    sender=request.user,
                    title='New Practical Task',
                    message=(
                        f'A new practical task "{task.title}" '
                        f'has been assigned to you. '
                        f'Deadline: {task.due_date}.'
                    ),
                    event_key=f'task:{task.id}:assigned',
                    target_url=reverse(
                        'student_practical_task_detail',
                        args=[task.id]
                    )
                )
                

                messages.success(
                    request,
                    'Practical task assigned successfully.'
                )

                return redirect(
                    'practical_task_detail',
                    id=task.id
                )

    else:

        form = PracticalTaskForm(
            enrollment=enrollment,
            initial={
                'due_date': timezone.localdate()
            }
        )

    return render(
        request,
        'learning/assign_practical_task.html',
        {
            'form': form,
            'enrollment': enrollment,
        }
    )
@login_required
@never_cache
@require_GET
def practical_task_detail(request, id):

    if request.user.role not in ['admin', 'trainer']:

        return HttpResponseForbidden('Access denied.')

    task = get_object_or_404(
        get_manageable_tasks(request.user),
        id=id
    )

    submissions = task.submissions.select_related(
        'reviewed_by'
    ).order_by('-attempt_number')

    can_review = (
        request.user.role == 'trainer'
        and task.status == 'submitted'
        and get_editable_task_enrollments(
            request.user
        ).filter(id=task.enrollment_id).exists()
    )

    return render(
        request,
        'learning/practical_task_detail.html',
        {
            'task': task,
            'submissions': submissions,
            'can_review': can_review,
            'can_submit': False,
            'is_student': False,
        }
    )
@login_required
@never_cache
@require_GET
def student_practical_tasks(request):

    if request.user.role != 'student':

        return HttpResponseForbidden('Access denied.')

    tasks = get_student_tasks(request.user)

    search = request.GET.get('search', '').strip()
    status = request.GET.get('status', '')

    if search:

        tasks = tasks.filter(
            Q(title__icontains=search)
            | Q(topic__topic_name__icontains=search)
            | Q(enrollment__course__course_name__icontains=search)
        )

    summary = {
        'total': tasks.count(),
        'assigned': tasks.filter(status='assigned').count(),
        'submitted': tasks.filter(status='submitted').count(),
        'revision': tasks.filter(
            status='revision_required'
        ).count(),
        'completed': tasks.filter(status='completed').count(),
        'overdue': tasks.filter(
            status__in=['assigned', 'revision_required'],
            due_date__lt=timezone.localdate(),
        ).count(),
    }

    if status in dict(PracticalTask.STATUS_CHOICES):

        tasks = tasks.filter(status=status)

    elif status == 'overdue':

        tasks = tasks.filter(
            status__in=['assigned', 'revision_required'],
            due_date__lt=timezone.localdate(),
        )

    paginator = Paginator(
        tasks.order_by('-assigned_at', '-id'),
        10
    )

    page_obj = paginator.get_page(
        request.GET.get('page')
    )

    query = request.GET.copy()
    query.pop('page', None)

    return render(
        request,
        'learning/practical_task_list.html',
        {
            'page_obj': page_obj,
            'summary': summary,
            'search': search,
            'selected_status': status,
            'status_choices': PracticalTask.STATUS_CHOICES,
            'filter_query': query.urlencode(),
            'is_student': True,
        }
    )
@login_required
@never_cache
@require_GET
def student_practical_task_detail(request, id):

    if request.user.role != 'student':

        return HttpResponseForbidden('Access denied.')

    task = get_object_or_404(
        get_student_tasks(request.user),
        id=id
    )

    submissions = task.submissions.select_related(
        'reviewed_by'
    ).order_by('-attempt_number')

    can_submit = (
        task.enrollment.status == 'active'
        and task.status in [
            'assigned',
            'revision_required',
        ]
        and (timezone.localdate() <= task.due_date or InstituteSettings.get_settings().allow_late_task_submission)
    )

    return render(
        request,
        'learning/practical_task_detail.html',
        {
            'task': task,
            'submissions': submissions,
            'can_submit': can_submit,
            'can_review': False,
            'is_student': True,
        }
    )
@login_required
@never_cache
@require_http_methods(['GET', 'POST'])
def submit_practical_task(request, id):

    if request.user.role != 'student':

        return HttpResponseForbidden('Access denied.')

    task = get_object_or_404(
        get_student_tasks(request.user).filter(
            enrollment__status='active'
        ),
        id=id
    )

    allowed_statuses = [
        'assigned',
        'revision_required',
    ]

    if task.status not in allowed_statuses:

        messages.error(
            request,
            'This task is not accepting submissions.'
        )

        return redirect(
            'student_practical_task_detail',
            id=id
        )

    if not (timezone.localdate() <= task.due_date or InstituteSettings.get_settings().allow_late_task_submission):
        messages.error(request, 'Late submissions are disabled by institute policy.')
        return redirect('student_practical_task_detail', id=id)

    if request.method == 'POST':

        form = TaskSubmissionForm(request.POST)

        if form.is_valid():

            try:

                with transaction.atomic():

                    task = get_object_or_404(
                        get_student_tasks(
                            request.user
                        ).filter(
                            enrollment__status='active'
                        ).select_for_update(of=('self',)),
                        id=id
                    )

                    if task.status not in allowed_statuses:

                        messages.error(
                            request,
                            'This task has already been submitted or completed.'
                        )

                        return redirect(
                            'student_practical_task_detail',
                            id=id
                        )

                    if not (timezone.localdate() <= task.due_date or InstituteSettings.get_settings().allow_late_task_submission):
                        messages.error(request, 'Late submissions are disabled by institute policy.')
                        return redirect('student_practical_task_detail', id=id)

                    last_attempt = (
                        task.submissions.aggregate(
                            maximum=Max('attempt_number')
                        )['maximum'] or 0
                    )

                    submission = form.save(commit=False)

                    submission.task = task

                    submission.attempt_number = (
                        last_attempt + 1
                    )

                    submission.is_late = (
                        timezone.localdate() > task.due_date
                    )

                    submission.review_status = 'pending'

                    submission.save()

                    previous_data = learning_snapshot(task)
                    task.status = 'submitted'

                    task.save(update_fields=[
                        'status',
                        'updated_at',
                    ])
                    create_learning_audit(

                        module='task',
                        action='submitted',
                        instance=task,
                        user=request.user,
                        previous_data=previous_data,
                        remarks=(
                            f'Submission attempt '
                            f'{submission.attempt_number}'
                        )
                    )

                    notify_course_trainers(
                        enrollment=task.enrollment,
                        sender=request.user,
                        title='New Practical Task Submission',
                        message=(
                            f'{task.enrollment.student.user.get_full_name()} '
                            f'has submitted "{task.title}". '
                            f'Attempt: {submission.attempt_number}.'
                        ),
                        event_key=f'submission:{submission.id}:submitted',
                        target_url=reverse(
                            'practical_task_detail',
                            args=[task.id]
                        )
                    )

                messages.success(
                    request,
                    'Practical task submitted successfully.'
                )

                return redirect(
                    'student_practical_task_detail',
                    id=id
                )

            except IntegrityError:

                form.add_error(
                    None,
                    'Submission could not be saved. Refresh the page and check the task status.'
                )

    else:

        form = TaskSubmissionForm()

    return render(
        request,
        'learning/submit_practical_task.html',
        {
            'task': task,
            'form': form,
        }
    )
@login_required
@never_cache
@require_http_methods(['GET', 'POST'])
def review_practical_task(request, id):

    if request.user.role != 'trainer':

        return HttpResponseForbidden(
            'Only trainers can review submissions.'
        )

    task = get_object_or_404(
        get_manageable_tasks(request.user).filter(
            enrollment__in=get_editable_task_enrollments(
                request.user
            )
        ),
        id=id
    )

    if task.status != 'submitted':

        messages.error(
            request,
            'This task is not awaiting review.'
        )

        return redirect(
            'practical_task_detail',
            id=id
        )

    submission = get_object_or_404(
        task.submissions,
        review_status='pending'
    )

    if request.method == 'POST':

        form = TaskReviewForm(request.POST)

        if form.is_valid():

            with transaction.atomic():

                task = get_object_or_404(
                    get_manageable_tasks(
                        request.user
                    ).filter(
                        enrollment__in=get_editable_task_enrollments(
                            request.user
                        )
                    ).select_for_update(of=('self',)),
                    id=id
                )

                if task.status != 'submitted':

                    messages.error(
                        request,
                        'This task has already been reviewed.'
                    )

                    return redirect(
                        'practical_task_detail',
                        id=id
                    )

                submission = get_object_or_404(
                    task.submissions.select_for_update(),
                    review_status='pending'
                )
                if request.POST.get('submission_id') != str(submission.id):
                    messages.error(request, 'The submission has changed. Please review the latest attempt.')
                    return redirect('practical_task_detail', id=id)

                previous_data = learning_snapshot(task)
                decision = form.cleaned_data['decision']

                now = timezone.now()

                submission.review_status = decision

                submission.trainer_feedback = (
                    form.cleaned_data['trainer_feedback']
                )

                submission.score = form.cleaned_data[
                    'score'
                ]

                submission.reviewed_by = request.user
                submission.reviewed_at = now

                submission.save(update_fields=[
                    'review_status',
                    'trainer_feedback',
                    'score',
                    'reviewed_by',
                    'reviewed_at',
                ])

                if decision == 'accepted':

                    task.status = 'completed'
                    task.completed_at = now

                else:

                    task.status = 'revision_required'
                    task.completed_at = None

                task.save(update_fields=[
                    'status',
                    'completed_at',
                    'updated_at',
                ])
                create_learning_audit(
                    module='task',
                    action=decision,
                    instance=task,
                    user=request.user,
                    previous_data=previous_data,
                    remarks=submission.trainer_feedback
                )

                if decision == 'accepted':

                    notification_title = 'Practical Task Completed'

                    notification_message = (
                        f'Your practical task "{task.title}" '
                        f'has been accepted by your trainer.'
                    )

                else:

                    notification_title = 'Practical Task Revision Required'

                    notification_message = (
                        f'Your practical task "{task.title}" '
                        f'requires corrections. '
                        f'Please check your trainer feedback.'
                    )

                notify_learning_student(
                    enrollment=task.enrollment,
                    sender=request.user,
                    title=notification_title,
                    message=notification_message,
                    event_key=f'submission:{submission.id}:{decision}',
                    target_url=reverse(
                        'student_practical_task_detail',
                        args=[task.id]
                    )
                )

            messages.success(
                request,
                'Submission reviewed successfully.'
            )

            return redirect(
                'practical_task_detail',
                id=id
            )

    else:

        form = TaskReviewForm()

    return render(
        request,
        'learning/review_practical_task.html',
        {
            'task': task,
            'submission': submission,
            'form': form,
        }
    )
@login_required
@never_cache
@require_GET
def presentation_list(request):

    if request.user.role == 'student':

        presentations = get_student_presentations(
            request.user
        )

        is_student = True

    elif request.user.role in ['admin', 'trainer']:

        presentations = get_manageable_presentations(
            request.user
        )

        is_student = False

    else:

        return HttpResponseForbidden('Access denied.')

    search = request.GET.get('search', '').strip()

    status = request.GET.get('status', '')

    if search:

        presentations = presentations.filter(
            Q(title__icontains=search)
            | Q(topic__topic_name__icontains=search)
            | Q(enrollment__course__course_name__icontains=search)
            | Q(enrollment__student__student_id__icontains=search)
            | Q(enrollment__student__user__first_name__icontains=search)
            | Q(enrollment__student__user__last_name__icontains=search)
        )

    summary = {
        'total': presentations.count(),

        'scheduled': presentations.filter(
            status='scheduled'
        ).count(),

        'rescheduled': presentations.filter(
            status='rescheduled'
        ).count(),

        'completed': presentations.filter(
            status='completed'
        ).count(),

        'not_presented': presentations.filter(
            status='not_presented'
        ).count(),

        'cancelled': presentations.filter(
            status='cancelled'
        ).count(),

        'overdue': presentations.filter(
            status__in=['scheduled', 'rescheduled'],
            scheduled_date__lt=timezone.localdate(),
        ).count(),
    }

    if status in dict(StudentPresentation.STATUS_CHOICES):

        presentations = presentations.filter(
            status=status
        )

    elif status == 'overdue':

        presentations = presentations.filter(
            status__in=['scheduled', 'rescheduled'],
            scheduled_date__lt=timezone.localdate(),
        )

    paginator = Paginator(
        presentations.order_by('-scheduled_date', '-id'),
        10
    )

    page_obj = paginator.get_page(
        request.GET.get('page')
    )

    query = request.GET.copy()
    query.pop('page', None)

    return render(
        request,
        'learning/presentation_list.html',
        {
            'page_obj': page_obj,
            'summary': summary,
            'search': search,
            'selected_status': status,
            'status_choices': StudentPresentation.STATUS_CHOICES,
            'filter_query': query.urlencode(),
            'is_student': is_student,
        }
    )
@login_required
@never_cache
@require_http_methods(['GET', 'POST'])
def schedule_presentation(request, enrollment_id):

    if request.user.role != 'trainer':

        return HttpResponseForbidden(
            'Only trainers can schedule presentations.'
        )

    enrollment = get_object_or_404(
        get_editable_task_enrollments(request.user),
        id=enrollment_id
    )

    if request.method == 'POST':

        form = StudentPresentationForm(
            request.POST,
            enrollment=enrollment
        )

        try:

            with transaction.atomic():

                enrollment = get_object_or_404(
                    get_editable_task_enrollments(
                        request.user
                    ).select_for_update(of=('self',)),
                    id=enrollment_id
                )

                form = StudentPresentationForm(
                    request.POST,
                    enrollment=enrollment
                )

                if form.is_valid():

                    presentation = form.save(commit=False)

                    presentation.enrollment = enrollment
                    presentation.assigned_by = request.user
                    presentation.status = 'scheduled'

                    presentation.save()
                    create_learning_audit(
                        module='presentation',
                        action='scheduled',
                        instance=presentation,
                        user=request.user
                    )

                    notify_learning_student(
                        enrollment=presentation.enrollment,
                        sender=request.user,
                        title='New Presentation Scheduled',
                        message=(
                            f'Your presentation "{presentation.title}" '
                            f'is scheduled for {presentation.scheduled_date}. '
                            f'Expected duration: '
                            f'{presentation.expected_duration} minutes.'
                        ),
                        event_key=f'presentation:{presentation.id}:scheduled',
                        target_url=reverse(
                            'presentation_detail',
                            args=[presentation.id]
                        ),
                        category='presentation'
                    )

                    messages.success(
                        request,
                        'Presentation scheduled successfully.'
                    )

                    return redirect(
                        'presentation_detail',
                        id=presentation.id
                    )

        except IntegrityError:

            form.add_error(
                None,
                'Unable to schedule. Check for duplicate presentations.'
            )

    else:

        form = StudentPresentationForm(
            enrollment=enrollment,
            initial={
                'scheduled_date': timezone.localdate(),
                'expected_duration': InstituteSettings.get_settings().default_presentation_duration,
            }
        )

    return render(
        request,
        'learning/schedule_presentation.html',
        {
            'form': form,
            'enrollment': enrollment,
        }
    )
@login_required
@never_cache
@require_GET
def presentation_detail(request, id):

    if request.user.role == 'student':

        presentation = get_object_or_404(
            get_student_presentations(request.user),
            id=id
        )

    elif request.user.role in ['admin', 'trainer']:

        presentation = get_object_or_404(
            get_manageable_presentations(request.user),
            id=id
        )

    else:

        return HttpResponseForbidden('Access denied.')

    allowed_statuses = [
        'scheduled',
        'rescheduled',
    ]

    can_update = (
        request.user.role == 'trainer'
        and presentation.status in allowed_statuses
        and get_editable_presentations(
            request.user
        ).filter(id=id).exists()
    )

    can_submit = (
        request.user.role == 'student'
        and presentation.enrollment.status == 'active'
        and presentation.status in allowed_statuses
        and (timezone.localdate() <= presentation.scheduled_date or InstituteSettings.get_settings().allow_late_presentation_submission)
    )

    submissions = presentation.submissions.select_related(
        'submitted_by'
    ).order_by('-attempt_number')

    latest_submission = submissions.first()

    return render(
        request,
        'learning/presentation_detail.html',
        {
            'presentation': presentation,
            'submissions': submissions,
            'latest_submission': latest_submission,
            'can_submit': can_submit,
            'can_update': can_update,
            'can_evaluate': (
                can_update
                and presentation.scheduled_date
                <= timezone.localdate()
            ),
        }
    )

@login_required
@never_cache
@require_http_methods(['GET', 'POST'])
def evaluate_presentation(request, id):

    if request.user.role != 'trainer':

        return HttpResponseForbidden(
            'Only trainers can evaluate presentations.'
        )

    presentation = get_object_or_404(
        get_editable_presentations(request.user),
        id=id
    )

    allowed_statuses = [
        'scheduled',
        'rescheduled',
    ]

    if (
        presentation.status not in allowed_statuses
        or presentation.scheduled_date > timezone.localdate()
    ):

        messages.error(
            request,
            'This presentation cannot be evaluated.'
        )

        return redirect(
            'presentation_detail',
            id=id
        )

    if request.method == 'POST':

        with transaction.atomic():

            presentation = get_object_or_404(
                get_editable_presentations(
                    request.user
                ).select_for_update(of=('self',)),
                id=id
            )

            current_version = format_date(timezone.template_localtime(presentation.updated_at), 'U.u')
            if request.POST.get('record_version') != current_version:
                messages.error(request, 'This presentation has changed. Please open the latest record.')
                return redirect('presentation_detail', id=id)

            if (
                presentation.status not in allowed_statuses
                or presentation.scheduled_date > timezone.localdate()
            ):

                messages.error(
                    request,
                    'Presentation status has changed.'
                )

                return redirect(
                    'presentation_detail',
                    id=id
                )
            previous_data = learning_snapshot(presentation)
            presentation.evaluated_by = request.user
            presentation.evaluated_at = timezone.now()

            form = PresentationEvaluationForm(
                request.POST,
                instance=presentation
            )

            if form.is_valid():

                presentation = form.save(commit=False)

                presentation.status = 'completed'

                presentation.full_clean()
                presentation.save()
                create_learning_audit(
                    module='presentation',
                    action='completed',
                    instance=presentation,
                    user=request.user,
                    previous_data=previous_data,
                    remarks=presentation.trainer_feedback
                )

                notify_learning_student(
                    enrollment=presentation.enrollment,
                    sender=request.user,
                    title='Presentation Evaluated',
                    message=(
                        f'Your presentation "{presentation.title}" '
                        f'has been evaluated. '
                        f'You can now view your trainer feedback.'
                    ),
                    event_key=f'presentation:{presentation.id}:completed',
                    target_url=reverse(
                        'presentation_detail',
                        args=[presentation.id]
                    ),
                    category='presentation'
                )

                messages.success(
                    request,
                    'Presentation evaluated successfully.'
                )

                return redirect(
                    'presentation_detail',
                    id=id
                )

    else:

        latest_submission = presentation.submissions.first()

        form = PresentationEvaluationForm(
            instance=presentation,
            initial={
                'presentation_url': (
                latest_submission.presentation_url
                if latest_submission
                else presentation.presentation_url
            )
        }
    )

    return render(
        request,
        'learning/evaluate_presentation.html',
        {
            'form': form,
            'presentation': presentation,
        }
    )
@login_required
@never_cache
@require_http_methods(['GET', 'POST'])
def change_presentation_status(request, id):

    if request.user.role != 'trainer':

        return HttpResponseForbidden(
            'Only trainers can change presentation status.'
        )

    presentation = get_object_or_404(
        get_editable_presentations(request.user),
        id=id
    )

    allowed_statuses = [
        'scheduled',
        'rescheduled',
    ]

    if presentation.status not in allowed_statuses:

        messages.error(
            request,
            'This presentation cannot be modified.'
        )

        return redirect(
            'presentation_detail',
            id=id
        )

    if request.method == 'POST':

        form = PresentationStatusForm(
            request.POST,
            presentation=presentation
        )

        try:

            with transaction.atomic():

                presentation = get_object_or_404(
                    get_editable_presentations(
                        request.user
                    ).select_for_update(of=('self',)),
                    id=id
                )

                current_version = format_date(timezone.template_localtime(presentation.updated_at), 'U.u')
                if request.POST.get('record_version') != current_version:
                    messages.error(request, 'This presentation has changed. Please open the latest record.')
                    return redirect('presentation_detail', id=id)

                if presentation.status not in allowed_statuses:

                    messages.error(
                        request,
                        'Presentation status has changed.'
                    )

                    return redirect(
                        'presentation_detail',
                        id=id
                    )

                form = PresentationStatusForm(
                    request.POST,
                    presentation=presentation
                )

                if form.is_valid():
                    previous_data = learning_snapshot(presentation)

                    action = form.cleaned_data['action']

                    remarks = form.cleaned_data[
                        'status_remarks'
                    ]

                    if action == 'rescheduled':

                        old_date = presentation.scheduled_date

                        presentation.scheduled_date = (
                            form.cleaned_data['scheduled_date']
                        )

                        remarks = (
                            f'Rescheduled from {old_date} '
                            f'to {presentation.scheduled_date}. '
                            f'Reason: {remarks}'
                        )

                    presentation.status = action

                    presentation.status_remarks = remarks

                    presentation.save(update_fields=[
                        'status',
                        'scheduled_date',
                        'status_remarks',
                        'updated_at',
                    ])
                    audit_log = create_learning_audit(
                        module='presentation',
                        action=action,
                        instance=presentation,
                        user=request.user,
                        previous_data=previous_data,
                        remarks=remarks
                    )

                    notify_learning_student(
                        enrollment=presentation.enrollment,
                        sender=request.user,
                        title='Presentation Status Updated',
                        message=(
                            f'Your presentation "{presentation.title}" '
                            f'has been updated to '
                            f'{presentation.get_status_display()}. '
                            f'Scheduled date: {presentation.scheduled_date}.'
                        ),
                        event_key=f'presentation:audit:{audit_log.id}',
                        target_url=reverse(
                            'presentation_detail',
                            args=[presentation.id]
                        ),
                        category='presentation'
                    )

                    messages.success(
                        request,
                        'Presentation status updated successfully.'
                    )

                    return redirect(
                        'presentation_detail',
                        id=id
                    )

        except IntegrityError:

            form.add_error(
                None,
                'Unable to update. Check for duplicate presentations.'
            )

    else:

        form = PresentationStatusForm(
            presentation=presentation
        )

    return render(
        request,
        'learning/change_presentation_status.html',
        {
            'form': form,
            'presentation': presentation,
        }
    )
# Admin learning dashboard

@login_required
@never_cache
@require_GET
def admin_learning_dashboard(request):

    if request.user.role != 'admin':

        return HttpResponseForbidden(
            'Access denied.'
        )

    context = get_learning_dashboard_data(
        request.user
    )

    context.update({
        'page_title': 'Admin Learning Dashboard',
        'portal_role': 'admin',
    })

    return render(
        request,
        'learning/learning_dashboard.html',
        context
    )


# Trainer learning dashboard

@login_required
@never_cache
@require_GET
def trainer_learning_dashboard(request):

    if request.user.role != 'trainer':

        return HttpResponseForbidden(
            'Access denied.'
        )

    context = get_learning_dashboard_data(
        request.user
    )

    context.update({
        'page_title': 'Trainer Learning Dashboard',
        'portal_role': 'trainer',
    })

    return render(
        request,
        'learning/learning_dashboard.html',
        context
    )


# Student learning dashboard

@login_required
@never_cache
@require_GET
def student_learning_dashboard(request):

    if request.user.role != 'student':

        return HttpResponseForbidden(
            'Access denied.'
        )

    context = get_learning_dashboard_data(
        request.user
    )

    context.update({
        'page_title': 'My Learning Dashboard',
        'portal_role': 'student',
    })

    return render(
        request,
        'learning/learning_dashboard.html',
        context
    )
@login_required
@never_cache
@require_GET
def learning_analytics(request):

    if request.user.role not in ['admin', 'trainer']:

        return HttpResponseForbidden('Access denied.')

    courses = get_manageable_courses(request.user)

    if request.user.role == 'admin':

        courses = Course.objects.all()

    course_id = request.GET.get('course', '')

    search = request.GET.get('search', '').strip()

    if course_id:

        try:

            course_id = int(course_id)
            if not 0 < course_id <= 9223372036854775807:
                raise ValueError("Invalid course ID")

        except (ValueError, TypeError):

            return HttpResponse(
                'Invalid course.',
                status=400
            )

        get_object_or_404(
            courses,
            id=course_id
        )

    analytics = get_learning_analytics(
        request.user,
        course_id=course_id or None,
        search=search
    )

    return render(
        request,
        'learning/learning_analytics.html',
        {
            'analytics': analytics,
            'courses': courses,
            'selected_course': course_id,
            'search': search,
        }
    )
def safe_learning_csv_text(value):

    value = str(value)

    if (
        value.lstrip().startswith(
            ('=', '+', '-', '@')
        )
        or value.startswith(
            ('\t', '\r', '\n')
        )
    ):

        return "'" + value

    return value


@login_required
@never_cache
@require_GET
def export_learning_analytics(request):

    if request.user.role not in ['admin', 'trainer']:

        return HttpResponseForbidden('Access denied.')

    courses = get_manageable_courses(request.user)

    if request.user.role == 'admin':

        courses = Course.objects.all()

    course_id = request.GET.get('course', '')

    search = request.GET.get('search', '').strip()

    if course_id:

        try:

            course_id = int(course_id)
            if not 0 < course_id <= 9223372036854775807:
                raise ValueError("Invalid course ID")

        except (ValueError, TypeError):

            return HttpResponse(
                'Invalid course.',
                status=400
            )

        get_object_or_404(
            courses,
            id=course_id
        )

    analytics = get_learning_analytics(
        request.user,
        course_id=course_id or None,
        search=search
    )

    response = HttpResponse(
        content_type='text/csv; charset=utf-8'
    )

    response['Content-Disposition'] = (
        'attachment; filename="learning_report.csv"'
    )

    response.write('\ufeff')

    writer = csv.writer(response)

    writer.writerow(['EduTrack Learning Report'])

    writer.writerow([
        'Overall Progress',
        analytics['overall_progress']
    ])

    writer.writerow([])

    writer.writerow([
        'Student ID',
        'Student Name',
        'Course',
        'Total Topics',
        'Completed Topics',
        'Progress (%)',
        'Total Tasks',
        'Completed Tasks',
        'Total Presentations',
        'Completed Presentations',
        'Average Task Score',
        'Average Presentation Score',
    ])

    for row in analytics['student_report']:

        writer.writerow([
            safe_learning_csv_text(row['student_id']),
            safe_learning_csv_text(row['student_name']),
            safe_learning_csv_text(row['course_name']),
            row['total_topics'],
            row['completed_topics'],
            row['progress_percentage'],
            row['total_tasks'],
            row['completed_tasks'],
            row['total_presentations'],
            row['completed_presentations'],
            row['task_average'],
            row['presentation_average'],
        ])

    writer.writerow([])

    writer.writerow(['Course-wise Report'])

    writer.writerow([
        'Course',
        'Students',
        'Progress (%)',
        'Total Tasks',
        'Completed Tasks',
        'Total Presentations',
        'Completed Presentations',
    ])

    for row in analytics['course_report']:

        writer.writerow([
            safe_learning_csv_text(row['course_name']),
            row['students'],
            row['progress_percentage'],
            row['total_tasks'],
            row['completed_tasks'],
            row['total_presentations'],
            row['completed_presentations'],
        ])

    return response
@login_required
@never_cache
@require_GET
def learning_audit_history(request):

    if request.user.role != 'admin':

        return HttpResponseForbidden('Access denied.')

    logs = ProgressAuditLog.objects.select_related(
        'performed_by',
        'enrollment__student__user',
        'enrollment__course'
    )

    module = request.GET.get('module', '')

    search = request.GET.get('search', '').strip()

    if module in dict(ProgressAuditLog.MODULE_CHOICES):

        logs = logs.filter(module=module)

    if search:

        logs = logs.filter(
            Q(action__icontains=search)
            | Q(performed_by__username__icontains=search)
            | Q(enrollment__student__student_id__icontains=search)
            | Q(remarks__icontains=search)
        )

    paginator = Paginator(
        logs.order_by('-created_at', '-id'),
        15
    )

    page_obj = paginator.get_page(
        request.GET.get('page')
    )

    query = request.GET.copy()

    query.pop('page', None)

    return render(
        request,
        'learning/learning_audit_history.html',
        {
            'page_obj': page_obj,
            'module_choices': ProgressAuditLog.MODULE_CHOICES,
            'selected_module': module,
            'search': search,
            'filter_query': query.urlencode(),
        }
    )
@login_required
@never_cache
@require_http_methods(['GET', 'POST'])
def submit_presentation(request, id):

    if request.user.role != 'student':

        return HttpResponseForbidden(
            'Only students can submit presentations.'
        )

    presentation = get_object_or_404(
        get_student_presentations(request.user).filter(
            enrollment__status='active'
        ),
        id=id
    )

    allowed_statuses = [
        'scheduled',
        'rescheduled',
    ]

    if presentation.status not in allowed_statuses:

        messages.error(
            request,
            'This presentation is not accepting submissions.'
        )

        return redirect(
            'presentation_detail',
            id=id
        )

    latest_submission = presentation.submissions.first()

    if not (timezone.localdate() <= presentation.scheduled_date or InstituteSettings.get_settings().allow_late_presentation_submission):
        messages.error(request, 'Late submissions are disabled by institute policy.')
        return redirect('presentation_detail', id=id)

    if request.method == 'POST':

        form = PresentationSubmissionForm(request.POST)

        if form.is_valid():

            try:

                with transaction.atomic():

                    presentation = get_object_or_404(
                        get_student_presentations(
                            request.user
                        ).filter(
                            enrollment__status='active'
                        ).select_for_update(of=('self',)),
                        id=id
                    )

                    if presentation.status not in allowed_statuses:

                        messages.error(
                            request,
                            'Presentation status has changed.'
                        )

                        return redirect(
                            'presentation_detail',
                            id=id
                        )

                    latest_submission = (
                        presentation.submissions.first()
                    )

                    submitted_url = form.cleaned_data[
                        'presentation_url'
                    ]

                    submitted_remarks = form.cleaned_data[
                        'remarks'
                    ]

                    # Prevent identical duplicate submissions

                    if (
                        latest_submission
                        and latest_submission.presentation_url == submitted_url
                        and latest_submission.remarks == submitted_remarks
                    ):

                        messages.info(
                            request,
                            'This presentation has already been submitted.'
                        )

                        return redirect(
                            'presentation_detail',
                            id=id
                        )

                    previous_data = (
                        learning_snapshot(latest_submission)
                        if latest_submission
                        else {}
                    )

                    if not (timezone.localdate() <= presentation.scheduled_date or InstituteSettings.get_settings().allow_late_presentation_submission):
                        messages.error(request, 'Late submissions are disabled by institute policy.')
                        return redirect('presentation_detail', id=id)

                    last_attempt = (
                        presentation.submissions.aggregate(
                            maximum=Max('attempt_number')
                        )['maximum'] or 0
                    )

                    submission = form.save(commit=False)

                    submission.presentation = presentation

                    submission.submitted_by = request.user

                    submission.attempt_number = (
                        last_attempt + 1
                    )

                    submission.is_late = (
                        timezone.localdate()
                        > presentation.scheduled_date
                    )

                    submission.save()

                    # Invalidate older presentation evaluation forms

                    presentation.save(
                        update_fields=['updated_at']
                    )

                    # Record submission history

                    ProgressAuditLog.objects.create(
                        module='presentation',
                        action=(
                            'resubmitted'
                            if last_attempt
                            else 'submitted'
                        ),
                        object_id=presentation.id,
                        enrollment=presentation.enrollment,
                        performed_by=request.user,
                        previous_data=previous_data,
                        updated_data=learning_snapshot(submission),
                        remarks=(
                            f'Submission attempt '
                            f'{submission.attempt_number}'
                        )
                    )

                    # Notify assigned trainers

                    notify_course_trainers(
                        enrollment=presentation.enrollment,
                        sender=request.user,
                        title='Presentation Submitted',
                        message=(
                            f'{request.user.get_full_name()} '
                            f'has submitted the presentation '
                            f'"{presentation.title}". '
                            f'Attempt: {submission.attempt_number}.'
                        ),
                        event_key=(
                            f'presentation-submission:'
                            f'{submission.id}'
                        ),
                        target_url=reverse(
                            'presentation_detail',
                            args=[presentation.id]
                        )
                    )

                messages.success(
                    request,
                    'Presentation submitted successfully.'
                )

                return redirect(
                    'presentation_detail',
                    id=id
                )

            except IntegrityError:

                form.add_error(
                    None,
                    'Unable to submit. Please refresh and try again.'
                )

    else:

        initial_data = {}

        if latest_submission:

            initial_data = {
                'presentation_url': (
                    latest_submission.presentation_url
                ),
                'remarks': latest_submission.remarks,
            }

        form = PresentationSubmissionForm(
            initial=initial_data
        )

    return render(
        request,
        'learning/submit_presentation.html',
        {
            'presentation': presentation,
            'form': form,
            'latest_submission': latest_submission,
        }
    )