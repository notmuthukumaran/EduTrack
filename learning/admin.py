from django.contrib import admin
from .models import LearningMaterial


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