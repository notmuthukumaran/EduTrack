import { Link, useParams } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'

import {
    ArrowLeft,
    ArrowRight,
    Wallet,
    IndianRupee,
    CreditCard,
    CalendarDays,
    History,
    Pencil,
    Receipt,
    ClipboardList,
    Percent,
} from 'lucide-react'

import { getFeeAccount } from '../../api/fees'

import PageHeader from '../../components/common/PageHeader'
import LoadingState from '../../components/common/LoadingState'
import ErrorState from '../../components/common/ErrorState'


const formatCurrency = (amount) =>
    Number(amount || 0).toLocaleString('en-IN', {
        style: 'currency',
        currency: 'INR',
    })


function FinancialCard({ title, amount, icon: Icon, color }) {

    return (

        <div className="rounded-xl border border-slate-200 bg-white p-5">

            <div className={`mb-4 inline-flex rounded-lg p-3 ${color}`}>
                <Icon size={22} />
            </div>

            <p className="text-sm text-slate-500">
                {title}
            </p>

            <p className="mt-2 break-words text-2xl font-bold text-slate-900">
                {formatCurrency(amount)}
            </p>

        </div>

    )

}


function ManagementCard({
    title,
    description,
    icon: Icon,
    path,
    color,
    available = false,
}) {

    const content = (

        <>

            <div className={`mb-4 inline-flex rounded-xl p-3 ${color}`}>
                <Icon size={24} />
            </div>

            <h3 className="font-semibold text-slate-900">
                {title}
            </h3>

            <p className="mt-2 text-sm text-slate-500">
                {description}
            </p>

            <div className="mt-5 flex items-center gap-2 text-sm font-medium">

                {available ? (

                    <>
                        Open Module
                        <ArrowRight size={16} />
                    </>

                ) : (

                    <span className="text-slate-400">
                        Available in Step 103.6
                    </span>

                )}

            </div>

        </>

    )

    const className = (
        'rounded-xl border border-slate-200 bg-white p-5'
    )

    return available ? (

        <Link
            to={path}
            className={`${className} text-blue-600 transition hover:border-blue-300 hover:shadow-sm`}
        >
            {content}
        </Link>

    ) : (

        <div className={className}>
            {content}
        </div>

    )

}


export default function FeeDetail() {

    const { id } = useParams()

    const {
        data: account,
        isLoading,
        isError,
        refetch,
    } = useQuery({

        queryKey: ['fee-account', id],

        queryFn: () => getFeeAccount(id),

    })

    if (isLoading) {

        return <LoadingState message="Loading fee account..." />

    }

    if (isError || !account) {

        return (
            <ErrorState
                message="Unable to load fee account."
                onRetry={refetch}
            />
        )

    }

    const percentage = Math.min(
        100,
        Math.max(0, Number(account.payment_percentage || 0))
    )

    const statusColor = (
        account.payment_status === 'Paid'
            ? 'bg-green-100 text-green-700'
            : account.payment_status === 'Partially Paid'
                ? 'bg-amber-100 text-amber-700'
                : 'bg-red-100 text-red-700'
    )

    return (

        <div className="space-y-6">

            <PageHeader
                title="Student Fee Account"
                description="Manage financial details and student fee payments."
            >

                <div className="flex flex-wrap gap-2">

                    <Link
                        to="/admin/fees"
                        className="flex items-center gap-2 rounded-lg border bg-white px-4 py-2 text-sm"
                    >
                        <ArrowLeft size={16} />
                        Back
                    </Link>

                    <Link
                        to={`/admin/fees/accounts/${id}/edit`}
                        className="flex items-center gap-2 rounded-lg bg-blue-600 px-4 py-2 text-sm text-white"
                    >
                        <Pencil size={16} />
                        Edit Fee
                    </Link>

                </div>

            </PageHeader>

            <div className="rounded-xl border border-slate-200 bg-white p-6">

                <div className="flex flex-wrap items-center justify-between gap-4">

                    <div>

                        <p className="text-sm text-slate-500">
                            Student Information
                        </p>

                        <h2 className="mt-1 text-2xl font-bold">
                            {account.student_name || account.student_code}
                        </h2>

                        <p className="mt-1 text-sm text-slate-500">
                            {account.student_code}
                            {' · '}
                            {account.course_name}
                        </p>

                    </div>

                    <span className={`rounded-full px-4 py-2 text-sm font-medium ${statusColor}`}>
                        {account.payment_status}
                    </span>

                </div>

                <div className="mt-5 grid gap-4 border-t border-slate-100 pt-5 sm:grid-cols-3">

                    <div>
                        <p className="text-xs text-slate-500">
                            Course Code
                        </p>
                        <p className="mt-1 font-medium">
                            {account.course_code}
                        </p>
                    </div>

                    <div>
                        <p className="text-xs text-slate-500">
                            Enrollment Date
                        </p>
                        <p className="mt-1 font-medium">
                            {account.enrollment_date}
                        </p>
                    </div>

                    <div>
                        <p className="text-xs text-slate-500">
                            Enrollment Status
                        </p>
                        <p className="mt-1 font-medium capitalize">
                            {account.enrollment_status}
                        </p>
                    </div>

                </div>

            </div>

            <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-5">

                <FinancialCard
                    title="Original Fee"
                    amount={account.original_fee}
                    icon={IndianRupee}
                    color="bg-blue-100 text-blue-600"
                />

                <FinancialCard
                    title="Discount"
                    amount={account.discount}
                    icon={Percent}
                    color="bg-purple-100 text-purple-600"
                />

                <FinancialCard
                    title="Total Payable"
                    amount={account.total_fee}
                    icon={Wallet}
                    color="bg-indigo-100 text-indigo-600"
                />

                <FinancialCard
                    title="Amount Paid"
                    amount={account.paid_amount}
                    icon={CreditCard}
                    color="bg-green-100 text-green-600"
                />

                <FinancialCard
                    title="Outstanding"
                    amount={account.balance_amount}
                    icon={Receipt}
                    color="bg-amber-100 text-amber-600"
                />

            </div>

            <div className="rounded-xl border border-slate-200 bg-white p-6">

                <div className="mb-4 flex items-center justify-between">

                    <h2 className="font-semibold">
                        Payment Progress
                    </h2>

                    <span className="font-bold text-green-600">
                        {percentage.toFixed(2)}%
                    </span>

                </div>

                <div className="h-3 overflow-hidden rounded-full bg-slate-100">

                    <div
                        className="h-full rounded-full bg-green-500 transition-all"
                        style={{ width: `${percentage}%` }}
                    />

                </div>

                <div className="mt-3 flex flex-wrap justify-between gap-2 text-sm text-slate-500">

                    <span>
                        Paid: {formatCurrency(account.paid_amount)}
                    </span>

                    <span>
                        Remaining: {formatCurrency(account.balance_amount)}
                    </span>

                </div>

            </div>

            <div className="grid gap-4 md:grid-cols-2">

                <ManagementCard
    title="Installment Management"
    description="Configure installment schedules and due dates."
    icon={CalendarDays}
    path={`/admin/fees/accounts/${id}/installments`}
    color="bg-blue-100 text-blue-600"
    available={true}
/>

                <ManagementCard
    title="Record Payment"
    description="Record student payments and generate receipts."
    icon={CreditCard}
    path={`/admin/fees/accounts/${id}/payments/add`}
    color="bg-green-100 text-green-600"
    available={true}
/>

                <ManagementCard
    title="Payment History"
    description="View completed and cancelled payments."
    icon={History}
    path={`/admin/fees/accounts/${id}/payments`}
    color="bg-purple-100 text-purple-600"
    available={true}
/>

                <ManagementCard
                    title="Financial Audit History"
                    description="Track changes, payments and financial activity."
                    icon={ClipboardList}
                    path={`/admin/fees/accounts/${id}/audit`}
                    color="bg-amber-100 text-amber-600"
                    available={true}
                />

            </div>

            <div className="grid gap-4 md:grid-cols-2">

                <div className="rounded-xl border bg-white p-5">

                    <h3 className="mb-3 font-semibold">
                        Discount Reason
                    </h3>

                    <p className="whitespace-pre-wrap text-sm text-slate-600">
                        {account.discount_reason || 'No discount reason provided.'}
                    </p>

                </div>

                <div className="rounded-xl border bg-white p-5">

                    <h3 className="mb-3 font-semibold">
                        Remarks
                    </h3>

                    <p className="whitespace-pre-wrap text-sm text-slate-600">
                        {account.remarks || 'No remarks available.'}
                    </p>

                </div>

            </div>

        </div>

    )

}