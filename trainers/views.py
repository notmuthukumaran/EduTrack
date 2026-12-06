from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponseForbidden
from django.db import transaction

from .models import Trainer
from .forms import TrainerUserForm, TrainerForm


# Add Trainer
@login_required
def add_trainer(request):

    if request.user.role != 'admin':
        return HttpResponseForbidden()

    if request.method == 'POST':

        user_form = TrainerUserForm(request.POST)
        trainer_form = TrainerForm(request.POST)

        user_valid = user_form.is_valid()
        trainer_valid = trainer_form.is_valid()

        if user_valid and trainer_valid:

            with transaction.atomic():

                user = user_form.save(commit=False)
                user.role = 'trainer'

                trainer = trainer_form.save(commit=False)

                user.is_active = trainer.status == 'active'
                user.save()

                trainer.user = user
                trainer.save()

            messages.success(
                request,
                'Trainer created successfully'
            )

            return redirect('trainer_list')

    else:

        user_form = TrainerUserForm()
        trainer_form = TrainerForm()

    return render(request, 'trainers/add_trainer.html', {
        'user_form': user_form,
        'trainer_form': trainer_form,
    })


# Trainer List
@login_required
def trainer_list(request):

    if request.user.role != 'admin':
        return HttpResponseForbidden()

    trainers = Trainer.objects.select_related(
        'user'
    ).order_by('trainer_id')

    return render(request, 'trainers/trainer_list.html', {
        'trainers': trainers,
    })