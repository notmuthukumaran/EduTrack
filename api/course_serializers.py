from django.core.validators import FileExtensionValidator
from django.utils import timezone

from rest_framework import serializers

from courses.models import (
    Course,
    CourseTopic,
    CourseTrainer,
    Enrollment,
)

from trainers.models import Trainer
from students.models import Student


class CourseSerializer(serializers.ModelSerializer):

    poster_url = serializers.SerializerMethodField()

    class Meta:

        model = Course

        fields = [
            'id',
            'course_code',
            'course_name',
            'description',
            'poster',
            'poster_url',
            'duration_months',
            'course_fee',
            'status',
            'created_at',
            'updated_at',
        ]

        read_only_fields = fields

    def get_poster_url(self, obj):

        if not obj.poster:
            return None

        request = self.context.get('request')

        if request:
            return request.build_absolute_uri(
                obj.poster.url
            )

        return obj.poster.url


class CourseWriteSerializer(serializers.ModelSerializer):

    poster = serializers.ImageField(
        required=False,
        allow_null=True,
        validators=[
            FileExtensionValidator(
                allowed_extensions=[
                    'jpg',
                    'jpeg',
                    'png',
                    'webp',
                ]
            )
        ],
    )

    class Meta:

        model = Course

        fields = [
            'course_code',
            'course_name',
            'description',
            'poster',
            'duration_months',
            'course_fee',
        ]

    def validate_course_code(self, value):

        value = value.strip().upper()

        if not value:

            raise serializers.ValidationError(
                'Course code is required.'
            )

        queryset = Course.objects.filter(
            course_code__iexact=value
        )

        if self.instance:

            queryset = queryset.exclude(
                pk=self.instance.pk
            )

        if queryset.exists():

            raise serializers.ValidationError(
                'This course code already exists.'
            )

        return value

    def validate_course_name(self, value):

        value = value.strip()

        if not value:

            raise serializers.ValidationError(
                'Course name is required.'
            )

        return value

    def validate_description(self, value):

        return value.strip()

    def validate_duration_months(self, value):

        if value <= 0:

            raise serializers.ValidationError(
                'Course duration must be greater than zero.'
            )

        return value

    def validate_course_fee(self, value):

        if value < 0:

            raise serializers.ValidationError(
                'Course fee cannot be negative.'
            )

        return value

    def validate_poster(self, value):

        if value is None:
            return value

        max_size = 5 * 1024 * 1024

        if value.size > max_size:

            raise serializers.ValidationError(
                'Poster size cannot exceed 5 MB.'
            )

        return value

    def create(self, validated_data):

        return Course.objects.create(
            status='active',
            **validated_data,
        )
class CourseTopicSerializer(serializers.ModelSerializer):

    course_name = serializers.CharField(
        source='course.course_name',
        read_only=True,
    )

    class Meta:

        model = CourseTopic

        fields = [
            'id',
            'course',
            'course_name',
            'topic_name',
            'description',
            'order',
        ]

        read_only_fields = fields


class CourseTopicWriteSerializer(serializers.ModelSerializer):

    class Meta:

        model = CourseTopic

        fields = [
            'topic_name',
            'description',
            'order',
        ]

    def validate_topic_name(self, value):

        value = value.strip()

        if not value:

            raise serializers.ValidationError(
                'Topic name is required.'
            )

        course = self.context['course']

        queryset = CourseTopic.objects.filter(
            course=course,
            topic_name__iexact=value,
        )

        if self.instance:

            queryset = queryset.exclude(
                pk=self.instance.pk
            )

        if queryset.exists():

            raise serializers.ValidationError(
                'This topic already exists in the course.'
            )

        return value

    def validate_order(self, value):

        if value < 1:

            raise serializers.ValidationError(
                'Topic order must be at least 1.'
            )

        return value
class CourseTrainerSerializer(serializers.ModelSerializer):

    trainer_name = serializers.CharField(
        source='trainer.user.get_full_name',
        read_only=True,
    )

    trainer_code = serializers.CharField(
        source='trainer.trainer_id',
        read_only=True,
    )

    specialization = serializers.CharField(
        source='trainer.specialization',
        read_only=True,
    )

    trainer_status = serializers.CharField(
        source='trainer.status',
        read_only=True,
    )

    course_name = serializers.CharField(
        source='course.course_name',
        read_only=True,
    )

    class Meta:

        model = CourseTrainer

        fields = [
            'id',
            'course',
            'course_name',
            'trainer',
            'trainer_code',
            'trainer_name',
            'specialization',
            'trainer_status',
            'assigned_at',
            'is_active',
        ]

        read_only_fields = fields


class CourseTrainerWriteSerializer(serializers.Serializer):

    trainer = serializers.PrimaryKeyRelatedField(
        queryset=Trainer.objects.filter(
            status='active',
            user__is_active=True,
        )
    )


class AvailableTrainerSerializer(serializers.ModelSerializer):

    full_name = serializers.CharField(
        source='user.get_full_name',
        read_only=True,
    )

    class Meta:

        model = Trainer

        fields = [
            'id',
            'trainer_id',
            'full_name',
            'specialization',
            'experience',
        ]

        read_only_fields = fields
class EnrollmentSerializer(serializers.ModelSerializer):

    student_name = serializers.CharField(
        source='student.user.get_full_name',
        read_only=True,
    )

    student_code = serializers.CharField(
        source='student.student_id',
        read_only=True,
    )

    student_status = serializers.CharField(
        source='student.status',
        read_only=True,
    )

    course_name = serializers.CharField(
        source='course.course_name',
        read_only=True,
    )

    course_code = serializers.CharField(
        source='course.course_code',
        read_only=True,
    )

    has_fee_account = serializers.SerializerMethodField()

    class Meta:

        model = Enrollment

        fields = [
            'id',
            'student',
            'student_name',
            'student_code',
            'student_status',
            'course',
            'course_name',
            'course_code',
            'enrollment_date',
            'agreed_fee',
            'status',
            'has_fee_account',
            'created_at',
            'updated_at',
        ]

        read_only_fields = fields

    def get_has_fee_account(self, obj):

        return hasattr(obj, 'fee_account')


class EnrollmentCreateSerializer(serializers.ModelSerializer):

    student = serializers.PrimaryKeyRelatedField(
        queryset=Student.objects.filter(
            status='active',
            user__is_active=True,
        )
    )

    class Meta:

        model = Enrollment

        fields = [
            'student',
            'enrollment_date',
            'agreed_fee',
        ]

    def validate_enrollment_date(self, value):

        from django.utils import timezone

        if value > timezone.localdate():

            raise serializers.ValidationError(
                'Enrollment date cannot be in the future.'
            )

        return value

    def validate_agreed_fee(self, value):

        if value < 0:

            raise serializers.ValidationError(
                'Agreed fee cannot be negative.'
            )

        return value

    def validate(self, attrs):

        course = self.context['course']

        student = attrs['student']

        if course.status != 'active':

            raise serializers.ValidationError(
                'Cannot enroll students in an inactive course.'
            )

        if Enrollment.objects.filter(
            student=student,
            course=course,
        ).exists():

            raise serializers.ValidationError(
                {
                    'student': 'Student is already enrolled in this course.'
                }
            )

        return attrs

    def create(self, validated_data):

        return Enrollment.objects.create(
            course=self.context['course'],
            status='active',
            **validated_data,
        )


class EnrollmentUpdateSerializer(serializers.ModelSerializer):

    class Meta:

        model = Enrollment

        fields = [
            'enrollment_date',
            'agreed_fee',
            'status',
        ]

    def validate_enrollment_date(self, value):

        from django.utils import timezone

        if value > timezone.localdate():

            raise serializers.ValidationError(
                'Enrollment date cannot be in the future.'
            )

        return value

    def validate_agreed_fee(self, value):

        if value < 0:

            raise serializers.ValidationError(
                'Agreed fee cannot be negative.'
            )

        return value

    def validate_status(self, value):

        if value not in [
            'active',
            'completed',
            'discontinued',
        ]:

            raise serializers.ValidationError(
                'Invalid enrollment status.'
            )

        return value

    def validate(self, attrs):

        enrollment = self.instance

        if hasattr(enrollment, 'fee_account'):

            new_fee = attrs.get(
                'agreed_fee',
                enrollment.agreed_fee,
            )

            if new_fee != enrollment.agreed_fee:

                raise serializers.ValidationError(
                    {
                        'agreed_fee': (
                            'A fee account already exists. '
                            'Manage financial changes through Fees Management.'
                        )
                    }
                )

            new_date = attrs.get(
                'enrollment_date',
                enrollment.enrollment_date,
            )

            if new_date != enrollment.enrollment_date:

                raise serializers.ValidationError(
                    {
                        'enrollment_date': (
                            'Enrollment date cannot be changed '
                            'after a fee account is created.'
                        )
                    }
                )

        new_status = attrs.get(
            'status',
            enrollment.status,
        )

        if (
            new_status == 'active'
            and enrollment.status != 'active'
        ):

            if (
                enrollment.course.status != 'active'
                or enrollment.student.status != 'active'
                or not enrollment.student.user.is_active
            ):

                raise serializers.ValidationError(
                    {
                        'status': (
                            'Student and course must be active '
                            'to reactivate enrollment.'
                        )
                    }
                )

        return attrs


class AvailableStudentSerializer(serializers.ModelSerializer):

    full_name = serializers.CharField(
        source='user.get_full_name',
        read_only=True,
    )

    class Meta:

        model = Student

        fields = [
            'id',
            'student_id',
            'full_name',
        ]

        read_only_fields = fields