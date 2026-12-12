from django import forms
from django.core.validators import URLValidator
from .models import StudentTopicProgress
from courses.models import Course, CourseTopic
from .models import LearningMaterial
from django.utils import timezone

from .models import PracticalTask, TaskSubmission

class LearningMaterialForm(forms.ModelForm):

    class Meta:

        model = LearningMaterial

        fields = [
            'course',
            'topic',
            'title',
            'description',
            'material_type',
            'resource_url',
        ]

        widgets = {
            'description': forms.Textarea(attrs={
                'rows': 4,
                'maxlength': 2000,
            }),
            'resource_url': forms.URLInput(attrs={
                'placeholder': 'https://example.com',
            }),
        }

    def __init__(self, *args, user=None, **kwargs):

        super().__init__(*args, **kwargs)

        courses = Course.objects.filter(status='active')

        if user and user.role == 'trainer':

            courses = courses.filter(
                trainer_assignments__trainer__user=user,
                trainer_assignments__trainer__status='active',
                trainer_assignments__is_active=True,
            ).distinct()

        elif not user or user.role != 'admin':

            courses = courses.none()

        self.fields['course'].queryset = courses

        self.fields['topic'].queryset = (
            CourseTopic.objects.filter(
                course__in=courses
            ).order_by('course_id', 'order')
        )

        self.fields['topic'].required = False

        if self.instance.pk:

            self.fields['course'].disabled = True

    def clean_title(self):

        title = self.cleaned_data['title'].strip()

        if not title:
            raise forms.ValidationError(
                'Title is required.'
            )

        return title

    def clean_description(self):

        description = self.cleaned_data[
            'description'
        ].strip()

        if len(description) > 2000:
            raise forms.ValidationError(
                'Description cannot exceed 2000 characters.'
            )

        return description

    def clean_resource_url(self):

        url = self.cleaned_data['resource_url'].strip()

        validator = URLValidator(
            schemes=['http', 'https']
        )

        validator(url)

        return url

    def clean(self):

        cleaned_data = super().clean()

        course = cleaned_data.get('course')
        topic = cleaned_data.get('topic')
        resource_url = cleaned_data.get('resource_url')

        if course and topic:

            if topic.course_id != course.id:

                self.add_error(
                    'topic',
                    'Selected topic does not belong to this course.'
                )

        if course and resource_url:

            existing = LearningMaterial.objects.filter(
                course=course,
                topic=topic,
                resource_url=resource_url,
            )

            if self.instance.pk:

                existing = existing.exclude(
                    pk=self.instance.pk
                )

            if existing.exists():

                self.add_error(
                    'resource_url',
                    'This resource already exists for this course and topic.'
                )

        return cleaned_data
class StudentTopicProgressForm(forms.Form):

    status = forms.ChoiceField(
        choices=StudentTopicProgress.STATUS_CHOICES
    )

    trainer_remarks = forms.CharField(
        required=False,
        max_length=2000,
        widget=forms.Textarea(attrs={
            'rows': 4,
            'placeholder': 'Enter trainer remarks',
        })
    )

    def clean_trainer_remarks(self):

        return self.cleaned_data[
            'trainer_remarks'
        ].strip()
class PracticalTaskForm(forms.ModelForm):

    class Meta:

        model = PracticalTask

        fields = [
            'topic',
            'title',
            'instructions',
            'reference_url',
            'due_date',
        ]

        widgets = {
            'instructions': forms.Textarea(attrs={
                'rows': 5,
                'maxlength': 5000,
            }),
            'due_date': forms.DateInput(attrs={
                'type': 'date',
            }),
        }

    def __init__(self, *args, enrollment=None, **kwargs):

        super().__init__(*args, **kwargs)

        self.fields['topic'].queryset = (
            CourseTopic.objects.none()
        )

        if enrollment:

            self.instance.enrollment = enrollment

            self.fields['topic'].queryset = (
                CourseTopic.objects.filter(
                    course_id=enrollment.course_id
                ).order_by('order', 'id')
            )

        self.fields['due_date'].widget.attrs['min'] = (
            timezone.localdate().isoformat()
        )

    def clean_title(self):

        title = self.cleaned_data['title'].strip()

        if not title:

            raise forms.ValidationError(
                'Task title is required.'
            )

        return title

    def clean_instructions(self):

        instructions = self.cleaned_data[
            'instructions'
        ].strip()

        if not instructions:

            raise forms.ValidationError(
                'Task instructions are required.'
            )

        if len(instructions) > 5000:

            raise forms.ValidationError(
                'Instructions cannot exceed 5000 characters.'
            )

        return instructions

    def clean_due_date(self):

        due_date = self.cleaned_data['due_date']

        if due_date < timezone.localdate():

            raise forms.ValidationError(
                'Deadline cannot be in the past.'
            )

        return due_date


class TaskSubmissionForm(forms.ModelForm):

    class Meta:

        model = TaskSubmission

        fields = [
            'submission_text',
            'submission_url',
        ]

        widgets = {
            'submission_text': forms.Textarea(attrs={
                'rows': 6,
                'maxlength': 10000,
                'placeholder': 'Enter your answer or project explanation',
            }),
            'submission_url': forms.URLInput(attrs={
                'placeholder': 'https://github.com/username/project',
            }),
        }

    def clean(self):

        cleaned_data = super().clean()

        submission_text = cleaned_data.get(
            'submission_text', ''
        ).strip()

        submission_url = cleaned_data.get(
            'submission_url', ''
        ).strip()

        if not submission_text and not submission_url:

            raise forms.ValidationError(
                'Enter a written answer or a project link.'
            )

        if len(submission_text) > 10000:

            self.add_error(
                'submission_text',
                'Answer cannot exceed 10000 characters.'
            )

        cleaned_data['submission_text'] = submission_text
        cleaned_data['submission_url'] = submission_url

        return cleaned_data


class TaskReviewForm(forms.Form):

    decision = forms.ChoiceField(
        choices=[
            ('accepted', 'Accept and Complete'),
            ('revision_required', 'Request Revision'),
        ],
        widget=forms.RadioSelect
    )

    trainer_feedback = forms.CharField(
        max_length=3000,
        widget=forms.Textarea(attrs={
            'rows': 5,
            'placeholder': 'Enter feedback and corrections',
        })
    )

    score = forms.DecimalField(
        required=False,
        min_value=0,
        max_value=10,
        max_digits=4,
        decimal_places=2,
        widget=forms.NumberInput(attrs={
            'min': 0,
            'max': 10,
            'step': '0.01',
        })
    )

    def clean_trainer_feedback(self):

        feedback = self.cleaned_data[
            'trainer_feedback'
        ].strip()

        if not feedback:

            raise forms.ValidationError(
                'Trainer feedback is required.'
            )

        return feedback