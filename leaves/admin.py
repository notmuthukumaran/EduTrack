from django.contrib import admin

from .models import LeaveApplication, LeaveAuditLog


class ReadOnlyLeaveAdmin(admin.ModelAdmin):

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(LeaveApplication)
class LeaveApplicationAdmin(ReadOnlyLeaveAdmin):

    list_display = (

        'id',
        'student',
        'leave_type',
        'start_date',
        'end_date',
        'total_days',
        'status',
        'applied_at',
        'reviewed_by',

    )

    list_filter = (

        'status',
        'leave_type',
        'start_date',

    )

    search_fields = (

        'student__student_id',
        'student__user__first_name',
        'student__user__last_name',

    )

    ordering = ('-applied_at',)


@admin.register(LeaveAuditLog)
class LeaveAuditLogAdmin(ReadOnlyLeaveAdmin):

    list_display = (

        'leave_application',
        'action',
        'performed_by',
        'created_at',

    )

    list_filter = (

        'action',
        'created_at',

    )

    search_fields = (

        'leave_application__student__student_id',
        'performed_by__username',

    )