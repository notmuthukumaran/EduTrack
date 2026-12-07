from django import forms
from .models import Course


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