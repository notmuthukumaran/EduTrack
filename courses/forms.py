from django import forms
from .models import Course,CourseTopic
from trainers.models import Trainer
from .models import CourseTrainer


class CourseForm(forms.ModelForm):

    class Meta:
        model = Course

        fields = [
            'course_code',
            'course_name',
            'description',
            'duration_months',
            'course_fee',
            'status',
        ]

        widgets = {
            'description': forms.Textarea(
                attrs={'rows': 4}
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
        ).exists():

            raise forms.ValidationError(
                'This trainer is already assigned to this course.'
            )

        return trainer