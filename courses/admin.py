from django.contrib import admin
from .models import Course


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