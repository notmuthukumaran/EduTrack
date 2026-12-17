from rest_framework import serializers

from fees.models import FeeAccount, FeePayment


class StudentFeeAccountSerializer(serializers.ModelSerializer):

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

    class Meta:

        model = FeeAccount

        fields = [
            'id',
            'course_id',
            'course_code',
            'course_name',
            'enrollment_date',
            'enrollment_status',
            'original_fee',
            'discount',
            'total_fee',
            'paid_amount',
            'balance_amount',
            'payment_status',
            'payment_percentage',
            'has_installments',
        ]

        read_only_fields = fields

    def get_payment_percentage(self, obj):

        if obj.total_fee <= 0:
            return 100.0

        return float(
            round(
                (obj.paid_amount / obj.total_fee) * 100,
                2
            )
        )

    def get_has_installments(self, obj):

        return obj.installments.exists()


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


class StudentInstallmentSerializer(serializers.Serializer):

    installment_number = serializers.IntegerField()

    amount = serializers.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    due_date = serializers.DateField()

    paid_amount = serializers.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    balance_amount = serializers.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    status = serializers.CharField()


class StudentFeeDueSummarySerializer(serializers.Serializer):

    overdue_amount = serializers.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    due_today_amount = serializers.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    upcoming_amount = serializers.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    next_due_date = serializers.DateField(
        allow_null=True
    )

    overdue_count = serializers.IntegerField()

    status = serializers.CharField()


class StudentInstallmentSummarySerializer(serializers.Serializer):

    scheduled_amount = serializers.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    unscheduled_amount = serializers.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    schedule_complete = serializers.BooleanField()