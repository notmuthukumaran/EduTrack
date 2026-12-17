from rest_framework import serializers

from .fee_serializers import FeeAccountSerializer

from .student_fee_serializers import (
    StudentInstallmentSerializer,
    StudentFeeDueSummarySerializer,
    StudentInstallmentSummarySerializer,
)


class PendingFeeSerializer(serializers.Serializer):

    fee_account = FeeAccountSerializer()

    due_summary = StudentFeeDueSummarySerializer()


class PendingFeeSummarySerializer(serializers.Serializer):

    total_pending_amount = serializers.DecimalField(
        max_digits=18,
        decimal_places=2
    )

    total_overdue_amount = serializers.DecimalField(
        max_digits=18,
        decimal_places=2
    )

    total_due_today_amount = serializers.DecimalField(
        max_digits=18,
        decimal_places=2
    )

    total_upcoming_amount = serializers.DecimalField(
        max_digits=18,
        decimal_places=2
    )

    pending_students = serializers.IntegerField()

    overdue_students = serializers.IntegerField()

    pending_accounts = serializers.IntegerField()


class AdminInstallmentTrackingSerializer(serializers.Serializer):

    fee_account = FeeAccountSerializer()

    installments = StudentInstallmentSerializer(
        many=True
    )

    installment_summary = StudentInstallmentSummarySerializer()

    due_summary = StudentFeeDueSummarySerializer()