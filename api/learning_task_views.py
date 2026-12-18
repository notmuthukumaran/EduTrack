from institute_settings.models import InstituteSettings
from django.db import transaction, IntegrityError
from django.db.models import Q, Max, Count
from django.shortcuts import get_object_or_404
from django.utils import timezone
from django.views.decorators.cache import never_cache

from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.pagination import PageNumberPagination
from rest_framework.response import Response

from courses.models import CourseTopic

from learning.models import PracticalTask

from learning.forms import (
    PracticalTaskForm,
    TaskSubmissionForm,
    TaskReviewForm,
)

from learning.utils import (
    get_manageable_tasks,
    get_student_tasks,
    get_editable_task_enrollments,
    learning_snapshot,
    create_learning_audit,
    notify_learning_student,
    notify_course_trainers,
)

from .permissions import IsTrainer, IsStudent

from .learning_views import (
    valid_learning_user,
    learning_courses,
    choice_list,
    form_error_response,
    pagination_data,
    valid_id,
)

from .learning_serializers import (
    LearningCourseSerializer,
    LearningTopicSerializer,
    LearningEnrollmentSerializer,
    PracticalTaskSerializer,
    PracticalTaskDetailSerializer,
)


# ==================================================
# TASK ACCESS HELPERS
# ==================================================

def accessible_tasks(user):

    if user.role == 'student':
        return get_student_tasks(user)

    return get_manageable_tasks(user)


def editable_tasks(user):

    return get_manageable_tasks(user).filter(
        enrollment__in=get_editable_task_enrollments(user)
    )


# ==================================================
# PRACTICAL TASK LIST
# ==================================================

@never_cache
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def practical_task_list_api(request):

    if not valid_learning_user(request.user):
        return Response({'message': 'Access denied.'}, status=403)

    tasks = accessible_tasks(request.user)

    search = request.query_params.get('search', '').strip()
    course_id = request.query_params.get('course', '')
    status = request.query_params.get('status', '')

    if search:

        tasks = tasks.filter(
            Q(title__icontains=search)
            | Q(topic__topic_name__icontains=search)
            | Q(enrollment__student__student_id__icontains=search)
            | Q(enrollment__student__user__first_name__icontains=search)
            | Q(enrollment__student__user__last_name__icontains=search)
        )

    if course_id:

        if not valid_id(course_id):
            return Response({'message': 'Invalid course.'}, status=400)

        tasks = tasks.filter(enrollment__course_id=int(course_id))

    overdue_filter = Q(
        status__in=['assigned', 'revision_required'],
        due_date__lt=timezone.localdate()
    )

    summary = tasks.aggregate(
        total=Count('id'),
        assigned=Count('id', filter=Q(status='assigned')),
        submitted=Count('id', filter=Q(status='submitted')),
        revision_required=Count(
            'id', filter=Q(status='revision_required')
        ),
        completed=Count('id', filter=Q(status='completed')),
        overdue=Count('id', filter=overdue_filter),
    )

    if status == 'overdue':

        tasks = tasks.filter(overdue_filter)

    elif status:

        if status not in dict(PracticalTask.STATUS_CHOICES):
            return Response({'message': 'Invalid status.'}, status=400)

        tasks = tasks.filter(status=status)

    paginator = PageNumberPagination()
    paginator.page_size = 10

    page = paginator.paginate_queryset(
        tasks.order_by('-assigned_at', '-id'),
        request
    )

    return Response({

        **pagination_data(paginator),

        'summary': summary,

        'results': PracticalTaskSerializer(
            page, many=True
        ).data,

        'courses': LearningCourseSerializer(
            learning_courses(request.user),
            many=True
        ).data,

        'status_choices': choice_list(
            PracticalTask.STATUS_CHOICES
        ) + [
            {'value': 'overdue', 'label': 'Overdue'}
        ],

        'can_assign': request.user.role == 'trainer',

        'today': timezone.localdate(),

    })


# ==================================================
# TASK ASSIGNMENT OPTIONS
# ==================================================

@never_cache
@api_view(['GET'])
@permission_classes([IsTrainer])
def practical_task_options_api(request):

    enrollments = get_editable_task_enrollments(
        request.user
    )

    topics = CourseTopic.objects.filter(
        course_id__in=enrollments.values('course_id')
    ).order_by('course_id', 'order', 'id')

    return Response({

        'enrollments': LearningEnrollmentSerializer(
            enrollments, many=True
        ).data,

        'topics': LearningTopicSerializer(
            topics, many=True
        ).data,

        'today': timezone.localdate(),
        'default_presentation_duration': InstituteSettings.get_settings().default_presentation_duration,

    })


# ==================================================
# ASSIGN PRACTICAL TASK
# ==================================================

@never_cache
@api_view(['POST'])
@permission_classes([IsTrainer])
def assign_practical_task_api(request, enrollment_id):

    with transaction.atomic():

        enrollment = get_object_or_404(
            get_editable_task_enrollments(
                request.user
            ).select_for_update(of=('self',)),
            id=enrollment_id
        )

        form = PracticalTaskForm(
            request.data,
            enrollment=enrollment
        )

        if not form.is_valid():
            return form_error_response(form)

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
            enrollment=enrollment,
            sender=request.user,
            title='New Practical Task',
            message=(
                f'Your trainer assigned "{task.title}". '
                f'Deadline: {task.due_date}.'
            ),
            event_key=f'task:{task.id}:assigned',
            target_url=f'/student/learning/tasks/{task.id}',
        )

    return Response({

        'message': 'Practical task assigned successfully.',

        'task': PracticalTaskSerializer(task).data,

    }, status=201)


# ==================================================
# TASK DETAILS
# ==================================================

@never_cache
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def practical_task_detail_api(request, id):

    if not valid_learning_user(request.user):
        return Response({'message': 'Access denied.'}, status=403)

    task = get_object_or_404(
        accessible_tasks(request.user).prefetch_related(
            'submissions__reviewed_by'
        ),
        id=id
    )

    can_submit = (
        request.user.role == 'student'
        and task.enrollment.status == 'active'
        and task.status in ['assigned', 'revision_required']
        and (timezone.localdate() <= task.due_date or InstituteSettings.get_settings().allow_late_task_submission)
    )

    can_review = (
        request.user.role == 'trainer'
        and task.status == 'submitted'
        and editable_tasks(request.user).filter(id=id).exists()
    )

    return Response({

        'task': PracticalTaskDetailSerializer(task).data,

        'can_submit': can_submit,

        'can_review': can_review,

        'today': timezone.localdate(),

    })


# ==================================================
# STUDENT TASK SUBMISSION
# ==================================================

@never_cache
@api_view(['POST'])
@permission_classes([IsStudent])
def submit_practical_task_api(request, id):

    form = TaskSubmissionForm(request.data)

    if not form.is_valid():
        return form_error_response(form)

    try:

        with transaction.atomic():

            task = get_object_or_404(
                get_student_tasks(request.user).filter(
                    enrollment__status='active'
                ).select_for_update(of=('self',)),
                id=id
            )

            if task.status not in [
                'assigned', 'revision_required'
            ]:

                return Response({
                    'message': 'This task is not accepting submissions.'
                }, status=409)

            if not (timezone.localdate() <= task.due_date or InstituteSettings.get_settings().allow_late_task_submission):
                return Response({'message': 'Late submissions are disabled by institute policy.'}, status=409)

            last_attempt = task.submissions.aggregate(
                maximum=Max('attempt_number')
            )['maximum'] or 0

            previous_data = learning_snapshot(task)

            submission = form.save(commit=False)

            submission.task = task
            submission.attempt_number = last_attempt + 1
            submission.is_late = (
                timezone.localdate() > task.due_date
            )
            submission.review_status = 'pending'

            submission.save()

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
                remarks=f'Submission attempt {submission.attempt_number}'
            )

            notify_course_trainers(
                enrollment=task.enrollment,
                sender=request.user,
                title='New Practical Task Submission',
                message=(
                    f'{request.user.get_full_name()} submitted '
                    f'"{task.title}". '
                    f'Attempt: {submission.attempt_number}.'
                ),
                event_key=f'submission:{submission.id}:submitted',
                target_url=f'/trainer/learning/tasks/{task.id}',
            )

    except IntegrityError:

        return Response({
            'message': 'Submission already exists. Refresh the page.'
        }, status=409)

    return Response({

        'message': 'Practical task submitted successfully.',

        'task': PracticalTaskDetailSerializer(task).data,

    }, status=201)


# ==================================================
# TRAINER TASK REVIEW
# ==================================================

@never_cache
@api_view(['POST'])
@permission_classes([IsTrainer])
def review_practical_task_api(request, id):

    form = TaskReviewForm(request.data)

    if not form.is_valid():
        return form_error_response(form)

    with transaction.atomic():

        task = get_object_or_404(
            editable_tasks(request.user).select_for_update(
                of=('self',)
            ),
            id=id
        )

        if task.status != 'submitted':

            return Response({
                'message': 'This task is not awaiting review.'
            }, status=409)

        submission = get_object_or_404(
            task.submissions.select_for_update(),
            review_status='pending'
        )

        if str(request.data.get('submission_id')) != str(submission.id):

            return Response({
                'message': 'Submission changed. Review the latest attempt.'
            }, status=409)

        previous_data = learning_snapshot(task)

        decision = form.cleaned_data['decision']

        now = timezone.now()

        submission.review_status = decision

        submission.trainer_feedback = form.cleaned_data[
            'trainer_feedback'
        ]

        submission.score = form.cleaned_data['score']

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
            remarks=submission.trainer_feedback,
        )

        notify_learning_student(
            enrollment=task.enrollment,
            sender=request.user,
            title='Practical Task Reviewed',
            message=(
                f'Your task "{task.title}" has been reviewed. '
                f'Status: {task.get_status_display()}.'
            ),
            event_key=f'submission:{submission.id}:{decision}',
            target_url=f'/student/learning/tasks/{task.id}',
        )

    return Response({

        'message': 'Submission reviewed successfully.',

        'task': PracticalTaskDetailSerializer(task).data,

    })