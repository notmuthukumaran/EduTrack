import { useState } from 'react'
import { Link, useParams } from 'react-router-dom'

import {
    useQuery,
    useMutation,
    useQueryClient,
} from '@tanstack/react-query'

import {
    ArrowLeft,
    Plus,
    Pencil,
    CalendarDays,
    Save,
    X,
    AlertCircle,
    CheckCircle,
    LoaderCircle,
} from 'lucide-react'

import { toast } from 'sonner'

import {
    getFeeInstallments,
    createFeeInstallment,
    updateFeeInstallment,
} from '../../api/fees'

import PageHeader from '../../components/common/PageHeader'
import LoadingState from '../../components/common/LoadingState'
import ErrorState from '../../components/common/ErrorState'


const formatCurrency = (amount) =>
    Number(amount || 0).toLocaleString('en-IN', {
        style: 'currency',
        currency: 'INR',
    })


const inputClass =
    'w-full rounded-lg border border-slate-300 px-4 py-2.5 text-sm outline-none focus:border-blue-500 disabled:bg-slate-100'


function SummaryCard({ title, amount, color }) {

    return (

        <div className="rounded-xl border border-slate-200 bg-white p-5">

            <p className="text-sm text-slate-500">
                {title}
            </p>

            <p className={`mt-2 text-2xl font-bold ${color}`}>
                {formatCurrency(amount)}
            </p>

        </div>

    )

}


export default function FeeInstallments() {

    const { id } = useParams()

    const queryClient = useQueryClient()

    const [form, setForm] = useState(null)

    const [editingId, setEditingId] = useState(null)

    const [errors, setErrors] = useState({})


    const {
        data,
        isLoading,
        isError,
        refetch,
    } = useQuery({

        queryKey: ['fee-installments', id],

        queryFn: () => getFeeInstallments(id),

    })


    const mutation = useMutation({

        mutationFn: ({ installmentId, payload }) => (

            installmentId

                ? updateFeeInstallment(
                    installmentId,
                    payload
                )

                : createFeeInstallment(
                    id,
                    payload
                )

        ),

        onSuccess: async (response) => {

            toast.success(response.message)

            setForm(null)

            setEditingId(null)

            setErrors({})

            await Promise.all([

                queryClient.invalidateQueries({
                    queryKey: ['fee-installments'],
                }),

                queryClient.invalidateQueries({
                    queryKey: ['fee-account'],
                }),

                queryClient.invalidateQueries({
                    queryKey: ['fee-payments'],
                }),

                queryClient.invalidateQueries({
                    queryKey: ['fee-audit'],
                }),

                queryClient.invalidateQueries({
                    queryKey: ['student-fees'],
                }),
                queryClient.invalidateQueries({
    queryKey: ['student-fee-detail'],
}),

                queryClient.invalidateQueries({
                    queryKey: ['fee-analytics'],
                }),
                queryClient.invalidateQueries({
    queryKey: ['pending-fees'],
}),

queryClient.invalidateQueries({
    queryKey: ['fee-tracking'],
}),

            ])

        },

        onError: (error) => {

            const response = error.response?.data

            const fieldErrors = {}

            if (response && typeof response === 'object') {

                Object.entries(response).forEach(
                    ([key, value]) => {

                        if (Array.isArray(value)) {

                            fieldErrors[key] = value.map(
                                (item) =>
                                    item.message || String(item)
                            ).join(' ')

                        }

                    }
                )

            }

            setErrors(fieldErrors)

            toast.error(
                response?.message
                || response?.detail
                || 'Unable to save installment.'
            )

        },

    })


    function openAddForm() {

        setEditingId(null)

        setErrors({})

        setForm({

            installment_number:
                data.next_installment_number,

            amount:
                Number(
                    data.summary.unscheduled_amount
                ).toFixed(2),

            due_date:
                data.today < data.fee_account.enrollment_date
                    ? data.fee_account.enrollment_date
                    : data.today,

            remarks: '',

        })

    }


    function openEditForm(installment) {

        setEditingId(installment.id)

        setErrors({})

        setForm({

            installment_number:
                installment.installment_number,

            amount: installment.amount,

            due_date: installment.due_date,

            remarks: installment.remarks || '',

        })

    }


    function closeForm() {

        if (mutation.isPending) return

        setForm(null)

        setEditingId(null)

        setErrors({})

    }


    function handleChange(e) {

        const { name, value } = e.target

        setForm((previous) => ({

            ...previous,

            [name]: value,

        }))

        setErrors((previous) => ({

            ...previous,

            [name]: '',

        }))

    }


    function handleSubmit(e) {

        e.preventDefault()

        if (mutation.isPending || data.payments_exist) {
            return
        }

        setErrors({})

        mutation.mutate({

            installmentId: editingId,

            payload: {

                installment_number:
                    Number(form.installment_number),

                amount: form.amount,

                due_date: form.due_date,

                remarks: form.remarks.trim(),

            },

        })

    }


    if (isLoading) {

        return (
            <LoadingState message="Loading installments..." />
        )

    }


    if (isError || !data) {

        return (

            <ErrorState
                message="Unable to load installment details."
                onRetry={refetch}
            />

        )

    }


    const account = data.fee_account

    const installments = data.installments || []

    const summary = data.summary

    const scheduledAmount = installments.reduce(

        (total, installment) =>
            total + Number(installment.amount),

        0

    )

    const editingInstallment = installments.find(
        (item) => item.id === editingId
    )

    const maximumAmount = (

        Number(summary.unscheduled_amount)

        + Number(editingInstallment?.amount || 0)

    ).toFixed(2)


    return (

        <div className="space-y-6">

            <PageHeader
                title="Installment Management"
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

                    <button
                        onClick={openAddForm}
                        disabled={
                            !data.can_add_installment
                            || mutation.isPending
                        }
                        className="flex items-center gap-2 rounded-lg bg-blue-600 px-4 py-2 text-sm text-white disabled:opacity-50"
                    >
                        <Plus size={18} />
                        Add Installment
                    </button>

                </div>

            </PageHeader>


            {/* Financial Summary */}

            <div className="grid gap-4 sm:grid-cols-3">

                <SummaryCard
                    title="Total Payable"
                    amount={account.total_fee}
                    color="text-blue-600"
                />

                <SummaryCard
                    title="Scheduled Amount"
                    amount={scheduledAmount}
                    color="text-green-600"
                />

                <SummaryCard
                    title="Unscheduled Amount"
                    amount={summary.unscheduled_amount}
                    color="text-amber-600"
                />

            </div>


            {/* Schedule Status */}

            {summary.schedule_complete ? (

                <div className="flex items-center gap-3 rounded-xl border border-green-200 bg-green-50 p-4 text-sm text-green-700">

                    <CheckCircle size={20} />

                    Installment schedule is complete.

                </div>

            ) : installments.length > 0 ? (

                <div className="flex items-center gap-3 rounded-xl border border-amber-200 bg-amber-50 p-4 text-sm text-amber-700">

                    <AlertCircle size={20} />

                    Complete the installment schedule before recording payments.

                </div>

            ) : (

                <div className="rounded-xl border border-blue-200 bg-blue-50 p-4 text-sm text-blue-700">

                    No installment schedule configured.
                    Direct payments are allowed.

                </div>

            )}


            {data.payments_exist && (

                <div className="flex items-center gap-3 rounded-xl border border-amber-200 bg-amber-50 p-4 text-sm text-amber-700">

                    <AlertCircle size={20} />

                    Installment changes are restricted because completed payments exist.

                </div>

            )}


            {/* Add and Edit Form */}

            {form && (

                <form
                    onSubmit={handleSubmit}
                    className="space-y-5 rounded-xl border border-slate-200 bg-white p-6"
                >

                    <div className="flex items-center justify-between">

                        <h2 className="text-lg font-semibold">

                            {editingId
                                ? 'Edit Installment'
                                : 'Add Installment'}

                        </h2>

                        <button
                            type="button"
                            onClick={closeForm}
                            disabled={mutation.isPending}
                            aria-label="Close installment form"
                        >
                            <X size={20} />
                        </button>

                    </div>


                    <div className="grid gap-5 md:grid-cols-3">

                        <div>

                            <label className="mb-2 block text-sm font-medium">
                                Installment Number
                            </label>

                            <input
                                type="number"
                                name="installment_number"
                                min="1"
                                step="1"
                                required
                                value={form.installment_number}
                                onChange={handleChange}
                                disabled={mutation.isPending}
                                className={inputClass}
                            />

                            {errors.installment_number && (

                                <p className="mt-1 text-sm text-red-600">
                                    {errors.installment_number}
                                </p>

                            )}

                        </div>


                        <div>

                            <label className="mb-2 block text-sm font-medium">
                                Amount (₹)
                            </label>

                            <input
                                type="number"
                                name="amount"
                                min="0.01"
                                max={maximumAmount}
                                step="0.01"
                                required
                                value={form.amount}
                                onChange={handleChange}
                                disabled={mutation.isPending}
                                className={inputClass}
                            />

                            <p className="mt-1 text-xs text-slate-500">

                                Maximum: {formatCurrency(maximumAmount)}

                            </p>

                            {errors.amount && (

                                <p className="mt-1 text-sm text-red-600">
                                    {errors.amount}
                                </p>

                            )}

                        </div>


                        <div>

                            <label className="mb-2 block text-sm font-medium">
                                Due Date
                            </label>

                            <input
                                type="date"
                                name="due_date"
                                min={account.enrollment_date}
                                required
                                value={form.due_date}
                                onChange={handleChange}
                                disabled={mutation.isPending}
                                className={inputClass}
                            />

                            {errors.due_date && (

                                <p className="mt-1 text-sm text-red-600">
                                    {errors.due_date}
                                </p>

                            )}

                        </div>

                    </div>


                    <div>

                        <label className="mb-2 block text-sm font-medium">
                            Remarks
                        </label>

                        <textarea
                            name="remarks"
                            rows={3}
                            value={form.remarks}
                            onChange={handleChange}
                            disabled={mutation.isPending}
                            placeholder="Optional remarks"
                            className={inputClass}
                        />

                        {errors.remarks && (

                            <p className="text-sm text-red-600">
                                {errors.remarks}
                            </p>

                        )}

                    </div>


                    {errors.__all__ && (

                        <p className="rounded-lg bg-red-50 p-3 text-sm text-red-600">
                            {errors.__all__}
                        </p>

                    )}


                    <div className="flex justify-end gap-3 border-t pt-4">

                        <button
                            type="button"
                            onClick={closeForm}
                            disabled={mutation.isPending}
                            className="rounded-lg border px-4 py-2 text-sm"
                        >
                            Cancel
                        </button>

                        <button
                            type="submit"
                            disabled={
                                mutation.isPending
                                || data.payments_exist
                            }
                            className="flex items-center gap-2 rounded-lg bg-blue-600 px-4 py-2 text-sm text-white disabled:opacity-50"
                        >

                            {mutation.isPending

                                ? <LoaderCircle
                                    size={18}
                                    className="animate-spin"
                                />

                                : <Save size={18} />

                            }

                            {mutation.isPending
                                ? 'Saving...'
                                : 'Save Installment'}

                        </button>

                    </div>

                </form>

            )}


            {/* Installment Table */}

            <div className="overflow-hidden rounded-xl border border-slate-200 bg-white">

                <div className="border-b p-5">

                    <h2 className="font-semibold">
                        Installment Schedule
                    </h2>

                    <p className="mt-1 text-sm text-slate-500">
                        Total installments: {installments.length}
                    </p>

                </div>

                <div className="overflow-x-auto">

                    <table className="w-full whitespace-nowrap text-left text-sm">

                        <thead className="bg-slate-50 text-slate-600">

                            <tr>
                                <th className="px-5 py-4">Installment</th>
                                <th className="px-5 py-4">Amount</th>
                                <th className="px-5 py-4">Due Date</th>
                                <th className="px-5 py-4">Remarks</th>
                                <th className="px-5 py-4">Actions</th>
                            </tr>

                        </thead>

                        <tbody className="divide-y divide-slate-100">

                            {installments.map((installment) => (

                                <tr
                                    key={installment.id}
                                    className="hover:bg-slate-50"
                                >

                                    <td className="px-5 py-4 font-medium">

                                        Installment {installment.installment_number}

                                    </td>

                                    <td className="px-5 py-4 font-semibold">

                                        {formatCurrency(installment.amount)}

                                    </td>

                                    <td className="px-5 py-4">

                                        {installment.due_date}

                                    </td>

                                    <td className="max-w-xs whitespace-normal px-5 py-4 text-slate-500">

                                        {installment.remarks || '—'}

                                    </td>

                                    <td className="px-5 py-4">

                                        <button
                                            onClick={() =>
                                                openEditForm(installment)
                                            }
                                            disabled={
                                                data.payments_exist
                                                || mutation.isPending
                                            }
                                            className="inline-flex items-center gap-2 rounded-lg bg-blue-50 px-3 py-2 text-blue-600 disabled:opacity-40"
                                        >

                                            <Pencil size={15} />

                                            Edit

                                        </button>

                                    </td>

                                </tr>

                            ))}


                            {installments.length === 0 && (

                                <tr>

                                    <td
                                        colSpan={5}
                                        className="px-5 py-14 text-center text-slate-500"
                                    >

                                        <CalendarDays
                                            size={36}
                                            className="mx-auto mb-3 text-slate-300"
                                        />

                                        No installments configured.

                                    </td>

                                </tr>

                            )}

                        </tbody>

                    </table>

                </div>

            </div>

        </div>

    )

}