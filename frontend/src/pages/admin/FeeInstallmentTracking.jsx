import { Link, useParams } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'

import {
    ArrowLeft,
    Wallet,
    CircleCheck,
    Clock,
    AlertCircle,
    CalendarDays,
    RefreshCw,
    IndianRupee,
} from 'lucide-react'

import { getAdminInstallmentTracking } from '../../api/fees'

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

    return new Date(`${value}T00:00:00`)
        .toLocaleDateString('en-IN', {
            day: 'numeric',
            month: 'short',
            year: 'numeric',
        })

}


function StatusBadge({ status }) {

    const styles = {
        Paid: 'bg-green-100 text-green-700',
        Overdue: 'bg-red-100 text-red-700',
        'Due Today': 'bg-orange-100 text-orange-700',
        'Partially Paid': 'bg-amber-100 text-amber-700',
        Upcoming: 'bg-blue-100 text-blue-700',
        Pending: 'bg-amber-100 text-amber-700',
        'No Schedule': 'bg-slate-100 text-slate-600',
    }

    return (

        <span className={`rounded-full px-3 py-1 text-xs font-medium ${
            styles[status] || 'bg-slate-100 text-slate-600'
        }`}>

            {status}

        </span>

    )

}


function AmountCard({ title, amount, color, icon }) {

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


export default function FeeInstallmentTracking() {

    const { id } = useParams()


    const {
        data,
        isLoading,
        isError,
        isFetching,
        refetch,
    } = useQuery({

        queryKey: ['fee-tracking', id],

        queryFn: () => getAdminInstallmentTracking(id),

        enabled: Boolean(id),

        staleTime: 0,

    })


    if (isLoading) {

        return (
            <LoadingState message="Loading installment tracking..." />
        )

    }


    if (isError || !data) {

        return (

            <div className="space-y-4">

                <Link
                    to="/admin/fees/pending"
                    className="text-sm text-blue-600"
                >
                    Back to Pending Fees
                </Link>

                <ErrorState
                    message="Unable to load installment information."
                    onRetry={refetch}
                />

            </div>

        )

    }


    const account = data.fee_account

    const installments = data.installments || []

    const schedule = data.installment_summary

    const due = data.due_summary


    const percentage = Math.min(
        100,
        Math.max(0, Number(account.payment_percentage || 0))
    )


    const canRecordPayment =

        Number(account.balance_amount) > 0 &&

        (
            installments.length === 0 ||
            schedule.schedule_complete
        )


    return (

        <div className="space-y-6">

            <Link
                to="/admin/fees/pending"
                className="inline-flex items-center gap-2 text-sm font-medium text-blue-600"
            >
                <ArrowLeft size={17} />
                Back to Pending Fees
            </Link>


            <PageHeader
                title="Installment Tracking"
                description={`${account.student_name} · ${account.course_name}`}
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


            {/* Student Information */}

            <div className="rounded-xl border border-slate-200 bg-white p-6">

                <div className="flex flex-wrap items-center justify-between gap-4">

                    <div>

                        <h2 className="text-lg font-semibold">
                            {account.student_name}
                        </h2>

                        <p className="mt-1 text-sm text-slate-500">
                            Student ID: {account.student_code}
                        </p>

                        <p className="mt-1 text-sm text-slate-500">
                            Course: {account.course_name}
                        </p>

                    </div>

                    <StatusBadge status={due.status} />

                </div>


                <div className="mt-5 flex flex-wrap gap-3">

                    <Link
                        to={`/admin/fees/accounts/${id}`}
                        className="rounded-lg border px-4 py-2 text-sm font-medium"
                    >
                        View Fee Account
                    </Link>


                    <Link
                        to={`/admin/fees/accounts/${id}/installments`}
                        className="rounded-lg border px-4 py-2 text-sm font-medium"
                    >
                        Manage Installments
                    </Link>


                    <Link
                        to={`/admin/fees/accounts/${id}/payments`}
                        className="rounded-lg border px-4 py-2 text-sm font-medium"
                    >
                        Payment History
                    </Link>


                    {canRecordPayment && (

                        <Link
                            to={`/admin/fees/accounts/${id}/payments/add`}
                            className="inline-flex items-center gap-2 rounded-lg bg-green-600 px-4 py-2 text-sm font-medium text-white hover:bg-green-700"
                        >
                            <IndianRupee size={16} />
                            Record Payment
                        </Link>

                    )}

                </div>

            </div>


            {/* Financial Summary */}

            <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-3">

                <AmountCard
                    title="Total Payable"
                    amount={account.total_fee}
                    color="text-blue-600"
                    icon={<Wallet size={22} />}
                />

                <AmountCard
                    title="Total Paid"
                    amount={account.paid_amount}
                    color="text-green-600"
                    icon={<CircleCheck size={22} />}
                />

                <AmountCard
                    title="Outstanding Balance"
                    amount={account.balance_amount}
                    color="text-amber-600"
                    icon={<Clock size={22} />}
                />

                <AmountCard
                    title="Overdue Amount"
                    amount={due.overdue_amount}
                    color="text-red-600"
                    icon={<AlertCircle size={22} />}
                />

                <AmountCard
                    title="Due Today"
                    amount={due.due_today_amount}
                    color="text-orange-600"
                    icon={<CalendarDays size={22} />}
                />

                <AmountCard
                    title="Upcoming — 7 Days"
                    amount={due.upcoming_amount}
                    color="text-blue-600"
                    icon={<CalendarDays size={22} />}
                />

            </div>


            {/* Overall Progress */}

            <div className="rounded-xl border border-slate-200 bg-white p-6">

                <div className="flex justify-between gap-3">

                    <h2 className="font-semibold">
                        Overall Payment Progress
                    </h2>

                    <span className="font-bold text-green-600">
                        {percentage.toFixed(1)}%
                    </span>

                </div>


                <div className="mt-4 h-3 overflow-hidden rounded-full bg-slate-100">

                    <div
                        className="h-full rounded-full bg-green-500"
                        style={{ width: `${percentage}%` }}
                    />

                </div>


                <div className="mt-5 grid gap-3 sm:grid-cols-2">

                    <div className="rounded-lg bg-slate-50 p-4">

                        <p className="text-sm text-slate-500">
                            Earliest Unpaid Due Date
                        </p>

                        <p className="mt-1 font-semibold">
                            {formatDate(due.next_due_date)}
                        </p>

                    </div>


                    <div className="rounded-lg bg-red-50 p-4">

                        <p className="text-sm text-red-600">
                            Overdue Installments
                        </p>

                        <p className="mt-1 font-bold text-red-700">
                            {due.overdue_count}
                        </p>

                    </div>

                </div>

            </div>


            {/* Schedule Summary */}

            <div className="rounded-xl border border-slate-200 bg-white p-6">

                <h2 className="font-semibold">
                    Installment Schedule Summary
                </h2>


                <div className="mt-4 grid gap-4 sm:grid-cols-3">

                    <div className="rounded-lg bg-slate-50 p-4">

                        <p className="text-sm text-slate-500">
                            Total Installments
                        </p>

                        <p className="mt-2 text-xl font-bold">
                            {installments.length}
                        </p>

                    </div>


                    <div className="rounded-lg bg-blue-50 p-4">

                        <p className="text-sm text-blue-700">
                            Scheduled Amount
                        </p>

                        <p className="mt-2 text-xl font-bold text-blue-600">
                            {formatCurrency(schedule.scheduled_amount)}
                        </p>

                    </div>


                    <div className="rounded-lg bg-amber-50 p-4">

                        <p className="text-sm text-amber-700">
                            Unscheduled Amount
                        </p>

                        <p className="mt-2 text-xl font-bold text-amber-600">
                            {formatCurrency(schedule.unscheduled_amount)}
                        </p>

                    </div>

                </div>


                {installments.length > 0 && !schedule.schedule_complete && (

                    <div className="mt-4 rounded-lg bg-amber-50 p-4 text-sm text-amber-700">

                        The installment schedule is incomplete.
                        Complete the schedule before recording payments.

                    </div>

                )}

            </div>


            {/* Installment Tracking */}

            <div className="rounded-xl border border-slate-200 bg-white p-6">

                <h2 className="font-semibold">
                    Individual Installment Tracking
                </h2>


                <div className="mt-5 space-y-4">

                    {installments.map((installment) => {

                        const amount = Number(installment.amount)

                        const paid = Number(installment.paid_amount)

                        const progress = amount > 0

                            ? Math.min(
                                100,
                                Math.max(0, paid / amount * 100)
                            )

                            : 100


                        return (

                            <div
                                key={installment.installment_number}
                                className="rounded-xl border border-slate-200 p-5"
                            >

                                <div className="flex flex-wrap items-center justify-between gap-3">

                                    <div>

                                        <h3 className="font-semibold">
                                            Installment {installment.installment_number}
                                        </h3>

                                        <p className="mt-1 text-sm text-slate-500">
                                            Due: {formatDate(installment.due_date)}
                                        </p>

                                    </div>

                                    <StatusBadge status={installment.status} />

                                </div>


                                <div className="mt-5 grid gap-3 sm:grid-cols-3">

                                    <div>

                                        <p className="text-sm text-slate-500">
                                            Installment Amount
                                        </p>

                                        <p className="mt-1 font-semibold">
                                            {formatCurrency(installment.amount)}
                                        </p>

                                    </div>


                                    <div>

                                        <p className="text-sm text-slate-500">
                                            Paid Amount
                                        </p>

                                        <p className="mt-1 font-semibold text-green-600">
                                            {formatCurrency(installment.paid_amount)}
                                        </p>

                                    </div>


                                    <div>

                                        <p className="text-sm text-slate-500">
                                            Remaining Amount
                                        </p>

                                        <p className="mt-1 font-semibold text-amber-600">
                                            {formatCurrency(installment.balance_amount)}
                                        </p>

                                    </div>

                                </div>


                                <div className="mt-5 h-2.5 overflow-hidden rounded-full bg-slate-100">

                                    <div
                                        className="h-full rounded-full bg-green-500"
                                        style={{ width: `${progress}%` }}
                                    />

                                </div>


                                <p className="mt-2 text-right text-xs text-slate-500">
                                    {progress.toFixed(1)}% paid
                                </p>

                            </div>

                        )

                    })}


                    {installments.length === 0 && (

                        <div className="py-10 text-center text-slate-500">

                            <CalendarDays
                                size={40}
                                className="mx-auto mb-3 text-slate-300"
                            />

                            <p>No installment schedule configured.</p>

                            <Link
                                to={`/admin/fees/accounts/${id}/installments`}
                                className="mt-3 inline-block text-sm font-medium text-blue-600"
                            >
                                Configure Installments
                            </Link>

                        </div>

                    )}

                </div>

            </div>


            <div className="rounded-xl border border-blue-200 bg-blue-50 p-4 text-sm text-blue-700">

                Payments are allocated to installments in due-date order.
                Cancelled payments are excluded from installment allocations.

            </div>

        </div>

    )

}