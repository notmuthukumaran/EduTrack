import { useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'

import {
    ArrowLeft,
    History,
    ShieldCheck,
    ChevronDown,
    ChevronUp,
    ChevronLeft,
    ChevronRight,
    RefreshCw,
    UserRound,
    Clock,
    FilePlus,
    Pencil,
    CalendarPlus,
    CalendarDays,
    CreditCard,
    Ban,
} from 'lucide-react'

import { getFeeAuditHistory } from '../../api/fees'

import PageHeader from '../../components/common/PageHeader'
import LoadingState from '../../components/common/LoadingState'
import ErrorState from '../../components/common/ErrorState'


const actionStyles = {

    created: {
        icon: FilePlus,
        color: 'bg-blue-100 text-blue-700',
    },

    updated: {
        icon: Pencil,
        color: 'bg-purple-100 text-purple-700',
    },

    installment_added: {
        icon: CalendarPlus,
        color: 'bg-indigo-100 text-indigo-700',
    },

    installment_updated: {
        icon: CalendarDays,
        color: 'bg-amber-100 text-amber-700',
    },

    payment_added: {
        icon: CreditCard,
        color: 'bg-green-100 text-green-700',
    },

    payment_cancelled: {
        icon: Ban,
        color: 'bg-red-100 text-red-700',
    },

}


const formatCurrency = (amount) =>
    Number(amount || 0).toLocaleString('en-IN', {
        style: 'currency',
        currency: 'INR',
    })


function formatDateTime(value) {

    if (!value) return '—'

    return new Date(value).toLocaleString('en-IN', {

        timeZone: 'Asia/Kolkata',

        dateStyle: 'medium',

        timeStyle: 'short',

    })

}


function formatLabel(value) {

    return value

        .replaceAll('_', ' ')

        .replaceAll('.', ' / ')

        .replace(/\b\w/g, (letter) =>
            letter.toUpperCase()
        )

}


function flattenData(data, prefix = '') {

    const result = {}

    Object.entries(data || {}).forEach(
        ([key, value]) => {

            const field = prefix
                ? `${prefix}.${key}`
                : key

            if (
                value !== null
                && typeof value === 'object'
                && !Array.isArray(value)
            ) {

                Object.assign(
                    result,
                    flattenData(value, field)
                )

            } else {

                result[field] = value

            }

        }
    )

    return result

}


function formatValue(field, value) {

    if (
        value === undefined
        || value === null
        || value === ''
    ) {
        return '—'
    }

    if (typeof value === 'boolean') {

        return value ? 'Yes' : 'No'

    }

    if (typeof value === 'object') {

        return JSON.stringify(value)

    }

    const fieldName = field.split('.').pop()

    const currencyFields = [

        'original_fee',

        'discount',

        'total_fee',

        'paid_amount',

        'balance_amount',

        'amount',

        'agreed_fee',

        'balance_after_cancellation',

        'scheduled_amount',

        'unscheduled_amount',

    ]

    if (
        currencyFields.includes(fieldName)
        && Number.isFinite(Number(value))
    ) {

        return formatCurrency(value)

    }

    if (
        fieldName.endsWith('_at')
        && !Number.isNaN(Date.parse(value))
    ) {

        return formatDateTime(value)

    }

    return String(value)

}


function AuditComparison({ previousData, updatedData }) {

    const previous = flattenData(previousData)

    const updated = flattenData(updatedData)

    const fields = [

        ...new Set([

            ...Object.keys(previous),

            ...Object.keys(updated),

        ]),

    ]


    if (fields.length === 0) {

        return (

            <p className="rounded-lg bg-slate-50 p-4 text-sm text-slate-500">

                No additional financial values recorded.

            </p>

        )

    }


    return (

        <div className="overflow-x-auto rounded-lg border border-slate-200">

            <table className="w-full text-left text-sm">

                <thead className="bg-slate-50 text-slate-600">

                    <tr>

                        <th className="px-4 py-3">
                            Field
                        </th>

                        <th className="px-4 py-3">
                            Previous Value
                        </th>

                        <th className="px-4 py-3">
                            Updated Value
                        </th>

                    </tr>

                </thead>


                <tbody className="divide-y divide-slate-100">

                    {fields.map((field) => {

                        const oldValue = previous[field]

                        const newValue = updated[field]

                        const changed =
                            JSON.stringify(oldValue)
                            !== JSON.stringify(newValue)

                        return (

                            <tr
                                key={field}
                                className={
                                    changed
                                        ? 'bg-amber-50/40'
                                        : ''
                                }
                            >

                                <td className="px-4 py-3 font-medium text-slate-700">

                                    {formatLabel(field)}

                                </td>


                                <td className={`max-w-xs break-all px-4 py-3 ${
                                    changed && oldValue !== undefined
                                        ? 'text-red-600'
                                        : 'text-slate-500'
                                }`}>

                                    {formatValue(
                                        field,
                                        oldValue
                                    )}

                                </td>


                                <td className={`max-w-xs break-all px-4 py-3 ${
                                    changed && newValue !== undefined
                                        ? 'font-medium text-green-700'
                                        : 'text-slate-500'
                                }`}>

                                    {formatValue(
                                        field,
                                        newValue
                                    )}

                                </td>

                            </tr>

                        )

                    })}

                </tbody>

            </table>

        </div>

    )

}


function AuditCard({ log }) {

    const [expanded, setExpanded] = useState(false)

    const style = actionStyles[log.action] || {

        icon: History,

        color: 'bg-slate-100 text-slate-700',

    }

    const ActionIcon = style.icon


    return (

        <div className="overflow-hidden rounded-xl border border-slate-200 bg-white">

            <button
                type="button"
                onClick={() => setExpanded((value) => !value)}
                aria-expanded={expanded}
                className="flex w-full items-start gap-4 p-5 text-left hover:bg-slate-50"
            >

                <div className={`shrink-0 rounded-xl p-3 ${style.color}`}>

                    <ActionIcon size={22} />

                </div>


                <div className="min-w-0 flex-1">

                    <div className="flex flex-wrap items-center gap-2">

                        <h3 className="font-semibold text-slate-900">

                            {log.action_display
                                || formatLabel(log.action)}

                        </h3>

                    </div>


                    <div className="mt-2 flex flex-wrap gap-x-5 gap-y-2 text-xs text-slate-500">

                        <span className="flex items-center gap-1.5">

                            <UserRound size={14} />

                            {log.performed_by_name
                                || log.performed_by_username
                                || 'Unknown user'}

                        </span>


                        <span className="flex items-center gap-1.5">

                            <Clock size={14} />

                            {formatDateTime(log.created_at)}

                        </span>

                    </div>


                    {log.reason && (

                        <p className="mt-3 break-words text-sm text-slate-600">

                            {log.reason}

                        </p>

                    )}

                </div>


                <div className="shrink-0 text-slate-500">

                    {expanded

                        ? <ChevronUp size={20} />

                        : <ChevronDown size={20} />

                    }

                </div>

            </button>


            {expanded && (

                <div className="space-y-4 border-t border-slate-200 p-5">

                    <div>

                        <h4 className="font-semibold">

                            Financial Changes

                        </h4>

                        <p className="mt-1 text-xs text-slate-500">

                            Compare the recorded previous and updated values.

                        </p>

                    </div>


                    <AuditComparison

                        previousData={log.previous_data}

                        updatedData={log.updated_data}

                    />


                    {log.reason && (

                        <div className="rounded-lg bg-slate-50 p-4">

                            <p className="text-xs font-medium text-slate-500">

                                Reason / Remarks

                            </p>

                            <p className="mt-2 whitespace-pre-wrap break-words text-sm">

                                {log.reason}

                            </p>

                        </div>

                    )}

                </div>

            )}

        </div>

    )

}


export default function FeeAuditHistory() {

    const { id } = useParams()

    const [action, setAction] = useState('')

    const [page, setPage] = useState(1)


    const {
        data,
        isLoading,
        isError,
        isFetching,
        refetch,
    } = useQuery({

        queryKey: [

            'fee-audit',

            id,

            action,

            page,

        ],

        queryFn: () => getFeeAuditHistory(id, {

            action,

            page,

        }),

    })


    if (isLoading) {

        return (

            <LoadingState message="Loading financial audit history..." />

        )

    }


    if (isError || !data) {

        return (

            <ErrorState

                message="Unable to load financial audit history."

                onRetry={refetch}

            />

        )

    }


    const account = data.fee_account

    const logs = data.results || []

    const totalPages = Math.max(

        1,

        Math.ceil((data.count || 0) / 10)

    )


    return (

        <div className="space-y-6">

            <PageHeader

                title="Financial Audit History"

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


            {/* Audit Information */}

            <div className="flex items-start gap-3 rounded-xl border border-blue-200 bg-blue-50 p-5 text-blue-700">

                <ShieldCheck
                    size={26}
                    className="shrink-0"
                />

                <div>

                    <h2 className="font-semibold">

                        Financial Activity Tracking

                    </h2>

                    <p className="mt-1 text-sm">

                        Financial changes are recorded with
                        administrator details, timestamps,
                        previous values and updated values.

                        Audit records cannot be edited or deleted
                        through this page.

                    </p>

                </div>

            </div>


            {/* Financial Summary */}

            <div className="grid gap-4 sm:grid-cols-3">

                <div className="rounded-xl border border-slate-200 bg-white p-5">

                    <p className="text-sm text-slate-500">

                        Total Payable

                    </p>

                    <p className="mt-2 text-2xl font-bold text-blue-600">

                        {formatCurrency(account.total_fee)}

                    </p>

                </div>


                <div className="rounded-xl border border-slate-200 bg-white p-5">

                    <p className="text-sm text-slate-500">

                        Total Paid

                    </p>

                    <p className="mt-2 text-2xl font-bold text-green-600">

                        {formatCurrency(account.paid_amount)}

                    </p>

                </div>


                <div className="rounded-xl border border-slate-200 bg-white p-5">

                    <p className="text-sm text-slate-500">

                        Outstanding Balance

                    </p>

                    <p className="mt-2 text-2xl font-bold text-amber-600">

                        {formatCurrency(account.balance_amount)}

                    </p>

                </div>

            </div>


            {/* Audit Filters */}

            <div className="rounded-xl border border-slate-200 bg-white p-5">

                <div className="flex flex-wrap items-center justify-between gap-4">

                    <div>

                        <h2 className="font-semibold">

                            Financial Activity

                        </h2>

                        <p className="mt-1 text-sm text-slate-500">

                            Matching records: {data.count || 0}

                        </p>

                    </div>


                    <div className="flex flex-wrap gap-2">

                        <select
                            value={action}
                            onChange={(e) => {

                                setAction(e.target.value)

                                setPage(1)

                            }}
                            className="rounded-lg border border-slate-300 bg-white px-4 py-2.5 text-sm"
                        >

                            <option value="">

                                All Activities

                            </option>


                            {(data.action_choices || []).map((item) => (

                                <option

                                    key={item.value}

                                    value={item.value}

                                >

                                    {item.label}

                                </option>

                            ))}

                        </select>


                        <button
                            onClick={() => {

                                setAction('')

                                setPage(1)

                            }}
                            className="rounded-lg border px-4 py-2 text-sm hover:bg-slate-50"
                        >

                            Reset

                        </button>


                        <button
                            onClick={() => refetch()}
                            disabled={isFetching}
                            className="flex items-center gap-2 rounded-lg border px-4 py-2 text-sm"
                        >

                            <RefreshCw

                                size={16}

                                className={
                                    isFetching
                                        ? 'animate-spin'
                                        : ''
                                }

                            />

                            Refresh

                        </button>

                    </div>

                </div>

            </div>


            {/* Audit Records */}

            <div className="space-y-4">

                {logs.map((log) => (

                    <AuditCard

                        key={log.id}

                        log={log}

                    />

                ))}


                {logs.length === 0 && (

                    <div className="rounded-xl border border-slate-200 bg-white p-14 text-center">

                        <History

                            size={42}

                            className="mx-auto mb-4 text-slate-300"

                        />

                        <h3 className="font-medium text-slate-700">

                            No financial activities found.

                        </h3>

                        <p className="mt-2 text-sm text-slate-500">

                            Financial changes will appear here
                            when they are recorded.

                        </p>

                    </div>

                )}

            </div>


            {/* Pagination */}

            <div className="flex flex-wrap items-center justify-between gap-3 rounded-xl border border-slate-200 bg-white p-4">

                <p className="text-sm text-slate-500">

                    Total records: {data.count || 0}

                </p>


                <div className="flex items-center gap-3">

                    <button
                        onClick={() => setPage((value) => value - 1)}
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
                        onClick={() => setPage((value) => value + 1)}
                        disabled={!data.next || isFetching}
                        aria-label="Next page"
                        className="rounded-lg border p-2 disabled:opacity-40"
                    >

                        <ChevronRight size={18} />

                    </button>

                </div>

            </div>

        </div>

    )

}