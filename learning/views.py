from django.shortcuts import (
    render,
    redirect,
    get_object_or_404,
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

from .models import LearningMaterial
from .forms import LearningMaterialForm
from .utils import (
    get_manageable_courses,
    get_student_learning_courses,
)
from django.utils import timezone

from courses.models import Enrollment, CourseTopic

from .models import StudentTopicProgress
from .forms import StudentTopicProgressForm

from .utils import (
    get_manageable_enrollments,
    get_student_enrollments,
    get_enrollment_progress,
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

    if course_id.isdigit():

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

                form = LearningMaterialForm(
                    request.POST,
                    instance=material,
                    user=request.user
                )

                if form.is_valid():

                    form.save()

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

        material.is_active = action == 'activate'

        material.save(
            update_fields=[
                'is_active',
                'updated_at',
            ]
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

    if course_id.isdigit():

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