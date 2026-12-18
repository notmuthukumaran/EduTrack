from institute_settings.models import InstituteSettings
from django import forms
from django.core.validators import URLValidator
from .models import StudentTopicProgress
from courses.models import Course, CourseTopic
from .models import LearningMaterial
from django.utils import timezone
from urllib.parse import urlsplit
from .models import PresentationSubmission
from .models import StudentPresentation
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
class StudentPresentationForm(forms.ModelForm):

    class Meta:

        model = StudentPresentation

        fields = [
            'topic',
            'title',
            'instructions',
            'scheduled_date',
            'expected_duration',
        ]

        widgets = {
            'instructions': forms.Textarea(attrs={
                'rows': 4,
                'maxlength': 3000,
            }),
            'scheduled_date': forms.DateInput(attrs={
                'type': 'date',
            }),
            'expected_duration': forms.NumberInput(attrs={
                'min': 1,
                'max': 120,
            }),
        }

    def __init__(self, *args, enrollment=None, **kwargs):

        super().__init__(*args, **kwargs)

        if not self.instance.pk:
            duration = InstituteSettings.get_settings().default_presentation_duration
            self.initial['expected_duration'] = duration
            self.fields['expected_duration'].required = False


        self.enrollment = enrollment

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

        self.fields['scheduled_date'].widget.attrs['min'] = (
            timezone.localdate().isoformat()
        )

    def clean_expected_duration(self):
        duration = self.cleaned_data.get('expected_duration')
        if duration is None:
            duration = InstituteSettings.get_settings().default_presentation_duration
        field = self.fields['expected_duration']
        field.run_validators(duration)
        return duration

    def clean_title(self):

        title = self.cleaned_data['title'].strip()

        if not title:

            raise forms.ValidationError(
                'Presentation title is required.'
            )

        return title

    def clean_instructions(self):

        instructions = self.cleaned_data[
            'instructions'
        ].strip()

        if len(instructions) > 3000:

            raise forms.ValidationError(
                'Instructions cannot exceed 3000 characters.'
            )

        return instructions

    def clean_scheduled_date(self):

        scheduled_date = self.cleaned_data[
            'scheduled_date'
        ]

        if scheduled_date < timezone.localdate():

            raise forms.ValidationError(
                'Presentation cannot be scheduled in the past.'
            )

        return scheduled_date

    def clean(self):

        cleaned_data = super().clean()

        topic = cleaned_data.get('topic')

        scheduled_date = cleaned_data.get(
            'scheduled_date'
        )

        if self.enrollment and topic and scheduled_date:

            existing = StudentPresentation.objects.filter(
                enrollment=self.enrollment,
                topic=topic,
                scheduled_date=scheduled_date,
                status__in=['scheduled', 'rescheduled'],
            )

            if existing.exists():

                self.add_error(
                    'scheduled_date',
                    'An active presentation already exists for this topic and date.'
                )

        return cleaned_data
class PresentationEvaluationForm(forms.ModelForm):

    class Meta:

        model = StudentPresentation

        fields = [
            'presented_on',
            'actual_duration',
            'presentation_url',
            'trainer_feedback',
            'score',
        ]

        widgets = {
            'presented_on': forms.DateInput(attrs={
                'type': 'date',
            }),
            'actual_duration': forms.NumberInput(attrs={
                'min': 1,
                'max': 180,
            }),
            'trainer_feedback': forms.Textarea(attrs={
                'rows': 5,
                'maxlength': 3000,
            }),
            'score': forms.NumberInput(attrs={
                'min': 0,
                'max': 10,
                'step': '0.01',
            }),
        }

    def __init__(self, *args, **kwargs):

        super().__init__(*args, **kwargs)

        self.fields['presented_on'].required = True
        self.fields['actual_duration'].required = True
        self.fields['trainer_feedback'].required = True

        self.fields['presented_on'].widget.attrs['max'] = (
            timezone.localdate().isoformat()
        )

        self.fields['presented_on'].initial = (
            timezone.localdate()
        )

        self.fields['actual_duration'].initial = (
            self.instance.expected_duration
        )

        # Set the intended status before model validation.
        self.instance.status = 'completed'

    def clean_presented_on(self):

        presented_on = self.cleaned_data[
            'presented_on'
        ]

        if presented_on > timezone.localdate():

            raise forms.ValidationError(
                'Presentation date cannot be in the future.'
            )

        if self.instance.created_at:

            assigned_date = timezone.localtime(
                self.instance.created_at
            ).date()

            if presented_on < assigned_date:

                raise forms.ValidationError(
                    'Presentation date cannot be before assignment.'
                )

        return presented_on

    def clean_trainer_feedback(self):

        feedback = self.cleaned_data[
            'trainer_feedback'
        ].strip()

        if not feedback:

            raise forms.ValidationError(
                'Trainer feedback is required.'
            )

        if len(feedback) > 3000:

            raise forms.ValidationError(
                'Feedback cannot exceed 3000 characters.'
            )

        return feedback
class PresentationStatusForm(forms.Form):

    action = forms.ChoiceField(
        choices=[
            ('rescheduled', 'Reschedule Presentation'),
            ('not_presented', 'Mark as Not Presented'),
            ('cancelled', 'Cancel Presentation'),
        ],
        widget=forms.RadioSelect
    )

    scheduled_date = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={
            'type': 'date',
        })
    )

    status_remarks = forms.CharField(
        max_length=2000,
        widget=forms.Textarea(attrs={
            'rows': 4,
            'placeholder': 'Enter reason',
        })
    )

    def __init__(self, *args, presentation=None, **kwargs):

        super().__init__(*args, **kwargs)

        self.presentation = presentation

        self.fields['scheduled_date'].widget.attrs['min'] = (
            timezone.localdate().isoformat()
        )

    def clean(self):

        cleaned_data = super().clean()

        action = cleaned_data.get('action')

        scheduled_date = cleaned_data.get(
            'scheduled_date'
        )

        if action == 'rescheduled':

            if not scheduled_date:

                self.add_error(
                    'scheduled_date',
                    'Select a new presentation date.'
                )

            elif scheduled_date < timezone.localdate():

                self.add_error(
                    'scheduled_date',
                    'New date cannot be in the past.'
                )

            elif self.presentation:

                if scheduled_date == self.presentation.scheduled_date:

                    self.add_error(
                        'scheduled_date',
                        'Select a different presentation date.'
                    )

                existing = StudentPresentation.objects.filter(
                    enrollment=self.presentation.enrollment,
                    topic=self.presentation.topic,
                    scheduled_date=scheduled_date,
                    status__in=['scheduled', 'rescheduled'],
                ).exclude(
                    id=self.presentation.id
                )

                if existing.exists():

                    self.add_error(
                        'scheduled_date',
                        'Another active presentation exists on this date.'
                    )

        if action == 'not_presented' and self.presentation:

            if self.presentation.scheduled_date > timezone.localdate():

                self.add_error(
                    'action',
                    'Cannot mark a future presentation as not presented.'
                )

        return cleaned_data
class PresentationSubmissionForm(forms.ModelForm):

    class Meta:

        model = PresentationSubmission

        fields = [
            'presentation_url',
            'remarks',
        ]

        widgets = {
            'presentation_url': forms.URLInput(attrs={
                'placeholder': 'https://drive.google.com/...',
            }),

            'remarks': forms.Textarea(attrs={
                'rows': 4,
                'placeholder': 'Additional remarks (optional)',
            }),
        }

        labels = {
            'presentation_url': 'Google Drive / Google Slides Link',
        }

    def clean_presentation_url(self):

        url = self.cleaned_data['presentation_url'].strip()

        parsed = urlsplit(url)

        allowed_domains = [
            'drive.google.com',
            'docs.google.com',
        ]

        if (
            parsed.scheme != 'https'
            or parsed.hostname not in allowed_domains
            or parsed.username
            or parsed.password
        ):

            raise forms.ValidationError(
                'Please enter a valid HTTPS Google Drive or Google Slides link.'
            )

        if parsed.hostname == 'docs.google.com':

            if not parsed.path.startswith('/presentation/'):

                raise forms.ValidationError(
                    'Please enter a Google Slides presentation link.'
                )

        return url

    def clean_remarks(self):

        remarks = self.cleaned_data.get(
            'remarks', ''
        ).strip()

        if len(remarks) > 2000:

            raise forms.ValidationError(
                'Remarks cannot exceed 2000 characters.'
            )

        return remarks