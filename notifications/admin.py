from django.contrib import admin
from .models import Notification


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):

    list_display = (

        'id',
        'recipient',
        'title',
        'category',
        'priority',
        'is_read',
        'created_at',

    )

    list_filter = (

        'category',
        'priority',
        'is_read',
        'created_at',

    )

    search_fields = (

        'recipient__username',
        'recipient__first_name',
        'recipient__last_name',
        'title',
        'message',
        'event_key',

    )

    readonly_fields = (

        'recipient',
        'sender',
        'title',
        'message',
        'category',
        'priority',
        'target_url',
        'event_key',
        'is_read',
        'read_at',
        'created_at',

    )

    ordering = ('-created_at',)

    def has_add_permission(self, request):

        return False

    def has_change_permission(self, request, obj=None):

        return False

    def has_delete_permission(self, request, obj=None):

        return False