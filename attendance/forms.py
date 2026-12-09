from django import forms
from django.utils import timezone
from .models import Attendance


class AttendanceForm(forms.ModelForm):

    reason = forms.CharField(
        required=True,
        widget=forms.Textarea(attrs={'rows': 3}),
        label='Reason for adding or correcting attendance'
    )

    class Meta:

        model = Attendance

        fields = [
            'student',
            'date',
            'status',
            'check_in',
            'lunch_out',
            'lunch_in',
            'check_out',
            'morning_session',
            'afternoon_session',
            'remarks',
        ]

        widgets = {

            'date': forms.DateInput(
                attrs={'type': 'date'},
                format='%Y-%m-%d'
            ),

            'check_in': forms.DateTimeInput(
                attrs={
                    'type': 'datetime-local',
                    'step': '1'
                },
                format='%Y-%m-%dT%H:%M:%S'
            ),

            'check_out': forms.DateTimeInput(
                attrs={
                    'type': 'datetime-local',
                    'step': '1'
                },
                format='%Y-%m-%dT%H:%M:%S'
            ),

            'lunch_out': forms.DateTimeInput(
                attrs={
                    'type': 'datetime-local',
                    'step': '1'
                },
                format='%Y-%m-%dT%H:%M:%S'
            ),

            'lunch_in': forms.DateTimeInput(
                attrs={
                    'type': 'datetime-local',
                    'step': '1'
                },
                format='%Y-%m-%dT%H:%M:%S'
            ),

            'remarks': forms.Textarea(
                attrs={'rows': 3}
            ),

        } 

    def __init__(self, *args, **kwargs):

        super().__init__(*args, **kwargs)

        if self.instance.pk:

            self.fields['student'].disabled = True
            self.fields['date'].disabled = True

        else:

            self.fields['date'].initial = timezone.localdate()

            self.fields['student'].queryset = (
                self.fields['student'].queryset.filter(
                    status='active'
                )
            )

    def clean(self):

        cleaned_data = super().clean()

        date = cleaned_data.get('date')
        status = cleaned_data.get('status')

        check_in = cleaned_data.get('check_in')
        check_out = cleaned_data.get('check_out')

        lunch_out = cleaned_data.get('lunch_out')
        lunch_in = cleaned_data.get('lunch_in')

        morning = cleaned_data.get('morning_session')
        afternoon = cleaned_data.get('afternoon_session')

        if date and date > timezone.localdate():

            self.add_error(
                'date',
                'Future attendance is not allowed.'
            )

        timestamps = {
            'check_in': check_in,
            'check_out': check_out,
            'lunch_out': lunch_out,
            'lunch_in': lunch_in,
        }

        for field, value in timestamps.items():

            if value:

                if date and timezone.localtime(value).date() != date:

                    self.add_error(
                        field,
                        'Time must belong to the attendance date.'
                    )

                if value > timezone.now():

                    self.add_error(
                        field,
                        'Future time is not allowed.'
                    )

        if check_out and not check_in:

            self.add_error(
                'check_out',
                'Check-in is required before check-out.'
            )

        if check_in and check_out and check_out < check_in:

            self.add_error(
                'check_out',
                'Check-out cannot be before check-in.'
            )

        if lunch_out and not check_in:

            self.add_error(
                'lunch_out',
                'Check-in is required before lunch out.'
            )

        if lunch_out and check_in and lunch_out < check_in:

            self.add_error(
                'lunch_out',
                'Lunch out cannot be before check-in.'
            )

        if lunch_in and not lunch_out:

            self.add_error(
                'lunch_in',
                'Lunch out is required before lunch return.'
            )

        if lunch_out and lunch_in and lunch_in < lunch_out:

            self.add_error(
                'lunch_in',
                'Lunch return cannot be before lunch out.'
            )

        if check_out and lunch_out and not lunch_in:

            self.add_error(
                'lunch_in',
                'Record lunch return before check-out.'
            )

        if check_out and lunch_in and check_out < lunch_in:

            self.add_error(
                'check_out',
                'Check-out cannot be before lunch return.'
            )

        if status in ['absent', 'leave']:

            if any([
                check_in,
                check_out,
                lunch_out,
                lunch_in,
                morning,
                afternoon
            ]):

                raise forms.ValidationError(
                    'Absent or leave records cannot contain '
                    'attendance times or attended sessions.'
                )

        return cleaned_data