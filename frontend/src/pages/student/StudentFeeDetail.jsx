import { useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'

import {
    ArrowLeft,
    Wallet,
    CircleCheck,
    Clock,
    CalendarDays,
    Receipt,
    AlertCircle,
    RefreshCw,
    ChevronLeft,
    ChevronRight,
} from 'lucide-react'

import { getStudentFeeDetail } from '../../api/fees'
import { useAuth } from '../../hooks/useAuth'

import PageHeader from '../../components/common/PageHeader'
import LoadingState from '../../components/common/LoadingState'
import ErrorState from '../../components/common/ErrorState'


const formatCurrency = (amount) =>
    Number(amount || 0).toLocaleString('en-IN', {
        style: 'currency',
        currency: 'INR',
    })


function formatDate(value) {
    if (!value) return '—'

    return new Date(`${value.slice(0, 10)}T00:00:00`)
        .toLocaleDateString('en-IN', {
            day: 'numeric',
            month: 'short',
            year: 'numeric',
        })
}


function PaymentBadge({ status }) {

    const styles = {
        Paid: 'bg-green-100 text-green-700',
        Completed: 'bg-green-100 text-green-700',
        'Partially Paid': 'bg-amber-100 text-amber-700',
        Unpaid: 'bg-red-100 text-red-700',
        Overdue: 'bg-red-100 text-red-700',
        'Due Today': 'bg-orange-100 text-orange-700',
        Upcoming: 'bg-blue-100 text-blue-700',
        Cancelled: 'bg-red-100 text-red-700',
        Pending: 'bg-amber-100 text-amber-700',
    }

    return (
        <span className={`rounded-full px-3 py-1 text-xs font-medium ${
            styles[status] || 'bg-slate-100 text-slate-600'
        }`}>
            {status}
        </span>
    )
}


function AmountCard({ title, amount, icon, color }) {

    return (
        <div className="rounded-xl border border-slate-200 bg-white p-5">

            <div className={`flex items-center gap-2 ${color}`}>
                {icon}
                <span className="text-sm font-medium">
                    {title}
                </span>
            </div>

            <p className={`mt-4 text-2xl font-bold ${color}`}>
                {formatCurrency(amount)}
            </p>

        </div>
    )
}


function InstallmentCard({ installment }) {

    const amount = Number(installment.amount)
    const paid = Number(installment.paid_amount)

    const percentage = amount > 0
        ? Math.min(100, Math.max(0, paid / amount * 100))
        : 100

    return (

        <div className="rounded-xl border border-slate-200 p-5">

            <div className="flex flex-wrap items-center justify-between gap-3">

                <div>
                    <h3 className="font-semibold text-slate-900">
                        Installment {installment.installment_number}
                    </h3>

                    <p className="mt-1 flex items-center gap-2 text-sm text-slate-500">
                        <CalendarDays size={15} />
                        Due: {formatDate(installment.due_date)}
                    </p>
                </div>

                <PaymentBadge status={installment.status} />

            </div>


            <div className="mt-5 grid grid-cols-3 gap-3">

                <div>
                    <p className="text-xs text-slate-500">
                        Amount
                    </p>

                    <p className="mt-1 font-semibold">
                        {formatCurrency(installment.amount)}
                    </p>
                </div>

                <div>
                    <p className="text-xs text-slate-500">
                        Paid
                    </p>

                    <p className="mt-1 font-semibold text-green-600">
                        {formatCurrency(installment.paid_amount)}
                    </p>
                </div>

                <div>
                    <p className="text-xs text-slate-500">
                        Balance
                    </p>

                    <p className="mt-1 font-semibold text-amber-600">
                        {formatCurrency(installment.balance_amount)}
                    </p>
                </div>

            </div>


            <div className="mt-5 h-2 overflow-hidden rounded-full bg-slate-100">

                <div
                    className="h-full rounded-full bg-green-500"
                    style={{ width: `${percentage}%` }}
                />

            </div>

            <p className="mt-2 text-right text-xs text-slate-500">
                {percentage.toFixed(1)}% paid
            </p>

        </div>

    )

}


export default function StudentFeeDetail() {

    const { id } = useParams()
    const { user } = useAuth()

    const [paymentStatus, setPaymentStatus] = useState('')
    const [page, setPage] = useState(1)


    const {
        data,
        isLoading,
        isError,
        isFetching,
        refetch,
    } = useQuery({

        queryKey: [
            'student-fee-detail',
            user?.id,
            id,
            paymentStatus,
            page,
        ],

        queryFn: () => getStudentFeeDetail(id, {
            status: paymentStatus,
            page,
        }),

        enabled: Boolean(user?.id && id),

        staleTime: 0,

    })


    if (isLoading) {

        return (
            <LoadingState message="Loading fee details..." />
        )

    }


    if (isError || !data) {

        return (

            <div className="space-y-4">

                <Link
                    to="/student/fees"
                    className="flex items-center gap-2 text-sm text-blue-600"
                >
                    <ArrowLeft size={16} />
                    Back to My Fees
                </Link>

                <ErrorState
                    message="Unable to load this fee account."
                    onRetry={refetch}
                />

            </div>

        )

    }


    const account = data.fee_account
    const installments = data.installments || []
    const schedule = data.installment_summary
    const due = data.due_summary
    const payments = data.payments

    const percentage = Math.min(
        100,
        Math.max(0, Number(account.payment_percentage || 0))
    )

    const totalPages = Math.max(
        1,
        Math.ceil(payments.count / 10)
    )


    return (

        <div className="space-y-6">

            {/* Back Navigation */}

            <Link
                to="/student/fees"
                className="inline-flex items-center gap-2 text-sm font-medium text-blue-600"
            >
                <ArrowLeft size={17} />
                Back to My Fees
            </Link>


            {/* Page Header */}

            <PageHeader
                title={account.course_name}
                description={`Fee details · ${account.course_code}`}
            >

                <button
                    onClick={() => refetch()}
                    disabled={isFetching}
                    className="flex items-center gap-2 rounded-lg border bg-white px-4 py-2 text-sm"
                >

                    <RefreshCw
                        size={16}
                        className={isFetching ? 'animate-spin' : ''}
                    />

                    Refresh

                </button>

            </PageHeader>


            {/* Financial Summary */}

            <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-3">

                <AmountCard
                    title="Total Payable"
                    amount={account.total_fee}
                    icon={<Wallet size={20} />}
                    color="text-blue-600"
                />

                <AmountCard
                    title="Total Paid"
                    amount={account.paid_amount}
                    icon={<CircleCheck size={20} />}
                    color="text-green-600"
                />

                <AmountCard
                    title="Outstanding Balance"
                    amount={account.balance_amount}
                    icon={<Clock size={20} />}
                    color="text-amber-600"
                />

            </div>


            {/* Fee Breakdown */}

            <div className="rounded-xl border border-slate-200 bg-white p-6">

                <div className="flex flex-wrap items-center justify-between gap-3">

                    <h2 className="font-semibold text-slate-900">
                        Fee Breakdown
                    </h2>

                    <PaymentBadge status={account.payment_status} />

                </div>


                <div className="mt-5 space-y-4 text-sm">

                    <div className="flex justify-between">
                        <span className="text-slate-500">
                            Original Course Fee
                        </span>

                        <span className="font-medium">
                            {formatCurrency(account.original_fee)}
                        </span>
                    </div>


                    <div className="flex justify-between">
                        <span className="text-slate-500">
                            Discount / Concession
                        </span>

                        <span className="font-medium text-green-600">
                            − {formatCurrency(account.discount)}
                        </span>
                    </div>


                    <div className="flex justify-between border-t pt-4">
                        <span className="font-medium">
                            Final Payable Fee
                        </span>

                        <span className="font-bold text-blue-600">
                            {formatCurrency(account.total_fee)}
                        </span>
                    </div>

                </div>


                <div className="mt-6">

                    <div className="mb-2 flex justify-between text-sm">
                        <span>Payment Progress</span>

                        <span className="font-semibold text-green-600">
                            {percentage.toFixed(1)}%
                        </span>
                    </div>

                    <div className="h-3 overflow-hidden rounded-full bg-slate-100">

                        <div
                            className="h-full rounded-full bg-green-500"
                            style={{ width: `${percentage}%` }}
                        />

                    </div>

                </div>

            </div>


            {/* Due Summary */}

            <div className="rounded-xl border border-slate-200 bg-white p-6">

                <div className="flex flex-wrap items-center justify-between gap-3">

                    <h2 className="font-semibold text-slate-900">
                        Payment Due Summary
                    </h2>

                    <PaymentBadge status={due.status} />

                </div>


                <div className="mt-5 grid gap-4 sm:grid-cols-2 xl:grid-cols-4">

                    <div className="rounded-lg bg-red-50 p-4">

                        <p className="text-sm text-red-700">
                            Overdue Amount
                        </p>

                        <p className="mt-2 text-xl font-bold text-red-600">
                            {formatCurrency(due.overdue_amount)}
                        </p>

                        <p className="mt-1 text-xs text-red-600">
                            {due.overdue_count} overdue installment(s)
                        </p>

                    </div>


                    <div className="rounded-lg bg-orange-50 p-4">

                        <p className="text-sm text-orange-700">
                            Due Today
                        </p>

                        <p className="mt-2 text-xl font-bold text-orange-600">
                            {formatCurrency(due.due_today_amount)}
                        </p>

                    </div>


                    <div className="rounded-lg bg-blue-50 p-4">

                        <p className="text-sm text-blue-700">
                            Upcoming — 7 Days
                        </p>

                        <p className="mt-2 text-xl font-bold text-blue-600">
                            {formatCurrency(due.upcoming_amount)}
                        </p>

                    </div>


                    <div className="rounded-lg bg-slate-50 p-4">

                        <p className="text-sm text-slate-600">
                            Earliest Unpaid Due Date
                        </p>

                        <p className="mt-2 text-lg font-bold text-slate-800">
                            {formatDate(due.next_due_date)}
                        </p>

                    </div>

                </div>


                {Number(due.overdue_amount) > 0 && (

                    <div className="mt-4 flex items-start gap-2 rounded-lg bg-red-50 p-4 text-sm text-red-700">

                        <AlertCircle size={18} className="shrink-0" />

                        Please contact the administrator regarding your overdue payments.

                    </div>

                )}

            </div>


            {/* Installment Schedule */}

            <div className="rounded-xl border border-slate-200 bg-white p-6">

                <h2 className="font-semibold text-slate-900">
                    Installment Schedule
                </h2>


                {installments.length > 0 ? (

                    <>

                        <div className="mt-4 grid gap-3 sm:grid-cols-2">

                            <div className="rounded-lg bg-slate-50 p-4">

                                <p className="text-sm text-slate-500">
                                    Scheduled Amount
                                </p>

                                <p className="mt-1 font-semibold">
                                    {formatCurrency(schedule.scheduled_amount)}
                                </p>

                            </div>


                            <div className="rounded-lg bg-slate-50 p-4">

                                <p className="text-sm text-slate-500">
                                    Unscheduled Amount
                                </p>

                                <p className="mt-1 font-semibold">
                                    {formatCurrency(schedule.unscheduled_amount)}
                                </p>

                            </div>

                        </div>


                        {!schedule.schedule_complete && (

                            <p className="mt-4 rounded-lg bg-amber-50 p-3 text-sm text-amber-700">
                                Your installment schedule is not fully configured.
                            </p>

                        )}


                        <div className="mt-5 grid gap-4 lg:grid-cols-2">

                            {installments.map((installment) => (

                                <InstallmentCard
                                    key={installment.installment_number}
                                    installment={installment}
                                />

                            ))}

                        </div>

                    </>

                ) : (

                    <div className="py-10 text-center text-sm text-slate-500">

                        <CalendarDays
                            size={36}
                            className="mx-auto mb-3 text-slate-300"
                        />

                        No installment schedule has been configured.

                    </div>

                )}

            </div>


            {/* Payment History */}

            <div className="rounded-xl border border-slate-200 bg-white p-6">

                <div className="flex flex-wrap items-center justify-between gap-4">

                    <div>

                        <h2 className="font-semibold text-slate-900">
                            Payment History
                        </h2>

                        <p className="mt-1 text-sm text-slate-500">
                            {payments.count} payment record(s)
                        </p>

                    </div>


                    <select

                        value={paymentStatus}

                        onChange={(event) => {

                            setPaymentStatus(event.target.value)
                            setPage(1)

                        }}

                        className="rounded-lg border border-slate-300 bg-white px-4 py-2 text-sm"

                    >

                        <option value="">All Payments</option>

                        {data.payment_statuses.map((item) => (

                            <option
                                key={item.value}
                                value={item.value}
                            >
                                {item.label}
                            </option>

                        ))}

                    </select>

                </div>


                <div className="mt-5 overflow-x-auto">

                    <table className="w-full whitespace-nowrap text-left text-sm">

                        <thead className="bg-slate-50 text-slate-600">

                            <tr>
                                <th className="p-3">Receipt Number</th>
                                <th className="p-3">Date</th>
                                <th className="p-3">Amount</th>
                                <th className="p-3">Method</th>
                                <th className="p-3">Status</th>
                                <th className="p-3">Action</th>
                            </tr>

                        </thead>


                        <tbody className="divide-y divide-slate-100">

                            {payments.results.map((payment) => (

                                <tr key={payment.id}>

                                    <td className="p-3 font-medium">

                                        <span
                                            className="block max-w-44 truncate"
                                            title={payment.receipt_number}
                                        >
                                            {payment.receipt_number}
                                        </span>

                                    </td>


                                    <td className="p-3">
                                        {formatDate(payment.payment_date)}
                                    </td>


                                    <td className={`p-3 font-semibold ${
                                        payment.status === 'cancelled'
                                            ? 'text-red-500 line-through'
                                            : 'text-green-600'
                                    }`}>

                                        {formatCurrency(payment.amount)}

                                    </td>


                                    <td className="p-3">
                                        {payment.payment_method_display}
                                    </td>


                                    <td className="p-3">

                                        <PaymentBadge
                                            status={payment.status_display}
                                        />

                                    </td>


                                    <td className="p-3">

                                        <Link

                                            to={`/student/fees/payments/${payment.id}/receipt`}

                                            className="inline-flex items-center gap-2 font-medium text-blue-600 hover:text-blue-800"

                                        >

                                            <Receipt size={16} />
                                            View Receipt

                                        </Link>

                                    </td>

                                </tr>

                            ))}


                            {payments.results.length === 0 && (

                                <tr>

                                    <td
                                        colSpan={6}
                                        className="p-10 text-center text-slate-500"
                                    >
                                        No payment records found.
                                    </td>

                                </tr>

                            )}

                        </tbody>

                    </table>

                </div>


                {/* Pagination */}

                <div className="mt-5 flex flex-wrap items-center justify-between gap-3">

                    <p className="text-sm text-slate-500">
                        Page {page} of {totalPages}
                    </p>


                    <div className="flex gap-2">

                        <button

                            disabled={!payments.previous || isFetching}

                            onClick={() => setPage((current) => current - 1)}

                            className="flex items-center gap-1 rounded-lg border px-3 py-2 text-sm disabled:opacity-40"

                        >

                            <ChevronLeft size={16} />
                            Previous

                        </button>


                        <button

                            disabled={!payments.next || isFetching}

                            onClick={() => setPage((current) => current + 1)}

                            className="flex items-center gap-1 rounded-lg border px-3 py-2 text-sm disabled:opacity-40"

                        >

                            Next
                            <ChevronRight size={16} />

                        </button>

                    </div>

                </div>

            </div>


            <div className="rounded-xl border border-blue-200 bg-blue-50 p-4 text-sm text-blue-700">

                Payments are recorded by the institute administrator.
                Contact the administrator for payment-related corrections.

            </div>

        </div>

    )

}