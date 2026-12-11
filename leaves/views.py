from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden
from django.contrib import messages
from django.db import transaction
from django.utils import timezone
from django.views.decorators.cache import never_cache

from students.models import Student

from .forms import LeaveApplicationForm

from .utils import (
    leave_snapshot,
    create_leave_audit_log
)


@login_required
@never_cache
def apply_leave(request):

    if request.user.role != 'student':

        return HttpResponseForbidden()

    if request.method == 'POST':

        with transaction.atomic():

            student = get_object_or_404(

                Student.objects.select_for_update(),

                user=request.user,

                status='active'

            )

            form = LeaveApplicationForm(

                request.POST,

                student=student

            )

            if form.is_valid():

                leave = form.save(commit=False)

                leave.student = student

                leave.status = 'pending'

                leave.save()

                create_leave_audit_log(

                    leave_application=leave,

                    action='applied',

                    user=request.user,

                    updated_data=leave_snapshot(leave),

                    remarks='Student submitted leave application'

                )

                messages.success(

                    request,

                    'Leave application submitted successfully.'

                )

                return redirect('apply_leave')

    else:

        student = get_object_or_404(

            Student,

            user=request.user,

            status='active'

        )

        form = LeaveApplicationForm(

            student=student,

            initial={

                'start_date': timezone.localdate(),

                'end_date': timezone.localdate(),

            }

        )

    context = {

        'student': student,

        'form': form,

    }

    return render(

        request,

        'leaves/apply_leave.html',

        context

    )