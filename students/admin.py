from django.contrib import admin
from .models import Student


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):

    list_display = (
        'student_id',
        'user',
        'phone',
        'qualification',
        'joining_date',
        'status',
    )

    search_fields = (
        'student_id',
        'user__username',
        'user__first_name',
        'user__last_name',
        'user__email',
        'phone',
    )

    list_filter = (
        'gender',
        'status',
        'joining_date',
    )

    ordering = ('student_id',)

    readonly_fields = (
        'created_at',
        'updated_at',
    )