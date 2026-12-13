from django import forms
from django.contrib.auth import get_user_model
from django.utils import timezone

from courses.models import Course
from .models import Announcement

User = get_user_model()


class AnnouncementForm(forms.ModelForm):

    class Meta:

        model = Announcement

        fields = [
            'title',
            'message',
            'audience',
            'course',
            'selected_users',
            'priority',
            'publish_at',
            'expires_at',
        ]

        widgets = {
            'title': forms.TextInput(attrs={
                'placeholder': 'Announcement title',
            }),

            'message': forms.Textarea(attrs={
                'rows': 5,
                'placeholder': 'Enter announcement message',
            }),

            'selected_users': forms.SelectMultiple(attrs={
                'size': 6,
            }),

            'publish_at': forms.DateTimeInput(
                format='%Y-%m-%dT%H:%M',
                attrs={'type': 'datetime-local'}
            ),

            'expires_at': forms.DateTimeInput(
                format='%Y-%m-%dT%H:%M',
                attrs={'type': 'datetime-local'}
            ),
        }

    def __init__(self, *args, **kwargs):

        super().__init__(*args, **kwargs)

        self.fields['course'].queryset = (
            Course.objects.filter(
                status='active'
            ).order_by('course_name')
        )

        self.fields['selected_users'].queryset = (
            User.objects.filter(
                is_active=True,
                role__in=['admin', 'student', 'trainer']
            ).order_by('first_name', 'username')
        )

        self.fields['course'].required = False

        self.fields['selected_users'].required = False

        self.fields['publish_at'].required = False

        self.fields['expires_at'].required = False

        self.fields['publish_at'].input_formats = [
            '%Y-%m-%dT%H:%M'
        ]

        self.fields['expires_at'].input_formats = [
            '%Y-%m-%dT%H:%M'
        ]

    def clean_title(self):

        title = self.cleaned_data['title'].strip()

        if not title:

            raise forms.ValidationError(
                'Announcement title is required.'
            )

        return title

    def clean_message(self):

        message = self.cleaned_data['message'].strip()

        if not message:

            raise forms.ValidationError(
                'Announcement message is required.'
            )

        if len(message) > 5000:

            raise forms.ValidationError(
                'Message cannot exceed 5000 characters.'
            )

        return message

    def clean(self):

        cleaned_data = super().clean()

        audience = cleaned_data.get('audience')

        course = cleaned_data.get('course')

        selected_users = cleaned_data.get(
            'selected_users'
        )

        publish_at = cleaned_data.get('publish_at')

        expires_at = cleaned_data.get('expires_at')

        now = timezone.now()

        if audience == 'course':

            if not course:

                self.add_error(
                    'course',
                    'Please select a course.'
                )

        else:

            cleaned_data['course'] = None

        if audience == 'individual':

            if not selected_users:

                self.add_error(
                    'selected_users',
                    'Please select at least one user.'
                )

        else:

            cleaned_data['selected_users'] = (
                User.objects.none()
            )

        if publish_at and publish_at <= now:

            self.add_error(
                'publish_at',
                'Publishing time must be in the future.'
            )

        if expires_at and expires_at <= now:

            self.add_error(
                'expires_at',
                'Expiry time must be in the future.'
            )

        if (
            publish_at
            and expires_at
            and expires_at <= publish_at
        ):

            self.add_error(
                'expires_at',
                'Expiry must be after publishing time.'
            )

        return cleaned_data