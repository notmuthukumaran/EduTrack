from rest_framework import serializers
from math import isfinite
from attendance.models import (
    Attendance,
    InstituteLocation,
    AttendanceCorrection,
)


# Attendance Record Serializer

class AttendanceSerializer(serializers.ModelSerializer):

    student_code = serializers.CharField(
        source='student.student_id',
        read_only=True
    )

    student_name = serializers.CharField(
        source='student.user.get_full_name',
        read_only=True
    )

    class Meta:

        model = Attendance

        fields = [
            'id',
            'student',
            'student_code',
            'student_name',
            'date',
            'check_in',
            'check_out',
            'check_in_latitude',
            'check_in_longitude',
            'check_out_latitude',
            'check_out_longitude',
            'lunch_out',
            'lunch_in',
            'morning_session',
            'afternoon_session',
            'status',
            'remarks',
            'created_at',
            'updated_at',
        ]

        read_only_fields = fields


# Institute Location Serializer

class InstituteLocationSerializer(serializers.ModelSerializer):

    class Meta:

        model = InstituteLocation

        fields = [
            'id',
            'institute_name',
            'latitude',
            'longitude',
            'radius',
            'is_active',
            'updated_at',
        ]

        read_only_fields = fields


# GPS Validation Serializer

class GPSVerificationSerializer(serializers.Serializer):

    latitude = serializers.DecimalField(
        max_digits=9,
        decimal_places=6,
        min_value=-90,
        max_value=90
    )

    longitude = serializers.DecimalField(
        max_digits=9,
        decimal_places=6,
        min_value=-180,
        max_value=180
    )

    accuracy = serializers.FloatField(
        min_value=0,
        max_value=100
    )

    def validate_accuracy(self, value):

        if not isfinite(value) or value <= 0:

            raise serializers.ValidationError(
                'Invalid GPS accuracy.'
            )

        return value

# Check-in and Check-out Serializer

class AttendanceActionSerializer(GPSVerificationSerializer):

    qr_token = serializers.CharField(
        required=False,
        allow_blank=False,
        max_length=2048,
        write_only=True
    )


# Lunch Attendance Serializer

class LunchAttendanceSerializer(GPSVerificationSerializer):

    pass


# Attendance Correction History Serializer

class AttendanceCorrectionSerializer(serializers.ModelSerializer):

    corrected_by_name = serializers.CharField(
        source='corrected_by.get_full_name',
        read_only=True
    )

    corrected_by_username = serializers.CharField(
        source='corrected_by.username',
        read_only=True
    )

    class Meta:

        model = AttendanceCorrection

        fields = [
            'id',
            'attendance',
            'corrected_by',
            'corrected_by_name',
            'corrected_by_username',
            'previous_data',
            'updated_data',
            'reason',
            'corrected_at',
        ]

        read_only_fields = fields