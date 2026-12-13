from django.contrib import admin
from .models import LearningMaterial
from .models import ProgressAuditLog
from .models import StudentTopicProgress
from .models import PracticalTask, TaskSubmission
from .models import StudentPresentation
from .models import PresentationSubmission
@admin.register(LearningMaterial)
class LearningMaterialAdmin(admin.ModelAdmin):

    list_display = (
        'title',
        'course',
        'topic',
        'material_type',
        'added_by',
        'is_active',
        'created_at',
    )

    list_filter = (
        'course',
        'material_type',
        'is_active',
    )

    search_fields = (
        'title',
        'course__course_name',
        'topic__topic_name',
        'resource_url',
    )

    readonly_fields = (
        'created_at',
        'updated_at',
    )

    list_per_page = 20

    def has_add_permission(self, request):

        return False

    def has_change_permission(self, request, obj=None):

        return False

    def has_delete_permission(self, request, obj=None):

        return False
@admin.register(StudentTopicProgress)
class StudentTopicProgressAdmin(admin.ModelAdmin):

    list_display = (
        'enrollment',
        'topic',
        'status',
        'updated_by',
        'started_at',
        'completed_at',
        'updated_at',
    )

    list_filter = (
        'status',
        'enrollment__course',
    )

    search_fields = (
        'enrollment__student__student_id',
        'enrollment__student__user__first_name',
        'enrollment__student__user__last_name',
        'topic__topic_name',
    )

    list_per_page = 20

    def has_add_permission(self, request):

        return False

    def has_change_permission(self, request, obj=None):

        return False

    def has_delete_permission(self, request, obj=None):

        return False
@admin.register(PracticalTask)
class PracticalTaskAdmin(admin.ModelAdmin):

    list_display = (
        'title',
        'enrollment',
        'topic',
        'assigned_by',
        'due_date',
        'status',
    )

    list_filter = (
        'status',
        'enrollment__course',
    )

    search_fields = (
        'title',
        'enrollment__student__student_id',
    )

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(TaskSubmission)
class TaskSubmissionAdmin(admin.ModelAdmin):

    list_display = (
        'task',
        'attempt_number',
        'submitted_at',
        'is_late',
        'review_status',
        'score',
        'reviewed_by',
    )

    list_filter = (
        'review_status',
        'is_late',
    )

    search_fields = (
        'task__title',
        'task__enrollment__student__student_id',
    )

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
@admin.register(StudentPresentation)
class StudentPresentationAdmin(admin.ModelAdmin):

    list_display = (
        'title',
        'enrollment',
        'topic',
        'scheduled_date',
        'expected_duration',
        'actual_duration',
        'status',
        'score',
    )

    list_filter = (
        'status',
        'scheduled_date',
        'enrollment__course',
    )

    search_fields = (
        'title',
        'topic__topic_name',
        'enrollment__student__student_id',
        'enrollment__student__user__first_name',
        'enrollment__student__user__last_name',
    )

    list_per_page = 20

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
@admin.register(ProgressAuditLog)
class ProgressAuditLogAdmin(admin.ModelAdmin):

    list_display = (
        'module',
        'action',
        'object_id',
        'enrollment',
        'performed_by',
        'created_at',
    )

    list_filter = (
        'module',
        'action',
        'created_at',
    )

    search_fields = (
        'performed_by__username',
        'remarks',
        'enrollment__student__student_id',
    )

    list_per_page = 20

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
@admin.register(PresentationSubmission)
class PresentationSubmissionAdmin(admin.ModelAdmin):

    list_display = (
        'presentation',
        'submitted_by',
        'attempt_number',
        'is_late',
        'submitted_at',
    )

    list_filter = (
        'is_late',
        'submitted_at',
    )

    search_fields = (
        'presentation__title',
        'submitted_by__username',
    )

    readonly_fields = (
        'presentation',
        'submitted_by',
        'presentation_url',
        'remarks',
        'attempt_number',
        'is_late',
        'submitted_at',
    )

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False