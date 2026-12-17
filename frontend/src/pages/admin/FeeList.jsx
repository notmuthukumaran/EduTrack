import { useState } from 'react'
import { Link } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'

import {
    Wallet,
    Users,
    CheckCircle,
    Clock,
    Search,
    RefreshCw,
    Settings,
    Eye,
    ChevronLeft,
    ChevronRight,
    BarChart3,
    
} from 'lucide-react'

import { getFeeEnrollments } from '../../api/fees'

import PageHeader from '../../components/common/PageHeader'
import LoadingState from '../../components/common/LoadingState'
import ErrorState from '../../components/common/ErrorState'

import useDebounce from '../../hooks/useDebounce'


const formatCurrency = (amount) =>
    Number(amount || 0).toLocaleString('en-IN', {
        style: 'currency',
        currency: 'INR',
    })


function SummaryCard({ title, value, icon: Icon, color }) {

    return (
        <div className="rounded-xl border border-slate-200 bg-white p-5">

            <div className="flex items-center justify-between">

                <div>
                    <p className="text-sm text-slate-500">
                        {title}
                    </p>

                    <h2 className="mt-2 text-2xl font-bold text-slate-900">
                        {value}
                    </h2>
                </div>

                <div className={`rounded-xl p-3 ${color}`}>
                    <Icon size={24} />
                </div>

            </div>

        </div>
    )
}


export default function FeeList() {

    const [search, setSearch] = useState('')
    const [feeStatus, setFeeStatus] = useState('')
    const [page, setPage] = useState(1)

    const debouncedSearch = useDebounce(search)

    const {
        data,
        isLoading,
        isError,
        refetch,
        isFetching,
    } = useQuery({

        queryKey: [
            'fee-enrollments',
            debouncedSearch,
            feeStatus,
            page,
        ],

        queryFn: () => getFeeEnrollments({
            search: debouncedSearch,
            fee_status: feeStatus,
            page,
        }),

    })

    const summary = data?.summary || {}
    const enrollments = data?.results || []

    const totalPages = Math.max(
        1,
        Math.ceil((data?.count || 0) / 10)
    )

    return (

        <div className="space-y-6">

            <PageHeader
                title="Fees Management"
                description="Manage student fees, discounts, installments and payments."
            >
                <Link
    to="/admin/fees/analytics"
    className="inline-flex items-center gap-2 rounded-lg bg-blue-600 px-4 py-2.5 text-sm font-medium text-white hover:bg-blue-700"
>
    <BarChart3 size={18} />

    Financial Analytics

</Link>
<Link
    to="/admin/fees/pending"
    className="inline-flex items-center gap-2 rounded-lg bg-amber-600 px-4 py-2.5 text-sm font-medium text-white hover:bg-amber-700"
>
    <Clock size={18} />

    Pending Fees

</Link>

                <button
                    onClick={() => refetch()}
                    disabled={isFetching}
                    className="flex items-center gap-2 rounded-lg border border-slate-300 bg-white px-4 py-2 text-sm"
                >
                    <RefreshCw
                        size={16}
                        className={isFetching ? 'animate-spin' : ''}
                    />
                    Refresh
                </button>

            </PageHeader>

            <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-3">

                <SummaryCard
                    title="Total Enrollments"
                    value={summary.total_enrollments ?? '—'}
                    icon={Users}
                    color="bg-blue-100 text-blue-600"
                />

                <SummaryCard
                    title="Fees Configured"
                    value={summary.configured_count ?? '—'}
                    icon={CheckCircle}
                    color="bg-green-100 text-green-600"
                />

                <SummaryCard
                    title="Pending Configuration"
                    value={summary.not_configured_count ?? '—'}
                    icon={Clock}
                    color="bg-amber-100 text-amber-600"
                />

            </div>

            <div className="rounded-xl border border-slate-200 bg-white">

                <div className="flex flex-col gap-3 border-b border-slate-200 p-4 md:flex-row">

                    <div className="relative flex-1">

                        <Search
                            size={18}
                            className="absolute left-3 top-3 text-slate-400"
                        />

                        <input
                            type="text"
                            value={search}
                            placeholder="Search student or course..."
                            onChange={(e) => {
                                setSearch(e.target.value)
                                setPage(1)
                            }}
                            className="w-full rounded-lg border border-slate-300 py-2.5 pl-10 pr-4 text-sm outline-none focus:border-blue-500"
                        />

                    </div>

                    <select
                        value={feeStatus}
                        onChange={(e) => {
                            setFeeStatus(e.target.value)
                            setPage(1)
                        }}
                        className="rounded-lg border border-slate-300 px-4 py-2.5 text-sm"
                    >
                        <option value="">All Fee Statuses</option>
                        <option value="configured">Configured</option>
                        <option value="not_configured">Not Configured</option>
                    </select>

                </div>

                {isLoading ? (

                    <LoadingState message="Loading fee enrollments..." />

                ) : isError ? (

                    <ErrorState
                        message="Unable to load fee enrollments."
                        onRetry={refetch}
                    />

                ) : (

                    <>

                        <div className="overflow-x-auto">

                            <table className="w-full whitespace-nowrap text-left text-sm">

                                <thead className="bg-slate-50 text-slate-600">

                                    <tr>
                                        <th className="px-5 py-4">Student</th>
                                        <th className="px-5 py-4">Course</th>
                                        <th className="px-5 py-4">Agreed Fee</th>
                                        <th className="px-5 py-4">Enrollment Date</th>
                                        <th className="px-5 py-4">Fee Status</th>
                                        <th className="px-5 py-4">Actions</th>
                                    </tr>

                                </thead>

                                <tbody className="divide-y divide-slate-100">

                                    {enrollments.map((item) => (

                                        <tr
                                            key={item.id}
                                            className="hover:bg-slate-50"
                                        >

                                            <td className="px-5 py-4">

                                                <p className="font-semibold text-slate-900">
                                                    {item.student_name || item.student_code}
                                                </p>

                                                <p className="text-xs text-slate-500">
                                                    {item.student_code}
                                                </p>

                                            </td>

                                            <td className="px-5 py-4">

                                                <p>{item.course_name}</p>

                                                <p className="text-xs text-slate-500">
                                                    {item.course_code}
                                                </p>

                                            </td>

                                            <td className="px-5 py-4 font-semibold">
                                                {formatCurrency(item.agreed_fee)}
                                            </td>

                                            <td className="px-5 py-4">
                                                {item.enrollment_date}
                                            </td>

                                            <td className="px-5 py-4">

                                                <span className={`rounded-full px-3 py-1 text-xs font-medium ${
                                                    item.fee_configured
                                                        ? 'bg-green-100 text-green-700'
                                                        : 'bg-amber-100 text-amber-700'
                                                }`}>

                                                    {item.fee_configured
                                                        ? 'Configured'
                                                        : 'Not Configured'}

                                                </span>

                                            </td>

                                            <td className="px-5 py-4">

                                                {item.fee_configured ? (

                                                    <Link
                                                        to={`/admin/fees/accounts/${item.fee_account_id}`}
                                                        className="inline-flex items-center gap-2 rounded-lg bg-blue-50 px-3 py-2 font-medium text-blue-700 hover:bg-blue-100"
                                                    >
                                                        <Eye size={16} />
                                                        View Fees
                                                    </Link>

                                                ) : (

                                                    <Link
                                                        to={`/admin/fees/configure/${item.id}`}
                                                        className="inline-flex items-center gap-2 rounded-lg bg-blue-600 px-3 py-2 font-medium text-white hover:bg-blue-700"
                                                    >
                                                        <Settings size={16} />
                                                        Configure
                                                    </Link>

                                                )}

                                            </td>

                                        </tr>

                                    ))}

                                    {enrollments.length === 0 && (

                                        <tr>

                                            <td
                                                colSpan={6}
                                                className="px-5 py-16 text-center text-slate-500"
                                            >
                                                <Wallet
                                                    size={36}
                                                    className="mx-auto mb-3 text-slate-300"
                                                />
                                                No fee enrollments found.
                                            </td>

                                        </tr>

                                    )}

                                </tbody>

                            </table>

                        </div>

                        <div className="flex items-center justify-between border-t border-slate-200 p-4">

                            <p className="text-sm text-slate-500">
                                Total records: {data?.count || 0}
                            </p>

                            <div className="flex items-center gap-3">

                                <button
                                    disabled={!data?.previous || isFetching}
                                    onClick={() => setPage((p) => p - 1)}
                                    className="rounded-lg border p-2 disabled:opacity-40"
                                >
                                    <ChevronLeft size={18} />
                                </button>

                                <span className="text-sm">
                                    {page} / {totalPages}
                                </span>

                                <button
                                    disabled={!data?.next || isFetching}
                                    onClick={() => setPage((p) => p + 1)}
                                    className="rounded-lg border p-2 disabled:opacity-40"
                                >
                                    <ChevronRight size={18} />
                                </button>

                            </div>

                        </div>

                    </>

                )}

            </div>

        </div>

    )
}