from courses.models import Course
from django.db.models import Count, Q
from .models import PracticalTask
from courses.models import Enrollment, CourseTopic
from .models import StudentTopicProgress
from .models import StudentPresentation
def get_manageable_courses(user):

    courses = Course.objects.filter(
        status='active'
    )

    if not user.is_authenticated or not user.is_active:

        return courses.none()

    if user.role == 'admin':

        return courses

    if user.role == 'trainer':

        return courses.filter(
            trainer_assignments__trainer__user=user,
            trainer_assignments__trainer__status='active',
            trainer_assignments__is_active=True,
        ).distinct()

    return courses.none()


def get_student_learning_courses(user):

    if (
        not user.is_authenticated
        or not user.is_active
        or user.role != 'student'
    ):

        return Course.objects.none()

    return Course.objects.filter(
        enrollments__student__user=user,
        enrollments__student__status='active',
        enrollments__status__in=[
            'active',
            'completed',
        ],
        status='active',
    ).distinct()
def get_manageable_enrollments(user):

    enrollments = Enrollment.objects.select_related(
        'student',
        'student__user',
        'course',
    )

    if not user.is_authenticated or not user.is_active:

        return enrollments.none()

    if user.role == 'admin':

        return enrollments

    if user.role == 'trainer':

        return enrollments.filter(
            course__in=get_manageable_courses(user),
            student__status='active',
            status__in=['active', 'completed'],
        )

    return enrollments.none()


def get_student_enrollments(user):

    if (
        not user.is_authenticated
        or not user.is_active
        or user.role != 'student'
    ):

        return Enrollment.objects.none()

    return Enrollment.objects.filter(
        student__user=user,
        student__status='active',
        status__in=['active', 'completed'],
        course__status='active',
    ).select_related(
        'student',
        'student__user',
        'course',
    )


def get_enrollment_progress(enrollment):

    topics = CourseTopic.objects.filter(
        course=enrollment.course
    ).order_by('order', 'id')

    progress_records = StudentTopicProgress.objects.filter(
        enrollment=enrollment,
        topic__course_id=enrollment.course_id,
    ).select_related(
        'updated_by'
    )

    progress_map = {
        record.topic_id: record
        for record in progress_records
    }

    topic_rows = []

    completed = 0
    in_progress = 0
    not_started = 0

    for topic in topics:

        progress = progress_map.get(topic.id)

        status = (
            progress.status
            if progress
            else 'not_started'
        )

        if status == 'completed':

            completed += 1

        elif status == 'in_progress':

            in_progress += 1

        else:

            not_started += 1

        topic_rows.append({
            'topic': topic,
            'progress': progress,
            'status': status,
            'status_label': dict(
                StudentTopicProgress.STATUS_CHOICES
            ).get(status),
        })

    total_topics = len(topic_rows)

    percentage = round(
        (completed / total_topics) * 100,
        2
    ) if total_topics else 0

    return {
        'enrollment': enrollment,
        'topic_rows': topic_rows,
        'total_topics': total_topics,
        'completed': completed,
        'in_progress': in_progress,
        'not_started': not_started,
        'percentage': percentage,
    }
def get_manageable_tasks(user):

    enrollments = get_manageable_enrollments(user)

    return PracticalTask.objects.filter(
        enrollment__in=enrollments
    ).select_related(
        'enrollment',
        'enrollment__student',
        'enrollment__student__user',
        'enrollment__course',
        'topic',
        'assigned_by',
    )


def get_student_tasks(user):

    enrollments = get_student_enrollments(user)

    return PracticalTask.objects.filter(
        enrollment__in=enrollments
    ).select_related(
        'enrollment',
        'enrollment__course',
        'enrollment__student',
        'enrollment__student__user',
        'topic',
        'assigned_by',
    )


def get_editable_task_enrollments(user):

    if user.role != 'trainer':

        return Enrollment.objects.none()

    return get_manageable_enrollments(user).filter(
        status='active',
        student__status='active',
        course__status='active',
    )
def get_manageable_presentations(user):

    return StudentPresentation.objects.filter(
        enrollment__in=get_manageable_enrollments(user)
    ).select_related(
        'enrollment',
        'enrollment__student',
        'enrollment__student__user',
        'enrollment__course',
        'topic',
        'assigned_by',
        'evaluated_by',
    )


def get_student_presentations(user):

    return StudentPresentation.objects.filter(
        enrollment__in=get_student_enrollments(user)
    ).select_related(
        'enrollment',
        'enrollment__course',
        'topic',
        'assigned_by',
        'evaluated_by',
    )


def get_editable_presentations(user):

    return get_manageable_presentations(user).filter(
        enrollment__in=get_editable_task_enrollments(user)
    )