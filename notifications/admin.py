from django.contrib import admin
from .models import Notification
from .models import Announcement, AnnouncementRecipient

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
@admin.register(Announcement)
class AnnouncementAdmin(admin.ModelAdmin):

    list_display = (
        'title',
        'audience',
        'priority',
        'status',
        'publish_at',
        'published_at',
        'expires_at',
        'created_by',
    )

    list_filter = (
        'audience',
        'priority',
        'status',
    )

    search_fields = (
        'title',
        'message',
        'created_by__username',
    )

    list_per_page = 20

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(AnnouncementRecipient)
class AnnouncementRecipientAdmin(admin.ModelAdmin):

    list_display = (
        'announcement',
        'recipient',
        'is_read',
        'read_at',
        'delivered_at',
    )

    list_filter = (
        'is_read',
        'delivered_at',
    )

    search_fields = (
        'announcement__title',
        'recipient__username',
    )

    list_per_page = 20

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False