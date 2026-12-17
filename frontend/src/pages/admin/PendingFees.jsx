import { useState } from 'react'
import { Link } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'

import {
    ArrowLeft,
    Wallet,
    AlertCircle,
    CalendarDays,
    Clock,
    Users,
    UserX,
    RefreshCw,
    Search,
    ChevronLeft,
    ChevronRight,
} from 'lucide-react'

import { getPendingFees } from '../../api/fees'
import useDebounce from '../../hooks/useDebounce'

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


function SummaryCard({ title, value, icon, color }) {

    return (
        <div className="rounded-xl border border-slate-200 bg-white p-5">

            <div className="flex items-center justify-between gap-3">

                <p className="text-sm text-slate-500">
                    {title}
                </p>

                <div className={color}>
                    {icon}
                </div>

            </div>

            <p className={`mt-4 text-2xl font-bold ${color}`}>
                {value}
            </p>

        </div>
    )
}


function DueBadge({ status }) {

    const styles = {
        Overdue: 'bg-red-100 text-red-700',
        'Due Today': 'bg-orange-100 text-orange-700',
        Upcoming: 'bg-blue-100 text-blue-700',
        Pending: 'bg-amber-100 text-amber-700',
        'No Schedule': 'bg-slate-100 text-slate-600',
        Paid: 'bg-green-100 text-green-700',
    }

    return (
        <span className={`rounded-full px-3 py-1 text-xs font-medium ${
            styles[status] || 'bg-slate-100 text-slate-600'
        }`}>
            {status}
        </span>
    )
}


export default function PendingFees() {

    const [search, setSearch] = useState('')
    const [courseId, setCourseId] = useState('')
    const [dueStatus, setDueStatus] = useState('')
    const [page, setPage] = useState(1)

    const debouncedSearch = useDebounce(search, 400)


    const {
        data,
        isLoading,
        isError,
        isFetching,
        refetch,
    } = useQuery({

        queryKey: [
            'pending-fees',
            debouncedSearch,
            courseId,
            dueStatus,
            page,
        ],

        queryFn: () => getPendingFees({

            search: debouncedSearch,

            course_id: courseId,

            due_status: dueStatus,

            page,

        }),

        staleTime: 0,

        placeholderData: (previousData) => previousData,

    })


    if (isLoading) {

        return (
            <LoadingState message="Loading pending fees..." />
        )

    }


    if (isError || !data) {

        return (

            <div className="space-y-4">

                <Link
                    to="/admin/fees"
                    className="text-sm text-blue-600"
                >
                    Back to Fees
                </Link>

                <ErrorState
                    message="Unable to load pending fees."
                    onRetry={refetch}
                />

            </div>

        )

    }


    const summary = data.summary

    const totalPages = Math.max(
        1,
        Math.ceil(data.count / 10)
    )


    function resetFilters() {

        setSearch('')
        setCourseId('')
        setDueStatus('')
        setPage(1)

    }


    return (

        <div className="space-y-6">

            <Link
                to="/admin/fees"
                className="inline-flex items-center gap-2 text-sm font-medium text-blue-600"
            >
                <ArrowLeft size={17} />
                Back to Fees
            </Link>


            <PageHeader
                title="Pending Fees"
                description="Track outstanding balances, overdue installments and upcoming payments."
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


            {/* Summary Cards */}

            <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-3">

                <SummaryCard
                    title="Total Outstanding"
                    value={formatCurrency(summary.total_pending_amount)}
                    icon={<Wallet size={24} />}
                    color="text-amber-600"
                />

                <SummaryCard
                    title="Overdue Amount"
                    value={formatCurrency(summary.total_overdue_amount)}
                    icon={<AlertCircle size={24} />}
                    color="text-red-600"
                />

                <SummaryCard
                    title="Due Today"
                    value={formatCurrency(summary.total_due_today_amount)}
                    icon={<CalendarDays size={24} />}
                    color="text-orange-600"
                />

                <SummaryCard
                    title="Upcoming — 7 Days"
                    value={formatCurrency(summary.total_upcoming_amount)}
                    icon={<Clock size={24} />}
                    color="text-blue-600"
                />

                <SummaryCard
                    title="Pending Students"
                    value={summary.pending_students}
                    icon={<Users size={24} />}
                    color="text-slate-700"
                />

                <SummaryCard
                    title="Overdue Students"
                    value={summary.overdue_students}
                    icon={<UserX size={24} />}
                    color="text-red-600"
                />

            </div>


            {/* Filters */}

            <div className="rounded-xl border border-slate-200 bg-white p-5">

                <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-4">

                    <div className="relative">

                        <Search
                            size={18}
                            className="absolute left-3 top-3 text-slate-400"
                        />

                        <input
                            type="text"
                            value={search}
                            placeholder="Search student or course..."
                            onChange={(event) => {
                                setSearch(event.target.value)
                                setPage(1)
                            }}
                            className="w-full rounded-lg border border-slate-300 py-2.5 pl-10 pr-3 text-sm"
                        />

                    </div>


                    <select
                        value={courseId}
                        onChange={(event) => {
                            setCourseId(event.target.value)
                            setPage(1)
                        }}
                        className="rounded-lg border border-slate-300 bg-white px-3 py-2.5 text-sm"
                    >

                        <option value="">
                            All Courses
                        </option>

                        {data.available_courses.map((course) => (

                            <option
                                key={course.id}
                                value={course.id}
                            >
                                {course.course_name}
                            </option>

                        ))}

                    </select>


                    <select
                        value={dueStatus}
                        onChange={(event) => {
                            setDueStatus(event.target.value)
                            setPage(1)
                        }}
                        className="rounded-lg border border-slate-300 bg-white px-3 py-2.5 text-sm"
                    >

                        <option value="">
                            All Due Statuses
                        </option>

                        {data.due_status_choices.map((item) => (

                            <option
                                key={item.value}
                                value={item.value}
                            >
                                {item.label}
                            </option>

                        ))}

                    </select>


                    <button
                        onClick={resetFilters}
                        className="rounded-lg border border-slate-300 px-4 py-2.5 text-sm font-medium hover:bg-slate-50"
                    >
                        Reset Filters
                    </button>

                </div>


                <p className="mt-4 text-xs text-slate-500">

                    Summary cards reflect search and course filters.
                    Due status filters apply to the account list only.

                </p>


                {isFetching && (

                    <p className="mt-2 text-xs text-blue-600">
                        Updating results...
                    </p>

                )}

            </div>


            {/* Pending Accounts Table */}

            <div className="rounded-xl border border-slate-200 bg-white p-5">

                <h2 className="font-semibold text-slate-900">
                    Pending Fee Accounts
                </h2>

                <p className="mt-1 text-sm text-slate-500">
                    {data.count} matching account(s)
                </p>


                <div className="mt-5 overflow-x-auto">

                    <table className="w-full whitespace-nowrap text-left text-sm">

                        <thead className="bg-slate-50 text-slate-600">

                            <tr>
                                <th className="p-3">Student</th>
                                <th className="p-3">Course</th>
                                <th className="p-3">Payable</th>
                                <th className="p-3">Paid</th>
                                <th className="p-3">Outstanding</th>
                                <th className="p-3">Overdue</th>
                                <th className="p-3">Due Today</th>
                                <th className="p-3">Upcoming</th>
                                <th className="p-3">Earliest Unpaid Due</th>
                                <th className="p-3">Status</th>
                                <th className="p-3">Actions</th>
                            </tr>

                        </thead>


                        <tbody className="divide-y divide-slate-100">

                            {data.results.map((item) => {

                                const account = item.fee_account

                                const due = item.due_summary

                                return (

                                    <tr key={account.id}>

                                        <td className="p-3">

                                            <p className="font-medium text-slate-900">
                                                {account.student_name}
                                            </p>

                                            <p className="text-xs text-slate-500">
                                                {account.student_code}
                                            </p>

                                        </td>


                                        <td className="p-3">

                                            <p>{account.course_name}</p>

                                            <p className="text-xs text-slate-500">
                                                {account.course_code}
                                            </p>

                                        </td>


                                        <td className="p-3">
                                            {formatCurrency(account.total_fee)}
                                        </td>


                                        <td className="p-3 text-green-600">
                                            {formatCurrency(account.paid_amount)}
                                        </td>


                                        <td className="p-3 font-semibold text-amber-600">
                                            {formatCurrency(account.balance_amount)}
                                        </td>


                                        <td className="p-3 font-medium text-red-600">
                                            {formatCurrency(due.overdue_amount)}
                                        </td>


                                        <td className="p-3 text-orange-600">
                                            {formatCurrency(due.due_today_amount)}
                                        </td>


                                        <td className="p-3 text-blue-600">
                                            {formatCurrency(due.upcoming_amount)}
                                        </td>


                                        <td className="p-3">
                                            {formatDate(due.next_due_date)}
                                        </td>


                                        <td className="p-3">
                                            <DueBadge status={due.status} />
                                        </td>


                                        <td className="p-3">

                                            <div className="flex flex-col gap-2">

                                                <Link
                                                    to={`/admin/fees/accounts/${account.id}/tracking`}
                                                    className="font-medium text-blue-600 hover:underline"
                                                >
                                                    Track Installments
                                                </Link>


                                                <Link
                                                    to={`/admin/fees/accounts/${account.id}/payments/add`}
                                                    className="font-medium text-green-600 hover:underline"
                                                >
                                                    Record Payment
                                                </Link>


                                                <Link
                                                    to={`/admin/fees/accounts/${account.id}`}
                                                    className="text-slate-600 hover:underline"
                                                >
                                                    View Account
                                                </Link>

                                            </div>

                                        </td>

                                    </tr>

                                )

                            })}


                            {data.results.length === 0 && (

                                <tr>

                                    <td
                                        colSpan={11}
                                        className="p-12 text-center text-slate-500"
                                    >
                                        No pending fee accounts found.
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
                            disabled={!data.previous || isFetching}
                            onClick={() => setPage((current) => current - 1)}
                            className="flex items-center gap-1 rounded-lg border px-3 py-2 text-sm disabled:opacity-40"
                        >
                            <ChevronLeft size={16} />
                            Previous
                        </button>


                        <button
                            disabled={!data.next || isFetching}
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

                Accounts without installment schedules are not automatically
                classified as overdue. Cancelled payments are excluded
                from collection calculations.

            </div>

        </div>

    )

}