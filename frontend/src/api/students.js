import api from './axios'


// Get Students

export async function getStudents(params = {}) {

  const response = await api.get('students/', {
    params,
  })

  return response.data

}


// Get Student Details

export async function getStudent(id) {

  const response = await api.get(
    `students/${id}/`
  )

  return response.data

}


// Create Student

export async function createStudent(data) {

  const response = await api.post(
    'students/',
    data
  )

  return response.data

}


// Update Student

export async function updateStudent(id, data) {

  const response = await api.patch(
    `students/${id}/`,
    data
  )

  return response.data

}


// Update Student Status

export async function updateStudentStatus(id, status) {

  const response = await api.patch(

    `students/${id}/status/`,

    { status }

  )

  return response.data

}


// Get Personal Profile

export async function getStudentProfile() {

  const response = await api.get(
    'students/profile/'
  )

  return response.data

}