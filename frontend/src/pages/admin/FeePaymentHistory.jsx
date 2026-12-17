import { useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'

import {
    ArrowLeft,
    Plus,
    Receipt,
    History,
    Wallet,
    CreditCard,
    Ban,
    ChevronLeft,
    ChevronRight,
    RefreshCw,
} from 'lucide-react'

import { getFeePayments } from '../../api/fees'

import PageHeader from '../../components/common/PageHeader'
import LoadingState from '../../components/common/LoadingState'
import ErrorState from '../../components/common/ErrorState'


const formatCurrency = (amount) =>
    Number(amount || 0).toLocaleString('en-IN', {
        style: 'currency',
        currency: 'INR',
    })


function SummaryCard({ title, amount, icon: Icon, color }) {

    return (

        <div className="rounded-xl border border-slate-200 bg-white p-5">

            <div className="flex items-center justify-between gap-3">

                <div>

                    <p className="text-sm text-slate-500">
                        {title}
                    </p>

                    <p className="mt-2 text-2xl font-bold text-slate-900">
                        {formatCurrency(amount)}
                    </p>

                </div>

                <div className={`rounded-xl p-3 ${color}`}>
                    <Icon size={24} />
                </div>

            </div>

        </div>

    )

}


export default function FeePaymentHistory() {

    const { id } = useParams()

    const [paymentMethod, setPaymentMethod] = useState('')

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
            'fee-payments',
            id,
            paymentMethod,
            paymentStatus,
            page,
        ],

        queryFn: () => getFeePayments(id, {
    payment_method: paymentMethod,
    status: paymentStatus,
    page,
}),

    })


    function resetFilters() {

        setPaymentMethod('')

        setPaymentStatus('')

        setPage(1)

    }


    if (isLoading) {

        return (
            <LoadingState message="Loading payment history..." />
        )

    }


    if (isError || !data) {

        return (

            <ErrorState
                message="Unable to load payment history."
                onRetry={refetch}
            />

        )

    }


    const account = data.fee_account

    const payments = data.results || []

    const totalPages = Math.max(
        1,
        Math.ceil((data.count || 0) / 10)
    )


    return (

        <div className="space-y-6">

            <PageHeader
                title="Payment History"
                description={`${account.student_name || account.student_code} — ${account.course_name}`}
            >

                <div className="flex flex-wrap gap-2">

                    <Link
                        to={`/admin/fees/accounts/${id}`}
                        className="flex items-center gap-2 rounded-lg border bg-white px-4 py-2 text-sm"
                    >

                        <ArrowLeft size={16} />

                        Back

                    </Link>

                    {data.can_record_payment && (

                        <Link
                            to={`/admin/fees/accounts/${id}/payments/add`}
                            className="flex items-center gap-2 rounded-lg bg-blue-600 px-4 py-2 text-sm text-white hover:bg-blue-700"
                        >

                            <Plus size={18} />

                            Record Payment

                        </Link>

                    )}

                </div>

            </PageHeader>


            {/* Financial Summary */}

            <div className="grid gap-4 sm:grid-cols-3">

                <SummaryCard
                    title="Total Payable"
                    amount={account.total_fee}
                    icon={Wallet}
                    color="bg-blue-100 text-blue-600"
                />

                <SummaryCard
                    title="Amount Paid"
                    amount={account.paid_amount}
                    icon={CreditCard}
                    color="bg-green-100 text-green-600"
                />

                <SummaryCard
                    title="Outstanding Balance"
                    amount={account.balance_amount}
                    icon={Receipt}
                    color="bg-amber-100 text-amber-600"
                />

            </div>


            {/* Payment History */}

            <div className="overflow-hidden rounded-xl border border-slate-200 bg-white">

                <div className="border-b border-slate-200 p-5">

                    <h2 className="font-semibold text-slate-900">

                        Payment Records

                    </h2>

                    <p className="mt-1 text-sm text-slate-500">

                        View completed and cancelled payments.

                    </p>

                </div>


                {/* Filters */}

                <div className="flex flex-wrap items-center gap-3 border-b border-slate-200 p-4">

                    <select
                        value={paymentMethod}
                        onChange={(e) => {

                            setPaymentMethod(e.target.value)

                            setPage(1)

                        }}
                        className="rounded-lg border border-slate-300 bg-white px-4 py-2.5 text-sm"
                    >

                        <option value="">
                            All Payment Methods
                        </option>

                        {data.payment_methods.map((method) => (

                            <option
                                key={method.value}
                                value={method.value}
                            >

                                {method.label}

                            </option>

                        ))}

                    </select>


                    <select
                        value={paymentStatus}
                        onChange={(e) => {

                            setPaymentStatus(e.target.value)

                            setPage(1)

                        }}
                        className="rounded-lg border border-slate-300 bg-white px-4 py-2.5 text-sm"
                    >

                        <option value="">
                            All Payment Statuses
                        </option>

                        {data.payment_statuses.map((status) => (

                            <option
                                key={status.value}
                                value={status.value}
                            >

                                {status.label}

                            </option>

                        ))}

                    </select>


                    <button
                        onClick={resetFilters}
                        className="rounded-lg border border-slate-300 px-4 py-2.5 text-sm hover:bg-slate-50"
                    >

                        Reset Filters

                    </button>


                    <button
                        onClick={() => refetch()}
                        disabled={isFetching}
                        className="ml-auto flex items-center gap-2 rounded-lg border border-slate-300 px-4 py-2.5 text-sm"
                    >

                        <RefreshCw
                            size={16}
                            className={isFetching ? 'animate-spin' : ''}
                        />

                        Refresh

                    </button>

                </div>


                {/* Payment Table */}

                <div className="overflow-x-auto">

                    <table className="w-full whitespace-nowrap text-left text-sm">

                        <thead className="bg-slate-50 text-slate-600">

                            <tr>

                                <th className="px-5 py-4">
                                    Receipt Number
                                </th>

                                <th className="px-5 py-4">
                                    Payment Date
                                </th>

                                <th className="px-5 py-4">
                                    Amount
                                </th>

                                <th className="px-5 py-4">
                                    Payment Method
                                </th>

                                <th className="px-5 py-4">
                                    Reference
                                </th>

                                <th className="px-5 py-4">
                                    Received By
                                </th>

                                <th className="px-5 py-4">
                                    Status
                                </th>

                                <th className="px-5 py-4">
                                    Actions
                                </th>

                            </tr>

                        </thead>


                        <tbody className="divide-y divide-slate-100">

                            {payments.map((payment) => (

                                <tr
                                    key={payment.id}
                                    className="hover:bg-slate-50"
                                >

                                    <td className="px-5 py-4">

                                        <p
                                            title={payment.receipt_number}
                                            className="max-w-48 truncate font-medium text-blue-600"
                                        >

                                            {payment.receipt_number}

                                        </p>

                                    </td>


                                    <td className="px-5 py-4">

                                        {payment.payment_date}

                                    </td>


                                    <td className="px-5 py-4">

                                        <span className={`font-semibold ${
                                            payment.status === 'cancelled'
                                                ? 'text-slate-400 line-through'
                                                : 'text-green-600'
                                        }`}>

                                            {formatCurrency(payment.amount)}

                                        </span>

                                    </td>


                                    <td className="px-5 py-4">

                                        {payment.payment_method_display}

                                    </td>


                                    <td className="px-5 py-4">

                                        <span
                                            title={payment.transaction_reference}
                                            className="block max-w-40 truncate text-slate-500"
                                        >

                                            {payment.transaction_reference || '—'}

                                        </span>

                                    </td>


                                    <td className="px-5 py-4">

                                        {payment.received_by_name
                                            || payment.received_by_username
                                            || '—'}

                                    </td>


                                    <td className="px-5 py-4">

                                        <span className={`rounded-full px-3 py-1 text-xs font-medium ${
                                            payment.status === 'completed'
                                                ? 'bg-green-100 text-green-700'
                                                : 'bg-red-100 text-red-700'
                                        }`}>

                                            {payment.status_display}

                                        </span>

                                        {payment.status === 'cancelled' && (

                                            <p className="mt-2 max-w-48 whitespace-normal text-xs text-slate-500">

                                                {payment.cancellation_reason}

                                            </p>

                                        )}

                                    </td>


                                    <td className="px-5 py-4">

                                        <div className="flex flex-wrap gap-2">

                                            {/* View Payment Receipt */}

<Link
    to={`/admin/fees/payments/${payment.id}/receipt`}
    className="flex items-center gap-1 rounded-lg bg-blue-50 px-3 py-2 text-xs text-blue-600 hover:bg-blue-100"
>

    <Receipt size={15} />

    Receipt

</Link>


                                            {/* Payment Cancellation */}

{payment.status === 'completed' && (

    <Link
        to={`/admin/fees/payments/${payment.id}/cancel`}
        className="flex items-center gap-1 rounded-lg bg-red-50 px-3 py-2 text-xs text-red-600 hover:bg-red-100"
    >

        <Ban size={15} />

        Cancel

    </Link>

)}

                                        </div>

                                    </td>

                                </tr>

                            ))}


                            {payments.length === 0 && (

                                <tr>

                                    <td
                                        colSpan={8}
                                        className="px-5 py-16 text-center text-slate-500"
                                    >

                                        <History
                                            size={40}
                                            className="mx-auto mb-3 text-slate-300"
                                        />

                                        <p className="font-medium">

                                            No payment records found.

                                        </p>

                                        <p className="mt-1 text-xs">

                                            Record a payment or change the filters.

                                        </p>

                                    </td>

                                </tr>

                            )}

                        </tbody>

                    </table>

                </div>


                {/* Pagination */}

                <div className="flex flex-wrap items-center justify-between gap-3 border-t border-slate-200 p-4">

                    <p className="text-sm text-slate-500">

                        Total records: {data.count || 0}

                    </p>

                    <div className="flex items-center gap-3">

                        <button
                            onClick={() => setPage((p) => p - 1)}
                            disabled={!data.previous || isFetching}
                            aria-label="Previous page"
                            className="rounded-lg border p-2 disabled:opacity-40"
                        >

                            <ChevronLeft size={18} />

                        </button>

                        <span className="text-sm text-slate-600">

                            Page {page} of {totalPages}

                        </span>

                        <button
                            onClick={() => setPage((p) => p + 1)}
                            disabled={!data.next || isFetching}
                            aria-label="Next page"
                            className="rounded-lg border p-2 disabled:opacity-40"
                        >

                            <ChevronRight size={18} />

                        </button>

                    </div>

                </div>

            </div>


            {/* Financial Information */}

            <div className="rounded-xl border border-blue-200 bg-blue-50 p-4 text-sm text-blue-700">

                Cancelled payments remain in the payment history
                for financial auditing. They are excluded from
                the total amount paid.

            </div>

        </div>

    )

}