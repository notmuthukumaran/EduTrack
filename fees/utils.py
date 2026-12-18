from calendar import month_abbr
from datetime import timedelta
from decimal import Decimal
from django.db.models import Sum
from django.db.models.functions import ExtractMonth
from django.utils import timezone
from .models import FeeAccount, FeePayment, FeeAuditLog
from institute_settings.models import InstituteSettings

def fee_account_snapshot(fee_account):

    return {

        'enrollment_id': fee_account.enrollment_id,

        'original_fee': str(fee_account.original_fee),

        'discount': str(fee_account.discount),

        'discount_reason': fee_account.discount_reason,

        'total_fee': str(fee_account.total_fee),

        'paid_amount': str(fee_account.paid_amount),

        'balance_amount': str(fee_account.balance_amount),

        'remarks': fee_account.remarks,

    }


def create_fee_audit_log(
    fee_account,
    action,
    user,
    previous_data=None,
    updated_data=None,
    reason=''
):

    return FeeAuditLog.objects.create(

        fee_account=fee_account,

        action=action,

        performed_by=user,

        previous_data=previous_data or {},

        updated_data=updated_data or {},

        reason=reason

    )
def installment_snapshot(installment):

    return {

        'installment_number':
            installment.installment_number,

        'amount':
            str(installment.amount),

        'due_date':
            installment.due_date.isoformat(),

        'remarks':
            installment.remarks,

    }


def get_installment_summary(fee_account):

    scheduled_amount = fee_account.installments.aggregate(
        total=Sum('amount')
    )['total'] or Decimal('0.00')

    unscheduled_amount = (
        fee_account.total_fee - scheduled_amount
    )

    return {

        'scheduled_amount': scheduled_amount,

        'unscheduled_amount': unscheduled_amount,

        'schedule_complete': unscheduled_amount == 0,

    }
def payment_snapshot(payment):

    return {

        'receipt_number': payment.receipt_number,

        'amount': str(payment.amount),

        'payment_date': payment.payment_date.isoformat(),

        'payment_method': payment.payment_method,

        'transaction_reference': payment.transaction_reference,

        'status': payment.status,

        'received_by': payment.received_by_id,

        'remarks': payment.remarks,

        'cancelled_by': payment.cancelled_by_id,

        'cancellation_reason': payment.cancellation_reason,

        'cancelled_at': (
            payment.cancelled_at.isoformat()
            if payment.cancelled_at
            else None
        ),

    }
def flatten_audit_data(data, parent_key=''):

    result = {}

    for key, value in data.items():

        full_key = (
            f'{parent_key}.{key}'
            if parent_key
            else key
        )

        if isinstance(value, dict):

            result.update(
                flatten_audit_data(value, full_key)
            )

        else:

            result[full_key] = value

    return result


def normalize_audit_data(data):

    if not data:

        return {}

    if 'fee_account' in data or 'payment' in data:

        return flatten_audit_data(data)

    if 'original_fee' in data:

        return flatten_audit_data({
            'fee_account': data
        })

    return flatten_audit_data(data)


def format_audit_value(key, value):

    if value is None or value == '':

        return '-'

    money_fields = [
        'original_fee',
        'discount',
        'total_fee',
        'paid_amount',
        'balance_amount',
        'amount',
    ]

    field_name = key.split('.')[-1]

    if field_name in money_fields:

        try:

            return f'₹{Decimal(str(value)):,.2f}'

        except (ValueError, ArithmeticError):

            return str(value)

    if isinstance(value, bool):

        return 'Yes' if value else 'No'

    if field_name in ['status', 'payment_method']:

        return str(value).replace('_', ' ').title()

    return str(value)


def prepare_audit_rows(previous_data, updated_data):

    previous = normalize_audit_data(previous_data)

    updated = normalize_audit_data(updated_data)

    keys = list(
        dict.fromkeys([
            *previous.keys(),
            *updated.keys()
        ])
    )

    rows = []

    for key in keys:

        previous_value = format_audit_value(
            key,
            previous.get(key)
        )

        updated_value = format_audit_value(
            key,
            updated.get(key)
        )

        label = key.replace('.', ' - ')

        label = label.replace('_', ' ').title()

        rows.append({

            'label': label,

            'previous': previous_value,

            'updated': updated_value,

            'changed': previous_value != updated_value,

        })

    return rows
def get_installment_payment_details(fee_account):

    remaining_paid = fee_account.paid_amount

    today = timezone.localdate()

    installment_details = []

    installments = fee_account.installments.order_by(
        'due_date',
        'installment_number'
    )

    for installment in installments:

        paid_amount = min(
            remaining_paid,
            installment.amount
        )

        balance_amount = installment.amount - paid_amount

        remaining_paid -= paid_amount

        if balance_amount == 0:

            status = 'Paid'

        elif installment.due_date < today:

            status = 'Overdue'

        elif paid_amount > 0:

            status = 'Partially Paid'

        elif installment.due_date == today:

            status = 'Due Today'

        else:

            status = 'Upcoming'

        installment_details.append({

            'installment_number':
                installment.installment_number,

            'amount':
                installment.amount,

            'due_date':
                installment.due_date,

            'paid_amount':
                paid_amount,

            'balance_amount':
                balance_amount,

            'status':
                status,

        })

    return installment_details
def get_fee_due_summary(fee_account):

    today = timezone.localdate()

    upcoming_date = today + timedelta(days=7)

    installments = get_installment_payment_details(
        fee_account
    )

    overdue_amount = Decimal('0.00')
    due_today_amount = Decimal('0.00')
    upcoming_amount = Decimal('0.00')

    next_due_date = None

    overdue_count = 0

    for installment in installments:

        balance = installment['balance_amount']

        due_date = installment['due_date']

        if balance <= 0:
            continue

        if due_date < today:

            overdue_amount += balance

            overdue_count += 1

        elif due_date == today:

            due_today_amount += balance

        elif due_date <= upcoming_date:

            upcoming_amount += balance

        if next_due_date is None:

            next_due_date = due_date

        elif due_date < next_due_date:

            next_due_date = due_date

    if fee_account.balance_amount <= 0:

        status = 'Paid'

    elif overdue_amount > 0:

        status = 'Overdue'

    elif due_today_amount > 0:

        status = 'Due Today'

    elif upcoming_amount > 0:

        status = 'Upcoming'

    elif not installments:

        status = 'No Schedule'

    else:

        status = 'Pending'

    return {

        'overdue_amount': overdue_amount,

        'due_today_amount': due_today_amount,

        'upcoming_amount': upcoming_amount,

        'next_due_date': next_due_date,

        'overdue_count': overdue_count,

        'status': status,

    }
def get_fee_analytics(year, course_id=None):

    zero = Decimal('0.00')

    accounts = FeeAccount.objects.select_related(
        'enrollment__course'
    )

    if course_id:

        accounts = accounts.filter(
            enrollment__course_id=course_id
        )

    payments = FeePayment.objects.filter(
        fee_account__in=accounts,
        status='completed'
    )

    account_totals = accounts.aggregate(
        original=Sum('original_fee'),
        discount=Sum('discount')
    )

    total_original = account_totals['original'] or zero

    total_discount = account_totals['discount'] or zero

    total_payable = total_original - total_discount

    total_collected = payments.aggregate(
        total=Sum('amount')
    )['total'] or zero

    total_outstanding = total_payable - total_collected

    if total_payable > 0:

        collection_percentage = round(
            total_collected / total_payable * 100,
            2
        )

    else:

        collection_percentage = zero

    yearly_payments = payments.filter(
        payment_date__year=year
    )

    yearly_collection = yearly_payments.aggregate(
        total=Sum('amount')
    )['total'] or zero

    monthly_records = yearly_payments.annotate(

        month=ExtractMonth('payment_date')

    ).values('month').annotate(

        total=Sum('amount')

    ).order_by('month')

    monthly_totals = {

        record['month']: record['total']

        for record in monthly_records

    }

    monthly_report = []

    for month in range(1, 13):

        monthly_report.append({

            'month': month_abbr[month],

            'amount': monthly_totals.get(month, zero),

        })

    method_records = yearly_payments.values(

        'payment_method'

    ).annotate(

        total=Sum('amount')

    ).order_by('-total')

    method_choices = dict(
        FeePayment.PAYMENT_METHODS
    )

    payment_method_report = []

    for record in method_records:

        payment_method_report.append({

            'method': method_choices.get(
                record['payment_method'],
                record['payment_method']
            ),

            'amount': record['total'],

        })

    course_records = {}

    paid_accounts = payments.values(

        'fee_account_id'

    ).annotate(

        total=Sum('amount')

    )

    paid_totals = {

        record['fee_account_id']: record['total']

        for record in paid_accounts

    }

    for account in accounts:

        course = account.enrollment.course

        if course.id not in course_records:

            course_records[course.id] = {

                'course_code': course.course_code,

                'course_name': course.course_name,

                'account_count': 0,

                'original_fee': zero,

                'discount': zero,

                'payable': zero,

                'collected': zero,

                'outstanding': zero,

            }

        record = course_records[course.id]

        paid = paid_totals.get(account.id, zero)

        record['account_count'] += 1

        record['original_fee'] += account.original_fee

        record['discount'] += account.discount

        record['payable'] += account.total_fee

        record['collected'] += paid

        record['outstanding'] += account.total_fee - paid

    course_report = sorted(

        course_records.values(),

        key=lambda record: record['course_name']

    )

    return {

        'total_original': total_original,

        'total_discount': total_discount,

        'total_payable': total_payable,

        'total_collected': total_collected,

        'total_outstanding': total_outstanding,

        'collection_percentage': collection_percentage,

        'yearly_collection': yearly_collection,

        'monthly_report': monthly_report,

        'payment_method_report': payment_method_report,

        'course_report': course_report,

        'monthly_chart_labels': [

            record['month']
            for record in monthly_report

        ],

        'monthly_chart_values': [

            float(record['amount'])
            for record in monthly_report

        ],

        'method_chart_labels': [

            record['method']
            for record in payment_method_report

        ],

        'method_chart_values': [

            float(record['amount'])
            for record in payment_method_report

        ],

    }

def get_receipt_branding(request):
    config = InstituteSettings.get_settings()

    def image_url(field):
        return request.build_absolute_uri(field.url) if field else None

    return {
        'institute_name': config.institute_name,
        'logo': image_url(config.logo),
        'address': config.address,
        'phone': config.phone,
        'email': config.email,
        'website': config.website,
        'receipt_footer': config.receipt_footer,
        'upi_id': config.upi_id,
        'payment_qr': image_url(config.payment_qr),
        'payment_instructions': config.payment_instructions,
    }
