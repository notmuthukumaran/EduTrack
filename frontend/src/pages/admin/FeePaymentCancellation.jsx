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
    AlertTriangle,
    Ban,
    Receipt,
    LoaderCircle,
    ShieldCheck,
} from 'lucide-react'

import { toast } from 'sonner'

import {
    getPaymentCancellation,
    cancelFeePayment,
} from '../../api/fees'

import PageHeader from '../../components/common/PageHeader'
import LoadingState from '../../components/common/LoadingState'
import ErrorState from '../../components/common/ErrorState'


const formatCurrency = (amount) =>
    Number(amount || 0).toLocaleString('en-IN', {
        style: 'currency',
        currency: 'INR',
    })


function CancellationForm({ data, paymentId }) {

    const navigate = useNavigate()

    const queryClient = useQueryClient()

    const payment = data.payment

    const account = data.fee_account

    const [reason, setReason] = useState('')

    const [confirmed, setConfirmed] = useState(false)

    const [errorMessage, setErrorMessage] = useState('')


    const historyPath =
        `/admin/fees/accounts/${account.id}/payments`


    const mutation = useMutation({

        mutationFn: (payload) =>
            cancelFeePayment(paymentId, payload),

        onSuccess: async (response) => {

            toast.success(
                response.message || 'Payment cancelled successfully.'
            )

            const queryKeys = [

                'fee-account',

                'fee-enrollments',

                'fee-payments',

                'fee-installments',

                'fee-audit',

                'fee-analytics',

                'pending-fees',

                'fee-tracking',

                'fee-receipt',

                'payment-cancellation',

                'student-fees',

                'student-fee-detail',

                'dashboard',

            ]

            await Promise.all(

                queryKeys.map((key) =>

                    queryClient.invalidateQueries({
                        queryKey: [key],
                    })

                )

            )

            navigate(historyPath, {
                replace: true,
            })

        },

        onError: (error) => {

            const response = error.response?.data

            const fieldErrors = response?.reason

            const message = Array.isArray(fieldErrors)

                ? fieldErrors.map(
                    (item) => item.message || String(item)
                ).join(' ')

                : response?.message
                    || response?.detail
                    || 'Unable to cancel payment. Refresh payment history and check its status.'

            setErrorMessage(message)

            toast.error(message)

            queryClient.invalidateQueries({
                queryKey: ['payment-cancellation', paymentId],
            })

            queryClient.invalidateQueries({
                queryKey: ['fee-payments'],
            })

            queryClient.invalidateQueries({
                queryKey: ['fee-account'],
            })
            

        },

    })


    function handleSubmit(e) {

        e.preventDefault()

        if (
            mutation.isPending
            || mutation.isSuccess
            || !data.can_cancel
        ) {
            return
        }

        setErrorMessage('')

        if (!reason.trim()) {

            setErrorMessage(
                'Cancellation reason is required.'
            )

            return

        }

        if (reason.trim().length > 1000) {

            setErrorMessage(
                'Cancellation reason cannot exceed 1000 characters.'
            )

            return

        }

        if (!confirmed) {

            setErrorMessage(
                'Please confirm the payment cancellation.'
            )

            return

        }

        mutation.mutate({

            reason: reason.trim(),

        })

    }


    const disabled =
        mutation.isPending || mutation.isSuccess


    return (

        <div className="space-y-6">

            <PageHeader
                title="Cancel Payment"
                description={`${account.student_name || account.student_code} — ${account.course_name}`}
            >

                <Link
                    to={historyPath}
                    className="flex items-center gap-2 rounded-lg border bg-white px-4 py-2 text-sm"
                >

                    <ArrowLeft size={16} />

                    Payment History

                </Link>

            </PageHeader>


            {/* Cancellation Warning */}

            <div className="flex items-start gap-3 rounded-xl border border-red-200 bg-red-50 p-5 text-red-700">

                <AlertTriangle
                    size={24}
                    className="shrink-0"
                />

                <div>

                    <h2 className="font-semibold">

                        Payment Cancellation Warning

                    </h2>

                    <p className="mt-2 text-sm">

                        Cancelling this payment will remove its
                        amount from the total fees collected and
                        increase the outstanding balance.

                    </p>

                    <p className="mt-2 text-sm">

                        The original payment record will remain
                        available for financial auditing.

                    </p>

                    <p className="mt-2 text-sm font-medium">

                        This action does not automatically refund
                        money to the student.

                    </p>

                </div>

            </div>


            <div className="grid gap-6 xl:grid-cols-3">


                {/* Payment Information */}

                <div className="space-y-5 xl:col-span-2">

                    <div className="rounded-xl border border-slate-200 bg-white p-6">

                        <div className="mb-5 flex items-center gap-3 border-b pb-4">

                            <div className="rounded-lg bg-blue-100 p-3 text-blue-600">

                                <Receipt size={24} />

                            </div>

                            <h2 className="font-semibold">

                                Original Payment Details

                            </h2>

                        </div>


                        <div className="grid gap-5 sm:grid-cols-2">

                            <div className="sm:col-span-2">

                                <p className="text-sm text-slate-500">

                                    Receipt Number

                                </p>

                                <p className="mt-1 break-all font-medium">

                                    {payment.receipt_number}

                                </p>

                            </div>


                            <div>

                                <p className="text-sm text-slate-500">

                                    Payment Amount

                                </p>

                                <p className="mt-1 text-xl font-bold text-green-600">

                                    {formatCurrency(payment.amount)}

                                </p>

                            </div>


                            <div>

                                <p className="text-sm text-slate-500">

                                    Payment Date

                                </p>

                                <p className="mt-1 font-medium">

                                    {payment.payment_date}

                                </p>

                            </div>


                            <div>

                                <p className="text-sm text-slate-500">

                                    Payment Method

                                </p>

                                <p className="mt-1 font-medium">

                                    {payment.payment_method_display}

                                </p>

                            </div>


                            <div>

                                <p className="text-sm text-slate-500">

                                    Transaction Reference

                                </p>

                                <p className="mt-1 break-all font-medium">

                                    {payment.transaction_reference || '—'}

                                </p>

                            </div>


                            <div>

                                <p className="text-sm text-slate-500">

                                    Received By

                                </p>

                                <p className="mt-1 font-medium">

                                    {payment.received_by_name
                                        || payment.received_by_username
                                        || '—'}

                                </p>

                            </div>


                            <div>

                                <p className="mb-2 text-sm text-slate-500">

                                    Payment Status

                                </p>

                                <span className={`rounded-full px-3 py-1 text-xs font-medium ${
                                    payment.status === 'completed'
                                        ? 'bg-green-100 text-green-700'
                                        : 'bg-red-100 text-red-700'
                                }`}>

                                    {payment.status_display}

                                </span>

                            </div>

                        </div>

                    </div>


                    {/* Cancellation Form */}

                    {data.can_cancel ? (

                        <form
                            onSubmit={handleSubmit}
                            className="space-y-5 rounded-xl border border-slate-200 bg-white p-6"
                        >

                            <h2 className="text-lg font-semibold">

                                Cancellation Details

                            </h2>


                            <div>

                                <label className="mb-2 block text-sm font-medium">

                                    Cancellation Reason *

                                </label>

                                <textarea
                                    rows={5}
                                    required
                                    maxLength={1000}
                                    value={reason}
                                    disabled={disabled}
                                    onChange={(e) => {

                                        setReason(e.target.value)

                                        setConfirmed(false)

                                        setErrorMessage('')

                                    }}
                                    placeholder="Explain why this payment is being cancelled..."
                                    className="w-full rounded-lg border border-slate-300 px-4 py-3 text-sm outline-none focus:border-red-500"
                                />

                                <p className="mt-1 text-right text-xs text-slate-500">

                                    {reason.length}/1000 characters

                                </p>

                            </div>


                            <div className="rounded-xl border border-red-200 bg-red-50 p-4">

                                <label className="flex items-start gap-3 text-sm text-red-800">

                                    <input
                                        type="checkbox"
                                        checked={confirmed}
                                        disabled={disabled}
                                        onChange={(e) =>
                                            setConfirmed(e.target.checked)
                                        }
                                        className="mt-1 h-4 w-4"
                                    />

                                    <span>

                                        I confirm that this payment
                                        must be cancelled and understand
                                        that the outstanding balance
                                        will be increased.

                                    </span>

                                </label>

                            </div>


                            {errorMessage && (

                                <p className="rounded-lg bg-red-50 p-3 text-sm text-red-600">

                                    {errorMessage}

                                </p>

                            )}


                            <div className="flex flex-wrap justify-end gap-3 border-t pt-5">

                                <Link
                                    to={historyPath}
                                    className="rounded-lg border px-5 py-2.5 text-sm"
                                >

                                    Go Back

                                </Link>


                                <button
                                    type="submit"
                                    disabled={
                                        disabled
                                        || !reason.trim()
                                        || !confirmed
                                    }
                                    className="flex items-center gap-2 rounded-lg bg-red-600 px-5 py-2.5 text-sm font-medium text-white hover:bg-red-700 disabled:opacity-50"
                                >

                                    {mutation.isPending

                                        ? <LoaderCircle
                                            size={18}
                                            className="animate-spin"
                                        />

                                        : <Ban size={18} />

                                    }

                                    {mutation.isPending
                                        ? 'Cancelling...'
                                        : 'Confirm Cancellation'}

                                </button>

                            </div>

                        </form>

                    ) : (

                        <div className="space-y-3 rounded-xl border border-slate-200 bg-white p-6">

                            <h2 className="font-semibold text-red-600">

                                Payment Cannot Be Cancelled

                            </h2>

                            <p className="text-sm text-slate-600">

                                This payment is no longer eligible
                                for cancellation.

                            </p>

                            {payment.status === 'cancelled' && (

                                <>

                                    <p className="text-sm">

                                        <strong>Reason:</strong>{' '}

                                        {payment.cancellation_reason}

                                    </p>

                                    <p className="text-sm">

                                        <strong>Cancelled By:</strong>{' '}

                                        {payment.cancelled_by_name
                                            || payment.cancelled_by_username
                                            || '—'}

                                    </p>

                                    <p className="text-sm">

                                        <strong>Cancelled At:</strong>{' '}

                                        {payment.cancelled_at

                                            ? new Date(
                                                payment.cancelled_at
                                            ).toLocaleString('en-IN', {
                                                timeZone: 'Asia/Kolkata',
                                            })

                                            : '—'}

                                    </p>

                                </>

                            )}

                        </div>

                    )}

                </div>


                {/* Financial Impact */}

                <div className="h-fit space-y-5 rounded-xl border border-slate-200 bg-white p-6">

                    <h2 className="text-lg font-semibold">

                        Financial Impact

                    </h2>


                    <div>

                        <p className="text-sm text-slate-500">

                            Total Payable

                        </p>

                        <p className="mt-1 text-xl font-bold">

                            {formatCurrency(account.total_fee)}

                        </p>

                    </div>


                    <div>

                        <p className="text-sm text-slate-500">

                            Current Amount Paid

                        </p>

                        <p className="mt-1 text-xl font-bold text-green-600">

                            {formatCurrency(account.paid_amount)}

                        </p>

                    </div>


                    <div className="border-t pt-4">

                        <p className="text-sm text-slate-500">

                            Current Outstanding Balance

                        </p>

                        <p className="mt-1 text-xl font-bold text-amber-600">

                            {formatCurrency(account.balance_amount)}

                        </p>

                    </div>


                    {data.can_cancel && (

                        <>

                            <div className="rounded-xl bg-red-50 p-4">

                                <p className="text-sm text-red-700">

                                    Payment Being Cancelled

                                </p>

                                <p className="mt-1 text-2xl font-bold text-red-600">

                                    {formatCurrency(payment.amount)}

                                </p>

                            </div>


                            <div>

                                <p className="text-sm text-slate-500">

                                    Amount Paid After Cancellation

                                </p>

                                <p className="mt-1 text-xl font-bold">

                                    {formatCurrency(
                                        Number(account.paid_amount)
                                        - Number(payment.amount)
                                    )}

                                </p>

                            </div>


                            <div className="border-t pt-4">

                                <p className="text-sm text-slate-500">

                                    Balance After Cancellation

                                </p>

                                <p className="mt-1 text-3xl font-bold text-red-600">

                                    {formatCurrency(
                                        data.balance_after_cancellation
                                    )}

                                </p>

                            </div>

                        </>

                    )}


                    <div className="flex items-start gap-2 rounded-lg bg-slate-50 p-3 text-xs text-slate-600">

                        <ShieldCheck
                            size={22}
                            className="shrink-0 text-green-600"
                        />

                        <p>

                            Cancellation details are permanently
                            recorded in the financial audit history.

                        </p>

                    </div>

                </div>

            </div>

        </div>

    )

}


export default function FeePaymentCancellation() {

    const { paymentId } = useParams()

    const {
        data,
        isLoading,
        isError,
        refetch,
    } = useQuery({

        queryKey: [
            'payment-cancellation',
            paymentId,
        ],

        queryFn: () =>
            getPaymentCancellation(paymentId),

        staleTime: 0,

    })


    if (isLoading) {

        return (

            <LoadingState
                message="Loading payment details..."
            />

        )

    }


    if (isError || !data) {

        return (

            <ErrorState
                message="Unable to load payment details."
                onRetry={refetch}
            />

        )

    }


    return (

        <CancellationForm
            key={paymentId}
            data={data}
            paymentId={paymentId}
        />

    )

}