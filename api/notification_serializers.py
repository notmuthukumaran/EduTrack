from rest_framework import serializers

from notifications.models import Notification


class NotificationSerializer(serializers.ModelSerializer):

    sender_name = serializers.SerializerMethodField()

    class Meta:

        model = Notification

        fields = [
            "id",
            "sender_name",
            "title",
            "message",
            "category",
            "priority",
            "target_url",
            "is_read",
            "read_at",
            "created_at",
        ]

        read_only_fields = fields

    def get_sender_name(self, obj):

        if not obj.sender:
            return "System"

        return (
            obj.sender.get_full_name()
            or obj.sender.username
        )