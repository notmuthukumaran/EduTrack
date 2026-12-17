import api from "./axios";

export async function getAnnouncements(params = {}) {
    const response = await api.get("announcements/", { params });
    return response.data;
}

export async function getAnnouncementOptions() {
    const response = await api.get("announcements/options/");
    return response.data;
}

export async function createAnnouncement(data) {
    const response = await api.post("announcements/create/", data);
    return response.data;
}

export async function getAnnouncementDetail(id) {
    const response = await api.get(`announcements/${id}/`);
    return response.data;
}

export async function updateAnnouncement(id, data) {
    const response = await api.put(`announcements/${id}/`, data);
    return response.data;
}

export async function announcementAction(id, action) {
    const response = await api.post(
        `announcements/${id}/action/`,
        { action }
    );
    return response.data;
}

export async function getMyAnnouncements(params = {}) {
    const response = await api.get(
        "announcements/mine/",
        { params }
    );
    return response.data;
}

export async function getMyAnnouncementDetail(id) {
    const response = await api.get(
        `announcements/mine/${id}/`
    );
    return response.data;
}

export async function markAnnouncementRead(id) {
    const response = await api.post(
        `announcements/mine/${id}/`
    );
    return response.data;
}