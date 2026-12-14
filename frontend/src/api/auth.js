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