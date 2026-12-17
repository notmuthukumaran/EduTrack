import api from "./axios";


// ==================================================
// LEARNING DASHBOARD
// ==================================================

export const getLearningDashboard = async () => {

    const response = await api.get(
        "learning/dashboard/"
    );

    return response.data;

};


// ==================================================
// LEARNING MATERIALS
// ==================================================

export const getLearningMaterials = async (params = {}) => {

    const response = await api.get(
        "learning/materials/",
        { params }
    );

    return response.data;

};


export const getLearningMaterialOptions = async () => {

    const response = await api.get(
        "learning/materials/options/"
    );

    return response.data;

};


export const createLearningMaterial = async (data) => {

    const response = await api.post(
        "learning/materials/create/",
        data
    );

    return response.data;

};


export const getLearningMaterial = async (id) => {

    const response = await api.get(
        `learning/materials/${id}/`
    );

    return response.data;

};


export const updateLearningMaterial = async (id, data) => {

    const response = await api.patch(
        `learning/materials/${id}/`,
        data
    );

    return response.data;

};


export const changeLearningMaterialStatus = async (id, action) => {

    const response = await api.post(
        `learning/materials/${id}/status/`,
        { action }
    );

    return response.data;

};


// ==================================================
// TOPIC PROGRESS
// ==================================================

export const getLearningProgress = async (params = {}) => {

    const response = await api.get(
        "learning/progress/",
        { params }
    );

    return response.data;

};


export const getLearningProgressDetail = async (enrollmentId) => {

    const response = await api.get(
        `learning/progress/${enrollmentId}/`
    );

    return response.data;

};


export const updateTopicProgress = async (
    enrollmentId,
    topicId,
    data
) => {

    const response = await api.post(

        `learning/progress/${enrollmentId}/topics/${topicId}/`,

        data

    );

    return response.data;

};
// ==================================================
// PRACTICAL TASK MANAGEMENT
// ==================================================

export const getPracticalTasks = async (params = {}) => {

    const response = await api.get(
        "learning/tasks/",
        { params }
    );

    return response.data;

};


export const getPracticalTaskOptions = async () => {

    const response = await api.get(
        "learning/tasks/options/"
    );

    return response.data;

};


export const assignPracticalTask = async (
    enrollmentId,
    data
) => {

    const response = await api.post(
        `learning/tasks/assign/${enrollmentId}/`,
        data
    );

    return response.data;

};


export const getPracticalTaskDetail = async (id) => {

    const response = await api.get(
        `learning/tasks/${id}/`
    );

    return response.data;

};


export const submitPracticalTask = async (id, data) => {

    const response = await api.post(
        `learning/tasks/${id}/submit/`,
        data
    );

    return response.data;

};


export const reviewPracticalTask = async (id, data) => {

    const response = await api.post(
        `learning/tasks/${id}/review/`,
        data
    );

    return response.data;

};


// ==================================================
// PRESENTATION MANAGEMENT
// ==================================================

export const getPresentations = async (params = {}) => {

    const response = await api.get(
        "learning/presentations/",
        { params }
    );

    return response.data;

};


export const schedulePresentation = async (
    enrollmentId,
    data
) => {

    const response = await api.post(
        `learning/presentations/schedule/${enrollmentId}/`,
        data
    );

    return response.data;

};


export const getPresentationDetail = async (id) => {

    const response = await api.get(
        `learning/presentations/${id}/`
    );

    return response.data;

};


export const submitPresentation = async (id, data) => {

    const response = await api.post(
        `learning/presentations/${id}/submit/`,
        data
    );

    return response.data;

};


export const evaluatePresentation = async (id, data) => {

    const response = await api.post(
        `learning/presentations/${id}/evaluate/`,
        data
    );

    return response.data;

};


export const changePresentationStatus = async (id, data) => {

    const response = await api.post(
        `learning/presentations/${id}/status/`,
        data
    );

    return response.data;

};
export async function getLearningAnalytics(params = {}) {

    const response = await api.get(
        "learning/analytics/",
        { params }
    );

    return response.data;

}


export async function exportLearningAnalytics(params = {}) {

    const response = await api.get(
        "learning/analytics/export/",
        {
            params,
            responseType: "blob",
        }
    );

    return response.data;

}


export async function getLearningAuditHistory(params = {}) {

    const response = await api.get(
        "learning/audit-history/",
        { params }
    );

    return response.data;

}