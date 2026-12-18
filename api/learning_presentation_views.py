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

from learning.models import (
    StudentPresentation,
    ProgressAuditLog,
)

from learning.forms import (
    StudentPresentationForm,
    PresentationEvaluationForm,
    PresentationStatusForm,
    PresentationSubmissionForm,
)

from learning.utils import (
    get_manageable_presentations,
    get_student_presentations,
    get_editable_presentations,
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
    StudentPresentationSerializer,
    StudentPresentationDetailSerializer,
)


ACTIVE_STATUSES = [
    'scheduled',
    'rescheduled',
]


# ==================================================
# PRESENTATION ACCESS
# ==================================================

def accessible_presentations(user):

    if user.role == 'student':
        return get_student_presentations(user)

    return get_manageable_presentations(user)


# ==================================================
# PRESENTATION LIST
# ==================================================

@never_cache
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def presentation_list_api(request):

    if not valid_learning_user(request.user):
        return Response({'message': 'Access denied.'}, status=403)

    presentations = accessible_presentations(request.user)

    search = request.query_params.get('search', '').strip()
    course_id = request.query_params.get('course', '')
    status = request.query_params.get('status', '')

    if search:

        presentations = presentations.filter(
            Q(title__icontains=search)
            | Q(topic__topic_name__icontains=search)
            | Q(enrollment__student__student_id__icontains=search)
            | Q(enrollment__student__user__first_name__icontains=search)
            | Q(enrollment__student__user__last_name__icontains=search)
        )

    if course_id:

        if not valid_id(course_id):
            return Response({'message': 'Invalid course.'}, status=400)

        presentations = presentations.filter(
            enrollment__course_id=int(course_id)
        )

    overdue_filter = Q(
        status__in=ACTIVE_STATUSES,
        scheduled_date__lt=timezone.localdate()
    )

    summary = presentations.aggregate(

        total=Count('id'),

        scheduled=Count('id', filter=Q(status='scheduled')),

        rescheduled=Count('id', filter=Q(status='rescheduled')),

        completed=Count('id', filter=Q(status='completed')),

        not_presented=Count(
            'id', filter=Q(status='not_presented')
        ),

        cancelled=Count('id', filter=Q(status='cancelled')),

        overdue=Count('id', filter=overdue_filter),

    )

    if status == 'overdue':

        presentations = presentations.filter(overdue_filter)

    elif status:

        if status not in dict(StudentPresentation.STATUS_CHOICES):

            return Response({
                'message': 'Invalid presentation status.'
            }, status=400)

        presentations = presentations.filter(status=status)

    paginator = PageNumberPagination()
    paginator.page_size = 10

    page = paginator.paginate_queryset(
        presentations.order_by('-scheduled_date', '-id'),
        request
    )

    return Response({

        **pagination_data(paginator),

        'summary': summary,

        'results': StudentPresentationSerializer(
            page, many=True
        ).data,

        'courses': LearningCourseSerializer(
            learning_courses(request.user),
            many=True
        ).data,

        'status_choices': choice_list(
            StudentPresentation.STATUS_CHOICES
        ) + [
            {'value': 'overdue', 'label': 'Overdue'}
        ],

        'can_schedule': request.user.role == 'trainer',
        'default_presentation_duration': InstituteSettings.get_settings().default_presentation_duration,

        'today': timezone.localdate(),

    })


# ==================================================
# SCHEDULE PRESENTATION
# ==================================================

@never_cache
@api_view(['POST'])
@permission_classes([IsTrainer])
def schedule_presentation_api(request, enrollment_id):

    try:

        with transaction.atomic():

            enrollment = get_object_or_404(
                get_editable_task_enrollments(
                    request.user
                ).select_for_update(of=('self',)),
                id=enrollment_id
            )

            form = StudentPresentationForm(
                request.data,
                enrollment=enrollment
            )

            if not form.is_valid():
                return form_error_response(form)

            presentation = form.save(commit=False)

            presentation.enrollment = enrollment
            presentation.assigned_by = request.user
            presentation.status = 'scheduled'

            presentation.save()

            create_learning_audit(
                module='presentation',
                action='scheduled',
                instance=presentation,
                user=request.user,
            )

            notify_learning_student(
                enrollment=enrollment,
                sender=request.user,
                title='New Presentation Scheduled',
                message=(
                    f'Presentation: "{presentation.title}". '
                    f'Date: {presentation.scheduled_date}. '
                    f'Duration: {presentation.expected_duration} minutes.'
                ),
                event_key=f'presentation:{presentation.id}:scheduled',
                target_url=f'/student/presentations/{presentation.id}',
                category='presentation',
            )

    except IntegrityError:

        return Response({
            'message': 'Unable to schedule. Check for duplicate presentations.'
        }, status=409)

    return Response({

        'message': 'Presentation scheduled successfully.',

        'presentation': StudentPresentationSerializer(
            presentation
        ).data,

    }, status=201)


# ==================================================
# PRESENTATION DETAILS
# ==================================================

@never_cache
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def presentation_detail_api(request, id):

    if not valid_learning_user(request.user):
        return Response({'message': 'Access denied.'}, status=403)

    presentation = get_object_or_404(
        accessible_presentations(request.user).prefetch_related(
            'submissions__submitted_by'
        ),
        id=id
    )

    can_manage = (
        request.user.role == 'trainer'
        and get_editable_presentations(
            request.user
        ).filter(id=id).exists()
    )

    is_open = presentation.status in ACTIVE_STATUSES

    can_submit = (
        request.user.role == 'student'
        and presentation.enrollment.status == 'active'
        and is_open
        and (timezone.localdate() <= presentation.scheduled_date or InstituteSettings.get_settings().allow_late_presentation_submission)
    )

    latest_submission = presentation.submissions.first()

    return Response({

        'presentation': StudentPresentationDetailSerializer(
            presentation
        ).data,

        'can_submit': can_submit,
        'late_submission_blocked': (
            request.user.role == 'student'
            and presentation.enrollment.status == 'active'
            and is_open
            and timezone.localdate() > presentation.scheduled_date
            and not InstituteSettings.get_settings().allow_late_presentation_submission
        ),

        'can_evaluate': can_manage and is_open,

        'can_change_status': can_manage and (
            is_open or presentation.status == 'not_presented'
        ),

        'latest_submission_id': (
            latest_submission.id if latest_submission else None
        ),

        'today': timezone.localdate(),

    })


# ==================================================
# STUDENT PRESENTATION SUBMISSION
# ==================================================

@never_cache
@api_view(['POST'])
@permission_classes([IsStudent])
def submit_presentation_api(request, id):

    form = PresentationSubmissionForm(request.data)

    if not form.is_valid():
        return form_error_response(form)

    try:

        with transaction.atomic():

            presentation = get_object_or_404(
                get_student_presentations(request.user).filter(
                    enrollment__status='active'
                ).select_for_update(of=('self',)),
                id=id
            )

            if presentation.status not in ACTIVE_STATUSES:

                return Response({
                    'message': 'This presentation is not accepting submissions.'
                }, status=409)

            if not (timezone.localdate() <= presentation.scheduled_date or InstituteSettings.get_settings().allow_late_presentation_submission):
                return Response({'message': 'Late submissions are disabled by institute policy.'}, status=409)

            latest = presentation.submissions.first()

            if (
                latest
                and latest.presentation_url == form.cleaned_data['presentation_url']
                and latest.remarks == form.cleaned_data['remarks']
            ):

                return Response({
                    'message': 'This presentation has already been submitted.'
                }, status=409)

            previous_data = (
                learning_snapshot(latest)
                if latest else {}
            )

            last_attempt = presentation.submissions.aggregate(
                maximum=Max('attempt_number')
            )['maximum'] or 0

            submission = form.save(commit=False)

            submission.presentation = presentation
            submission.submitted_by = request.user
            submission.attempt_number = last_attempt + 1

            submission.is_late = (
                timezone.localdate() > presentation.scheduled_date
            )

            submission.save()

            presentation.save(update_fields=['updated_at'])

            ProgressAuditLog.objects.create(

                module='presentation',

                action='resubmitted' if last_attempt else 'submitted',

                object_id=presentation.id,

                enrollment=presentation.enrollment,

                performed_by=request.user,

                previous_data=previous_data,

                updated_data=learning_snapshot(submission),

                remarks=f'Submission attempt {submission.attempt_number}',

            )

            notify_course_trainers(
                enrollment=presentation.enrollment,
                sender=request.user,
                title='Presentation Submitted',
                message=(
                    f'{request.user.get_full_name()} submitted '
                    f'"{presentation.title}". '
                    f'Attempt: {submission.attempt_number}.'
                ),
                event_key=f'presentation-submission:{submission.id}',
                target_url=f'/trainer/presentations/{presentation.id}',
            )

    except IntegrityError:

        return Response({
            'message': 'Unable to submit. Refresh and try again.'
        }, status=409)

    return Response({

        'message': 'Presentation submitted successfully.',

        'presentation': StudentPresentationDetailSerializer(
            presentation
        ).data,

    }, status=201)


# ==================================================
# TRAINER PRESENTATION EVALUATION
# ==================================================

@never_cache
@api_view(['POST'])
@permission_classes([IsTrainer])
def evaluate_presentation_api(request, id):

    with transaction.atomic():

        presentation = get_object_or_404(
            get_editable_presentations(
                request.user
            ).select_for_update(of=('self',)),
            id=id
        )

        if presentation.status not in ACTIVE_STATUSES:

            return Response({
                'message': 'This presentation cannot be evaluated.'
            }, status=409)

        if request.data.get('updated_at') != (
            StudentPresentationSerializer(presentation).data['updated_at']
        ):

            return Response({
                'message': 'Presentation changed. Refresh before evaluating.'
            }, status=409)

        previous_data = learning_snapshot(presentation)

        payload = request.data.copy()

        latest = presentation.submissions.first()

        if latest:

            payload['presentation_url'] = latest.presentation_url

        form = PresentationEvaluationForm(
            payload,
            instance=presentation
        )

        if not form.is_valid():
            return form_error_response(form)

        presentation = form.save(commit=False)

        presentation.status = 'completed'
        presentation.evaluated_by = request.user
        presentation.evaluated_at = timezone.now()

        presentation.save()

        audit_log = create_learning_audit(
            module='presentation',
            action='evaluated',
            instance=presentation,
            user=request.user,
            previous_data=previous_data,
            remarks=presentation.trainer_feedback,
        )

        notify_learning_student(
            enrollment=presentation.enrollment,
            sender=request.user,
            title='Presentation Evaluated',
            message=(
                f'Your presentation "{presentation.title}" '
                f'has been evaluated. Check your marks and feedback.'
            ),
            event_key=f'presentation:audit:{audit_log.id}',
            target_url=f'/student/presentations/{presentation.id}',
            category='presentation',
        )

    return Response({

        'message': 'Presentation evaluated successfully.',

        'presentation': StudentPresentationDetailSerializer(
            presentation
        ).data,

    })


# ==================================================
# RESCHEDULE / NOT PRESENTED / CANCEL
# ==================================================

@never_cache
@api_view(['POST'])
@permission_classes([IsTrainer])
def change_presentation_status_api(request, id):

    try:

        with transaction.atomic():

            presentation = get_object_or_404(
                get_editable_presentations(
                    request.user
                ).select_for_update(of=('self',)),
                id=id
            )

            if presentation.status in ['completed', 'cancelled']:

                return Response({
                    'message': 'This presentation status cannot be changed.'
                }, status=409)

            if request.data.get('updated_at') != (
                StudentPresentationSerializer(presentation).data['updated_at']
            ):

                return Response({
                    'message': 'Presentation changed. Refresh the page.'
                }, status=409)

            form = PresentationStatusForm(
                request.data,
                presentation=presentation
            )

            if not form.is_valid():
                return form_error_response(form)

            previous_data = learning_snapshot(presentation)

            action = form.cleaned_data['action']

            remarks = form.cleaned_data['status_remarks']

            if action == 'rescheduled':

                old_date = presentation.scheduled_date

                presentation.scheduled_date = form.cleaned_data[
                    'scheduled_date'
                ]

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
                remarks=remarks,
            )

            notify_learning_student(
                enrollment=presentation.enrollment,
                sender=request.user,
                title='Presentation Status Updated',
                message=(
                    f'Your presentation "{presentation.title}" '
                    f'is now {presentation.get_status_display()}. '
                    f'Date: {presentation.scheduled_date}.'
                ),
                event_key=f'presentation:audit:{audit_log.id}',
                target_url=f'/student/presentations/{presentation.id}',
                category='presentation',
            )

    except IntegrityError:

        return Response({
            'message': 'Unable to update. Check for duplicate presentations.'
        }, status=409)

    return Response({

        'message': 'Presentation status updated successfully.',

        'presentation': StudentPresentationDetailSerializer(
            presentation
        ).data,

    })