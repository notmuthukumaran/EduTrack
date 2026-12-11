from django import forms
from django.utils import timezone

from .models import LeaveApplication


class LeaveApplicationForm(forms.ModelForm):

    class Meta:

        model = LeaveApplication

        fields = [
            'leave_type',
            'start_date',
            'end_date',
            'reason',
        ]

        widgets = {

            'start_date': forms.DateInput(
                attrs={'type': 'date'}
            ),

            'end_date': forms.DateInput(
                attrs={'type': 'date'}
            ),

            'reason': forms.Textarea(
                attrs={
                    'rows': 5,
                    'placeholder': 'Enter your reason for leave',
                    'maxlength': 1000
                }
            ),

        }

    def __init__(self, *args, **kwargs):

        self.student = kwargs.pop('student', None)

        super().__init__(*args, **kwargs)

        today = timezone.localdate().isoformat()

        self.fields['start_date'].widget.attrs['min'] = today

        self.fields['end_date'].widget.attrs['min'] = today

    def clean_reason(self):

        reason = self.cleaned_data['reason'].strip()

        if not reason:

            raise forms.ValidationError(
                'Please enter a reason for leave.'
            )

        if len(reason) > 1000:

            raise forms.ValidationError(
                'Reason cannot exceed 1000 characters.'
            )

        return reason

    def clean(self):

        cleaned_data = super().clean()

        start_date = cleaned_data.get('start_date')

        end_date = cleaned_data.get('end_date')

        today = timezone.localdate()

        if not start_date or not end_date:

            return cleaned_data

        if start_date < today:

            self.add_error(
                'start_date',
                'Leave cannot be applied for past dates.'
            )

        if end_date < start_date:

            self.add_error(
                'end_date',
                'End date cannot be before start date.'
            )

        if self.errors:

            return cleaned_data

        if self.student:

            overlapping_leave = LeaveApplication.objects.filter(

                student=self.student,

                status__in=['pending', 'approved'],

                start_date__lte=end_date,

                end_date__gte=start_date

            ).exists()

            if overlapping_leave:

                raise forms.ValidationError(
                    'You already have a pending or approved '
                    'leave application for these dates.'
                )

        return cleaned_data
class LeaveReviewForm(forms.Form):

    DECISION_CHOICES = (
        ('approved', 'Approve Leave'),
        ('rejected', 'Reject Leave'),
    )

    decision = forms.ChoiceField(
        choices=DECISION_CHOICES,
        widget=forms.RadioSelect
    )

    admin_remarks = forms.CharField(
        required=False,
        max_length=1000,
        widget=forms.Textarea(
            attrs={
                'rows': 5,
                'placeholder': 'Enter your remarks'
            }
        )
    )

    def clean(self):

        cleaned_data = super().clean()

        decision = cleaned_data.get('decision')

        admin_remarks = cleaned_data.get(
            'admin_remarks', ''
        ).strip()

        if decision == 'rejected' and not admin_remarks:

            self.add_error(
                'admin_remarks',
                'Remarks are required when rejecting leave.'
            )

        cleaned_data['admin_remarks'] = admin_remarks

        return cleaned_data
class LeaveCancellationForm(forms.Form):

    cancellation_reason = forms.CharField(

        required=True,

        max_length=1000,

        label='Cancellation Reason',

        widget=forms.Textarea(
            attrs={
                'rows': 5,
                'placeholder': 'Enter the reason for cancellation',
                'maxlength': 1000
            }
        )

    )

    def clean_cancellation_reason(self):

        reason = self.cleaned_data[
            'cancellation_reason'
        ].strip()

        if not reason:

            raise forms.ValidationError(
                'Cancellation reason is required.'
            )

        return reason