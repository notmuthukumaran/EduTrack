from rest_framework import serializers

from notifications.models import (
    Announcement,
    AnnouncementRecipient,
)


class AnnouncementSerializer(serializers.ModelSerializer):

    course_name = serializers.CharField(
        source="course.course_name",
        read_only=True,
        allow_null=True,
    )

    created_by_name = serializers.SerializerMethodField()

    audience_display = serializers.CharField(
        source="get_audience_display",
        read_only=True,
    )

    priority_display = serializers.CharField(
        source="get_priority_display",
        read_only=True,
    )

    status_display = serializers.CharField(
        source="get_status_display",
        read_only=True,
    )

    is_expired = serializers.BooleanField(
        read_only=True
    )

    is_visible = serializers.BooleanField(
        read_only=True
    )

    class Meta:

        model = Announcement

        fields = [
            "id",
            "title",
            "message",
            "audience",
            "audience_display",
            "course",
            "course_name",
            "priority",
            "priority_display",
            "status",
            "status_display",
            "publish_at",
            "published_at",
            "expires_at",
            "created_by_name",
            "created_at",
            "updated_at",
            "is_expired",
            "is_visible",
        ]

        read_only_fields = fields

    def get_created_by_name(self, obj):

        return (
            obj.created_by.get_full_name()
            or obj.created_by.username
        )


class AdminAnnouncementSerializer(
    AnnouncementSerializer
):

    selected_users = serializers.PrimaryKeyRelatedField(
        many=True,
        read_only=True,
    )

    class Meta(AnnouncementSerializer.Meta):

        fields = AnnouncementSerializer.Meta.fields + [
            "selected_users",
        ]

        read_only_fields = fields


class AnnouncementRecipientSerializer(
    serializers.ModelSerializer
):

    recipient_name = serializers.SerializerMethodField()

    recipient_role = serializers.CharField(
        source="recipient.role",
        read_only=True,
    )

    class Meta:

        model = AnnouncementRecipient

        fields = [
            "id",
            "recipient",
            "recipient_name",
            "recipient_role",
            "is_read",
            "read_at",
            "delivered_at",
        ]

        read_only_fields = fields

    def get_recipient_name(self, obj):

        return (
            obj.recipient.get_full_name()
            or obj.recipient.username
        )


class ReceivedAnnouncementSerializer(
    serializers.ModelSerializer
):

    announcement = AnnouncementSerializer(
        read_only=True
    )

    class Meta:

        model = AnnouncementRecipient

        fields = [
            "id",
            "announcement",
            "is_read",
            "read_at",
            "delivered_at",
        ]

        read_only_fields = fields