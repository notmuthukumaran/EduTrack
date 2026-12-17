import api from "./axios";


// Student leave history

export const getStudentLeaves = async (params = {}) => {

    const response = await api.get(
        "student/leaves/",
        { params }
    );

    return response.data;

};


// Submit leave application

export const applyStudentLeave = async (data) => {

    const response = await api.post(
        "student/leaves/",
        data
    );

    return response.data;

};


// Student leave details

export const getStudentLeaveDetail = async (id) => {

    const response = await api.get(
        `student/leaves/${id}/`
    );

    return response.data;

};


// Cancel student leave

export const cancelStudentLeave = async (id, data) => {

    const response = await api.post(
        `student/leaves/${id}/cancel/`,
        data
    );

    return response.data;

};
// ==================================================
// ADMIN LEAVE MANAGEMENT
// ==================================================


// Admin leave list

export const getAdminLeaves = async (params = {}) => {

    const response = await api.get(
        "leaves/",
        { params }
    );

    return response.data;

};


// Admin leave details

export const getAdminLeaveDetail = async (id) => {

    const response = await api.get(
        `leaves/${id}/`
    );

    return response.data;

};


// Approve or reject leave

export const reviewLeave = async (id, data) => {

    const response = await api.post(
        `leaves/${id}/review/`,
        data
    );

    return response.data;

};


// Admin leave cancellation

export const cancelAdminLeave = async (id, data) => {

    const response = await api.post(
        `leaves/${id}/cancel/`,
        data
    );

    return response.data;

};


// Leave audit history

export const getLeaveAuditHistory = async (
    id,
    params = {}
) => {

    const response = await api.get(
        `leaves/${id}/audit/`,
        { params }
    );

    return response.data;

};
// Leave Analytics

export const getLeaveAnalytics = async (params = {}) => {

    const response = await api.get(
        "leaves/analytics/",
        { params }
    );

    return response.data;

};


// Leave Analytics CSV Export

export const exportLeaveAnalytics = async (params = {}) => {

    const response = await api.get(
        "leaves/analytics/export/",
        {
            params,
            responseType: "blob",
        }
    );

    return response.data;

};