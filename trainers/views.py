from django.db.models import Q
from django.core.paginator import Paginator
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponseForbidden
from django.db import transaction

from .models import Trainer
from .forms import TrainerUserForm, TrainerForm
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST

from .forms import (
    TrainerUserForm,
    TrainerForm,
    TrainerUserUpdateForm,
)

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

    search = request.GET.get('search', '').strip()
    status = request.GET.get('status', '')

    trainers = Trainer.objects.select_related(
        'user'
    ).order_by('trainer_id')

    if search:
        trainers = trainers.filter(
            Q(trainer_id__icontains=search) |
            Q(user__first_name__icontains=search) |
            Q(user__last_name__icontains=search) |
            Q(user__username__icontains=search) |
            Q(user__email__icontains=search) |
            Q(phone__icontains=search) |
            Q(specialization__icontains=search) |
            Q(qualification__icontains=search)
        )

    if status:
        trainers = trainers.filter(status=status)

    paginator = Paginator(trainers, 5)

    page_number = request.GET.get('page')

    page_obj = paginator.get_page(page_number)

    return render(request, 'trainers/trainer_list.html', {
        'trainers': page_obj,
        'page_obj': page_obj,
        'search': search,
        'status': status,
        'total_trainers': Trainer.objects.count(),
        'active_trainers': Trainer.objects.filter(
            status='active'
        ).count(),
        'inactive_trainers': Trainer.objects.filter(
            status='inactive'
        ).count(),
    })
# View Trainer Details
@login_required
def trainer_detail(request, id):

    if request.user.role != 'admin':
        return HttpResponseForbidden()

    trainer = get_object_or_404(Trainer, id=id)

    return render(request, 'trainers/trainer_detail.html', {
        'trainer': trainer,
    })


# Edit Trainer
@login_required
def edit_trainer(request, id):

    if request.user.role != 'admin':
        return HttpResponseForbidden()

    trainer = get_object_or_404(Trainer, id=id)

    if request.method == 'POST':

        user_form = TrainerUserUpdateForm(
            request.POST,
            instance=trainer.user
        )

        trainer_form = TrainerForm(
            request.POST,
            instance=trainer
        )

        user_valid = user_form.is_valid()
        trainer_valid = trainer_form.is_valid()

        if user_valid and trainer_valid:

            with transaction.atomic():

                user = user_form.save(commit=False)
                trainer = trainer_form.save(commit=False)

                user.is_active = trainer.status == 'active'

                user.save()
                trainer.save()

            messages.success(
                request,
                'Trainer updated successfully'
            )

            return redirect('trainer_list')

    else:

        user_form = TrainerUserUpdateForm(
            instance=trainer.user
        )

        trainer_form = TrainerForm(
            instance=trainer
        )

    return render(request, 'trainers/edit_trainer.html', {
        'user_form': user_form,
        'trainer_form': trainer_form,
        'trainer': trainer,
    })


# Deactivate Trainer
@login_required
@require_POST
def deactivate_trainer(request, id):

    if request.user.role != 'admin':
        return HttpResponseForbidden()

    trainer = get_object_or_404(Trainer, id=id)

    with transaction.atomic():

        trainer.status = 'inactive'
        trainer.user.is_active = False

        trainer.save()
        trainer.user.save()

    messages.success(
        request,
        'Trainer deactivated successfully'
    )

    return redirect('trainer_list')


# Activate Trainer
@login_required
@require_POST
def activate_trainer(request, id):

    if request.user.role != 'admin':
        return HttpResponseForbidden()

    trainer = get_object_or_404(Trainer, id=id)

    with transaction.atomic():

        trainer.status = 'active'
        trainer.user.is_active = True

        trainer.save()
        trainer.user.save()

    messages.success(
        request,
        'Trainer activated successfully'
    )

    return redirect('trainer_list')
@login_required
def trainer_profile(request):

    if request.user.role != 'trainer':
        return HttpResponseForbidden()

    trainer = get_object_or_404(
        Trainer,
        user=request.user
    )

    return render(request, 'trainers/trainer_profile.html', {
        'trainer': trainer,
    })