import api from "./axios";

export async function getReportsDashboard() {
  const response = await api.get("reports/dashboard/");
  return response.data;
}

export async function getStudentPerformance(params = {}) {
  const response = await api.get(
    "reports/student-performance/",
    { params }
  );
  return response.data;
}

export async function getAttendanceLeaveReport(params = {}) {
  const response = await api.get(
    "reports/attendance-leave/",
    { params }
  );
  return response.data;
}

export async function getFinancialReport(params = {}) {
  const response = await api.get(
    "reports/financial/",
    { params }
  );
  return response.data;
}

export async function getCoursePerformance(params = {}) {
  const response = await api.get(
    "reports/course-performance/",
    { params }
  );
  return response.data;
}

export async function getTrainerPerformance(params = {}) {
  const response = await api.get(
    "reports/trainer-performance/",
    { params }
  );
  return response.data;
}

export async function getConsolidatedStudents(params = {}) {
  const response = await api.get(
    "reports/students/",
    { params }
  );
  return response.data;
}

export async function getConsolidatedStudentReport(id) {
  const response = await api.get(
    `reports/students/${id}/`
  );
  return response.data;
}
export async function exportReport(type, format, params = {}) {
    const response = await api.get(
        `reports/export/${type}/${format}/`,
        {
            params,
            responseType: "blob",
        }
    );

    return response.data;
}

export async function exportStudentReport(id, format) {
    const response = await api.get(
        `reports/students/${id}/export/${format}/`,
        {
            responseType: "blob",
        }
    );

    return response.data;
}