from django.shortcuts import get_object_or_404
from django.views.decorators.cache import never_cache

from rest_framework.decorators import (
    api_view,
    permission_classes,
)
from rest_framework.response import Response

from courses.models import (
    Course,
    CourseTopic,
    CourseTrainer,
    Enrollment,
)

from students.models import Student
from trainers.models import Trainer

from .permissions import IsStudent, IsTrainer


# Common Course Information

def serialize_portal_course(course, request):

    return {
        'id': course.id,
        'course_code': course.course_code,
        'course_name': course.course_name,
        'description': course.description,
        'duration_months': course.duration_months,
        'status': course.status,

        'poster_url': (
            request.build_absolute_uri(course.poster.url)
            if course.poster else None
        ),

        'total_topics': course.topics.count(),
    }


# Student Course List

@never_cache
@api_view(['GET'])
@permission_classes([IsStudent])
def student_courses_api(request):

    student = get_object_or_404(
        Student,
        user=request.user,
        status='active',
    )

    enrollments = Enrollment.objects.filter(
        student=student,
        status__in=['active', 'completed'],
        course__status='active',
    ).select_related(
        'course'
    ).order_by(
        '-enrollment_date',
        '-id',
    )

    courses = []

    for enrollment in enrollments:

        course_data = serialize_portal_course(
            enrollment.course,
            request,
        )

        course_data.update({
            'enrollment_id': enrollment.id,
            'enrollment_date': enrollment.enrollment_date,
            'enrollment_status': enrollment.status,
            'agreed_fee': str(enrollment.agreed_fee),
        })

        courses.append(course_data)

    return Response({
        'total_courses': len(courses),
        'courses': courses,
    })


# Student Course Details

@never_cache
@api_view(['GET'])
@permission_classes([IsStudent])
def student_course_detail_api(request, course_id):

    student = get_object_or_404(
        Student,
        user=request.user,
        status='active',
    )

    enrollment = get_object_or_404(
        Enrollment.objects.select_related('course'),
        student=student,
        course_id=course_id,
        course__status='active',
        status__in=['active', 'completed'],
    )

    course = enrollment.course

    course_data = serialize_portal_course(
        course,
        request,
    )

    topics = CourseTopic.objects.filter(
        course=course,
    ).order_by(
        'order',
        'id',
    ).values(
        'id',
        'topic_name',
        'description',
        'order',
    )

    assignments = CourseTrainer.objects.filter(
        course=course,
        is_active=True,
        trainer__status='active',
        trainer__user__is_active=True,
    ).select_related(
        'trainer__user'
    )

    trainers = []

    for assignment in assignments:

        trainer = assignment.trainer

        trainers.append({
            'id': trainer.id,
            'trainer_code': trainer.trainer_id,
            'trainer_name': (
                trainer.user.get_full_name()
                or trainer.user.username
            ),
            'specialization': trainer.specialization,
        })

    return Response({

        'course': course_data,

        'enrollment': {
            'id': enrollment.id,
            'enrollment_date': enrollment.enrollment_date,
            'status': enrollment.status,
            'agreed_fee': str(enrollment.agreed_fee),
        },

        'topics': list(topics),

        'trainers': trainers,

    })


# Trainer Course List

@never_cache
@api_view(['GET'])
@permission_classes([IsTrainer])
def trainer_courses_api(request):

    trainer = get_object_or_404(
        Trainer,
        user=request.user,
        status='active',
    )

    assignments = CourseTrainer.objects.filter(
        trainer=trainer,
        is_active=True,
        course__status='active',
    ).select_related(
        'course'
    ).order_by(
        'course__course_name',
        'id',
    )

    courses = []

    for assignment in assignments:

        course = assignment.course

        course_data = serialize_portal_course(
            course,
            request,
        )

        total_students = Enrollment.objects.filter(
            course=course,
            status='active',
            student__status='active',
            student__user__is_active=True,
        ).count()

        course_data.update({
            'assignment_id': assignment.id,
            'assigned_at': assignment.assigned_at,
            'total_students': total_students,
        })

        courses.append(course_data)

    return Response({
        'total_courses': len(courses),
        'courses': courses,
    })


# Trainer Course Details

@never_cache
@api_view(['GET'])
@permission_classes([IsTrainer])
def trainer_course_detail_api(request, course_id):

    trainer = get_object_or_404(
        Trainer,
        user=request.user,
        status='active',
    )

    assignment = get_object_or_404(
        CourseTrainer.objects.select_related('course'),
        trainer=trainer,
        course_id=course_id,
        course__status='active',
        is_active=True,
    )

    course = assignment.course

    course_data = serialize_portal_course(
        course,
        request,
    )

    topics = CourseTopic.objects.filter(
        course=course,
    ).order_by(
        'order',
        'id',
    ).values(
        'id',
        'topic_name',
        'description',
        'order',
    )

    enrollments = Enrollment.objects.filter(
        course=course,
        status='active',
        student__status='active',
        student__user__is_active=True,
    ).select_related(
        'student__user'
    ).order_by(
        'student__student_id'
    )

    students = []

    for enrollment in enrollments:

        student = enrollment.student

        students.append({
            'id': student.id,
            'enrollment_id': enrollment.id,
            'student_code': student.student_id,
            'student_name': (
                student.user.get_full_name()
                or student.user.username
            ),
            'enrollment_date': enrollment.enrollment_date,
            'status': enrollment.status,
        })

    return Response({

        'course': course_data,

        'assignment': {
            'id': assignment.id,
            'assigned_at': assignment.assigned_at,
        },

        'total_students': len(students),

        'topics': list(topics),

        'students': students,

    })