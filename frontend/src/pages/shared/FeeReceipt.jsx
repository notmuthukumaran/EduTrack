import { Link, useParams } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'

import {
    ArrowLeft,
    Printer,
    Receipt,
    CheckCircle,
    AlertTriangle,
} from 'lucide-react'

import { useAuth } from '../../hooks/useAuth'
import { getFeeReceipt } from '../../api/fees'

import PageHeader from '../../components/common/PageHeader'
import LoadingState from '../../components/common/LoadingState'
import ErrorState from '../../components/common/ErrorState'

import './FeeReceipt.css'


const formatCurrency = (amount) =>
    Number(amount || 0).toLocaleString('en-IN', {
        style: 'currency',
        currency: 'INR',
    })


function ReceiptField({ label, value }) {

    return (

        <div>

            <p className="text-sm text-slate-500">
                {label}
            </p>

            <p className="mt-1 break-words font-medium">
                {value ?? '—'}
            </p>

        </div>

    )

}


export default function FeeReceipt() {

    const { paymentId } = useParams()

    const { user } = useAuth()

    const {
        data,
        isLoading,
        isError,
        refetch,
    } = useQuery({

        queryKey: [
            'fee-receipt',
            user?.id,
            paymentId,
        ],

        queryFn: () => getFeeReceipt(paymentId),

        staleTime: 0,

    })


    if (isLoading) {

        return (
            <LoadingState message="Loading payment receipt..." />
        )

    }


    if (isError || !data) {

        return (

            <ErrorState
                message="Unable to load payment receipt."
                onRetry={refetch}
            />

        )

    }


    const payment = data.payment

    const account = data.fee_account

    const student = data.student

    const course = data.course

    const isCancelled = data.is_cancelled

    const branding = data.branding || {}
    const instituteName = branding.institute_name || data.institute_name || 'EduTrack'
    const showPaymentDetails = !isCancelled && Number(account.balance_amount) > 0 && Boolean(branding.upi_id || branding.payment_qr || branding.payment_instructions)

    const backPath = user?.role === 'admin'
    ? `/admin/fees/accounts/${account.id}/payments`
    : `/student/fees/${account.id}`


    function handlePrint() {

        window.print()

    }


    return (

        <div className="space-y-6">

            {/* Page Actions */}

            <div className="receipt-no-print">

                <PageHeader
                    title="Payment Receipt"
                    description="View, print or save the payment receipt as PDF."
                >

                    <div className="flex flex-wrap gap-2">

                        <Link
                            to={backPath}
                            className="flex items-center gap-2 rounded-lg border bg-white px-4 py-2 text-sm"
                        >

                            <ArrowLeft size={16} />

                            Back

                        </Link>

                        <button
                            onClick={handlePrint}
                            className="flex items-center gap-2 rounded-lg bg-blue-600 px-4 py-2 text-sm text-white hover:bg-blue-700"
                        >

                            <Printer size={18} />

                            Print / Save PDF

                        </button>

                    </div>

                </PageHeader>

            </div>


            {/* Printable Receipt */}

            <div
                id="printable-fee-receipt"
                className="mx-auto max-w-3xl rounded-xl border border-slate-200 bg-white p-3 text-slate-900 shadow-sm sm:p-10"
            >

                {/* Institute Branding */}

                <div className="border-b-2 border-slate-800 pb-6 text-center">

                    {branding.logo ? (
                        <img src={branding.logo} alt={`${instituteName} logo`} className="mx-auto mb-4 h-20 w-32 object-contain" />
                    ) : (
                        <div className="mx-auto mb-4 flex h-16 w-16 items-center justify-center rounded-xl bg-blue-100 text-blue-600">
                            <Receipt size={32} />
                        </div>
                    )}

                    <h1 className="break-words text-2xl font-bold sm:text-3xl">

                        {instituteName}

                    </h1>

                    {branding.address && <p className="mt-2 whitespace-pre-line break-words text-sm text-slate-600">{branding.address}</p>}
                    <p className="mt-1 break-words text-sm text-slate-500">
                        {[branding.phone, branding.email, branding.website].filter(Boolean).join(' | ')}
                    </p>

                    <h2 className="mt-5 text-xl font-semibold uppercase tracking-widest">

                        Fee Payment Receipt

                    </h2>

                </div>


                {/* Cancelled Receipt Warning */}

                {isCancelled && (

                    <div className="mt-6 flex items-center justify-center gap-3 rounded-lg border-2 border-red-500 bg-red-50 p-4 text-red-700">

                        <AlertTriangle size={24} />

                        <div>

                            <p className="text-lg font-bold">

                                CANCELLED RECEIPT

                            </p>

                            <p className="text-sm">

                                This payment is no longer valid.

                            </p>

                        </div>

                    </div>

                )}


                {/* Receipt Information */}

                <div className="grid min-w-0 gap-4 sm:gap-5 border-b border-slate-200 py-6 sm:grid-cols-2">

                    <ReceiptField
                        label="Receipt Number"
                        value={payment.receipt_number}
                    />

                    <ReceiptField
                        label="Payment Date"
                        value={payment.payment_date}
                    />

                </div>


                {/* Student Information */}

                <div className="border-b border-slate-200 py-6">

                    <h3 className="mb-5 font-semibold">

                        Student Information

                    </h3>

                    <div className="grid min-w-0 gap-4 sm:gap-5 sm:grid-cols-2">

                        <ReceiptField
                            label="Student Name"
                            value={student.full_name}
                        />

                        <ReceiptField
                            label="Student ID"
                            value={student.student_id}
                        />

                        <ReceiptField
                            label="Course Name"
                            value={course.course_name}
                        />

                        <ReceiptField
                            label="Course Code"
                            value={course.course_code}
                        />

                    </div>

                </div>


                {/* Payment Information */}

                <div className="border-b border-slate-200 py-6">

                    <h3 className="mb-5 font-semibold">

                        Payment Information

                    </h3>

                    <div className="grid min-w-0 gap-4 sm:gap-5 sm:grid-cols-2">

                        <ReceiptField
                            label="Payment Method"
                            value={payment.payment_method_display}
                        />

                        <ReceiptField
                            label="Transaction Reference"
                            value={payment.transaction_reference || '—'}
                        />

                        <ReceiptField
                            label="Payment Status"
                            value={payment.status_display}
                        />

                        {user?.role === 'admin' && (

                            <ReceiptField
                                label="Received By"
                                value={
                                    payment.received_by_name
                                    || payment.received_by_username
                                    || '—'
                                }
                            />

                        )}

                    </div>

                    <div className={`mt-6 rounded-xl border p-5 text-center ${
                        isCancelled
                            ? 'border-red-200 bg-red-50'
                            : 'border-green-200 bg-green-50'
                    }`}>

                        <p className="text-sm font-medium">

                            {isCancelled
                                ? 'Cancelled Payment Amount'
                                : 'Amount Received'}

                        </p>

                        <p className={`mt-2 break-words text-2xl font-bold sm:text-4xl ${
                            isCancelled
                                ? 'text-red-600 line-through'
                                : 'text-green-700'
                        }`}>

                            {formatCurrency(payment.amount)}

                        </p>

                        {!isCancelled && (

                            <div className="mt-3 flex items-center justify-center gap-2 text-sm text-green-700">

                                <CheckCircle size={18} />

                                Payment Recorded

                            </div>

                        )}

                    </div>

                </div>


                {/* Financial Summary */}

                <div className="py-6">

                    <h3 className="mb-4 font-semibold">

                        Current Fee Account Summary

                    </h3>

                    <table className="w-full text-sm">

                        <tbody className="divide-y divide-slate-200">

                            <tr>

                                <td className="py-3">
                                    Original Course Fee
                                </td>

                                <td className="py-3 text-right font-medium">

                                    {formatCurrency(account.original_fee)}

                                </td>

                            </tr>

                            <tr>

                                <td className="py-3">
                                    Discount / Concession
                                </td>

                                <td className="py-3 text-right font-medium">

                                    {formatCurrency(account.discount)}

                                </td>

                            </tr>

                            <tr>

                                <td className="py-3 font-medium">
                                    Total Payable
                                </td>

                                <td className="py-3 text-right font-semibold">

                                    {formatCurrency(account.total_fee)}

                                </td>

                            </tr>

                            <tr>

                                <td className="py-3">
                                    Total Amount Paid
                                </td>

                                <td className="py-3 text-right font-semibold text-green-700">

                                    {formatCurrency(account.paid_amount)}

                                </td>

                            </tr>

                            <tr className="bg-slate-50">

                                <td className="px-1 py-4 font-bold sm:px-3">

                                    Outstanding Balance

                                </td>

                                <td className="px-1 py-4 text-right text-sm font-bold sm:px-3 sm:text-lg">

                                    {formatCurrency(account.balance_amount)}

                                </td>

                            </tr>

                        </tbody>

                    </table>

                    <p className="mt-3 text-xs text-slate-500">

                        The fee account summary reflects the current
                        balance, not the historical balance on the
                        original payment date.

                    </p>

                </div>


                {/* Cancellation Information */}

                {isCancelled && (

                    <div className="mb-6 space-y-3 rounded-lg border border-red-200 bg-red-50 p-4">

                        <h3 className="font-semibold text-red-700">

                            Cancellation Information

                        </h3>

                        <ReceiptField
                            label="Cancelled At"
                            value={
                                payment.cancelled_at
                                    ? new Date(
                                        payment.cancelled_at
                                    ).toLocaleString('en-IN', {
                                        timeZone: 'Asia/Kolkata',
                                    })
                                    : '—'
                            }
                        />

                        {user?.role === 'admin' && (

                            <>

                                <ReceiptField
                                    label="Cancellation Reason"
                                    value={payment.cancellation_reason}
                                />

                                <ReceiptField
                                    label="Cancelled By"
                                    value={
                                        payment.cancelled_by_name
                                        || payment.cancelled_by_username
                                        || '—'
                                    }
                                />

                            </>

                        )}

                    </div>

                )}


                {showPaymentDetails && (
                    <section className="mb-6 break-inside-avoid rounded-lg border border-slate-200 p-4">
                        <h3 className="font-semibold">Pay Remaining Fees</h3>
                        <p className="mt-1 text-sm text-slate-600">For future payments only. This is not a request to pay the recorded amount again.</p>
                        {branding.upi_id && <div className="mt-3"><ReceiptField label="UPI ID" value={branding.upi_id} /></div>}
                        {branding.payment_qr && <img src={branding.payment_qr} alt="Institute payment QR code" className="mt-3 h-auto w-36 max-w-full object-contain" />}
                        {branding.payment_instructions && <p className="mt-3 whitespace-pre-line break-words text-sm">{branding.payment_instructions}</p>}
                        <p className="mt-2 text-xs text-slate-500">Verify the recipient before paying. Payments must be confirmed by the institute.</p>
                    </section>
                )}

                {/* Receipt Footer */}

                <div className="border-t-2 border-slate-800 pt-6 text-center">

                    <p className="whitespace-pre-line break-words text-sm font-medium">

                        {isCancelled

                            ? 'This receipt is retained for record purposes only.'

                            : (branding.receipt_footer || 'Thank you for your payment.')}

                    </p>

                    <p className="mt-3 text-xs text-slate-500">

                        This is a computer-generated receipt.

                    </p>

                    <p className="mt-1 text-xs text-slate-500">

                        Generated by {instituteName}

                    </p>

                </div>

            </div>

        </div>

    )

}