from django import forms
from django.utils import timezone

from .models import Course, CourseTopic, CourseTrainer, Enrollment
from trainers.models import Trainer
from students.models import Student


class CourseForm(forms.ModelForm):

    class Meta:

        model = Course

        fields = [
            'course_code',
            'course_name',
            'description',
            'poster',
            'duration_months',
            'course_fee',
            'status',
        ]

        widgets = {

            'description': forms.Textarea(
                attrs={'rows': 4}
            ),

            'poster': forms.ClearableFileInput(
                attrs={'accept': 'image/jpeg,image/png,image/webp'}
            ),

        }

    def clean_duration_months(self):

        duration = self.cleaned_data['duration_months']

        if duration <= 0:

            raise forms.ValidationError(
                'Course duration must be at least 1 month.'
            )

        return duration

    def clean_course_fee(self):

        fee = self.cleaned_data['course_fee']

        if fee < 0:

            raise forms.ValidationError(
                'Course fee cannot be negative.'
            )

        return fee

    def clean_poster(self):

        poster = self.cleaned_data.get('poster')

        if poster and hasattr(poster, 'content_type'):

            if poster.size > 5 * 1024 * 1024:

                raise forms.ValidationError(
                    'Image size must not exceed 5 MB.'
                )

            if poster.image.format not in ['JPEG', 'PNG', 'WEBP']:

                raise forms.ValidationError(
                    'Only JPG, PNG and WEBP images are allowed.'
                )

        return poster


class CourseTopicForm(forms.ModelForm):

    class Meta:

        model = CourseTopic

        fields = [
            'topic_name',
            'description',
            'order',
        ]

        widgets = {

            'description': forms.Textarea(
                attrs={'rows': 3}
            ),

        }

    def __init__(self, *args, course, **kwargs):

        super().__init__(*args, **kwargs)

        self.course = course

    def clean_topic_name(self):

        topic_name = self.cleaned_data['topic_name'].strip()

        topics = CourseTopic.objects.filter(
            course=self.course,
            topic_name__iexact=topic_name
        ).exclude(pk=self.instance.pk)

        if topics.exists():

            raise forms.ValidationError(
                'This topic already exists in this course.'
            )

        return topic_name

    def clean_order(self):

        order = self.cleaned_data['order']

        if order < 1:

            raise forms.ValidationError(
                'Order must be at least 1.'
            )

        return order


class CourseTrainerForm(forms.ModelForm):

    class Meta:

        model = CourseTrainer

        fields = ['trainer']

    def __init__(self, *args, course, **kwargs):

        super().__init__(*args, **kwargs)

        self.course = course

        self.fields['trainer'].queryset = (
            Trainer.objects.filter(
                status='active',
                user__is_active=True
            ).select_related('user').order_by('trainer_id')
        )

    def clean_trainer(self):

        trainer = self.cleaned_data['trainer']

        if CourseTrainer.objects.filter(
            course=self.course,
            trainer=trainer,
            is_active=True
        ).exclude(pk=self.instance.pk).exists():

            raise forms.ValidationError(
                'This trainer is already assigned to this course.'
            )

        return trainer


class EnrollmentForm(forms.ModelForm):

    class Meta:

        model = Enrollment

        fields = [
            'student',
            'enrollment_date',
            'agreed_fee',
        ]

        widgets = {

            'enrollment_date': forms.DateInput(
                attrs={'type': 'date'},
                format='%Y-%m-%d'
            ),

        }

    def __init__(self, *args, course, **kwargs):

        super().__init__(*args, **kwargs)

        self.course = course

        self.fields['student'].queryset = (
            Student.objects.filter(
                status='active',
                user__is_active=True
            ).select_related('user').order_by('student_id')
        )

        self.fields['enrollment_date'].initial = (
            timezone.localdate()
        )

        self.fields['agreed_fee'].initial = course.course_fee

    def clean_student(self):

        student = self.cleaned_data['student']

        if Enrollment.objects.filter(
            student=student,
            course=self.course
        ).exists():

            raise forms.ValidationError(
                'This student is already enrolled in this course.'
            )

        return student

    def clean_agreed_fee(self):

        fee = self.cleaned_data['agreed_fee']

        if fee < 0:

            raise forms.ValidationError(
                'Course fee cannot be negative.'
            )

        return fee


class EnrollmentUpdateForm(forms.ModelForm):

    class Meta:

        model = Enrollment

        fields = [
            'enrollment_date',
            'agreed_fee',
            'status',
        ]

        widgets = {

            'enrollment_date': forms.DateInput(
                attrs={'type': 'date'},
                format='%Y-%m-%d'
            ),

        }

    def clean_agreed_fee(self):

        agreed_fee = self.cleaned_data['agreed_fee']

        if agreed_fee < 0:

            raise forms.ValidationError(
                'Course fee cannot be negative.'
            )

        if self.instance.pk:

            if hasattr(self.instance, 'fee_account'):

                if agreed_fee != self.instance.agreed_fee:

                    raise forms.ValidationError(
                        'The enrollment fee cannot be changed after '
                        'the fee account has been configured.'
                    )

        return agreed_fee

    def clean_status(self):

        status = self.cleaned_data['status']

        if status == 'active':

            if self.instance.course.status != 'active':

                raise forms.ValidationError(
                    'This course is inactive.'
                )

            if (
                self.instance.student.status != 'active'
                or not self.instance.student.user.is_active
            ):

                raise forms.ValidationError(
                    'This student is inactive.'
                )

        return status