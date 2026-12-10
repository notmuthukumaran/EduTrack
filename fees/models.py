import uuid

from decimal import Decimal

from django.db import models
from django.db.models import Sum, Q, F
from django.conf import settings
from django.utils import timezone
from django.core.validators import MinValueValidator

from courses.models import Enrollment


def generate_receipt_number():

    return f"EDU-{uuid.uuid4().hex.upper()}"


class FeeAccount(models.Model):

    enrollment = models.OneToOneField(
        Enrollment,
        on_delete=models.PROTECT,
        related_name='fee_account'
    )

    original_fee = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.00'))]
    )

    discount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=Decimal('0.00'),
        validators=[MinValueValidator(Decimal('0.00'))]
    )

    discount_reason = models.TextField(
        blank=True
    )

    remarks = models.TextField(
        blank=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    @property
    def total_fee(self):

        return self.original_fee - self.discount

    @property
    def paid_amount(self):

        return self.payments.filter(
            status='completed'
        ).aggregate(
            total=Sum('amount')
        )['total'] or Decimal('0.00')

    @property
    def balance_amount(self):

        return self.total_fee - self.paid_amount

    @property
    def payment_status(self):

        paid = self.paid_amount

        if paid >= self.total_fee:

            return 'Paid'

        if paid > 0:

            return 'Partially Paid'

        return 'Unpaid'

    class Meta:

        constraints = [

            models.CheckConstraint(
                condition=Q(original_fee__gte=0),
                name='valid_original_fee'
            ),

            models.CheckConstraint(
                condition=Q(discount__gte=0),
                name='valid_fee_discount'
            ),

            models.CheckConstraint(
                condition=Q(discount__lte=F('original_fee')),
                name='discount_within_original_fee'
            ),

        ]

    def __str__(self):

        return str(self.enrollment)


class FeeInstallment(models.Model):

    fee_account = models.ForeignKey(
        FeeAccount,
        on_delete=models.PROTECT,
        related_name='installments'
    )

    installment_number = models.PositiveIntegerField(
        validators=[MinValueValidator(1)]
    )

    amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.01'))]
    )

    due_date = models.DateField()

    remarks = models.TextField(
        blank=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    class Meta:

        ordering = [
            'due_date',
            'installment_number'
        ]

        constraints = [

            models.UniqueConstraint(
                fields=[
                    'fee_account',
                    'installment_number'
                ],
                name='unique_fee_installment'
            ),

            models.CheckConstraint(
                condition=Q(amount__gt=0),
                name='positive_installment_amount'
            ),

            models.CheckConstraint(
                condition=Q(installment_number__gte=1),
                name='valid_installment_number'
            ),

        ]

    def __str__(self):

        return (
            f"{self.fee_account} - "
            f"Installment {self.installment_number}"
        )


class FeePayment(models.Model):

    submission_token = models.UUIDField(
    unique=True,
    default=uuid.uuid4,
    editable=False
)

    PAYMENT_METHODS = (

        ('cash', 'Cash'),

        ('upi', 'UPI'),

        ('bank_transfer', 'Bank Transfer'),

        ('cheque', 'Cheque'),

        ('card', 'Card'),

        ('other', 'Other'),

    )

    STATUS_CHOICES = (

        ('completed', 'Completed'),

        ('cancelled', 'Cancelled'),

    )

    fee_account = models.ForeignKey(
        FeeAccount,
        on_delete=models.PROTECT,
        related_name='payments'
    )

    receipt_number = models.CharField(
        max_length=50,
        unique=True,
        default=generate_receipt_number,
        editable=False
    )

    amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.01'))]
    )

    payment_date = models.DateField(
        default=timezone.localdate
    )

    payment_method = models.CharField(
        max_length=20,
        choices=PAYMENT_METHODS
    )

    transaction_reference = models.CharField(
        max_length=150,
        blank=True
    )

    status = models.CharField(
        max_length=15,
        choices=STATUS_CHOICES,
        default='completed'
    )

    received_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='received_fee_payments'
    )

    remarks = models.TextField(
        blank=True
    )

    cancelled_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='cancelled_fee_payments',
        null=True,
        blank=True
    )

    cancellation_reason = models.TextField(
        blank=True
    )

    cancelled_at = models.DateTimeField(
        null=True,
        blank=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    class Meta:

        ordering = [
            '-payment_date',
            '-created_at'
        ]

        constraints = [

            models.CheckConstraint(
                condition=Q(amount__gt=0),
                name='positive_fee_payment'
            ),

            models.CheckConstraint(
                condition=(
                    Q(
                        status='completed',
                        cancelled_at__isnull=True,
                        cancelled_by__isnull=True,
                        cancellation_reason=''
                    )
                    |
                    (
                        Q(
                            status='cancelled',
                            cancelled_at__isnull=False,
                            cancelled_by__isnull=False
                        )
                        &
                        ~Q(cancellation_reason='')
                    )
                ),
                name='valid_fee_payment_cancellation'
            ),

        ]

    def __str__(self):

        return self.receipt_number


class FeeAuditLog(models.Model):

    ACTION_CHOICES = (

        ('created', 'Fee Account Created'),

        ('updated', 'Fee Account Updated'),

        ('installment_added', 'Installment Added'),

        ('installment_updated', 'Installment Updated'),

        ('payment_added', 'Payment Added'),

        ('payment_cancelled', 'Payment Cancelled'),

    )

    fee_account = models.ForeignKey(
        FeeAccount,
        on_delete=models.PROTECT,
        related_name='audit_logs'
    )

    action = models.CharField(
        max_length=30,
        choices=ACTION_CHOICES
    )

    performed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='fee_audit_logs'
    )

    previous_data = models.JSONField(
        default=dict,
        blank=True
    )

    updated_data = models.JSONField(
        default=dict,
        blank=True
    )

    reason = models.TextField(
        blank=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    class Meta:

        ordering = ['-created_at']

    def __str__(self):

        return (
            f"{self.fee_account} - "
            f"{self.get_action_display()}"
        )