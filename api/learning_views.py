from django.db import transaction, IntegrityError
from django.db.models import Q, Count
from django.shortcuts import get_object_or_404
from django.utils import timezone
from django.views.decorators.cache import never_cache

from rest_framework.decorators import (
    api_view,
    permission_classes,
)
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.pagination import PageNumberPagination

from courses.models import CourseTopic

from learning.models import (
    LearningMaterial,
    StudentTopicProgress,
)

from learning.forms import (
    LearningMaterialForm,
    StudentTopicProgressForm,
)

from learning.utils import (
    get_manageable_courses,
    get_student_learning_courses,
    get_manageable_enrollments,
    get_student_enrollments,
    get_editable_task_enrollments,
    get_enrollment_progress,
    get_learning_dashboard_data,
    learning_snapshot,
    create_learning_audit,
    notify_learning_student,
)

from .permissions import IsAdminOrTrainer, IsTrainer

from .learning_serializers import (
    LearningCourseSerializer,
    LearningTopicSerializer,
    LearningMaterialSerializer,
    StudentTopicProgressSerializer,
    EnrollmentProgressSerializer,
    EnrollmentProgressSummarySerializer,
    LearningDashboardSerializer,
)


# ==================================================
# COMMON HELPERS
# ==================================================

def valid_learning_user(user):

    return (
        user.is_authenticated
        and user.is_active
        and user.role in ['admin', 'trainer', 'student']
    )


def learning_courses(user):

    if user.role == 'student':
        return get_student_learning_courses(user)

    return get_manageable_courses(user)


def learning_enrollments(user):

    if user.role == 'student':
        return get_student_enrollments(user)

    return get_manageable_enrollments(user)


def choice_list(choices):

    return [
        {'value': value, 'label': label}
        for value, label in choices
    ]


def form_error_response(form):

    return Response(
        {
            'message': 'Please correct the errors.',
            'errors': form.errors.get_json_data(),
        },
        status=400
    )


def pagination_data(paginator):

    return {
        'count': paginator.page.paginator.count,
        'next': paginator.get_next_link(),
        'previous': paginator.get_previous_link(),
    }


def valid_id(value):

    return (
        value.isascii()
        and value.isdigit()
        and len(value) <= 18
        and int(value) > 0
    )


# ==================================================
# LEARNING MATERIAL LIST
# ==================================================

@never_cache
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def learning_material_list_api(request):

    if not valid_learning_user(request.user):

        return Response(
            {'message': 'Access denied.'},
            status=403
        )

    courses = learning_courses(request.user)

    is_student = request.user.role == 'student'

    materials = LearningMaterial.objects.filter(
        course__in=courses
    ).select_related(
        'course',
        'topic',
        'added_by',
    )

    if is_student:

        materials = materials.filter(
            is_active=True
        )

    search = request.query_params.get(
        'search', ''
    ).strip()

    course_id = request.query_params.get(
        'course', ''
    )

    material_type = request.query_params.get(
        'type', ''
    )

    selected_status = request.query_params.get(
        'status', ''
    )

    if search:

        materials = materials.filter(
            Q(title__icontains=search)
            | Q(description__icontains=search)
            | Q(course__course_name__icontains=search)
            | Q(topic__topic_name__icontains=search)
        )

    if course_id:

        if not valid_id(course_id):

            return Response(
                {'message': 'Invalid course.'},
                status=400
            )

        materials = materials.filter(
            course_id=int(course_id)
        )

    if material_type:

        if material_type not in dict(
            LearningMaterial.MATERIAL_TYPES
        ):

            return Response(
                {'message': 'Invalid material type.'},
                status=400
            )

        materials = materials.filter(
            material_type=material_type
        )

    summary = materials.aggregate(

        total=Count('id'),

        active=Count(
            'id',
            filter=Q(is_active=True)
        ),

        inactive=Count(
            'id',
            filter=Q(is_active=False)
        ),

    )

    if not is_student:

        if selected_status == 'active':

            materials = materials.filter(
                is_active=True
            )

        elif selected_status == 'inactive':

            materials = materials.filter(
                is_active=False
            )

        elif selected_status:

            return Response(
                {'message': 'Invalid material status.'},
                status=400
            )

    paginator = PageNumberPagination()

    paginator.page_size = 10

    page = paginator.paginate_queryset(
        materials.order_by('-created_at', '-id'),
        request
    )

    return Response({

        **pagination_data(paginator),

        'summary': summary,

        'results': LearningMaterialSerializer(
            page,
            many=True
        ).data,

        'courses': LearningCourseSerializer(
            courses.order_by('course_name', 'id'),
            many=True
        ).data,

        'material_types': choice_list(
            LearningMaterial.MATERIAL_TYPES
        ),

        'can_manage': not is_student,

        'filters': {
            'search': search,
            'course': course_id,
            'type': material_type,
            'status': selected_status,
        },

    })


# ==================================================
# MATERIAL FORM OPTIONS
# ==================================================

@never_cache
@api_view(['GET'])
@permission_classes([IsAdminOrTrainer])
def learning_material_options_api(request):

    courses = get_manageable_courses(
        request.user
    )

    topics = CourseTopic.objects.filter(
        course__in=courses
    ).order_by(
        'course_id',
        'order',
        'id'
    )

    return Response({

        'courses': LearningCourseSerializer(
            courses.order_by('course_name', 'id'),
            many=True
        ).data,

        'topics': LearningTopicSerializer(
            topics,
            many=True
        ).data,

        'material_types': choice_list(
            LearningMaterial.MATERIAL_TYPES
        ),

    })


# ==================================================
# CREATE LEARNING MATERIAL
# ==================================================

@never_cache
@api_view(['POST'])
@permission_classes([IsAdminOrTrainer])
def create_learning_material_api(request):

    form = LearningMaterialForm(
        request.data,
        user=request.user
    )

    if not form.is_valid():

        return form_error_response(form)

    try:

        with transaction.atomic():

            material = form.save(commit=False)

            material.added_by = request.user

            material.save()

            create_learning_audit(
                module='material',
                action='created',
                instance=material,
                user=request.user
            )

    except IntegrityError:

        return Response(
            {
                'message': (
                    'Unable to save. '
                    'Check for duplicate resources.'
                )
            },
            status=409
        )

    return Response(
        {
            'message': 'Learning material added successfully.',
            'material': LearningMaterialSerializer(
                material
            ).data,
        },
        status=201
    )


# ==================================================
# MATERIAL DETAILS AND UPDATE
# ==================================================

@never_cache
@api_view(['GET', 'PATCH'])
@permission_classes([IsAuthenticated])
def learning_material_detail_api(request, id):

    if not valid_learning_user(request.user):

        return Response(
            {'message': 'Access denied.'},
            status=403
        )

    courses = learning_courses(request.user)

    materials = LearningMaterial.objects.filter(
        course__in=courses
    )

    is_student = request.user.role == 'student'

    if is_student:

        materials = materials.filter(
            is_active=True
        )

    if request.method == 'GET':

        material = get_object_or_404(

            materials.select_related(
                'course',
                'topic',
                'added_by'
            ),

            id=id

        )

        return Response({

            'material': LearningMaterialSerializer(
                material
            ).data,

            'can_manage': not is_student,

        })

    if is_student:

        return Response(
            {'message': 'Students cannot edit materials.'},
            status=403
        )

    try:

        with transaction.atomic():

            material = get_object_or_404(
                materials.select_for_update(),
                id=id
            )

            previous_data = learning_snapshot(
                material
            )

            # Preserve unchanged fields for PATCH

            payload = {

                'course': material.course_id,

                'topic': material.topic_id,

                'title': material.title,

                'description': material.description,

                'material_type': material.material_type,

                'resource_url': material.resource_url,

            }

            editable_fields = [
                'topic',
                'title',
                'description',
                'material_type',
                'resource_url',
            ]

            for field in editable_fields:

                if field in request.data:

                    payload[field] = request.data[field]

            form = LearningMaterialForm(

                payload,

                instance=material,

                user=request.user,

            )

            if not form.is_valid():

                return form_error_response(form)

            if not form.has_changed():

                return Response({

                    'message': 'No changes detected.',

                    'material': LearningMaterialSerializer(
                        material
                    ).data,

                })

            material = form.save()

            create_learning_audit(

                module='material',

                action='updated',

                instance=material,

                user=request.user,

                previous_data=previous_data,

            )

    except IntegrityError:

        return Response(
            {
                'message': (
                    'Unable to update. '
                    'Check for duplicate resources.'
                )
            },
            status=409
        )

    return Response({

        'message': 'Learning material updated successfully.',

        'material': LearningMaterialSerializer(
            material
        ).data,

    })


# ==================================================
# ACTIVATE / DEACTIVATE MATERIAL
# ==================================================

@never_cache
@api_view(['POST'])
@permission_classes([IsAdminOrTrainer])
def change_learning_material_status_api(request, id):

    action = request.data.get('action')

    if action not in ['activate', 'deactivate']:

        return Response(
            {'message': 'Invalid action.'},
            status=400
        )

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

            previous_data = learning_snapshot(
                material
            )

            material.is_active = new_status

            material.save(
                update_fields=[
                    'is_active',
                    'updated_at',
                ]
            )

            create_learning_audit(

                module='material',

                action=action,

                instance=material,

                user=request.user,

                previous_data=previous_data,

            )

    return Response({

        'message': 'Material status updated successfully.',

        'material': LearningMaterialSerializer(
            material
        ).data,

    })


# ==================================================
# LEARNING PROGRESS LIST
# ==================================================

@never_cache
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def learning_progress_list_api(request):

    if not valid_learning_user(request.user):

        return Response(
            {'message': 'Access denied.'},
            status=403
        )

    enrollments = learning_enrollments(
        request.user
    )

    courses = learning_courses(
        request.user
    )

    search = request.query_params.get(
        'search', ''
    ).strip()

    course_id = request.query_params.get(
        'course', ''
    )

    if search:

        enrollments = enrollments.filter(

            Q(student__student_id__icontains=search)

            | Q(student__user__first_name__icontains=search)

            | Q(student__user__last_name__icontains=search)

            | Q(course__course_name__icontains=search)

        )

    if course_id:

        if not valid_id(course_id):

            return Response(
                {'message': 'Invalid course.'},
                status=400
            )

        enrollments = enrollments.filter(
            course_id=int(course_id)
        )

    enrollments = enrollments.order_by(
        'student__student_id',
        'course__course_name',
        'id'
    )

    paginator = PageNumberPagination()

    paginator.page_size = 10

    page = paginator.paginate_queryset(
        enrollments,
        request
    )

    progress_rows = [

        get_enrollment_progress(enrollment)

        for enrollment in page

    ]

    return Response({

        **pagination_data(paginator),

        'results': EnrollmentProgressSummarySerializer(
            progress_rows,
            many=True
        ).data,

        'courses': LearningCourseSerializer(
            courses.order_by('course_name', 'id'),
            many=True
        ).data,

        'filters': {
            'search': search,
            'course': course_id,
        },

    })


# ==================================================
# COURSE PROGRESS DETAILS
# ==================================================

@never_cache
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def learning_progress_detail_api(request, enrollment_id):

    if not valid_learning_user(request.user):

        return Response(
            {'message': 'Access denied.'},
            status=403
        )

    enrollment = get_object_or_404(

        learning_enrollments(request.user),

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

    return Response({

        'progress': EnrollmentProgressSerializer(
            progress
        ).data,

        'can_update': can_update,

        'status_choices': choice_list(
            StudentTopicProgress.STATUS_CHOICES
        ),

    })


# ==================================================
# TRAINER TOPIC PROGRESS UPDATE
# ==================================================

@never_cache
@api_view(['POST'])
@permission_classes([IsTrainer])
def update_topic_progress_api(
    request,
    enrollment_id,
    topic_id
):

    form = StudentTopicProgressForm(
        request.data
    )

    if not form.is_valid():

        return form_error_response(form)

    try:

        with transaction.atomic():

            enrollment = get_object_or_404(

                get_editable_task_enrollments(
                    request.user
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
                    topic=topic
                )

                .first()

            )

            previous_data = (

                learning_snapshot(progress)

                if progress is not None

                else {}

            )

            if progress is None:

                progress = StudentTopicProgress(

                    enrollment=enrollment,

                    topic=topic,

                )

            selected_status = form.cleaned_data[
                'status'
            ]

            remarks = form.cleaned_data[
                'trainer_remarks'
            ]

            if (
                progress.pk
                and progress.status == selected_status
                and progress.trainer_remarks == remarks
            ):

                return Response({

                    'message': 'No changes detected.',

                    'topic_progress': StudentTopicProgressSerializer(
                        progress
                    ).data,

                    'progress': EnrollmentProgressSerializer(
                        get_enrollment_progress(enrollment)
                    ).data,

                })

            now = timezone.now()

            if selected_status == 'not_started':

                progress.started_at = None

                progress.completed_at = None

            elif selected_status == 'in_progress':

                if not progress.started_at:

                    progress.started_at = now

                progress.completed_at = None

            elif selected_status == 'completed':

                if not progress.started_at:

                    progress.started_at = now

                if not progress.completed_at:

                    progress.completed_at = now

            progress.status = selected_status

            progress.trainer_remarks = remarks

            progress.updated_by = request.user

            progress.full_clean()

            progress.save()

            audit_log = create_learning_audit(

                module='progress',

                action='updated',

                instance=progress,

                user=request.user,

                previous_data=previous_data,

                remarks=progress.trainer_remarks,

            )

            # Notify only when status changes

            if previous_data.get(
                'status', 'not_started'
            ) != progress.status:

                notify_learning_student(

                    enrollment=enrollment,

                    sender=request.user,

                    title='Learning Progress Updated',

                    message=(

                        f'Your progress for "{topic.topic_name}" '

                        f'has been updated to '

                        f'{progress.get_status_display()}.'

                    ),

                    event_key=f'progress:audit:{audit_log.id}',

                    target_url=(
                        f'/student/learning/progress/{enrollment.id}'
                    ),

                    category='progress',

                )

            updated_progress = get_enrollment_progress(
                enrollment
            )

    except IntegrityError:

        return Response(
            {
                'message': (
                    'Unable to update progress. '
                    'Refresh the page and try again.'
                )
            },
            status=409
        )

    return Response({

        'message': 'Topic progress updated successfully.',

        'topic_progress': StudentTopicProgressSerializer(
            progress
        ).data,

        'progress': EnrollmentProgressSerializer(
            updated_progress
        ).data,

    })


# ==================================================
# ROLE-BASED LEARNING DASHBOARD
# ==================================================

@never_cache
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def learning_dashboard_api(request):

    if not valid_learning_user(request.user):

        return Response(
            {'message': 'Access denied.'},
            status=403
        )

    dashboard = get_learning_dashboard_data(
        request.user
    )

    return Response({

        'role': request.user.role,

        'dashboard': LearningDashboardSerializer(
            dashboard
        ).data,

    })