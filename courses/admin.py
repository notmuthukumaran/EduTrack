from django.contrib import admin
from .models import Course
from .models import Enrollment
from .models import Course, CourseTopic, CourseTrainer


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):

    list_display = (
        'course_code',
        'course_name',
        'duration_months',
        'course_fee',
        'status',
    )

    search_fields = (
        'course_code',
        'course_name',
    )

    list_filter = (
        'status',
        'duration_months',
    )

    ordering = ('course_code',)

    readonly_fields = (
        'created_at',
        'updated_at',
    )
@admin.register(CourseTopic)
class CourseTopicAdmin(admin.ModelAdmin):

    list_display = (
        'course',
        'topic_name',
        'order',
    )

    search_fields = (
        'course__course_name',
        'topic_name',
    )

    list_filter = ('course',)

    ordering = ('course', 'order')

    readonly_fields = (
        'created_at',
        'updated_at',
    )
@admin.register(CourseTrainer)
class CourseTrainerAdmin(admin.ModelAdmin):

    list_display = (
        'course',
        'trainer',
        'assigned_at',
        'is_active',
    )

    search_fields = (
        'course__course_name',
        'trainer__trainer_id',
        'trainer__user__first_name',
        'trainer__user__last_name',
    )

    list_filter = (
        'course',
        'is_active',
    )

    readonly_fields = ('assigned_at',)
@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):

    list_display = (
        'student',
        'course',
        'enrollment_date',
        'agreed_fee',
        'status',
    )

    search_fields = (
        'student__student_id',
        'student__user__first_name',
        'student__user__last_name',
        'course__course_name',
    )

    list_filter = (
        'course',
        'status',
        'enrollment_date',
    )

    readonly_fields = (
        'created_at',
        'updated_at',
    )