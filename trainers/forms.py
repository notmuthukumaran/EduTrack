from django import forms
from django.contrib.auth.forms import UserCreationForm
from accounts.models import User
from .models import Trainer


class TrainerUserForm(UserCreationForm):

    email = forms.EmailField(required=True)
    first_name = forms.CharField(max_length=150)
    last_name = forms.CharField(max_length=150)

    class Meta:
        model = User

        fields = [
            'username',
            'first_name',
            'last_name',
            'email',
            'password1',
            'password2',
        ]


class TrainerForm(forms.ModelForm):

    class Meta:
        model = Trainer

        fields = [
            'trainer_id',
            'phone',
            'date_of_birth',
            'gender',
            'address',
            'qualification',
            'specialization',
            'experience',
            'joining_date',
            'status',
        ]

        widgets = {
            'date_of_birth': forms.DateInput(
                attrs={'type': 'date'},
                format='%Y-%m-%d'
            ),

            'joining_date': forms.DateInput(
                attrs={'type': 'date'},
                format='%Y-%m-%d'
            ),

            'address': forms.Textarea(
                attrs={'rows': 3}
            ),
        }
class TrainerUserUpdateForm(forms.ModelForm):

    email = forms.EmailField(required=True)
    first_name = forms.CharField(max_length=150)
    last_name = forms.CharField(max_length=150)

    class Meta:
        model = User

        fields = [
            'first_name',
            'last_name',
            'email',
        ]