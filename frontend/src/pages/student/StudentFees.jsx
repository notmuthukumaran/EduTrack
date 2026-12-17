import { Link } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'

import {
    Wallet,
    CircleCheck,
    Clock,
    Tag,
    BookOpen,
    ArrowRight,
    RefreshCw,
    Receipt,
    CalendarDays,
} from 'lucide-react'

import { getStudentFees } from '../../api/fees'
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

    return new Date(`${value}T00:00:00`).toLocaleDateString(
        'en-IN',
        {
            day: 'numeric',
            month: 'short',
            year: 'numeric',
        }
    )

}


function SummaryCard({
    title,
    amount,
    icon: Icon,
    color,
    background,
}) {

    return (

        <div className="rounded-xl border border-slate-200 bg-white p-5">

            <div className="flex items-center justify-between">

                <p className="text-sm font-medium text-slate-500">
                    {title}
                </p>

                <div className={`rounded-xl p-3 ${background}`}>

                    <Icon size={22} className={color} />

                </div>

            </div>

            <p className={`mt-4 text-2xl font-bold ${color}`}>

                {formatCurrency(amount)}

            </p>

        </div>

    )

}


function PaymentStatus({ status }) {

    const styles = {

        Paid: 'bg-green-100 text-green-700',

        'Partially Paid': 'bg-amber-100 text-amber-700',

        Unpaid: 'bg-red-100 text-red-700',

    }

    return (

        <span className={`rounded-full px-3 py-1 text-xs font-medium ${
            styles[status] || 'bg-slate-100 text-slate-600'
        }`}>

            {status}

        </span>

    )

}


function FeeCard({ account }) {

    const percentage = Math.min(
        100,
        Math.max(
            0,
            Number(account.payment_percentage || 0)
        )
    )

    return (

        <div className="rounded-xl border border-slate-200 bg-white p-6">

            {/* Course Information */}

            <div className="flex flex-wrap items-start justify-between gap-3">

                <div className="flex items-start gap-3">

                    <div className="rounded-xl bg-blue-50 p-3 text-blue-600">

                        <BookOpen size={24} />

                    </div>

                    <div>

                        <h2 className="font-semibold text-slate-900">

                            {account.course_name}

                        </h2>

                        <p className="mt-1 text-sm text-slate-500">

                            {account.course_code}

                        </p>

                    </div>

                </div>

                <PaymentStatus status={account.payment_status} />

            </div>


            <div className="mt-4 flex items-center gap-2 text-sm text-slate-500">

                <CalendarDays size={16} />

                Enrolled: {formatDate(account.enrollment_date)}

            </div>


            {/* Fee Breakdown */}

            <div className="mt-6 space-y-4 border-t border-slate-100 pt-5">

                <div className="flex justify-between text-sm">

                    <span className="text-slate-500">

                        Original Course Fee

                    </span>

                    <span className="font-medium">

                        {formatCurrency(account.original_fee)}

                    </span>

                </div>


                <div className="flex justify-between text-sm">

                    <span className="text-slate-500">

                        Discount / Concession

                    </span>

                    <span className="font-medium text-green-600">

                        − {formatCurrency(account.discount)}

                    </span>

                </div>


                <div className="flex justify-between text-sm">

                    <span className="text-slate-500">

                        Total Payable

                    </span>

                    <span className="font-semibold text-blue-600">

                        {formatCurrency(account.total_fee)}

                    </span>

                </div>


                <div className="flex justify-between text-sm">

                    <span className="text-slate-500">

                        Amount Paid

                    </span>

                    <span className="font-semibold text-green-600">

                        {formatCurrency(account.paid_amount)}

                    </span>

                </div>


                <div className="flex justify-between rounded-lg bg-slate-50 p-3 text-sm">

                    <span className="font-medium text-slate-700">

                        Outstanding Balance

                    </span>

                    <span className="font-bold text-amber-600">

                        {formatCurrency(account.balance_amount)}

                    </span>

                </div>

            </div>


            {/* Payment Progress */}

            <div className="mt-6">

                <div className="mb-2 flex justify-between text-sm">

                    <span className="text-slate-500">

                        Payment Progress

                    </span>

                    <span className="font-semibold text-green-600">

                        {percentage.toFixed(1)}%

                    </span>

                </div>


                <div className="h-2.5 overflow-hidden rounded-full bg-slate-100">

                    <div

                        className="h-full rounded-full bg-green-500 transition-all"

                        style={{
                            width: `${percentage}%`,
                        }}

                    />

                </div>

            </div>


            {/* Installment Information */}

            <div className="mt-5 flex items-center gap-2 text-xs text-slate-500">

                <Receipt size={15} />

                {account.has_installments

                    ? 'Installment schedule available'

                    : 'No installment schedule configured'}

            </div>


            {/* Details Button */}

            <Link

                to={`/student/fees/${account.id}`}

                className="mt-5 flex items-center justify-center gap-2 rounded-lg bg-blue-600 px-4 py-3 text-sm font-medium text-white hover:bg-blue-700"

            >

                View Fee Details

                <ArrowRight size={16} />

            </Link>

        </div>

    )

}


export default function StudentFees() {

    const { user } = useAuth()


    const {
        data,
        isLoading,
        isError,
        isFetching,
        refetch,
    } = useQuery({

        queryKey: [
            'student-fees',
            user?.id,
        ],

        queryFn: getStudentFees,

        enabled: Boolean(user?.id),

        staleTime: 0,

    })


    if (isLoading) {

        return (

            <LoadingState message="Loading your fee information..." />

        )

    }


    if (isError || !data) {

        return (

            <ErrorState

                message="Unable to load your fee information."

                onRetry={refetch}

            />

        )

    }


    const summary = data.summary

    const accounts = data.fee_accounts || []

    const percentage = Math.min(
        100,
        Math.max(
            0,
            Number(summary.payment_percentage || 0)
        )
    )


    return (

        <div className="space-y-6">

            <PageHeader

                title="My Fees"

                description="View your course fees, payments and outstanding balances."

            >

                <button

                    onClick={() => refetch()}

                    disabled={isFetching}

                    className="flex items-center gap-2 rounded-lg border bg-white px-4 py-2 text-sm hover:bg-slate-50"

                >

                    <RefreshCw

                        size={16}

                        className={isFetching ? 'animate-spin' : ''}

                    />

                    Refresh

                </button>

            </PageHeader>


            {/* Financial Summary */}

            <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">

                <SummaryCard

                    title="Total Payable"

                    amount={summary.total_payable}

                    icon={Wallet}

                    color="text-blue-600"

                    background="bg-blue-50"

                />


                <SummaryCard

                    title="Total Paid"

                    amount={summary.total_paid}

                    icon={CircleCheck}

                    color="text-green-600"

                    background="bg-green-50"

                />


                <SummaryCard

                    title="Outstanding Balance"

                    amount={summary.total_outstanding}

                    icon={Clock}

                    color="text-amber-600"

                    background="bg-amber-50"

                />


                <SummaryCard

                    title="Total Discount"

                    amount={summary.total_discount}

                    icon={Tag}

                    color="text-purple-600"

                    background="bg-purple-50"

                />

            </div>


            {/* Overall Payment Progress */}

            <div className="rounded-xl border border-slate-200 bg-white p-6">

                <div className="flex items-center justify-between">

                    <div>

                        <h2 className="font-semibold text-slate-900">

                            Overall Payment Progress

                        </h2>

                        <p className="mt-1 text-sm text-slate-500">

                            {formatCurrency(summary.total_paid)}

                            {' '}paid out of{' '}

                            {formatCurrency(summary.total_payable)}

                        </p>

                    </div>

                    <span className="text-2xl font-bold text-green-600">

                        {percentage.toFixed(1)}%

                    </span>

                </div>


                <div className="mt-5 h-3 overflow-hidden rounded-full bg-slate-100">

                    <div

                        className="h-full rounded-full bg-green-500 transition-all"

                        style={{
                            width: `${percentage}%`,
                        }}

                    />

                </div>


                <div className="mt-5 grid grid-cols-3 gap-3 text-center">

                    <div className="rounded-lg bg-green-50 p-3">

                        <p className="text-xl font-bold text-green-600">

                            {summary.paid_accounts}

                        </p>

                        <p className="text-xs text-green-700">

                            Fully Paid

                        </p>

                    </div>


                    <div className="rounded-lg bg-amber-50 p-3">

                        <p className="text-xl font-bold text-amber-600">

                            {summary.partially_paid_accounts}

                        </p>

                        <p className="text-xs text-amber-700">

                            Partially Paid

                        </p>

                    </div>


                    <div className="rounded-lg bg-red-50 p-3">

                        <p className="text-xl font-bold text-red-600">

                            {summary.unpaid_accounts}

                        </p>

                        <p className="text-xs text-red-700">

                            Unpaid

                        </p>

                    </div>

                </div>

            </div>


            {/* Course Fee Accounts */}

            <div>

                <h2 className="text-lg font-semibold text-slate-900">

                    Course Fee Accounts

                </h2>

                <p className="mt-1 text-sm text-slate-500">

                    {accounts.length} configured fee account(s)

                </p>

            </div>


            {accounts.length > 0 ? (

                <div className="grid gap-5 lg:grid-cols-2">

                    {accounts.map((account) => (

                        <FeeCard

                            key={account.id}

                            account={account}

                        />

                    ))}

                </div>

            ) : (

                <div className="rounded-xl border border-slate-200 bg-white p-12 text-center">

                    <Wallet

                        size={44}

                        className="mx-auto mb-4 text-slate-300"

                    />

                    <h3 className="font-semibold text-slate-700">

                        No Fee Accounts Available

                    </h3>

                    <p className="mt-2 text-sm text-slate-500">

                        Your course fee information will appear here

                        once the administrator configures your fees.

                    </p>

                </div>

            )}


            {/* Student Information */}

            <div className="rounded-xl border border-blue-200 bg-blue-50 p-4 text-sm text-blue-700">

                For payment-related questions or corrections,

                please contact the institute administrator.

            </div>

        </div>

    )

}