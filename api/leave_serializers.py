from django.utils import timezone

from rest_framework import serializers

from leaves.models import (
    LeaveApplication,
    LeaveAuditLog,
)


# ==================================================
# STUDENT LEAVE SERIALIZER
# ==================================================

class StudentLeaveSerializer(serializers.ModelSerializer):

    application_number = serializers.SerializerMethodField()

    leave_type_display = serializers.CharField(
        source='get_leave_type_display',
        read_only=True
    )

    status_display = serializers.CharField(
        source='get_status_display',
        read_only=True
    )

    total_days = serializers.IntegerField(
        read_only=True
    )

    can_cancel = serializers.SerializerMethodField()

    class Meta:

        model = LeaveApplication

        fields = [

            'id',

            'application_number',

            'leave_type',

            'leave_type_display',

            'start_date',

            'end_date',

            'total_days',

            'reason',

            'status',

            'status_display',

            'applied_at',

            'reviewed_at',

            'admin_remarks',

            'cancelled_at',

            'cancellation_reason',

            'can_cancel',

            'updated_at',

        ]

        read_only_fields = fields

    def get_application_number(self, obj):

        return f'LV-{obj.id}'

    def get_can_cancel(self, obj):

        return obj.status == 'pending'


# ==================================================
# ADMIN LEAVE SERIALIZER
# ==================================================

class LeaveApplicationSerializer(StudentLeaveSerializer):

    student_id = serializers.IntegerField(
        read_only=True
    )

    student_code = serializers.CharField(
        source='student.student_id',
        read_only=True
    )

    student_name = serializers.SerializerMethodField()

    student_status = serializers.CharField(
        source='student.status',
        read_only=True
    )

    reviewed_by_name = serializers.SerializerMethodField()

    cancelled_by_name = serializers.SerializerMethodField()

    can_review = serializers.SerializerMethodField()

    class Meta(StudentLeaveSerializer.Meta):

        fields = [

            'id',

            'application_number',

            'student_id',

            'student_code',

            'student_name',

            'student_status',

            'leave_type',

            'leave_type_display',

            'start_date',

            'end_date',

            'total_days',

            'reason',

            'status',

            'status_display',

            'applied_at',

            'reviewed_by',

            'reviewed_by_name',

            'reviewed_at',

            'admin_remarks',

            'cancelled_by',

            'cancelled_by_name',

            'cancelled_at',

            'cancellation_reason',

            'can_review',

            'can_cancel',

            'updated_at',

        ]

        read_only_fields = fields

    def get_student_name(self, obj):

        return (
            obj.student.user.get_full_name()
            or obj.student.user.username
        )

    def get_reviewed_by_name(self, obj):

        if not obj.reviewed_by:

            return None

        return (
            obj.reviewed_by.get_full_name()
            or obj.reviewed_by.username
        )

    def get_cancelled_by_name(self, obj):

        if not obj.cancelled_by:

            return None

        return (
            obj.cancelled_by.get_full_name()
            or obj.cancelled_by.username
        )

    def get_can_review(self, obj):

        return obj.status == 'pending'

    def get_can_cancel(self, obj):

        if obj.status == 'pending':

            return True

        if obj.status == 'approved':

            return (
                obj.start_date >= timezone.localdate()
            )

        return False


# ==================================================
# LEAVE AUDIT HISTORY SERIALIZER
# ==================================================

class LeaveAuditLogSerializer(serializers.ModelSerializer):

    action_display = serializers.CharField(
        source='get_action_display',
        read_only=True
    )

    performed_by_name = serializers.SerializerMethodField()

    performed_by_username = serializers.CharField(
        source='performed_by.username',
        read_only=True
    )

    class Meta:

        model = LeaveAuditLog

        fields = [

            'id',

            'leave_application',

            'action',

            'action_display',

            'performed_by',

            'performed_by_name',

            'performed_by_username',

            'previous_data',

            'updated_data',

            'remarks',

            'created_at',

        ]

        read_only_fields = fields

    def get_performed_by_name(self, obj):

        return (
            obj.performed_by.get_full_name()
            or obj.performed_by.username
        )


# ==================================================
# LEAVE SUMMARY SERIALIZER
# ==================================================

class LeaveSummarySerializer(serializers.Serializer):

    total = serializers.IntegerField()

    pending = serializers.IntegerField()

    approved = serializers.IntegerField()

    rejected = serializers.IntegerField()

    cancelled = serializers.IntegerField()