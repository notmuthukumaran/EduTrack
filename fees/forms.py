from django import forms
from decimal import Decimal
from .models import FeeAccount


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