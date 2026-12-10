import uuid
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden
from django.contrib import messages
from django.db.models import Q
from django.core.paginator import Paginator
from .utils import prepare_audit_rows
from courses.models import Enrollment
from decimal import Decimal
from django.db.models import Sum
from students.models import Student
from .models import FeeAccount
from .forms import FeeAccountForm
from .utils import fee_account_snapshot, create_fee_audit_log
from django.db.models import Max
from django.utils import timezone
from django.db import transaction, IntegrityError
from .models import FeeInstallment

from .forms import FeeInstallmentForm
from .models import FeePayment

from .forms import FeePaymentForm
from .utils import get_fee_due_summary
from .utils import get_installment_payment_details
from .utils import payment_snapshot
from .forms import PaymentCancellationForm
from .models import FeeAuditLog
import csv

from django.http import HttpResponse
from courses.models import Course
from .utils import get_fee_analytics
from django.views.decorators.cache import never_cache

from .utils import (
    installment_snapshot,
    get_installment_summary
)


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
@login_required
def installment_list(request, id):

    if request.user.role != 'admin':

        return HttpResponseForbidden()

    fee_account = get_object_or_404(
        FeeAccount,
        id=id
    )

    installments = fee_account.installments.all()

    summary = get_installment_summary(
        fee_account
    )

    context = {

        'fee_account': fee_account,

        'installments': installments,

        'today': timezone.localdate(),

        'payments_exist': fee_account.payments.filter(
            status='completed'
        ).exists(),

        **summary,

    }

    return render(

        request,

        'fees/installment_list.html',

        context

    )
@login_required
def add_installment(request, id):

    if request.user.role != 'admin':

        return HttpResponseForbidden()

    if request.method == 'POST':

        with transaction.atomic():

            fee_account = get_object_or_404(

                FeeAccount.objects.select_for_update(),

                id=id

            )

            form = FeeInstallmentForm(

                request.POST,

                fee_account=fee_account

            )

            if form.is_valid():

                installment = form.save(commit=False)

                installment.fee_account = fee_account

                installment.save()

                create_fee_audit_log(

                    fee_account=fee_account,

                    action='installment_added',

                    user=request.user,

                    updated_data=installment_snapshot(
                        installment
                    ),

                    reason='New installment configured'

                )

                messages.success(
                    request,
                    'Installment added successfully.'
                )

                return redirect(
                    'installment_list',
                    id=fee_account.id
                )

    else:

        fee_account = get_object_or_404(
            FeeAccount,
            id=id
        )

        if fee_account.payments.filter(
            status='completed'
        ).exists():

            messages.error(
                request,
                'Installment changes are restricted after payment.'
            )

            return redirect(
                'installment_list',
                id=id
            )

        summary = get_installment_summary(
            fee_account
        )

        if summary['unscheduled_amount'] <= 0:

            messages.warning(
                request,
                'The entire fee amount is already scheduled.'
            )

            return redirect(
                'installment_list',
                id=id
            )

        last_number = fee_account.installments.aggregate(
            maximum=Max('installment_number')
        )['maximum'] or 0

        form = FeeInstallmentForm(

            fee_account=fee_account,

            initial={

                'installment_number': last_number + 1,

                'amount': summary['unscheduled_amount'],

                'due_date': timezone.localdate(),

            }

        )

    return render(

        request,

        'fees/installment_form.html',

        {

            'form': form,

            'fee_account': fee_account,

            'title': 'Add Installment',

            **get_installment_summary(fee_account),

        }

    )
@login_required
def edit_installment(request, id):

    if request.user.role != 'admin':

        return HttpResponseForbidden()

    if request.method == 'POST':

        with transaction.atomic():

            existing_installment = get_object_or_404(
                FeeInstallment,
                id=id
            )

            fee_account = get_object_or_404(

                FeeAccount.objects.select_for_update(),

                id=existing_installment.fee_account_id

            )

            installment = get_object_or_404(

                FeeInstallment.objects.select_for_update(),

                id=id,

                fee_account=fee_account

            )

            previous_data = installment_snapshot(
                installment
            )

            form = FeeInstallmentForm(

                request.POST,

                instance=installment,

                fee_account=fee_account

            )

            if form.is_valid():

                updated_installment = form.save(
                    commit=False
                )

                updated_data = installment_snapshot(
                    updated_installment
                )

                if previous_data != updated_data:

                    updated_installment.save()

                    create_fee_audit_log(

                        fee_account=fee_account,

                        action='installment_updated',

                        user=request.user,

                        previous_data=previous_data,

                        updated_data=updated_data,

                        reason='Installment schedule updated'

                    )

                    messages.success(
                        request,
                        'Installment updated successfully.'
                    )

                else:

                    messages.info(
                        request,
                        'No changes were made.'
                    )

                return redirect(
                    'installment_list',
                    id=fee_account.id
                )

    else:

        installment = get_object_or_404(
            FeeInstallment,
            id=id
        )

        fee_account = installment.fee_account

        if fee_account.payments.filter(
            status='completed'
        ).exists():

            messages.error(
                request,
                'Installment changes are restricted after payment.'
            )

            return redirect(
                'installment_list',
                id=fee_account.id
            )

        form = FeeInstallmentForm(

            instance=installment,

            fee_account=fee_account

        )

    return render(

        request,

        'fees/installment_form.html',

        {

            'form': form,

            'fee_account': fee_account,

            'title': 'Edit Installment',

            **get_installment_summary(fee_account),

        }

    )
@login_required
@never_cache
def record_payment(request, id):

    if request.user.role != 'admin':

        return HttpResponseForbidden()

    if request.method == 'POST':

        with transaction.atomic():

            fee_account = get_object_or_404(

                FeeAccount.objects.select_for_update(),

                id=id

            )

            try:

                submission_token = uuid.UUID(
                    request.POST.get('submission_token', '')
                )

            except (ValueError, TypeError, AttributeError):

                messages.error(
                    request,
                    'Invalid payment submission. Please try again.'
                )

                return redirect('record_payment', id=id)

            if FeePayment.objects.filter(
                submission_token=submission_token
            ).exists():

                messages.warning(
                    request,
                    'This payment submission has already been processed.'
                )

                return redirect('payment_history', id=id)

            if fee_account.balance_amount <= 0:

                messages.error(
                    request,
                    'No outstanding fees available.'
                )

                return redirect('payment_history', id=id)

            if fee_account.installments.exists():

                summary = get_installment_summary(
                    fee_account
                )

                if not summary['schedule_complete']:

                    messages.error(
                        request,
                        'Complete the installment schedule before recording payments.'
                    )

                    return redirect(
                        'installment_list',
                        id=id
                    )

            form = FeePaymentForm(

                request.POST,

                fee_account=fee_account

            )

            if form.is_valid():

                previous_data = fee_account_snapshot(
                    fee_account
                )

                payment = form.save(commit=False)

                payment.fee_account = fee_account

                payment.received_by = request.user

                payment.status = 'completed'

                payment.submission_token = submission_token

                try:

                    with transaction.atomic():

                        payment.save()

                except IntegrityError:

                    if FeePayment.objects.filter(
                        submission_token=submission_token
                    ).exists():

                        messages.warning(
                            request,
                            'This payment has already been recorded.'
                        )

                        return redirect(
                            'payment_history',
                            id=id
                        )

                    raise

                create_fee_audit_log(

                    fee_account=fee_account,

                    action='payment_added',

                    user=request.user,

                    previous_data=previous_data,

                    updated_data={

                        'payment': payment_snapshot(payment),

                        'fee_account': fee_account_snapshot(
                            fee_account
                        ),

                    },

                    reason='Student fee payment recorded'

                )

                messages.success(
                    request,
                    'Payment recorded successfully.'
                )

                return redirect(
                    'payment_history',
                    id=id
                )

    else:

        fee_account = get_object_or_404(
            FeeAccount,
            id=id
        )

        if fee_account.balance_amount <= 0:

            messages.warning(
                request,
                'No outstanding fees available.'
            )

            return redirect('payment_history', id=id)

        if fee_account.installments.exists():

            summary = get_installment_summary(
                fee_account
            )

            if not summary['schedule_complete']:

                messages.error(
                    request,
                    'Complete the installment schedule before recording payments.'
                )

                return redirect(
                    'installment_list',
                    id=id
                )

        form = FeePaymentForm(

            fee_account=fee_account,

            initial={

                'payment_date': timezone.localdate(),

                'payment_method': 'cash',

                'submission_token': uuid.uuid4(),

            }

        )

    context = {

        'fee_account': fee_account,

        'form': form,

    }

    return render(

        request,

        'fees/payment_form.html',

        context

    )
@login_required
@never_cache
def payment_history(request, id):

    if request.user.role != 'admin':

        return HttpResponseForbidden()

    fee_account = get_object_or_404(

        FeeAccount.objects.select_related(

            'enrollment__student__user',

            'enrollment__course'

        ),

        id=id

    )

    payments = fee_account.payments.select_related(

        'received_by',

        'cancelled_by'

    ).all()

    payment_method = request.GET.get(
        'payment_method', ''
    )

    payment_status = request.GET.get(
        'payment_status', ''
    )

    if payment_method:

        payments = payments.filter(
            payment_method=payment_method
        )

    if payment_status:

        payments = payments.filter(
            status=payment_status
        )

    payments = payments.order_by(
        '-payment_date',
        '-created_at',
        '-id'
    )

    paginator = Paginator(payments, 10)

    page_obj = paginator.get_page(
        request.GET.get('page')
    )

    context = {

        'fee_account': fee_account,

        'page_obj': page_obj,

        'payment_method': payment_method,

        'payment_status': payment_status,

        'payment_methods': FeePayment.PAYMENT_METHODS,

        'payment_statuses': FeePayment.STATUS_CHOICES,

    }

    return render(

        request,

        'fees/payment_history.html',

        context

    )
@login_required
@never_cache
def cancel_payment(request, id):

    if request.user.role != 'admin':

        return HttpResponseForbidden()

    if request.method == 'POST':

        with transaction.atomic():

            existing_payment = get_object_or_404(
                FeePayment,
                id=id
            )

            fee_account = get_object_or_404(

                FeeAccount.objects.select_for_update(),

                id=existing_payment.fee_account_id

            )

            payment = get_object_or_404(

                FeePayment.objects.select_for_update(),

                id=id,

                fee_account=fee_account

            )

            if payment.status != 'completed':

                messages.warning(
                    request,
                    'This payment is already cancelled.'
                )

                return redirect(
                    'payment_history',
                    id=fee_account.id
                )

            form = PaymentCancellationForm(
                request.POST
            )

            if form.is_valid():

                previous_data = {

                    'payment': payment_snapshot(payment),

                    'fee_account': fee_account_snapshot(
                        fee_account
                    ),

                }

                payment.status = 'cancelled'

                payment.cancelled_by = request.user

                payment.cancelled_at = timezone.now()

                payment.cancellation_reason = (
                    form.cleaned_data['reason']
                )

                payment.save(
                    update_fields=[
                        'status',
                        'cancelled_by',
                        'cancelled_at',
                        'cancellation_reason'
                    ]
                )

                updated_data = {

                    'payment': payment_snapshot(payment),

                    'fee_account': fee_account_snapshot(
                        fee_account
                    ),

                }

                create_fee_audit_log(

                    fee_account=fee_account,

                    action='payment_cancelled',

                    user=request.user,

                    previous_data=previous_data,

                    updated_data=updated_data,

                    reason=payment.cancellation_reason

                )

                messages.success(
                    request,
                    'Payment cancelled successfully. Fee balance updated.'
                )

                return redirect(
                    'payment_history',
                    id=fee_account.id
                )

    else:

        payment = get_object_or_404(
            FeePayment,
            id=id
        )

        fee_account = payment.fee_account

        if payment.status != 'completed':

            messages.warning(
                request,
                'This payment is already cancelled.'
            )

            return redirect(
                'payment_history',
                id=fee_account.id
            )

        form = PaymentCancellationForm()

    return render(
        request,
        'fees/cancel_payment.html',
        {
            'form': form,
            'payment': payment,
            'fee_account': fee_account,
            'balance_after_cancellation': (
                fee_account.balance_amount + payment.amount
            ),
        }
    )


@login_required
@never_cache
def fee_audit_history(request, id):

    if request.user.role != 'admin':

        return HttpResponseForbidden()

    fee_account = get_object_or_404(
        FeeAccount,
        id=id
    )

    selected_action = request.GET.get(
        'action', ''
    )

    audit_logs = fee_account.audit_logs.select_related(
        'performed_by'
    ).all()

    if selected_action:

        audit_logs = audit_logs.filter(
            action=selected_action
        )

    audit_logs = audit_logs.order_by(
        '-created_at',
        '-id'
    )

    paginator = Paginator(audit_logs, 10)

    page_obj = paginator.get_page(
        request.GET.get('page')
    )

    for log in page_obj:

        log.formatted_rows = prepare_audit_rows(

            log.previous_data,

            log.updated_data

        )

    context = {

        'fee_account': fee_account,

        'page_obj': page_obj,

        'selected_action': selected_action,

        'action_choices': FeeAuditLog.ACTION_CHOICES,

    }

    return render(

        request,

        'fees/fee_audit_history.html',

        context

    )
@login_required
@never_cache
def fee_receipt(request, id):

    payments = FeePayment.objects.select_related(

        'fee_account__enrollment__student__user',

        'fee_account__enrollment__course',

        'received_by',

        'cancelled_by'

    )

    if request.user.role == 'admin':

        payment = get_object_or_404(

            payments,

            id=id

        )

    elif request.user.role == 'student':

        payment = get_object_or_404(

            payments,

            id=id,

            fee_account__enrollment__student__user=request.user,

            fee_account__enrollment__student__status='active'

        )

    else:

        return HttpResponseForbidden()

    context = {

        'payment': payment,

        'fee_account': payment.fee_account,

        'student': payment.fee_account.enrollment.student,

        'course': payment.fee_account.enrollment.course,

        'institute_name': 'EduTrack',

    }

    return render(

        request,

        'fees/fee_receipt.html',

        context

    )
@login_required
@never_cache
def student_fees(request):

    if request.user.role != 'student':

        return HttpResponseForbidden()

    student = get_object_or_404(
        Student,
        user=request.user,
        status='active'
    )

    fee_accounts = FeeAccount.objects.filter(

        enrollment__student=student

    ).select_related(

        'enrollment__course'

    ).order_by('-created_at')

    total_fee = Decimal('0.00')

    total_paid = Decimal('0.00')

    total_balance = Decimal('0.00')

    for account in fee_accounts:

        total_fee += account.total_fee

        total_paid += account.paid_amount

        total_balance += account.balance_amount

    context = {

        'student': student,

        'fee_accounts': fee_accounts,

        'total_fee': total_fee,

        'total_paid': total_paid,

        'total_balance': total_balance,

    }

    return render(

        request,

        'fees/student_fees.html',

        context

    )
@login_required
@never_cache
def student_fee_detail(request, id):

    if request.user.role != 'student':

        return HttpResponseForbidden()

    student = get_object_or_404(

        Student,

        user=request.user,

        status='active'

    )

    fee_account = get_object_or_404(

        FeeAccount.objects.select_related(

            'enrollment__course',

            'enrollment__student__user'

        ),

        id=id,

        enrollment__student=student

    )

    installments = get_installment_payment_details(
        fee_account
    )

    payments = fee_account.payments.order_by(

        '-payment_date',

        '-created_at',

        '-id'

    )

    paginator = Paginator(payments, 10)

    page_obj = paginator.get_page(
        request.GET.get('page')
    )

    if fee_account.total_fee > 0:

        payment_percentage = round(

            fee_account.paid_amount /
            fee_account.total_fee * 100,

            2

        )

    else:

        payment_percentage = 100

    context = {

        'student': student,

        'fee_account': fee_account,

        'installments': installments,

        'page_obj': page_obj,

        'payment_percentage': payment_percentage,

    }

    return render(

        request,

        'fees/student_fee_detail.html',

        context

    )
@login_required
@never_cache
def pending_fees(request):

    if request.user.role != 'admin':

        return HttpResponseForbidden()

    search = request.GET.get('search', '').strip()

    selected_status = request.GET.get('status', '')

    fee_accounts = FeeAccount.objects.select_related(

        'enrollment__student__user',

        'enrollment__course'

    ).order_by(

        'enrollment__student__student_id',

        'id'

    )

    if search:

        fee_accounts = fee_accounts.filter(

            Q(enrollment__student__student_id__icontains=search) |

            Q(enrollment__student__user__first_name__icontains=search) |

            Q(enrollment__student__user__last_name__icontains=search) |

            Q(enrollment__course__course_name__icontains=search)

        )

    records = []

    total_pending = Decimal('0.00')

    total_overdue = Decimal('0.00')

    total_due_today = Decimal('0.00')

    total_upcoming = Decimal('0.00')

    pending_students = set()

    overdue_students = set()

    for account in fee_accounts:

        if account.balance_amount <= 0:

            continue

        due_summary = get_fee_due_summary(account)

        total_pending += account.balance_amount

        total_overdue += due_summary['overdue_amount']

        total_due_today += due_summary['due_today_amount']

        total_upcoming += due_summary['upcoming_amount']

        pending_students.add(
            account.enrollment.student_id
        )

        if due_summary['overdue_amount'] > 0:

            overdue_students.add(
                account.enrollment.student_id
            )

        record = {

            'account': account,

            'due_summary': due_summary,

        }

        if selected_status == 'Overdue':

            if due_summary['overdue_amount'] <= 0:
                continue

        elif selected_status == 'Due Today':

            if due_summary['due_today_amount'] <= 0:
                continue

        elif selected_status == 'Upcoming':

            if due_summary['upcoming_amount'] <= 0:
                continue

        elif selected_status:

            if due_summary['status'] != selected_status:
                continue

        records.append(record)

    records.sort(

        key=lambda record: (

            -record['due_summary']['overdue_amount'],

            -record['due_summary']['due_today_amount'],

            -record['account'].balance_amount

        )

    )

    paginator = Paginator(records, 10)

    page_obj = paginator.get_page(
        request.GET.get('page')
    )

    context = {

        'page_obj': page_obj,

        'search': search,

        'selected_status': selected_status,

        'total_pending': total_pending,

        'total_overdue': total_overdue,

        'total_due_today': total_due_today,

        'total_upcoming': total_upcoming,

        'pending_students_count': len(pending_students),

        'overdue_students_count': len(overdue_students),

        'today': timezone.localdate(),

    }

    return render(

        request,

        'fees/pending_fees.html',

        context

    )
@login_required
@never_cache
def admin_installment_tracking(request, id):

    if request.user.role != 'admin':

        return HttpResponseForbidden()

    fee_account = get_object_or_404(

        FeeAccount.objects.select_related(

            'enrollment__student__user',

            'enrollment__course'

        ),

        id=id

    )

    installments = get_installment_payment_details(
        fee_account
    )

    due_summary = get_fee_due_summary(
        fee_account
    )

    context = {

        'fee_account': fee_account,

        'installments': installments,

        'due_summary': due_summary,

    }

    return render(

        request,

        'fees/admin_installment_tracking.html',

        context

    )
def get_analytics_filters(request):

    current_year = timezone.localdate().year

    try:

        selected_year = int(
            request.GET.get('year', current_year)
        )

    except (ValueError, TypeError):

        selected_year = current_year

    if selected_year < 1900 or selected_year > current_year:

        selected_year = current_year

    course_id = request.GET.get('course', '')

    if course_id:

        try:

            course_id = int(course_id)

        except (ValueError, TypeError):

            course_id = None

        if course_id and not Course.objects.filter(
            id=course_id
        ).exists():

            course_id = None

    else:

        course_id = None

    return selected_year, course_id


@login_required
@never_cache
def fee_analytics(request):

    if request.user.role != 'admin':

        return HttpResponseForbidden()

    selected_year, course_id = get_analytics_filters(
        request
    )

    analytics = get_fee_analytics(
        selected_year,
        course_id
    )

    current_year = timezone.localdate().year

    earliest_payment = FeePayment.objects.order_by(
        'payment_date'
    ).first()

    earliest_year = (

        earliest_payment.payment_date.year

        if earliest_payment

        else current_year

    )

    years = range(
        current_year,
        min(earliest_year, selected_year) - 1,
        -1
    )

    context = {

        **analytics,

        'selected_year': selected_year,

        'selected_course': course_id,

        'years': years,

        'courses': Course.objects.order_by(
            'course_name'
        ),

        'today': timezone.localdate(),

    }

    return render(

        request,

        'fees/fee_analytics.html',

        context

    )
def safe_csv_text(value):

    value = str(value)

    if value.lstrip().startswith(
        ('=', '+', '-', '@')
    ) or value.startswith(('\t', '\r', '\n')):

        return "'" + value

    return value


@login_required
@never_cache
def export_fee_analytics(request):

    if request.user.role != 'admin':

        return HttpResponseForbidden()

    selected_year, course_id = get_analytics_filters(
        request
    )

    analytics = get_fee_analytics(
        selected_year,
        course_id
    )

    response = HttpResponse(
        content_type='text/csv; charset=utf-8'
    )

    response['Content-Disposition'] = (

        f'attachment; filename="fee_report_{selected_year}.csv"'

    )

    response.write('\ufeff')

    writer = csv.writer(response)

    writer.writerow([
        'EduTrack - Financial Report'
    ])

    writer.writerow([
        'Report Year',
        selected_year
    ])

    writer.writerow([
        'Generated Date',
        timezone.localdate()
    ])

    writer.writerow([])

    writer.writerow([
        'Overall Fee Summary - All Time'
    ])

    writer.writerow([
        'Original Fee',
        analytics['total_original']
    ])

    writer.writerow([
        'Total Discount',
        analytics['total_discount']
    ])

    writer.writerow([
        'Total Payable',
        analytics['total_payable']
    ])

    writer.writerow([
        'Total Collected',
        analytics['total_collected']
    ])

    writer.writerow([
        'Outstanding Balance',
        analytics['total_outstanding']
    ])

    writer.writerow([
        'Collection Percentage',
        analytics['collection_percentage']
    ])

    writer.writerow([])

    writer.writerow([
        'Selected Year Collection',
        analytics['yearly_collection']
    ])

    writer.writerow([])

    writer.writerow([
        'Monthly Collection Report'
    ])

    writer.writerow([
        'Month',
        'Amount Collected'
    ])

    for record in analytics['monthly_report']:

        writer.writerow([

            record['month'],

            record['amount']

        ])

    writer.writerow([])

    writer.writerow([
        'Payment Method Report'
    ])

    writer.writerow([
        'Payment Method',
        'Amount'
    ])

    for record in analytics['payment_method_report']:

        writer.writerow([

            record['method'],

            record['amount']

        ])

    writer.writerow([])

    writer.writerow([
        'Course-wise Financial Report - All Time'
    ])

    writer.writerow([

        'Course Code',

        'Course Name',

        'Fee Accounts',

        'Original Fee',

        'Discount',

        'Payable Fee',

        'Collected Amount',

        'Outstanding Balance'

    ])

    for record in analytics['course_report']:

        writer.writerow([

            safe_csv_text(record['course_code']),

            safe_csv_text(record['course_name']),

            record['account_count'],

            record['original_fee'],

            record['discount'],

            record['payable'],

            record['collected'],

            record['outstanding']

        ])

    return response