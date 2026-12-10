from django import forms
from decimal import Decimal
from .models import FeeAccount
from .models import FeeAccount, FeeInstallment
from django.utils import timezone
from .models import FeeAccount, FeeInstallment, FeePayment

class FeeAccountForm(forms.ModelForm):

    class Meta:

        model = FeeAccount

        fields = [
            'discount',
            'discount_reason',
            'remarks',
        ]

        widgets = {

            'discount': forms.NumberInput(
                attrs={
                    'min': '0',
                    'step': '0.01'
                }
            ),

            'discount_reason': forms.Textarea(
                attrs={'rows': 3}
            ),

            'remarks': forms.Textarea(
                attrs={'rows': 3}
            ),

        }

    def __init__(self, *args, enrollment=None, **kwargs):

        super().__init__(*args, **kwargs)

        self.enrollment = enrollment

        if self.instance.pk:

            self.original_fee = self.instance.original_fee

        else:

            self.original_fee = enrollment.agreed_fee

    def clean(self):

        cleaned_data = super().clean()

        discount = cleaned_data.get('discount')

        discount_reason = cleaned_data.get(
            'discount_reason', ''
        ).strip()

        if discount is None:

            return cleaned_data

        if discount < Decimal('0.00'):

            self.add_error(
                'discount',
                'Discount cannot be negative.'
            )

        if discount > self.original_fee:

            self.add_error(
                'discount',
                'Discount cannot exceed the original fee.'
            )

        if discount > 0 and not discount_reason:

            self.add_error(
                'discount_reason',
                'Please enter the reason for the discount.'
            )

        final_fee = self.original_fee - discount

        if self.instance.pk:

            if final_fee < self.instance.paid_amount:

                self.add_error(
                    'discount',
                    'Final fee cannot be less than the amount already paid.'
                )

            if self.instance.installments.exists():

                if discount != self.instance.discount:

                    self.add_error(
                        'discount',
                        'Revise the installment schedule before changing the discount.'
                    )

        return cleaned_data
class FeeInstallmentForm(forms.ModelForm):

    class Meta:

        model = FeeInstallment

        fields = [
            'installment_number',
            'amount',
            'due_date',
            'remarks',
        ]

        widgets = {

            'installment_number': forms.NumberInput(
                attrs={'min': '1'}
            ),

            'amount': forms.NumberInput(
                attrs={
                    'min': '0.01',
                    'step': '0.01'
                }
            ),

            'due_date': forms.DateInput(
                attrs={'type': 'date'},
                format='%Y-%m-%d'
            ),

            'remarks': forms.Textarea(
                attrs={'rows': 3}
            ),

        }

    def __init__(self, *args, fee_account=None, **kwargs):

        super().__init__(*args, **kwargs)

        self.fee_account = fee_account

    def clean(self):

        cleaned_data = super().clean()

        installment_number = cleaned_data.get(
            'installment_number'
        )

        amount = cleaned_data.get('amount')

        due_date = cleaned_data.get('due_date')

        installments = FeeInstallment.objects.filter(
            fee_account=self.fee_account
        )

        if self.instance.pk:

            installments = installments.exclude(
                pk=self.instance.pk
            )

        if installment_number is not None:

            if installments.filter(
                installment_number=installment_number
            ).exists():

                self.add_error(
                    'installment_number',
                    'This installment number already exists.'
                )

        if amount is not None:

            scheduled_amount = sum(
                installments.values_list(
                    'amount',
                    flat=True
                ),
                Decimal('0.00')
            )

            remaining_amount = (
                self.fee_account.total_fee -
                scheduled_amount
            )

            if amount > remaining_amount:

                self.add_error(
                    'amount',
                    f'Maximum allowed amount is ₹{remaining_amount}.'
                )

        if due_date:

            if due_date < self.fee_account.enrollment.enrollment_date:

                self.add_error(
                    'due_date',
                    'Due date cannot be before the enrollment date.'
                )

        if self.fee_account.payments.filter(
            status='completed'
        ).exists():

            self.add_error(
                None,
                'Installment changes are restricted after payments have been recorded.'
            )

        return cleaned_data
class FeePaymentForm(forms.ModelForm):
    submission_token = forms.UUIDField(
    widget=forms.HiddenInput()
)

    class Meta:

        model = FeePayment

        fields = [
            'amount',
            'payment_date',
            'payment_method',
            'transaction_reference',
            'remarks',
        ]

        widgets = {

            'amount': forms.NumberInput(
                attrs={
                    'min': '0.01',
                    'step': '0.01'
                }
            ),

            'payment_date': forms.DateInput(
                attrs={'type': 'date'},
                format='%Y-%m-%d'
            ),

            'remarks': forms.Textarea(
                attrs={'rows': 3}
            ),

        }

    def __init__(self, *args, fee_account=None, **kwargs):

        super().__init__(*args, **kwargs)

        self.fee_account = fee_account

    def clean(self):

        cleaned_data = super().clean()

        amount = cleaned_data.get('amount')

        payment_date = cleaned_data.get('payment_date')

        payment_method = cleaned_data.get('payment_method')

        transaction_reference = cleaned_data.get(
            'transaction_reference', ''
        ).strip()

        if amount is not None:

            if amount <= 0:

                self.add_error(
                    'amount',
                    'Payment amount must be greater than zero.'
                )

            elif amount > self.fee_account.balance_amount:

                self.add_error(
                    'amount',
                    f'Maximum payable amount is ₹{self.fee_account.balance_amount}.'
                )

        if payment_date:

            if payment_date > timezone.localdate():

                self.add_error(
                    'payment_date',
                    'Payment date cannot be in the future.'
                )

            elif payment_date < self.fee_account.enrollment.enrollment_date:

                self.add_error(
                    'payment_date',
                    'Payment date cannot be before enrollment.'
                )

        if payment_method in [
            'upi',
            'bank_transfer',
            'cheque',
            'card'
        ]:

            if not transaction_reference:

                self.add_error(
                    'transaction_reference',
                    'Transaction reference is required for this payment method.'
                )

        if transaction_reference:

            duplicate_payment = FeePayment.objects.filter(

                fee_account=self.fee_account,

                payment_method=payment_method,

                transaction_reference__iexact=transaction_reference,

                status='completed'

            ).exists()

            if duplicate_payment:

                self.add_error(
                    'transaction_reference',
                    'This transaction reference is already recorded for this fee account.'
                )

        cleaned_data['transaction_reference'] = (
            transaction_reference
        )

        return cleaned_data
class PaymentCancellationForm(forms.Form):

    reason = forms.CharField(

        label='Cancellation Reason',

        required=True,

        max_length=1000,

        widget=forms.Textarea(
            attrs={
                'rows': 4,
                'placeholder': 'Enter the reason for cancelling this payment'
            }
        )

    )

    def clean_reason(self):

        reason = self.cleaned_data['reason'].strip()

        if not reason:

            raise forms.ValidationError(
                'Cancellation reason is required.'
            )

        return reason