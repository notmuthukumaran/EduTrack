import api from './axios'


// Attendance Configuration

export async function getAttendanceConfig() {

  const response = await api.get(
    'attendance/config/'
  )

  return response.data

}


// GPS Verification

export async function verifyAttendanceGPS(data) {

  const response = await api.post(
    'attendance/verify-gps/',
    data
  )

  return response.data

}


// Institute Location

export async function getAttendanceLocation() {

  const response = await api.get(
    'attendance/location/'
  )

  return response.data

}


// Generate Attendance QR

export async function getAttendanceQR() {

  const response = await api.get(
    'attendance/qr/'
  )

  return response.data

}


// Verify Attendance QR

export async function verifyAttendanceQR(data) {

  const response = await api.post(
    'attendance/verify-qr/',
    data
  )

  return response.data

}
// Today's Attendance

export async function getTodayAttendance() {

  const response = await api.get(
    'attendance/today/'
  )

  return response.data

}


// Student Check-in

export async function checkInAttendance(data) {

  const response = await api.post(
    'attendance/check-in/',
    data
  )

  return response.data

}


// Student Check-out

export async function checkOutAttendance(data) {

  const response = await api.post(
    'attendance/check-out/',
    data
  )

  return response.data

}
// Lunch Out

export async function lunchOutAttendance(data) {

  const response = await api.post(
    'attendance/lunch-out/',
    data
  )

  return response.data

}


// Lunch Return

export async function lunchReturnAttendance(data) {

  const response = await api.post(
    'attendance/lunch-return/',
    data
  )

  return response.data

}
// Admin Attendance List

export async function getAttendanceRecords(params = {}) {

  const response = await api.get(
    'attendance/manage/',
    { params }
  )

  return response.data

}


// Admin Attendance Detail

export async function getAttendanceRecord(id) {

  const response = await api.get(
    `attendance/manage/${id}/`
  )

  return response.data

}


// Manually Add Attendance

export async function createAttendanceRecord(data) {

  const response = await api.post(
    'attendance/manage/',
    data
  )

  return response.data

}


// Correct Attendance

export async function updateAttendanceRecord(id, data) {

  const response = await api.patch(
    `attendance/manage/${id}/`,
    data
  )

  return response.data

}


// Attendance Correction History

export async function getAttendanceCorrections(id) {

  const response = await api.get(
    `attendance/manage/${id}/corrections/`
  )

  return response.data

}


// Available Students

export async function getAvailableAttendanceStudents(date) {

  const response = await api.get(
    'attendance/manage/students/available/',
    {
      params: { date }
    }
  )

  return response.data

}
// Student Attendance History

export async function getStudentAttendanceHistory(params = {}) {

  const response = await api.get(

    'attendance/history/',

    {
      params
    }

  )

  return response.data

}
// Admin Attendance Analytics

export async function getAttendanceAnalytics(params = {}) {

  const response = await api.get(

    'attendance/analytics/',

    {
      params
    }

  )

  return response.data

}