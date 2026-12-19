import api, {
  getCsrfToken,
  setCsrfToken,
} from './axios'


export async function loginUser(credentials) {

  await getCsrfToken()

  const response = await api.post(
    'auth/login/',
    credentials
  )

  setCsrfToken(response.data.csrfToken)

  return response.data

}


export async function logoutUser() {

  await getCsrfToken()

  const response = await api.post(
    'auth/logout/'
  )

  setCsrfToken(null)

  return response.data

}


export async function getCurrentUser() {

  const response = await api.get(
    'auth/me/'
  )

  return response.data.user

}


export async function checkApiStatus() {

  const response = await api.get('')

  return response.data

}


// Change Own Password

export async function changePassword(payload) {

  const response = await api.post(
    'auth/change-password/',
    payload
  )

  setCsrfToken(null)

  return response.data

}


// Reset Student Password

export async function resetStudentPassword(id, payload) {

  const response = await api.post(
    `students/${id}/reset-password/`,
    payload
  )

  return response.data

}


// Reset Trainer Password

export async function resetTrainerPassword(id, payload) {

  const response = await api.post(
    `trainers/${id}/reset-password/`,
    payload
  )

  return response.data

}
// Password Audit History

export async function getPasswordAuditHistory(params = {}) {

  const response = await api.get(
    'auth/password-audit/',
    { params }
  )

  return response.data

}