from django import forms

from .models import InstituteSettings


class InstituteSettingsForm(forms.ModelForm):

    class Meta:

        model = InstituteSettings

        exclude = [
            'singleton_id',
            'updated_by',
            'created_at',
            'updated_at',
        ]

        widgets = {
            'opening_time': forms.TimeInput(
                attrs={'type': 'time'}
            ),
            'closing_time': forms.TimeInput(
                attrs={'type': 'time'}
            ),
            'lunch_start_time': forms.TimeInput(
                attrs={'type': 'time'}
            ),
            'lunch_end_time': forms.TimeInput(
                attrs={'type': 'time'}
            ),
            'primary_color': forms.TextInput(
                attrs={'type': 'color'}
            ),
            'secondary_color': forms.TextInput(
                attrs={'type': 'color'}
            ),
        }

    def clean_institute_name(self):

        name = self.cleaned_data['institute_name'].strip()

        if not name:
            raise forms.ValidationError(
                'Institute name is required.'
            )

        return name

    def clean_receipt_prefix(self):

        return self.cleaned_data['receipt_prefix'].upper()