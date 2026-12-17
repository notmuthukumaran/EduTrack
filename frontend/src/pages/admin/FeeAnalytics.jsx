import { useState } from 'react'
import { Link } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'

import {
    ArrowLeft,
    Wallet,
    Tag,
    IndianRupee,
    CircleCheck,
    Clock,
    ChartPie,
    RefreshCw,
    AlertCircle,
    CalendarDays,
    Download,
    LoaderCircle,
} from 'lucide-react'

import {
    ResponsiveContainer,
    BarChart,
    Bar,
    XAxis,
    YAxis,
    CartesianGrid,
    Tooltip,
    PieChart,
    Pie,
    Cell,
    Legend,
   
} from 'recharts'

import {
    getFeeAnalytics,
    exportFeeAnalytics,
} from '../../api/fees'
import { toast } from 'sonner'
import PageHeader from '../../components/common/PageHeader'
import LoadingState from '../../components/common/LoadingState'
import ErrorState from '../../components/common/ErrorState'


const COLORS = [
    '#2563eb',
    '#16a34a',
    '#f59e0b',
    '#9333ea',
    '#ef4444',
    '#0891b2',
]


const formatCurrency = (amount) =>
    Number(amount || 0).toLocaleString('en-IN', {
        style: 'currency',
        currency: 'INR',
    })


const formatCompactCurrency = (amount) =>
    Number(amount || 0).toLocaleString('en-IN', {
        style: 'currency',
        currency: 'INR',
        notation: 'compact',
        maximumFractionDigits: 1,
    })


function AnalyticsCard({
    title,
    value,
    icon,
    color,
    background,
}) {

    return (

        <div className="rounded-xl border border-slate-200 bg-white p-5">

            <div className="flex items-center justify-between gap-3">

                <p className="text-sm font-medium text-slate-500">
                    {title}
                </p>

                <div className={`rounded-xl p-3 ${background} ${color}`}>
                    {icon}
                </div>

            </div>

            <p className={`mt-4 text-2xl font-bold ${color}`}>
                {value}
            </p>

        </div>

    )

}


export default function FeeAnalytics() {

    const currentYear = new Date().getFullYear()

    const [year, setYear] = useState(String(currentYear))
    const [courseId, setCourseId] = useState('')
    const [isExporting, setIsExporting] = useState(false)


    const {
        data,
        isLoading,
        isError,
        isFetching,
        refetch,
    } = useQuery({

        queryKey: [
            'fee-analytics',
            year,
            courseId,
        ],

        queryFn: () => getFeeAnalytics({

            year,

            course_id: courseId,

        }),

        staleTime: 0,

        placeholderData: (previousData) => previousData,

    })


    if (isLoading) {

        return (
            <LoadingState message="Loading financial analytics..." />
        )

    }


    if (isError || !data) {

        return (

            <div className="space-y-4">

                <Link
                    to="/admin/fees"
                    className="inline-flex items-center gap-2 text-sm text-blue-600"
                >
                    <ArrowLeft size={16} />
                    Back to Fees
                </Link>

                <ErrorState
                    message="Unable to load financial analytics."
                    onRetry={refetch}
                />

            </div>

        )

    }


    const analytics = data.analytics

    const displayedYear = data.filters.year

    const collectionPercentage = Number(
        analytics.collection_percentage || 0
    )

    const progress = Math.min(
        100,
        Math.max(0, collectionPercentage)
    )


    const monthlyData = analytics.monthly_report.map(
        (item) => ({
            month: item.month,
            amount: Number(item.amount),
        })
    )


    const methodData = analytics.payment_method_report

        .map((item) => ({
            method: item.method,
            amount: Number(item.amount),
        }))

        .filter((item) => item.amount > 0)


    const methodTotal = methodData.reduce(
        (total, item) => total + item.amount,
        0
    )
    async function handleExport() {

    if (isExporting || isFetching) return

    setIsExporting(true)

    let downloadUrl = null

    let link = null


    try {

        const blob = await exportFeeAnalytics({

            year: data.filters.year,

            course_id: data.filters.course_id ?? '',

        })


        const courseSuffix = data.filters.course_id

            ? `course_${data.filters.course_id}`

            : 'all_courses'


        const filename =
            `EduTrack_Financial_Report_${data.filters.year}_${courseSuffix}.csv`


        downloadUrl = window.URL.createObjectURL(blob)


        link = document.createElement('a')

        link.href = downloadUrl

        link.download = filename


        document.body.appendChild(link)

        link.click()


        toast.success(
            'Financial report downloaded successfully.'
        )

    } catch {

        toast.error(
            'Unable to export financial report.'
        )

    } finally {

        if (link) {

            link.remove()

        }


        if (downloadUrl) {

            window.setTimeout(() => {

                window.URL.revokeObjectURL(downloadUrl)

            }, 1000)

        }


        setIsExporting(false)

    }

}


    return (

        <div className="space-y-6">

            {/* Back Navigation */}

            <Link
                to="/admin/fees"
                className="inline-flex items-center gap-2 text-sm font-medium text-blue-600"
            >
                <ArrowLeft size={17} />
                Back to Fees
            </Link>


            {/* Page Header */}

            <PageHeader
                title="Financial Analytics"
                description="Monitor fee collections, outstanding balances and financial performance."
            >

                <div className="flex flex-wrap gap-2">

                    <button
                        onClick={() => refetch()}
                        disabled={isFetching}
                        className="flex items-center gap-2 rounded-lg border bg-white px-4 py-2 text-sm disabled:opacity-50"
                    >

                        <RefreshCw
                            size={16}
                            className={isFetching ? 'animate-spin' : ''}
                        />

                        Refresh

                    </button>
                    <button
    type="button"
    onClick={handleExport}
    disabled={isExporting || isFetching}
    className="inline-flex items-center gap-2 rounded-lg bg-green-600 px-4 py-2 text-sm font-medium text-white hover:bg-green-700 disabled:opacity-50"
>

    {isExporting ? (

        <LoaderCircle
            size={18}
            className="animate-spin"
        />

    ) : (

        <Download size={18} />

    )}

    {isExporting
        ? 'Exporting...'
        : 'Export CSV'
    }

</button>

                </div>

            </PageHeader>


            {/* Filters */}

            <div className="rounded-xl border border-slate-200 bg-white p-5">

                <div className="grid gap-4 sm:grid-cols-3">

                    <div>

                        <label className="mb-2 block text-sm font-medium text-slate-700">
                            Collection Year
                        </label>

                        <select
                            value={year}
                            onChange={(event) => setYear(event.target.value)}
                            className="w-full rounded-lg border border-slate-300 bg-white px-4 py-2.5 text-sm"
                        >

                            {data.available_years.map((item) => (

                                <option key={item} value={item}>
                                    {item}
                                </option>

                            ))}

                        </select>

                    </div>


                    <div>

                        <label className="mb-2 block text-sm font-medium text-slate-700">
                            Course
                        </label>

                        <select
                            value={courseId}
                            onChange={(event) => setCourseId(event.target.value)}
                            className="w-full rounded-lg border border-slate-300 bg-white px-4 py-2.5 text-sm"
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

                    </div>


                    <div className="flex items-end">

                        <button
                            onClick={() => {
                                setYear(String(currentYear))
                                setCourseId('')
                            }}
                            className="w-full rounded-lg border border-slate-300 px-4 py-2.5 text-sm font-medium hover:bg-slate-50"
                        >
                            Reset Filters
                        </button>

                    </div>

                </div>


                <div className="mt-4 rounded-lg bg-blue-50 p-3 text-xs text-blue-700">

                    The year filter applies to yearly collections,
                    monthly charts and payment methods.
                    Financial totals and course reports show lifetime values.

                </div>


                {isFetching && (

                    <p className="mt-3 text-xs text-blue-600">
                        Updating financial analytics...
                    </p>

                )}

            </div>


            {/* Financial Summary */}

            <div>

                <h2 className="text-lg font-semibold text-slate-900">
                    Lifetime Financial Summary
                </h2>

                <p className="mt-1 text-sm text-slate-500">
                    Overall financial performance for the selected course filter.
                </p>

            </div>


            <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-3">

                <AnalyticsCard
                    title="Original Fees"
                    value={formatCurrency(analytics.total_original)}
                    icon={<Wallet size={22} />}
                    color="text-slate-700"
                    background="bg-slate-100"
                />


                <AnalyticsCard
                    title="Total Discounts"
                    value={formatCurrency(analytics.total_discount)}
                    icon={<Tag size={22} />}
                    color="text-purple-600"
                    background="bg-purple-50"
                />


                <AnalyticsCard
                    title="Total Payable"
                    value={formatCurrency(analytics.total_payable)}
                    icon={<IndianRupee size={22} />}
                    color="text-blue-600"
                    background="bg-blue-50"
                />


                <AnalyticsCard
                    title="Total Collected"
                    value={formatCurrency(analytics.total_collected)}
                    icon={<CircleCheck size={22} />}
                    color="text-green-600"
                    background="bg-green-50"
                />


                <AnalyticsCard
                    title="Outstanding Balance"
                    value={formatCurrency(analytics.total_outstanding)}
                    icon={<Clock size={22} />}
                    color="text-amber-600"
                    background="bg-amber-50"
                />


                <AnalyticsCard
                    title="Collection Percentage"
                    value={`${collectionPercentage.toFixed(2)}%`}
                    icon={<ChartPie size={22} />}
                    color="text-green-600"
                    background="bg-green-50"
                />

            </div>


            {/* Overall Collection Progress */}

            <div className="rounded-xl border border-slate-200 bg-white p-6">

                <div className="flex flex-wrap items-center justify-between gap-3">

                    <div>

                        <h2 className="font-semibold text-slate-900">
                            Overall Collection Progress
                        </h2>

                        <p className="mt-1 text-sm text-slate-500">

                            {formatCurrency(analytics.total_collected)}

                            {' '}collected out of{' '}

                            {formatCurrency(analytics.total_payable)}

                        </p>

                    </div>


                    <p className="text-2xl font-bold text-green-600">
                        {collectionPercentage.toFixed(2)}%
                    </p>

                </div>


                <div className="mt-5 h-3 overflow-hidden rounded-full bg-slate-100">

                    <div
                        className="h-full rounded-full bg-green-500 transition-all"
                        style={{ width: `${progress}%` }}
                    />

                </div>


                <div className="mt-5 grid gap-4 sm:grid-cols-2">

                    <div className="rounded-lg bg-green-50 p-4">

                        <p className="text-sm text-green-700">
                            Collected Amount
                        </p>

                        <p className="mt-1 text-xl font-bold text-green-600">
                            {formatCurrency(analytics.total_collected)}
                        </p>

                    </div>


                    <div className="rounded-lg bg-amber-50 p-4">

                        <p className="text-sm text-amber-700">
                            Remaining Amount
                        </p>

                        <p className="mt-1 text-xl font-bold text-amber-600">
                            {formatCurrency(analytics.total_outstanding)}
                        </p>

                    </div>

                </div>

            </div>


            {/* Yearly Collection */}

            <div className="rounded-xl border border-blue-200 bg-blue-50 p-6">

                <div className="flex items-center justify-between">

                    <div>

                        <p className="text-sm font-medium text-blue-700">
                            Total Collection — {displayedYear}
                        </p>

                        <p className="mt-2 text-3xl font-bold text-blue-700">
                            {formatCurrency(analytics.yearly_collection)}
                        </p>

                        <p className="mt-2 text-xs text-blue-600">
                            Completed payments recorded in the selected year.
                        </p>

                    </div>

                    <CalendarDays
                        size={36}
                        className="text-blue-400"
                    />

                </div>

            </div>


            {/* Financial Charts */}

            <div className="grid gap-5 xl:grid-cols-2">

                {/* Monthly Collection Chart */}

                <div className="min-w-0 rounded-xl border border-slate-200 bg-white p-5">

                    <h2 className="font-semibold text-slate-900">
                        Monthly Fee Collection
                    </h2>

                    <p className="mt-1 text-sm text-slate-500">
                        Monthly collections during {displayedYear}
                    </p>


                    <div className="mt-6 h-80">

                        <ResponsiveContainer width="100%" height="100%">

                            <BarChart data={monthlyData}>

                                <CartesianGrid
                                    strokeDasharray="3 3"
                                    vertical={false}
                                    stroke="#e2e8f0"
                                />

                                <XAxis
                                    dataKey="month"
                                    tick={{ fontSize: 12 }}
                                />

                                <YAxis
                                    tickFormatter={formatCompactCurrency}
                                    tick={{ fontSize: 11 }}
                                    width={65}
                                />

                                <Tooltip
                                    formatter={(value) => [
                                        formatCurrency(value),
                                        'Collected',
                                    ]}
                                />

                                <Bar
                                    dataKey="amount"
                                    fill="#2563eb"
                                    radius={[5, 5, 0, 0]}
                                />

                            </BarChart>

                        </ResponsiveContainer>

                    </div>

                </div>


                {/* Payment Method Chart */}

                <div className="min-w-0 rounded-xl border border-slate-200 bg-white p-5">

                    <h2 className="font-semibold text-slate-900">
                        Payment Method Distribution
                    </h2>

                    <p className="mt-1 text-sm text-slate-500">
                        Payment methods used during {displayedYear}
                    </p>


                    {methodData.length > 0 ? (

                        <div className="mt-6 h-80">

                            <ResponsiveContainer width="100%" height="100%">

                                <PieChart>

                                    <Pie
                                        data={methodData}
                                        dataKey="amount"
                                        nameKey="method"
                                        cx="50%"
                                        cy="45%"
                                        innerRadius={55}
                                        outerRadius={95}
                                        paddingAngle={3}
                                    >

                                        {methodData.map((item, index) => (

                                            <Cell
                                                key={item.method}
                                                fill={COLORS[index % COLORS.length]}
                                            />

                                        ))}

                                    </Pie>


                                    <Tooltip
                                        formatter={(value) => formatCurrency(value)}
                                    />

                                    <Legend />

                                </PieChart>

                            </ResponsiveContainer>

                        </div>

                    ) : (

                        <div className="flex h-80 flex-col items-center justify-center text-sm text-slate-500">

                            <ChartPie
                                size={42}
                                className="mb-3 text-slate-300"
                            />

                            No payments recorded for this selection.

                        </div>

                    )}

                </div>

            </div>


            {/* Payment Method Breakdown */}

            <div className="rounded-xl border border-slate-200 bg-white p-6">

                <h2 className="font-semibold text-slate-900">
                    Payment Method Breakdown
                </h2>


                <div className="mt-5 space-y-5">

                    {methodData.map((item, index) => {

                        const percentage = methodTotal > 0
                            ? item.amount / methodTotal * 100
                            : 0

                        return (

                            <div key={item.method}>

                                <div className="mb-2 flex items-center justify-between gap-3 text-sm">

                                    <div className="flex items-center gap-2">

                                        <span
                                            className="h-3 w-3 rounded-full"
                                            style={{
                                                backgroundColor:
                                                    COLORS[index % COLORS.length],
                                            }}
                                        />

                                        <span className="font-medium">
                                            {item.method}
                                        </span>

                                    </div>


                                    <span className="font-semibold">

                                        {formatCurrency(item.amount)}

                                        <span className="ml-2 text-xs text-slate-500">
                                            ({percentage.toFixed(1)}%)
                                        </span>

                                    </span>

                                </div>


                                <div className="h-2 overflow-hidden rounded-full bg-slate-100">

                                    <div
                                        className="h-full rounded-full"
                                        style={{
                                            width: `${percentage}%`,
                                            backgroundColor:
                                                COLORS[index % COLORS.length],
                                        }}
                                    />

                                </div>

                            </div>

                        )

                    })}


                    {methodData.length === 0 && (

                        <p className="py-5 text-center text-sm text-slate-500">
                            No payment method information available.
                        </p>

                    )}

                </div>

            </div>


            {/* Course Financial Report */}

            <div className="rounded-xl border border-slate-200 bg-white p-6">

                <h2 className="font-semibold text-slate-900">
                    Course-wise Financial Report
                </h2>

                <p className="mt-1 text-sm text-slate-500">
                    Lifetime financial performance by course.
                </p>


                <div className="mt-5 overflow-x-auto">

                    <table className="w-full whitespace-nowrap text-left text-sm">

                        <thead className="bg-slate-50 text-slate-600">

                            <tr>

                                <th className="p-3">Course</th>

                                <th className="p-3">Accounts</th>

                                <th className="p-3">Original Fees</th>

                                <th className="p-3">Discount</th>

                                <th className="p-3">Payable</th>

                                <th className="p-3">Collected</th>

                                <th className="p-3">Outstanding</th>

                                <th className="p-3">Collection</th>

                            </tr>

                        </thead>


                        <tbody className="divide-y divide-slate-100">

                            {analytics.course_report.map((course) => {

                                const payable = Number(course.payable)

                                const collected = Number(course.collected)

                                const percentage = payable > 0
                                    ? collected / payable * 100
                                    : 100

                                return (

                                    <tr key={course.course_code}>

                                        <td className="p-3">

                                            <p className="font-medium text-slate-900">
                                                {course.course_name}
                                            </p>

                                            <p className="text-xs text-slate-500">
                                                {course.course_code}
                                            </p>

                                        </td>


                                        <td className="p-3">
                                            {course.account_count}
                                        </td>


                                        <td className="p-3">
                                            {formatCurrency(course.original_fee)}
                                        </td>


                                        <td className="p-3 text-purple-600">
                                            {formatCurrency(course.discount)}
                                        </td>


                                        <td className="p-3 font-medium text-blue-600">
                                            {formatCurrency(course.payable)}
                                        </td>


                                        <td className="p-3 font-medium text-green-600">
                                            {formatCurrency(course.collected)}
                                        </td>


                                        <td className="p-3 font-medium text-amber-600">
                                            {formatCurrency(course.outstanding)}
                                        </td>


                                        <td className="p-3">

                                            <div className="min-w-24">

                                                <p className="mb-1 text-xs font-medium text-green-600">
                                                    {percentage.toFixed(1)}%
                                                </p>

                                                <div className="h-2 overflow-hidden rounded-full bg-slate-100">

                                                    <div
                                                        className="h-full rounded-full bg-green-500"
                                                        style={{
                                                            width: `${Math.min(
                                                                100,
                                                                Math.max(0, percentage)
                                                            )}%`,
                                                        }}
                                                    />

                                                </div>

                                            </div>

                                        </td>

                                    </tr>

                                )

                            })}


                            {analytics.course_report.length === 0 && (

                                <tr>

                                    <td
                                        colSpan={8}
                                        className="p-10 text-center text-slate-500"
                                    >
                                        No course financial records found.
                                    </td>

                                </tr>

                            )}

                        </tbody>

                    </table>

                </div>

            </div>


            {/* Information */}

            <div className="flex items-start gap-3 rounded-xl border border-blue-200 bg-blue-50 p-4 text-sm text-blue-700">

                <AlertCircle
                    size={20}
                    className="shrink-0"
                />

                <p>

                    Financial analytics include completed payments only.
                    Cancelled payments are excluded from collection totals.
                    Outstanding balances reflect the current financial position.

                </p>

            </div>

        </div>

    )

}