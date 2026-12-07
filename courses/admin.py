from django.contrib import admin
from .models import Course
from .models import Course, CourseTopic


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