from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden
from django.contrib import messages
from django.db import transaction
from django.db.models import Q
from django.core.paginator import Paginator

from courses.models import Enrollment

from .models import FeeAccount
from .forms import FeeAccountForm
from .utils import fee_account_snapshot, create_fee_audit_log


@login_required
def fee_enrollment_list(request):

    if request.user.role != 'admin':

        return HttpResponseForbidden()

    search = request.GET.get('search', '').strip()

    fee_status = request.GET.get('fee_status', '')

    enrollments = Enrollment.objects.select_related(

        'student',
        'student__user',
        'course',
        'fee_account'

    ).all()

    if search:

        enrollments = enrollments.filter(

            Q(student__student_id__icontains=search) |

            Q(student__user__first_name__icontains=search) |

            Q(student__user__last_name__icontains=search) |

            Q(course__course_name__icontains=search)

        )

    if fee_status == 'configured':

        enrollments = enrollments.filter(
            fee_account__isnull=False
        )

    elif fee_status == 'not_configured':

        enrollments = enrollments.filter(
            fee_account__isnull=True
        )

    enrollments = enrollments.order_by(
        '-enrollment_date',
        '-id'
    )

    paginator = Paginator(enrollments, 10)

    page_obj = paginator.get_page(
        request.GET.get('page')
    )

    context = {

        'page_obj': page_obj,

        'search': search,

        'fee_status': fee_status,

    }

    return render(

        request,

        'fees/fee_enrollment_list.html',

        context

    )


@login_required
def configure_fee(request, enrollment_id):

    if request.user.role != 'admin':

        return HttpResponseForbidden()

    if request.method == 'POST':

        with transaction.atomic():

            enrollment = get_object_or_404(

                Enrollment.objects.select_for_update(),

                id=enrollment_id

            )

            existing_account = FeeAccount.objects.filter(
                enrollment=enrollment
            ).first()

            if existing_account:

                messages.warning(
                    request,
                    'Fee account already exists.'
                )

                return redirect(
                    'fee_account_detail',
                    id=existing_account.id
                )

            form = FeeAccountForm(
                request.POST,
                enrollment=enrollment
            )

            if form.is_valid():

                fee_account = form.save(commit=False)

                fee_account.enrollment = enrollment

                fee_account.original_fee = enrollment.agreed_fee

                fee_account.save()

                create_fee_audit_log(

                    fee_account=fee_account,

                    action='created',

                    user=request.user,

                    updated_data=fee_account_snapshot(
                        fee_account
                    ),

                    reason='Initial fee configuration'

                )

                messages.success(
                    request,
                    'Fee account created successfully.'
                )

                return redirect(
                    'fee_account_detail',
                    id=fee_account.id
                )

    else:

        enrollment = get_object_or_404(
            Enrollment,
            id=enrollment_id
        )

        existing_account = FeeAccount.objects.filter(
            enrollment=enrollment
        ).first()

        if existing_account:

            return redirect(
                'fee_account_detail',
                id=existing_account.id
            )

        form = FeeAccountForm(
            enrollment=enrollment
        )

    return render(

        request,

        'fees/fee_account_form.html',

        {
            'form': form,
            'enrollment': enrollment,
            'original_fee': enrollment.agreed_fee,
            'title': 'Configure Student Fee'
        }

    )


@login_required
def edit_fee_account(request, id):

    if request.user.role != 'admin':

        return HttpResponseForbidden()

    if request.method == 'POST':

        with transaction.atomic():

            fee_account = get_object_or_404(

                FeeAccount.objects.select_for_update(),

                id=id

            )

            previous_data = fee_account_snapshot(
                fee_account
            )

            form = FeeAccountForm(

                request.POST,

                instance=fee_account,

                enrollment=fee_account.enrollment

            )

            if form.is_valid():

                updated_account = form.save(commit=False)

                updated_data = fee_account_snapshot(
                    updated_account
                )

                if previous_data != updated_data:

                    updated_account.save()

                    create_fee_audit_log(

                        fee_account=updated_account,

                        action='updated',

                        user=request.user,

                        previous_data=previous_data,

                        updated_data=updated_data,

                        reason='Fee configuration updated'

                    )

                    messages.success(
                        request,
                        'Fee account updated successfully.'
                    )

                else:

                    messages.info(
                        request,
                        'No changes were made.'
                    )

                return redirect(
                    'fee_account_detail',
                    id=fee_account.id
                )

    else:

        fee_account = get_object_or_404(
            FeeAccount,
            id=id
        )

        form = FeeAccountForm(

            instance=fee_account,

            enrollment=fee_account.enrollment

        )

    return render(

        request,

        'fees/fee_account_form.html',

        {
            'form': form,
            'enrollment': fee_account.enrollment,
            'original_fee': fee_account.original_fee,
            'title': 'Edit Student Fee'
        }

    )


@login_required
def fee_account_detail(request, id):

    if request.user.role != 'admin':

        return HttpResponseForbidden()

    fee_account = get_object_or_404(

        FeeAccount.objects.select_related(

            'enrollment__student__user',

            'enrollment__course'

        ),

        id=id

    )

    return render(

        request,

        'fees/fee_account_detail.html',

        {
            'fee_account': fee_account
        }

    )