from rest_framework import serializers

from courses.models import (
    Course,
    CourseTopic,
    Enrollment,
)

from learning.models import (
    LearningMaterial,
    StudentTopicProgress,
    PracticalTask,
    TaskSubmission,
    StudentPresentation,
    PresentationSubmission,
    ProgressAuditLog,
)


# ==================================================
# COMMON USER NAME HELPER
# ==================================================

def get_user_name(user):

    if user is None:
        return None

    return user.get_full_name() or user.username


# ==================================================
# COURSE SERIALIZER
# ==================================================

class LearningCourseSerializer(serializers.ModelSerializer):

    class Meta:

        model = Course

        fields = [
            'id',
            'course_code',
            'course_name',
            'status',
        ]

        read_only_fields = fields


# ==================================================
# COURSE TOPIC SERIALIZER
# ==================================================

class LearningTopicSerializer(serializers.ModelSerializer):

    class Meta:

        model = CourseTopic

        fields = [
            'id',
            'course',
            'topic_name',
            'description',
            'order',
        ]

        read_only_fields = fields


# ==================================================
# ENROLLMENT SERIALIZER
# ==================================================

class LearningEnrollmentSerializer(serializers.ModelSerializer):

    student_code = serializers.CharField(
        source='student.student_id',
        read_only=True
    )

    student_name = serializers.SerializerMethodField()

    student_status = serializers.CharField(
        source='student.status',
        read_only=True
    )

    course_code = serializers.CharField(
        source='course.course_code',
        read_only=True
    )

    course_name = serializers.CharField(
        source='course.course_name',
        read_only=True
    )

    course_status = serializers.CharField(
        source='course.status',
        read_only=True
    )

    status_display = serializers.CharField(
        source='get_status_display',
        read_only=True
    )

    class Meta:

        model = Enrollment

        fields = [
            'id',
            'student',
            'student_code',
            'student_name',
            'student_status',
            'course',
            'course_code',
            'course_name',
            'course_status',
            'enrollment_date',
            'status',
            'status_display',
        ]

        read_only_fields = fields

    def get_student_name(self, obj):

        return get_user_name(
            obj.student.user
        )


# ==================================================
# LEARNING MATERIAL SERIALIZER
# ==================================================

class LearningMaterialSerializer(serializers.ModelSerializer):

    course_code = serializers.CharField(
        source='course.course_code',
        read_only=True
    )

    course_name = serializers.CharField(
        source='course.course_name',
        read_only=True
    )

    topic_name = serializers.CharField(
        source='topic.topic_name',
        read_only=True,
        allow_null=True
    )

    material_type_display = serializers.CharField(
        source='get_material_type_display',
        read_only=True
    )

    added_by_name = serializers.SerializerMethodField()

    status_display = serializers.SerializerMethodField()

    class Meta:

        model = LearningMaterial

        fields = [
            'id',
            'course',
            'course_code',
            'course_name',
            'topic',
            'topic_name',
            'title',
            'description',
            'material_type',
            'material_type_display',
            'resource_url',
            'added_by',
            'added_by_name',
            'is_active',
            'status_display',
            'created_at',
            'updated_at',
        ]

        read_only_fields = fields

    def get_added_by_name(self, obj):

        return get_user_name(
            obj.added_by
        )

    def get_status_display(self, obj):

        return (
            'Active'
            if obj.is_active
            else 'Inactive'
        )


# ==================================================
# STUDENT TOPIC PROGRESS SERIALIZER
# ==================================================

class StudentTopicProgressSerializer(serializers.ModelSerializer):

    topic_name = serializers.CharField(
        source='topic.topic_name',
        read_only=True
    )

    topic_order = serializers.IntegerField(
        source='topic.order',
        read_only=True
    )

    status_display = serializers.CharField(
        source='get_status_display',
        read_only=True
    )

    updated_by_name = serializers.SerializerMethodField()

    class Meta:

        model = StudentTopicProgress

        fields = [
            'id',
            'enrollment',
            'topic',
            'topic_name',
            'topic_order',
            'status',
            'status_display',
            'trainer_remarks',
            'updated_by',
            'updated_by_name',
            'started_at',
            'completed_at',
            'created_at',
            'updated_at',
        ]

        read_only_fields = fields

    def get_updated_by_name(self, obj):

        return get_user_name(
            obj.updated_by
        )


# ==================================================
# TOPIC PROGRESS ROW SERIALIZER
# ==================================================

class TopicProgressRowSerializer(serializers.Serializer):

    topic = LearningTopicSerializer(
        read_only=True
    )

    progress = StudentTopicProgressSerializer(
        read_only=True,
        allow_null=True
    )

    status = serializers.CharField(
        read_only=True
    )

    status_label = serializers.CharField(
        read_only=True
    )


# ==================================================
# ENROLLMENT PROGRESS SUMMARY
# ==================================================

class EnrollmentProgressSummarySerializer(serializers.Serializer):

    enrollment = LearningEnrollmentSerializer(
        read_only=True
    )

    total_topics = serializers.IntegerField(
        read_only=True
    )

    completed = serializers.IntegerField(
        read_only=True
    )

    in_progress = serializers.IntegerField(
        read_only=True
    )

    not_started = serializers.IntegerField(
        read_only=True
    )

    percentage = serializers.FloatField(
        read_only=True
    )


# ==================================================
# ENROLLMENT PROGRESS DETAIL
# ==================================================

class EnrollmentProgressSerializer(
    EnrollmentProgressSummarySerializer
):

    topic_rows = TopicProgressRowSerializer(
        many=True,
        read_only=True
    )


# ==================================================
# PRACTICAL TASK SERIALIZER
# ==================================================

class PracticalTaskSerializer(serializers.ModelSerializer):

    student_code = serializers.CharField(
        source='enrollment.student.student_id',
        read_only=True
    )

    student_name = serializers.SerializerMethodField()

    course_name = serializers.CharField(
        source='enrollment.course.course_name',
        read_only=True
    )

    topic_name = serializers.CharField(
        source='topic.topic_name',
        read_only=True
    )

    assigned_by_name = serializers.SerializerMethodField()

    status_display = serializers.CharField(
        source='get_status_display',
        read_only=True
    )

    is_overdue = serializers.BooleanField(
        read_only=True
    )

    class Meta:

        model = PracticalTask

        fields = [
            'id',
            'enrollment',
            'student_code',
            'student_name',
            'course_name',
            'topic',
            'topic_name',
            'title',
            'instructions',
            'reference_url',
            'assigned_by',
            'assigned_by_name',
            'due_date',
            'status',
            'status_display',
            'is_overdue',
            'assigned_at',
            'completed_at',
            'updated_at',
        ]

        read_only_fields = fields

    def get_student_name(self, obj):

        return get_user_name(
            obj.enrollment.student.user
        )

    def get_assigned_by_name(self, obj):

        return get_user_name(
            obj.assigned_by
        )


# ==================================================
# TASK SUBMISSION SERIALIZER
# ==================================================

class TaskSubmissionSerializer(serializers.ModelSerializer):

    review_status_display = serializers.CharField(
        source='get_review_status_display',
        read_only=True
    )

    reviewed_by_name = serializers.SerializerMethodField()

    class Meta:

        model = TaskSubmission

        fields = [
            'id',
            'task',
            'attempt_number',
            'submission_text',
            'submission_url',
            'submitted_at',
            'is_late',
            'review_status',
            'review_status_display',
            'trainer_feedback',
            'score',
            'reviewed_by',
            'reviewed_by_name',
            'reviewed_at',
        ]

        read_only_fields = fields

    def get_reviewed_by_name(self, obj):

        return get_user_name(
            obj.reviewed_by
        )


# ==================================================
# PRACTICAL TASK DETAIL SERIALIZER
# ==================================================

class PracticalTaskDetailSerializer(
    PracticalTaskSerializer
):

    submissions = TaskSubmissionSerializer(
        many=True,
        read_only=True
    )

    class Meta(PracticalTaskSerializer.Meta):

        fields = (
            PracticalTaskSerializer.Meta.fields
            + ['submissions']
        )

        read_only_fields = fields


# ==================================================
# STUDENT PRESENTATION SERIALIZER
# ==================================================

class StudentPresentationSerializer(serializers.ModelSerializer):

    student_code = serializers.CharField(
        source='enrollment.student.student_id',
        read_only=True
    )

    student_name = serializers.SerializerMethodField()

    course_name = serializers.CharField(
        source='enrollment.course.course_name',
        read_only=True
    )

    topic_name = serializers.CharField(
        source='topic.topic_name',
        read_only=True
    )

    assigned_by_name = serializers.SerializerMethodField()

    evaluated_by_name = serializers.SerializerMethodField()

    status_display = serializers.CharField(
        source='get_status_display',
        read_only=True
    )

    is_overdue = serializers.BooleanField(
        read_only=True
    )

    class Meta:

        model = StudentPresentation

        fields = [
            'id',
            'enrollment',
            'student_code',
            'student_name',
            'course_name',
            'topic',
            'topic_name',
            'title',
            'instructions',
            'scheduled_date',
            'expected_duration',
            'actual_duration',
            'status',
            'status_display',
            'presentation_url',
            'trainer_feedback',
            'score',
            'assigned_by',
            'assigned_by_name',
            'evaluated_by',
            'evaluated_by_name',
            'evaluated_at',
            'presented_on',
            'status_remarks',
            'is_overdue',
            'created_at',
            'updated_at',
        ]

        read_only_fields = fields

    def get_student_name(self, obj):

        return get_user_name(
            obj.enrollment.student.user
        )

    def get_assigned_by_name(self, obj):

        return get_user_name(
            obj.assigned_by
        )

    def get_evaluated_by_name(self, obj):

        return get_user_name(
            obj.evaluated_by
        )


# ==================================================
# PRESENTATION SUBMISSION SERIALIZER
# ==================================================

class PresentationSubmissionSerializer(serializers.ModelSerializer):

    submitted_by_name = serializers.SerializerMethodField()

    class Meta:

        model = PresentationSubmission

        fields = [
            'id',
            'presentation',
            'submitted_by',
            'submitted_by_name',
            'presentation_url',
            'remarks',
            'attempt_number',
            'is_late',
            'submitted_at',
        ]

        read_only_fields = fields

    def get_submitted_by_name(self, obj):

        return get_user_name(
            obj.submitted_by
        )


# ==================================================
# PRESENTATION DETAIL SERIALIZER
# ==================================================

class StudentPresentationDetailSerializer(
    StudentPresentationSerializer
):

    submissions = PresentationSubmissionSerializer(
        many=True,
        read_only=True
    )

    class Meta(StudentPresentationSerializer.Meta):

        fields = (
            StudentPresentationSerializer.Meta.fields
            + ['submissions']
        )

        read_only_fields = fields


# ==================================================
# LEARNING AUDIT LOG SERIALIZER
# ==================================================

class ProgressAuditLogSerializer(serializers.ModelSerializer):

    module_display = serializers.CharField(
        source='get_module_display',
        read_only=True
    )

    performed_by_name = serializers.SerializerMethodField()

    enrollment_details = LearningEnrollmentSerializer(
        source='enrollment',
        read_only=True,
        allow_null=True
    )

    class Meta:

        model = ProgressAuditLog

        fields = [
            'id',
            'module',
            'module_display',
            'action',
            'object_id',
            'enrollment',
            'enrollment_details',
            'performed_by',
            'performed_by_name',
            'previous_data',
            'updated_data',
            'remarks',
            'created_at',
        ]

        read_only_fields = fields

    def get_performed_by_name(self, obj):

        return get_user_name(
            obj.performed_by
        )


# ==================================================
# LEARNING DASHBOARD SERIALIZER
# ==================================================

class LearningDashboardSerializer(serializers.Serializer):

    total_students = serializers.IntegerField()

    total_courses = serializers.IntegerField()

    total_enrollments = serializers.IntegerField()

    total_materials = serializers.IntegerField()

    active_materials = serializers.IntegerField()

    total_topics = serializers.IntegerField()

    completed_topics = serializers.IntegerField()

    in_progress_topics = serializers.IntegerField()

    not_started_topics = serializers.IntegerField()

    overall_progress = serializers.FloatField()

    progress_rows = EnrollmentProgressSummarySerializer(
        many=True
    )

    task_summary = serializers.DictField()

    task_completion_percentage = serializers.FloatField()

    presentation_summary = serializers.DictField()

    average_task_score = serializers.FloatField(
        allow_null=True
    )

    average_presentation_score = serializers.FloatField(
        allow_null=True
    )

    upcoming_presentations = StudentPresentationSerializer(
        many=True
    )

    pending_tasks = PracticalTaskSerializer(
        many=True
    )

    pending_reviews = PracticalTaskSerializer(
        many=True
    )

    recent_materials = LearningMaterialSerializer(
        many=True
    )

    recent_presentations = StudentPresentationSerializer(
        many=True
    )

    progress_chart = serializers.DictField()

    task_chart = serializers.DictField()

    presentation_chart = serializers.DictField()

    today = serializers.DateField()