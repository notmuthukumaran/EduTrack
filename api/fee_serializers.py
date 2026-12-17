from rest_framework import serializers

from courses.models import Enrollment
from fees.models import FeeAccount, FeePayment
from fees.models import (
    FeeAccount,
    FeeInstallment,
    FeePayment,
    FeeAuditLog,
)


# Enrollment Fee Serializer

class FeeEnrollmentSerializer(serializers.ModelSerializer):

    student_code = serializers.CharField(
        source='student.student_id',
        read_only=True
    )

    student_name = serializers.CharField(
        source='student.user.get_full_name',
        read_only=True
    )

    course_name = serializers.CharField(
        source='course.course_name',
        read_only=True
    )

    course_code = serializers.CharField(
        source='course.course_code',
        read_only=True
    )

    fee_account_id = serializers.SerializerMethodField()

    fee_configured = serializers.SerializerMethodField()

    class Meta:

        model = Enrollment

        fields = [
            'id',
            'student',
            'student_code',
            'student_name',
            'course',
            'course_code',
            'course_name',
            'enrollment_date',
            'agreed_fee',
            'status',
            'fee_account_id',
            'fee_configured',
        ]

        read_only_fields = fields

    def get_fee_account_id(self, obj):

        account = getattr(obj, 'fee_account', None)

        return account.id if account else None

    def get_fee_configured(self, obj):

        return hasattr(obj, 'fee_account')


# Fee Account Serializer

class FeeAccountSerializer(serializers.ModelSerializer):

    student_id = serializers.IntegerField(
        source='enrollment.student_id',
        read_only=True
    )

    student_code = serializers.CharField(
        source='enrollment.student.student_id',
        read_only=True
    )

    student_name = serializers.CharField(
        source='enrollment.student.user.get_full_name',
        read_only=True
    )

    course_id = serializers.IntegerField(
        source='enrollment.course_id',
        read_only=True
    )

    course_code = serializers.CharField(
        source='enrollment.course.course_code',
        read_only=True
    )

    course_name = serializers.CharField(
        source='enrollment.course.course_name',
        read_only=True
    )

    enrollment_date = serializers.DateField(
        source='enrollment.enrollment_date',
        read_only=True
    )

    enrollment_status = serializers.CharField(
        source='enrollment.status',
        read_only=True
    )

    total_fee = serializers.DecimalField(
        max_digits=10,
        decimal_places=2,
        read_only=True
    )

    paid_amount = serializers.DecimalField(
        max_digits=10,
        decimal_places=2,
        read_only=True
    )

    balance_amount = serializers.DecimalField(
        max_digits=10,
        decimal_places=2,
        read_only=True
    )

    payment_status = serializers.CharField(
        read_only=True
    )

    payment_percentage = serializers.SerializerMethodField()

    has_installments = serializers.SerializerMethodField()

    has_payments = serializers.SerializerMethodField()

    class Meta:

        model = FeeAccount

        fields = [
            'id',
            'enrollment',
            'student_id',
            'student_code',
            'student_name',
            'course_id',
            'course_code',
            'course_name',
            'enrollment_date',
            'enrollment_status',
            'original_fee',
            'discount',
            'discount_reason',
            'total_fee',
            'paid_amount',
            'balance_amount',
            'payment_status',
            'payment_percentage',
            'has_installments',
            'has_payments',
            'remarks',
            'created_at',
            'updated_at',
        ]

        read_only_fields = fields

    def get_payment_percentage(self, obj):

        if obj.total_fee <= 0:

            return 100.0

        return float(
            round(
                obj.paid_amount / obj.total_fee * 100,
                2
            )
        )

    def get_has_installments(self, obj):

        return obj.installments.exists()

    def get_has_payments(self, obj):

        return obj.payments.filter(
            status='completed'
        ).exists()


# Fee Installment Serializer

class FeeInstallmentSerializer(serializers.ModelSerializer):

    class Meta:

        model = FeeInstallment

        fields = [
            'id',
            'fee_account',
            'installment_number',
            'amount',
            'due_date',
            'remarks',
            'created_at',
            'updated_at',
        ]

        read_only_fields = fields


# Fee Payment Serializer

class FeePaymentSerializer(serializers.ModelSerializer):

    payment_method_display = serializers.CharField(
        source='get_payment_method_display',
        read_only=True
    )

    status_display = serializers.CharField(
        source='get_status_display',
        read_only=True
    )

    received_by_name = serializers.CharField(
        source='received_by.get_full_name',
        read_only=True
    )

    received_by_username = serializers.CharField(
        source='received_by.username',
        read_only=True
    )

    cancelled_by_name = serializers.CharField(
        source='cancelled_by.get_full_name',
        read_only=True,
        allow_null=True
    )

    cancelled_by_username = serializers.CharField(
        source='cancelled_by.username',
        read_only=True,
        allow_null=True
    )

    class Meta:

        model = FeePayment

        fields = [
            'id',
            'fee_account',
            'receipt_number',
            'amount',
            'payment_date',
            'payment_method',
            'payment_method_display',
            'transaction_reference',
            'status',
            'status_display',
            'received_by',
            'received_by_name',
            'received_by_username',
            'remarks',
            'cancelled_by',
            'cancelled_by_name',
            'cancelled_by_username',
            'cancellation_reason',
            'cancelled_at',
            'created_at',
        ]

        read_only_fields = fields


# Financial Audit History Serializer

class FeeAuditLogSerializer(serializers.ModelSerializer):

    action_display = serializers.CharField(
        source='get_action_display',
        read_only=True
    )

    performed_by_name = serializers.CharField(
        source='performed_by.get_full_name',
        read_only=True
    )

    performed_by_username = serializers.CharField(
        source='performed_by.username',
        read_only=True
    )

    class Meta:

        model = FeeAuditLog

        fields = [
            'id',
            'fee_account',
            'action',
            'action_display',
            'performed_by',
            'performed_by_name',
            'performed_by_username',
            'previous_data',
            'updated_data',
            'reason',
            'created_at',
        ]

        read_only_fields = fields
class StudentFeePaymentSerializer(serializers.ModelSerializer):

    payment_method_display = serializers.CharField(
        source='get_payment_method_display',
        read_only=True
    )

    status_display = serializers.CharField(
        source='get_status_display',
        read_only=True
    )

    class Meta:

        model = FeePayment

        fields = [
            'id',
            'receipt_number',
            'amount',
            'payment_date',
            'payment_method',
            'payment_method_display',
            'transaction_reference',
            'status',
            'status_display',
            'cancelled_at',
        ]

        read_only_fields = fields