import { useState } from 'react'

import {
    Link,
    useParams,
    useNavigate,
} from 'react-router-dom'

import {
    useQuery,
    useMutation,
    useQueryClient,
} from '@tanstack/react-query'

import {
    ArrowLeft,
    Save,
    LoaderCircle,
    Info,
} from 'lucide-react'

import { toast } from 'sonner'

import {
    getFeeEnrollment,
    getFeeAccount,
    configureFeeAccount,
    updateFeeAccount,
} from '../../api/fees'

import PageHeader from '../../components/common/PageHeader'
import LoadingState from '../../components/common/LoadingState'
import ErrorState from '../../components/common/ErrorState'


const formatCurrency = (amount) =>
    Number(amount || 0).toLocaleString('en-IN', {
        style: 'currency',
        currency: 'INR',
    })


function FeeFormContent({ record, isEdit, id }) {

    const navigate = useNavigate()
    const queryClient = useQueryClient()

    const [form, setForm] = useState({

        discount: record.discount ?? '0.00',

        discount_reason: record.discount_reason ?? '',

        remarks: record.remarks ?? '',

    })

    const [errors, setErrors] = useState({})

    const originalFee = Number(
        isEdit ? record.original_fee : record.agreed_fee
    )

    const discount = Number(form.discount || 0)

    const paidAmount = Number(record.paid_amount || 0)

    const totalFee = originalFee - discount

    const balance = totalFee - paidAmount

    const discountLocked = (
        isEdit && record.has_installments
    )

    const validDiscount = (
        Number.isFinite(discount)
        && discount >= 0
        && discount <= originalFee
        && totalFee >= paidAmount
    )

    const mutation = useMutation({

        mutationFn: (payload) => (
            isEdit
                ? updateFeeAccount(id, payload)
                : configureFeeAccount(id, payload)
        ),

        onSuccess: async (response) => {

            toast.success(response.message)

            await Promise.all([

                queryClient.invalidateQueries({
                    queryKey: ['fee-enrollments'],
                }),

                queryClient.invalidateQueries({
                    queryKey: ['fee-account'],
                }),

                queryClient.invalidateQueries({
                    queryKey: ['fee-installments'],
                }),

                queryClient.invalidateQueries({
                    queryKey: ['fee-audit'],
                }),

                queryClient.invalidateQueries({
                    queryKey: ['fee-payments'],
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

                queryClient.invalidateQueries({
                    queryKey: ['dashboard'],
                }),

                queryClient.invalidateQueries({
                    queryKey: ['student-fees'],
                }),
                queryClient.invalidateQueries({
    queryKey: ['student-fee-detail'],
}),

            ])

            navigate(
                `/admin/fees/accounts/${response.fee_account.id}`
            )

        },

        onError: (error) => {

            const data = error.response?.data

            if (data && typeof data === 'object') {

                const fieldErrors = {}

                Object.entries(data).forEach(([key, value]) => {

                    if (Array.isArray(value)) {

                        fieldErrors[key] = value.map(
                            (item) => item.message || String(item)
                        ).join(' ')

                    }

                })

                setErrors(fieldErrors)

            }

            toast.error(
                data?.message
                || data?.detail
                || 'Unable to save fee configuration.'
            )

        },

    })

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

        if (mutation.isPending) return

        setErrors({})

        if (!validDiscount) {

            setErrors({
                discount: 'Enter a valid discount amount.',
            })

            return

        }

        if (discount > 0 && !form.discount_reason.trim()) {

            setErrors({
                discount_reason: 'Discount reason is required.',
            })

            return

        }

        mutation.mutate({

            discount: form.discount || '0.00',

            discount_reason: form.discount_reason.trim(),

            remarks: form.remarks.trim(),

        })

    }

    const backPath = isEdit
        ? `/admin/fees/accounts/${id}`
        : '/admin/fees'

    if (!isEdit && record.fee_configured) {

        return (

            <div className="rounded-xl border bg-white p-6">

                <p className="mb-4">
                    A fee account already exists for this enrollment.
                </p>

                <Link
                    to={`/admin/fees/accounts/${record.fee_account_id}`}
                    className="font-medium text-blue-600"
                >
                    View Fee Account
                </Link>

            </div>

        )

    }

    return (

        <div className="space-y-6">

            <PageHeader
                title={isEdit ? 'Edit Fee Configuration' : 'Configure Student Fee'}
                description="Manage course fees, discounts and concessions."
            >

                <Link
                    to={backPath}
                    className="flex items-center gap-2 rounded-lg border bg-white px-4 py-2 text-sm"
                >
                    <ArrowLeft size={16} />
                    Back
                </Link>

            </PageHeader>

            <div className="grid gap-6 xl:grid-cols-3">

                <form
                    onSubmit={handleSubmit}
                    className="space-y-5 rounded-xl border border-slate-200 bg-white p-6 xl:col-span-2"
                >

                    <div className="rounded-lg bg-slate-50 p-4">

                        <p className="text-xs text-slate-500">
                            Student
                        </p>

                        <p className="font-semibold">
                            {record.student_name || record.student_code}
                            {' — '}
                            {record.student_code}
                        </p>

                        <p className="mt-3 text-xs text-slate-500">
                            Course
                        </p>

                        <p className="font-semibold">
                            {record.course_name}
                        </p>

                    </div>

                    <div>

                        <label className="mb-2 block text-sm font-medium">
                            Original Course Fee
                        </label>

                        <input
                            readOnly
                            value={formatCurrency(originalFee)}
                            className="w-full rounded-lg border bg-slate-100 px-4 py-3 text-slate-600"
                        />

                    </div>

                    <div>

                        <label className="mb-2 block text-sm font-medium">
                            Discount / Concession (₹)
                        </label>

                        <input
                            type="number"
                            name="discount"
                            min="0"
                            max={originalFee}
                            step="0.01"
                            value={form.discount}
                            onChange={handleChange}
                            disabled={discountLocked || mutation.isPending}
                            className="w-full rounded-lg border border-slate-300 px-4 py-3 disabled:bg-slate-100"
                        />

                        {errors.discount && (
                            <p className="mt-1 text-sm text-red-600">
                                {errors.discount}
                            </p>
                        )}

                        {discountLocked && (

                            <div className="mt-2 flex gap-2 rounded-lg bg-amber-50 p-3 text-sm text-amber-700">

                                <Info size={18} className="shrink-0" />

                                Discount changes are restricted because
                                an installment schedule exists.

                            </div>

                        )}

                    </div>

                    <div>

                        <label className="mb-2 block text-sm font-medium">
                            Discount Reason {discount > 0 && '*'}
                        </label>

                        <textarea
                            name="discount_reason"
                            rows={3}
                            value={form.discount_reason}
                            onChange={handleChange}
                            required={discount > 0}
                            disabled={mutation.isPending}
                            placeholder="Enter the reason for the discount"
                            className="w-full rounded-lg border border-slate-300 px-4 py-3"
                        />

                        {errors.discount_reason && (
                            <p className="text-sm text-red-600">
                                {errors.discount_reason}
                            </p>
                        )}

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
                            className="w-full rounded-lg border border-slate-300 px-4 py-3"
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

                    <div className="flex justify-end gap-3 border-t pt-5">

                        <Link
                            to={backPath}
                            className="rounded-lg border px-5 py-2.5 text-sm"
                        >
                            Cancel
                        </Link>

                        <button
                            type="submit"
                            disabled={mutation.isPending || !validDiscount}
                            className="flex items-center gap-2 rounded-lg bg-blue-600 px-5 py-2.5 text-sm font-medium text-white disabled:opacity-50"
                        >

                            {mutation.isPending
                                ? <LoaderCircle size={18} className="animate-spin" />
                                : <Save size={18} />}

                            {mutation.isPending
                                ? 'Saving...'
                                : isEdit
                                    ? 'Save Changes'
                                    : 'Configure Fee'}

                        </button>

                    </div>

                </form>

                <div className="h-fit space-y-4 rounded-xl border border-slate-200 bg-white p-6">

                    <h2 className="text-lg font-bold">
                        Fee Summary
                    </h2>

                    <div className="flex justify-between text-sm">

                        <span className="text-slate-500">
                            Original Fee
                        </span>

                        <span className="font-medium">
                            {formatCurrency(originalFee)}
                        </span>

                    </div>

                    <div className="flex justify-between text-sm">

                        <span className="text-slate-500">
                            Discount
                        </span>

                        <span className="font-medium text-green-600">
                            - {formatCurrency(discount)}
                        </span>

                    </div>

                    <div className="border-t pt-4">

                        <p className="text-sm text-slate-500">
                            Total Payable
                        </p>

                        <p className="mt-1 text-3xl font-bold text-blue-600">
                            {validDiscount
                                ? formatCurrency(totalFee)
                                : 'Invalid'}
                        </p>

                    </div>

                    <div className="flex justify-between text-sm">

                        <span className="text-slate-500">
                            Already Paid
                        </span>

                        <span className="font-medium">
                            {formatCurrency(paidAmount)}
                        </span>

                    </div>

                    <div className="border-t pt-4">

                        <p className="text-sm text-slate-500">
                            Outstanding Balance
                        </p>

                        <p className="mt-1 text-2xl font-bold text-amber-600">
                            {validDiscount
                                ? formatCurrency(balance)
                                : 'Invalid'}
                        </p>

                    </div>

                </div>

            </div>

        </div>

    )

}


export default function FeeForm() {

    const { enrollmentId, id } = useParams()

    const isEdit = Boolean(id)

    const recordId = isEdit ? id : enrollmentId

    const {
        data,
        isLoading,
        isError,
        refetch,
    } = useQuery({

        queryKey: [
            isEdit ? 'fee-account' : 'fee-enrollment',
            recordId,
        ],

        queryFn: () => (
            isEdit
                ? getFeeAccount(recordId)
                : getFeeEnrollment(recordId)
        ),

    })

    if (isLoading) {

        return <LoadingState message="Loading fee details..." />

    }

    if (isError || !data) {

        return (
            <ErrorState
                message="Unable to load fee details."
                onRetry={refetch}
            />
        )

    }

    return (

        <FeeFormContent
            key={`${isEdit}-${recordId}`}
            record={data}
            isEdit={isEdit}
            id={recordId}
        />

    )

}