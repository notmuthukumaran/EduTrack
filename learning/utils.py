import json

from django.core.serializers.json import DjangoJSONEncoder
from django.db.models import Avg, Count, Q
from django.utils import timezone

from courses.models import Course, CourseTopic, Enrollment
from notifications.utils import create_notification

from .models import (
    LearningMaterial,
    PracticalTask,
    ProgressAuditLog,
    StudentPresentation,
    StudentTopicProgress,
    TaskSubmission,
)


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

    if not user.is_authenticated or not user.is_active or user.role != 'trainer':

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


def get_learning_dashboard_data(user):

    today = timezone.localdate()

    is_student = getattr(user, 'role', None) == 'student'

    # Role-based data access

    if is_student:

        enrollments = get_student_enrollments(user)

        courses = get_student_learning_courses(user)

        tasks = get_student_tasks(user)

        presentations = get_student_presentations(user)

    else:

        enrollments = get_manageable_enrollments(user)

        courses = get_manageable_courses(user)

        tasks = get_manageable_tasks(user)

        presentations = get_manageable_presentations(user)

        if user.is_authenticated and user.is_active and user.role == 'admin':

            courses = Course.objects.all()

    materials = LearningMaterial.objects.filter(
        course__in=courses
    )

    if is_student:

        materials = materials.filter(
            is_active=True
        )

    # Student progress

    enrollments = enrollments.order_by(
        'student__student_id',
        'course__course_name',
        'id',
    )

    progress_rows = [
        get_enrollment_progress(enrollment)
        for enrollment in enrollments
    ]

    total_topics = sum(
        row['total_topics']
        for row in progress_rows
    )

    completed_topics = sum(
        row['completed']
        for row in progress_rows
    )

    in_progress_topics = sum(
        row['in_progress']
        for row in progress_rows
    )

    not_started_topics = sum(
        row['not_started']
        for row in progress_rows
    )

    overall_progress = round(
        (completed_topics / total_topics) * 100,
        2
    ) if total_topics else 0

    # Practical task summary

    task_summary = tasks.aggregate(

        total=Count('id'),

        assigned=Count(
            'id',
            filter=Q(status='assigned')
        ),

        submitted=Count(
            'id',
            filter=Q(status='submitted')
        ),

        revision=Count(
            'id',
            filter=Q(status='revision_required')
        ),

        completed=Count(
            'id',
            filter=Q(status='completed')
        ),

        overdue=Count(
            'id',
            filter=Q(
                status__in=[
                    'assigned',
                    'revision_required',
                ],
                due_date__lt=today
            )
        ),

    )

    task_completion_percentage = round(
        (
            task_summary['completed']
            / task_summary['total']
        ) * 100,
        2
    ) if task_summary['total'] else 0

    # Presentation summary

    presentation_summary = presentations.aggregate(

        total=Count('id'),

        scheduled=Count(
            'id',
            filter=Q(status='scheduled')
        ),

        rescheduled=Count(
            'id',
            filter=Q(status='rescheduled')
        ),

        completed=Count(
            'id',
            filter=Q(status='completed')
        ),

        not_presented=Count(
            'id',
            filter=Q(status='not_presented')
        ),

        cancelled=Count(
            'id',
            filter=Q(status='cancelled')
        ),

        overdue=Count(
            'id',
            filter=Q(
                status__in=[
                    'scheduled',
                    'rescheduled',
                ],
                scheduled_date__lt=today
            )
        ),

    )

    # Average practical task score

    average_task_score = TaskSubmission.objects.filter(
        task__in=tasks,
        review_status='accepted',
        score__isnull=False,
    ).aggregate(
        average=Avg('score')
    )['average']

    # Average presentation score

    average_presentation_score = presentations.filter(
        status='completed',
        score__isnull=False,
    ).aggregate(
        average=Avg('score')
    )['average']

    # Upcoming presentations

    upcoming_presentations = presentations.filter(
        status__in=[
            'scheduled',
            'rescheduled',
        ],
        scheduled_date__gte=today,
    ).order_by(
        'scheduled_date',
        'id',
    )[:5]

    # Pending practical tasks

    pending_tasks = tasks.filter(
        status__in=[
            'assigned',
            'revision_required',
        ]
    ).order_by(
        'due_date',
        'id',
    )[:5]

    # Submissions awaiting review

    pending_reviews = tasks.filter(
        status='submitted'
    ).order_by(
        'updated_at',
        'id',
    )[:5]

    # Recent learning materials

    recent_materials = materials.filter(
        is_active=True
    ).select_related(
        'course',
        'topic',
    ).order_by(
        '-created_at',
        '-id',
    )[:5]

    # Recent completed presentations

    recent_presentations = presentations.filter(
        status='completed'
    ).order_by(
        '-evaluated_at',
        '-id',
    )[:5]

    # Chart data

    progress_chart = {
        'labels': [
            'Completed',
            'In Progress',
            'Not Started',
        ],
        'values': [
            completed_topics,
            in_progress_topics,
            not_started_topics,
        ],
    }

    task_chart = {
        'labels': [
            'Assigned',
            'Submitted',
            'Revision Required',
            'Completed',
        ],
        'values': [
            task_summary['assigned'],
            task_summary['submitted'],
            task_summary['revision'],
            task_summary['completed'],
        ],
    }

    presentation_chart = {
        'labels': [
            'Scheduled',
            'Rescheduled',
            'Completed',
            'Not Presented',
            'Cancelled',
        ],
        'values': [
            presentation_summary['scheduled'],
            presentation_summary['rescheduled'],
            presentation_summary['completed'],
            presentation_summary['not_presented'],
            presentation_summary['cancelled'],
        ],
    }

    return {

        'total_students': enrollments.values(
            'student_id'
        ).distinct().order_by().count(),

        'total_courses': courses.count(),

        'total_enrollments': len(progress_rows),

        'total_materials': materials.count(),

        'active_materials': materials.filter(
            is_active=True
        ).count(),

        'total_topics': total_topics,

        'completed_topics': completed_topics,

        'in_progress_topics': in_progress_topics,

        'not_started_topics': not_started_topics,

        'overall_progress': overall_progress,

        'progress_rows': progress_rows,

        'task_summary': task_summary,

        'task_completion_percentage': (
            task_completion_percentage
        ),

        'presentation_summary': presentation_summary,

        'average_task_score': (
            round(average_task_score, 2)
            if average_task_score is not None
            else None
        ),

        'average_presentation_score': (
            round(average_presentation_score, 2)
            if average_presentation_score is not None
            else None
        ),

        'upcoming_presentations': upcoming_presentations,

        'pending_tasks': pending_tasks,

        'pending_reviews': pending_reviews,

        'recent_materials': recent_materials,

        'recent_presentations': recent_presentations,

        'progress_chart': progress_chart,

        'task_chart': task_chart,

        'presentation_chart': presentation_chart,

        'today': today,

    }


def get_learning_analytics(user, course_id=None, search=''):

    enrollments = get_manageable_enrollments(user)

    if course_id:

        enrollments = enrollments.filter(
            course_id=course_id
        )

    if search:

        enrollments = enrollments.filter(
            Q(student__student_id__icontains=search)
            | Q(student__user__first_name__icontains=search)
            | Q(student__user__last_name__icontains=search)
        )

    enrollments = enrollments.select_related(
        'student__user',
        'course'
    ).order_by(
        'student__student_id',
        'course__course_name',
        'id'
    )

    student_report = []

    course_report = {}

    for enrollment in enrollments:

        progress = get_enrollment_progress(
            enrollment
        )

        tasks = PracticalTask.objects.filter(
            enrollment=enrollment
        )

        presentations = StudentPresentation.objects.filter(
            enrollment=enrollment
        )

        total_tasks = tasks.count()

        completed_tasks = tasks.filter(
            status='completed'
        ).count()

        completed_presentations = presentations.filter(
            status='completed'
        ).count()

        task_average = TaskSubmission.objects.filter(
            task__in=tasks,
            review_status='accepted',
            score__isnull=False
        ).aggregate(
            average=Avg('score')
        )['average']

        presentation_average = presentations.filter(
            status='completed',
            score__isnull=False
        ).aggregate(
            average=Avg('score')
        )['average']

        row = {
            'enrollment': enrollment,
            'student_id': enrollment.student.student_id,
            'student_name': (
                enrollment.student.user.get_full_name()
            ),
            'course_name': enrollment.course.course_name,
            'total_topics': progress['total_topics'],
            'completed_topics': progress['completed'],
            'progress_percentage': progress['percentage'],
            'total_tasks': total_tasks,
            'completed_tasks': completed_tasks,
            'total_presentations': presentations.count(),
            'completed_presentations': completed_presentations,
            'task_average': (
                round(task_average, 2)
                if task_average is not None
                else None
            ),
            'presentation_average': (
                round(presentation_average, 2)
                if presentation_average is not None
                else None
            ),
        }

        student_report.append(row)

        course_key = enrollment.course_id

        if course_key not in course_report:

            course_report[course_key] = {
                'course_name': enrollment.course.course_name,
                'students': 0,
                'total_topics': 0,
                'completed_topics': 0,
                'total_tasks': 0,
                'completed_tasks': 0,
                'total_presentations': 0,
                'completed_presentations': 0,
            }

        course = course_report[course_key]

        course['students'] += 1

        for field in [
            'total_topics',
            'completed_topics',
            'total_tasks',
            'completed_tasks',
            'total_presentations',
            'completed_presentations',
        ]:

            course[field] += row[field]

    courses = list(course_report.values())

    for course in courses:

        course['progress_percentage'] = round(
            course['completed_topics']
            / course['total_topics'] * 100,
            2
        ) if course['total_topics'] else 0

    total_topics = sum(
        row['total_topics']
        for row in student_report
    )

    completed_topics = sum(
        row['completed_topics']
        for row in student_report
    )

    return {
        'total_students': len({
            row['enrollment'].student_id
            for row in student_report
        }),
        'total_enrollments': len(student_report),
        'total_courses': len(courses),
        'total_topics': total_topics,
        'completed_topics': completed_topics,
        'overall_progress': round(
            completed_topics / total_topics * 100,
            2
        ) if total_topics else 0,
        'student_report': student_report,
        'course_report': courses,
        'chart_data': {
            'labels': [
                course['course_name']
                for course in courses
            ],
            'values': [
                course['progress_percentage']
                for course in courses
            ],
        },
    }


def learning_snapshot(instance):
    data = {
        field.attname: field.value_from_object(instance)
        for field in instance._meta.concrete_fields
    }
    return json.loads(json.dumps(data, cls=DjangoJSONEncoder))


def create_learning_audit(
    module, action, instance, user, previous_data=None, remarks=''
):
    return ProgressAuditLog.objects.create(
        module=module,
        action=action,
        object_id=instance.pk,
        enrollment_id=getattr(instance, 'enrollment_id', None),
        performed_by=user,
        previous_data=previous_data or {},
        updated_data=learning_snapshot(instance),
        remarks=remarks,
    )


def notify_learning_student(
    enrollment, sender, title, message, event_key, target_url,
    category='learning'
):
    return create_notification(
        recipient=enrollment.student.user,
        sender=sender,
        title=title,
        message=message,
        event_key=event_key,
        category=category,
        priority='important',
        target_url=target_url,
    )


def notify_course_trainers(
    enrollment, sender, title, message, event_key, target_url
):
    assignments = enrollment.course.trainer_assignments.filter(
        is_active=True,
        trainer__status='active',
        trainer__user__is_active=True,
        trainer__user__role='trainer',
    ).select_related('trainer__user')

    for assignment in assignments:
        create_notification(
            recipient=assignment.trainer.user,
            sender=sender,
            title=title,
            message=message,
            event_key=event_key,
            category='learning',
            priority='important',
            target_url=target_url,
        )
