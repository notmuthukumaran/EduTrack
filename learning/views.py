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