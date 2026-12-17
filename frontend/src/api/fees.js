import api from './axios'


// Get fee enrollments

export const getFeeEnrollments = async (params = {}) => {

    const response = await api.get(
        'fees/enrollments/',
        { params }
    )

    return response.data
}


// Get enrollment fee configuration

export const getFeeEnrollment = async (enrollmentId) => {

    const response = await api.get(
        `fees/enrollments/${enrollmentId}/configure/`
    )

    return response.data
}


// Configure fee account

export const configureFeeAccount = async (
    enrollmentId,
    data
) => {

    const response = await api.post(
        `fees/enrollments/${enrollmentId}/configure/`,
        data
    )

    return response.data
}


// Get fee account details

export const getFeeAccount = async (id) => {

    const response = await api.get(
        `fees/accounts/${id}/`
    )

    return response.data
}


// Update fee account

export const updateFeeAccount = async (id, data) => {

    const response = await api.patch(
        `fees/accounts/${id}/`,
        data
    )

    return response.data
}
// Get fee installments

export const getFeeInstallments = async (accountId) => {

    const response = await api.get(
        `fees/accounts/${accountId}/installments/`
    )

    return response.data
}


// Create installment

export const createFeeInstallment = async (
    accountId,
    data
) => {

    const response = await api.post(
        `fees/accounts/${accountId}/installments/`,
        data
    )

    return response.data
}


// Get installment details

export const getFeeInstallment = async (
    installmentId
) => {

    const response = await api.get(
        `fees/installments/${installmentId}/`
    )

    return response.data
}


// Update installment

export const updateFeeInstallment = async (
    installmentId,
    data
) => {

    const response = await api.patch(
        `fees/installments/${installmentId}/`,
        data
    )

    return response.data
}
// Get payment history

export const getFeePayments = async (
    accountId,
    params = {}
) => {

    const response = await api.get(
        `fees/accounts/${accountId}/payments/`,
        { params }
    )

    return response.data
}


// Record fee payment

export const recordFeePayment = async (
    accountId,
    data
) => {

    const response = await api.post(
        `fees/accounts/${accountId}/payments/`,
        data
    )

    return response.data
}


// Get payment cancellation details

export const getPaymentCancellation = async (
    paymentId
) => {

    const response = await api.get(
        `fees/payments/${paymentId}/cancel/`
    )

    return response.data
}


// Cancel fee payment

export const cancelFeePayment = async (
    paymentId,
    data
) => {

    const response = await api.post(
        `fees/payments/${paymentId}/cancel/`,
        data
    )

    return response.data
}


// Get payment receipt

export const getFeeReceipt = async (
    paymentId
) => {

    const response = await api.get(
        `fees/payments/${paymentId}/receipt/`
    )

    return response.data
}


// Get financial audit history

export const getFeeAuditHistory = async (
    accountId,
    params = {}
) => {

    const response = await api.get(
        `fees/accounts/${accountId}/audit/`,
        { params }
    )

    return response.data
}
// Student Fees

export async function getStudentFees() {

    const response = await api.get('student/fees/')

    return response.data

}
export async function getStudentFeeDetail(
    accountId,
    params = {}
) {

    const response = await api.get(

        `student/fees/${accountId}/`,

        {
            params,
        }

    )

    return response.data

}
// Financial Analytics

export async function getFeeAnalytics(params = {}) {

    const response = await api.get(

        'fees/analytics/',

        {
            params,
        }

    )

    return response.data

}
// Pending Fees

export async function getPendingFees(params = {}) {

    const response = await api.get(

        'fees/pending/',

        {
            params,
        }

    )

    return response.data

}


// Installment Tracking

export async function getAdminInstallmentTracking(accountId) {

    const response = await api.get(

        `fees/accounts/${accountId}/tracking/`

    )

    return response.data

}
// Export Financial Analytics CSV

export async function exportFeeAnalytics(params = {}) {

    const response = await api.get(

        'fees/analytics/export/',

        {

            params,

            responseType: 'blob',

        }

    )

    return response.data

}