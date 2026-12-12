from django import forms
from django.core.validators import URLValidator
from .models import StudentTopicProgress
from courses.models import Course, CourseTopic
from .models import LearningMaterial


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