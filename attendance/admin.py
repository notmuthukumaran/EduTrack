from django.contrib import admin
from .models import Attendance
from .models import InstituteLocation
from .models import AttendanceCorrection


@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):

    list_display = (
        'student',
        'date',
        'check_in',
        'check_out',
        'lunch_out',
        'lunch_in',
        'morning_session',
        'afternoon_session',
        'status',
    )

    search_fields = (
        'student__student_id',
        'student__user__first_name',
        'student__user__last_name',
        'student__user__username',
    )

    list_filter = (
        'date',
        'status',
        'morning_session',
        'afternoon_session',
    )

    ordering = ('-date',)

    readonly_fields = (
        'created_at',
        'updated_at',
    )

    date_hierarchy = 'date'

    list_per_page = 20

    def has_delete_permission(self, request, obj=None):

        return False
    def has_add_permission(self, request):

        return False


    def has_change_permission(self, request, obj=None):

        return False
@admin.register(InstituteLocation)
class InstituteLocationAdmin(admin.ModelAdmin):

    list_display = (
        'institute_name',
        'latitude',
        'longitude',
        'radius',
        'is_active',
        'updated_at',
    )

    readonly_fields = ('updated_at',)

    def has_add_permission(self, request):

        return (
            super().has_add_permission(request)
            and not InstituteLocation.objects.exists()
        )

    def has_delete_permission(self, request, obj=None):

        return False
@admin.register(AttendanceCorrection)
class AttendanceCorrectionAdmin(admin.ModelAdmin):

    list_display = (
        'attendance',
        'corrected_by',
        'corrected_at',
        'reason'
    )

    search_fields = (
        'attendance__student__student_id',
        'corrected_by__username',
        'reason'
    )

    list_filter = (
        'corrected_at',
    )

    readonly_fields = (
        'attendance',
        'corrected_by',
        'previous_data',
        'updated_data',
        'reason',
        'corrected_at'
    )

    def has_add_permission(self, request):

        return False

    def has_change_permission(self, request, obj=None):

        return False

    def has_delete_permission(self, request, obj=None):

        return False