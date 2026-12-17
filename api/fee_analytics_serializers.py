from rest_framework import serializers


class MonthlyFeeReportSerializer(serializers.Serializer):

    month = serializers.CharField()

    amount = serializers.DecimalField(
        max_digits=18,
        decimal_places=2
    )


class PaymentMethodReportSerializer(serializers.Serializer):

    method = serializers.CharField()

    amount = serializers.DecimalField(
        max_digits=18,
        decimal_places=2
    )


class CourseFeeReportSerializer(serializers.Serializer):

    course_code = serializers.CharField()

    course_name = serializers.CharField()

    account_count = serializers.IntegerField()

    original_fee = serializers.DecimalField(
        max_digits=18,
        decimal_places=2
    )

    discount = serializers.DecimalField(
        max_digits=18,
        decimal_places=2
    )

    payable = serializers.DecimalField(
        max_digits=18,
        decimal_places=2
    )

    collected = serializers.DecimalField(
        max_digits=18,
        decimal_places=2
    )

    outstanding = serializers.DecimalField(
        max_digits=18,
        decimal_places=2
    )


class FeeAnalyticsSerializer(serializers.Serializer):

    total_original = serializers.DecimalField(
        max_digits=18,
        decimal_places=2
    )

    total_discount = serializers.DecimalField(
        max_digits=18,
        decimal_places=2
    )

    total_payable = serializers.DecimalField(
        max_digits=18,
        decimal_places=2
    )

    total_collected = serializers.DecimalField(
        max_digits=18,
        decimal_places=2
    )

    total_outstanding = serializers.DecimalField(
        max_digits=18,
        decimal_places=2
    )

    collection_percentage = serializers.DecimalField(
        max_digits=8,
        decimal_places=2
    )

    yearly_collection = serializers.DecimalField(
        max_digits=18,
        decimal_places=2
    )

    monthly_report = MonthlyFeeReportSerializer(
        many=True
    )

    payment_method_report = PaymentMethodReportSerializer(
        many=True
    )

    course_report = CourseFeeReportSerializer(
        many=True
    )