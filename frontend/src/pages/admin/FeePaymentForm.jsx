import { useState } from 'react'

import {
    Link,
    useParams,
    useNavigate,
} from 'react-router-dom'

import {
    useQuery,
    useMutation,
    useQueryClient,
} from '@tanstack/react-query'

import {
    ArrowLeft,
    CreditCard,
    Wallet,
    AlertCircle,
    LoaderCircle,
    ShieldCheck,
} from 'lucide-react'

import { toast } from 'sonner'

import {
    getFeePayments,
    recordFeePayment,
} from '../../api/fees'

import PageHeader from '../../components/common/PageHeader'
import LoadingState from '../../components/common/LoadingState'
import ErrorState from '../../components/common/ErrorState'


const formatCurrency = (amount) =>
    Number(amount || 0).toLocaleString('en-IN', {
        style: 'currency',
        currency: 'INR',
    })


const inputClass =
    'min-w-0 w-full min-h-11 rounded-lg border border-slate-300 px-4 py-3 text-base sm:text-sm outline-none focus:border-blue-500 disabled:bg-slate-100'


function PaymentFormContent({ data, id }) {

    const navigate = useNavigate()

    const queryClient = useQueryClient()

    const account = data.fee_account

    const [submissionToken] = useState(
        () => crypto.randomUUID()
    )

    const [form, setForm] = useState({

        amount: '',

        payment_date: data.today,

        payment_method: 'cash',

        transaction_reference: '',

        remarks: '',

    })

    const [errors, setErrors] = useState({})

    const [confirmed, setConfirmed] = useState(false)

    const balance = Number(account.balance_amount)

    const amount = Number(form.amount || 0)

    const remainingBalance = balance - amount

    const referenceRequired = [

        'upi',

        'bank_transfer',

        'cheque',

        'card',

    ].includes(form.payment_method)


    const validAmount = (

        Number.isFinite(amount)

        && amount > 0

        && amount <= balance

    )


    const mutation = useMutation({

        mutationFn: (payload) =>
            recordFeePayment(id, payload),

        onSuccess: async (response) => {

            toast.success(response.message)

            await Promise.all([

                queryClient.invalidateQueries({
                    queryKey: ['fee-account'],
                }),

                queryClient.invalidateQueries({
                    queryKey: ['fee-enrollments'],
                }),

                queryClient.invalidateQueries({
                    queryKey: ['fee-payments'],
                }),

                queryClient.invalidateQueries({
                    queryKey: ['fee-installments'],
                }),

                queryClient.invalidateQueries({
                    queryKey: ['fee-audit'],
                }),

                queryClient.invalidateQueries({
                    queryKey: ['fee-analytics'],
                }),
                queryClient.invalidateQueries({
    queryKey: ['pending-fees'],
}),

queryClient.invalidateQueries({
    queryKey: ['fee-tracking'],
}),

                queryClient.invalidateQueries({
                    queryKey: ['student-fees'],
                }),
                queryClient.invalidateQueries({
    queryKey: ['student-fee-detail'],
}),

                queryClient.invalidateQueries({
                    queryKey: ['dashboard'],
                }),

            ])

            navigate(
                `/admin/fees/accounts/${id}`,
                { replace: true }
            )

        },

        onError: (error) => {

            const response = error.response?.data

            const fieldErrors = {}

            if (response && typeof response === 'object') {

                Object.entries(response).forEach(
                    ([key, value]) => {

                        if (Array.isArray(value)) {

                            fieldErrors[key] = value.map(
                                (item) =>
                                    item.message || String(item)
                            ).join(' ')

                        }

                    }
                )

            }

            setErrors(fieldErrors)

            if (error.response?.status === 409) {

                queryClient.invalidateQueries({
                    queryKey: ['fee-payments'],
                })

                queryClient.invalidateQueries({
                    queryKey: ['fee-account'],
                })

            }

            toast.error(
                response?.message
                || response?.detail
                || 'Unable to confirm payment. Check payment history before trying again.'
            )

        },

    })


    function handleChange(e) {

        const { name, value } = e.target

        setForm((previous) => ({

            ...previous,

            [name]: value,

            ...(name === 'payment_method'
                ? { transaction_reference: '' }
                : {}),

        }))

        setErrors((previous) => ({

            ...previous,

            [name]: '',

        }))

        setConfirmed(false)

    }


    function handleFullPayment() {

        setForm((previous) => ({

            ...previous,

            amount: account.balance_amount,

        }))

        setConfirmed(false)

        setErrors((previous) => ({
            ...previous,
            amount: '',
        }))

    }


    function handleSubmit(e) {

        e.preventDefault()

        if (
            mutation.isPending
            || mutation.isSuccess
            || !data.can_record_payment
        ) {
            return
        }

        setErrors({})

        const validationErrors = {}

        if (!validAmount) {

            validationErrors.amount =
                'Enter an amount within the outstanding balance.'

        }

        if (
            referenceRequired
            && !form.transaction_reference.trim()
        ) {

            validationErrors.transaction_reference =
                'Transaction reference is required.'

        }

        if (!form.payment_date) {

            validationErrors.payment_date =
                'Payment date is required.'

        } else if (form.payment_date > data.today) {

            validationErrors.payment_date =
                'Future payment dates are not allowed.'

        } else if (
            form.payment_date < account.enrollment_date
        ) {

            validationErrors.payment_date =
                'Payment date cannot be before enrollment.'

        }

        if (!confirmed) {

            validationErrors.confirmation =
                'Confirm that the payment has been received.'

        }

        if (Object.keys(validationErrors).length > 0) {

            setErrors(validationErrors)

            return

        }

        mutation.mutate({

            submission_token: submissionToken,

            amount: form.amount,

            payment_date: form.payment_date,

            payment_method: form.payment_method,

            transaction_reference:
                form.transaction_reference.trim(),

            remarks: form.remarks.trim(),

        })

    }


    const disabled =
        mutation.isPending || mutation.isSuccess


    return (

        <div className="space-y-6">

            <PageHeader
                title="Record Payment"
                description={`${account.student_name || account.student_code} — ${account.course_name}`}
            >

                <Link
                    to={`/admin/fees/accounts/${id}`}
                    className="flex items-center gap-2 rounded-lg border bg-white px-4 py-2 text-sm"
                >

                    <ArrowLeft size={16} />

                    Back

                </Link>

            </PageHeader>


            {!data.can_record_payment ? (

                <div className="flex items-start gap-3 rounded-xl border border-amber-200 bg-amber-50 p-4 sm:p-5 text-amber-700">

                    <AlertCircle
                        size={22}
                        className="shrink-0"
                    />

                    <div>

                        <h3 className="font-semibold">

                            Payment Not Available

                        </h3>

                        <p className="mt-1 text-sm">

                            {balance <= 0

                                ? 'All student fees have been paid.'

                                : 'Complete the installment schedule before recording a payment.'}

                        </p>

                        {balance > 0 && (

                            <Link
                                to={`/admin/fees/accounts/${id}/installments`}
                                className="mt-3 inline-block text-sm font-medium underline"
                            >

                                Manage Installments

                            </Link>

                        )}

                    </div>

                </div>

            ) : (

                <div className="grid min-w-0 gap-4 sm:gap-6 xl:grid-cols-3">

                    {/* Payment Form */}

                    <form
                        onSubmit={handleSubmit}
                        className="space-y-5 rounded-xl border border-slate-200 bg-white p-4 sm:p-6 xl:col-span-2"
                    >

                        <div className="flex items-center gap-3 border-b pb-5">

                            <div className="rounded-xl bg-blue-100 p-3 text-blue-600">

                                <CreditCard size={24} />

                            </div>

                            <div>

                                <h2 className="font-semibold">

                                    Payment Information

                                </h2>

                                <p className="text-sm text-slate-500">

                                    Enter the received payment details.

                                </p>

                            </div>

                        </div>


                        {/* Payment Amount */}

                        <div>

                            <div className="mb-2 flex items-center justify-between">

                                <label className="text-sm font-medium">

                                    Payment Amount (₹) *

                                </label>

                                <button
                                    type="button"
                                    onClick={handleFullPayment}
                                    disabled={disabled}
                                    className="text-sm font-medium text-blue-600"
                                >

                                    Full Payment

                                </button>

                            </div>

                            <input
                                type="number"
                                name="amount"
                                min="0.01"
                                max={account.balance_amount}
                                step="0.01"
                                required
                                value={form.amount}
                                onChange={handleChange}
                                disabled={disabled}
                                placeholder="Enter payment amount"
                                className={inputClass}
                            />

                            <p className="mt-1 text-xs text-slate-500">

                                Maximum payable: {formatCurrency(balance)}

                            </p>

                            {errors.amount && (

                                <p className="mt-1 text-sm text-red-600">

                                    {errors.amount}

                                </p>

                            )}

                        </div>


                        {/* Payment Date */}

                        <div>

                            <label className="mb-2 block text-sm font-medium">

                                Payment Date *

                            </label>

                            <input
                                type="date"
                                name="payment_date"
                                min={account.enrollment_date}
                                max={data.today}
                                required
                                value={form.payment_date}
                                onChange={handleChange}
                                disabled={disabled}
                                className={inputClass}
                            />

                            {errors.payment_date && (

                                <p className="mt-1 text-sm text-red-600">

                                    {errors.payment_date}

                                </p>

                            )}

                        </div>


                        {/* Payment Method */}

                        <div>

                            <label className="mb-2 block text-sm font-medium">

                                Payment Method *

                            </label>

                            <select
                                name="payment_method"
                                value={form.payment_method}
                                onChange={handleChange}
                                disabled={disabled}
                                required
                                className={inputClass}
                            >

                                {data.payment_methods.map((method) => (

                                    <option
                                        key={method.value}
                                        value={method.value}
                                    >

                                        {method.label}

                                    </option>

                                ))}

                            </select>

                            {errors.payment_method && (

                                <p className="mt-1 text-sm text-red-600">

                                    {errors.payment_method}

                                </p>

                            )}

                        </div>


                        {/* Transaction Reference */}

                        <div>

                            <label className="mb-2 block text-sm font-medium">

                                Transaction Reference

                                {referenceRequired && ' *'}

                            </label>

                            <input
                                type="text"
                                name="transaction_reference"
                                maxLength={150}
                                value={form.transaction_reference}
                                onChange={handleChange}
                                required={referenceRequired}
                                disabled={disabled}
                                placeholder={
                                    form.payment_method === 'upi'
                                        ? 'Enter UPI transaction ID'
                                        : form.payment_method === 'bank_transfer'
                                            ? 'Enter bank transaction reference'
                                            : form.payment_method === 'cheque'
                                                ? 'Enter cheque number'
                                                : form.payment_method === 'card'
                                                    ? 'Enter card payment reference'
                                                    : 'Optional payment reference'
                                }
                                className={inputClass}
                            />

                            {errors.transaction_reference && (

                                <p className="mt-1 text-sm text-red-600">

                                    {errors.transaction_reference}

                                </p>

                            )}

                        </div>


                        {/* Remarks */}

                        <div>

                            <label className="mb-2 block text-sm font-medium">

                                Remarks

                            </label>

                            <textarea
                                name="remarks"
                                rows={3}
                                value={form.remarks}
                                onChange={handleChange}
                                disabled={disabled}
                                placeholder="Optional payment remarks"
                                className={inputClass}
                            />

                            {errors.remarks && (

                                <p className="mt-1 text-sm text-red-600">

                                    {errors.remarks}

                                </p>

                            )}

                        </div>


                        {/* Confirmation */}

                        <div className="rounded-xl border border-blue-200 bg-blue-50 p-4">

                            <label className="flex items-start gap-3 text-sm text-blue-800">

                                <input
                                    type="checkbox"
                                    checked={confirmed}
                                    onChange={(e) =>
                                        setConfirmed(e.target.checked)
                                    }
                                    disabled={disabled}
                                    className="mt-1 h-4 w-4"
                                />

                                <span>

                                    I confirm that this payment has been
                                    received and the entered details
                                    are correct.

                                </span>

                            </label>

                            {errors.confirmation && (

                                <p className="mt-2 text-sm text-red-600">

                                    {errors.confirmation}

                                </p>

                            )}

                        </div>


                        {errors.__all__ && (

                            <p className="rounded-lg bg-red-50 p-3 text-sm text-red-600">

                                {errors.__all__}

                            </p>

                        )}


                        {errors.submission_token && (

                            <p className="rounded-lg bg-red-50 p-3 text-sm text-red-600">

                                {errors.submission_token}

                            </p>

                        )}


                        {/* Form Buttons */}

                        <div className="flex flex-col gap-3 sm:flex-row sm:flex-wrap sm:justify-end border-t pt-5">

                            <Link
                                to={`/admin/fees/accounts/${id}`}
                                className="rounded-lg border px-5 py-2.5 text-sm"
                            >

                                Cancel

                            </Link>

                            <button
                                type="submit"
                                disabled={
                                    disabled
                                    || !validAmount
                                    || !confirmed
                                }
                                className="flex items-center gap-2 rounded-lg bg-green-600 px-5 py-2.5 text-sm font-medium text-white hover:bg-green-700 disabled:opacity-50"
                            >

                                {mutation.isPending

                                    ? <LoaderCircle
                                        size={18}
                                        className="animate-spin"
                                    />

                                    : <CreditCard size={18} />

                                }

                                {mutation.isPending
                                    ? 'Recording...'
                                    : 'Record Payment'}

                            </button>

                        </div>

                    </form>


                    {/* Payment Summary */}

                    <div className="h-fit space-y-5 rounded-xl border border-slate-200 bg-white p-4 sm:p-6">

                        <div className="flex items-center gap-2">

                            <Wallet
                                size={22}
                                className="text-blue-600"
                            />

                            <h2 className="text-lg font-semibold">

                                Payment Summary

                            </h2>

                        </div>

                        <div className="flex justify-between text-sm">

                            <span className="text-slate-500">

                                Total Payable

                            </span>

                            <span className="font-semibold">

                                {formatCurrency(account.total_fee)}

                            </span>

                        </div>

                        <div className="flex justify-between text-sm">

                            <span className="text-slate-500">

                                Already Paid

                            </span>

                            <span className="font-semibold text-green-600">

                                {formatCurrency(account.paid_amount)}

                            </span>

                        </div>

                        <div className="border-t pt-4">

                            <p className="text-sm text-slate-500">

                                Current Outstanding

                            </p>

                            <p className="mt-1 text-2xl font-bold text-amber-600">

                                {formatCurrency(balance)}

                            </p>

                        </div>

                        <div className="rounded-xl bg-green-50 p-4">

                            <p className="text-sm text-green-700">

                                Current Payment

                            </p>

                            <p className="mt-1 text-2xl font-bold text-green-700">

                                {formatCurrency(amount)}

                            </p>

                        </div>

                        <div className="border-t pt-4">

                            <p className="text-sm text-slate-500">

                                Balance After Payment

                            </p>

                            <p className="mt-1 text-2xl font-bold text-blue-600">

                                {validAmount || amount === 0

                                    ? formatCurrency(remainingBalance)

                                    : 'Invalid amount'}

                            </p>

                        </div>

                        <div className="flex items-start gap-2 rounded-lg bg-slate-50 p-3 text-xs text-slate-600">

                            <ShieldCheck
                                size={20}
                                className="shrink-0 text-green-600"
                            />

                            <p>

                                Payments are securely recorded with a
                                unique submission token, receipt number
                                and financial audit history.

                            </p>

                        </div>

                    </div>

                </div>

            )}

        </div>

    )

}


export default function FeePaymentForm() {

    const { id } = useParams()

    const {
        data,
        isLoading,
        isError,
        refetch,
    } = useQuery({

        queryKey: ['fee-payments', id],

        queryFn: () => getFeePayments(id),

        staleTime: 0,

    })


    if (isLoading) {

        return (

            <LoadingState message="Loading payment information..." />

        )

    }


    if (isError || !data) {

        return (

            <ErrorState
                message="Unable to load payment information."
                onRetry={refetch}
            />

        )

    }


    return (

        <PaymentFormContent
            key={id}
            data={data}
            id={id}
        />

    )

}