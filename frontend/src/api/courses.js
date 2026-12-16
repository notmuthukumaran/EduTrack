import api from './axios'


// Get All Courses

export async function getCourses(params = {}) {

  const response = await api.get(
    'courses/',
    { params }
  )

  return response.data

}


// Get Single Course

export async function getCourse(id) {

  const response = await api.get(
    `courses/${id}/`
  )

  return response.data

}


// Create Course

export async function createCourse(data) {

  const response = await api.post(
    'courses/',
    data,
    data instanceof FormData
      ? {
          headers: {
            'Content-Type': undefined,
          },
        }
      : {}
  )

  return response.data

}


// Update Course

export async function updateCourse(id, data) {

  const response = await api.patch(
    `courses/${id}/`,
    data,
    data instanceof FormData
      ? {
          headers: {
            'Content-Type': undefined,
          },
        }
      : {}
  )

  return response.data

}


// Update Course Status

export async function updateCourseStatus(id, status) {

  const response = await api.patch(
    `courses/${id}/status/`,
    { status }
  )

  return response.data

}
// Get Course Topics

export async function getCourseTopics(courseId) {

  const response = await api.get(
    `courses/${courseId}/topics/`
  )

  return response.data

}


// Get Single Topic

export async function getCourseTopic(courseId, topicId) {

  const response = await api.get(
    `courses/${courseId}/topics/${topicId}/`
  )

  return response.data

}


// Create Topic

export async function createCourseTopic(courseId, data) {

  const response = await api.post(
    `courses/${courseId}/topics/`,
    data
  )

  return response.data

}


// Update Topic

export async function updateCourseTopic(
  courseId,
  topicId,
  data
) {

  const response = await api.patch(
    `courses/${courseId}/topics/${topicId}/`,
    data
  )

  return response.data

}


// Get Course Syllabus

export async function getCourseSyllabus(courseId) {

  const response = await api.get(
    `courses/${courseId}/syllabus/`
  )

  return response.data

}
// Get Assigned Trainers

export async function getCourseTrainers(courseId) {

  const response = await api.get(
    `courses/${courseId}/trainers/`
  )

  return response.data

}


// Get Available Trainers

export async function getAvailableCourseTrainers(courseId) {

  const response = await api.get(
    `courses/${courseId}/trainers/available/`
  )

  return response.data

}


// Assign Trainer

export async function assignCourseTrainer(
  courseId,
  trainerId
) {

  const response = await api.post(
    `courses/${courseId}/trainers/`,
    {
      trainer: trainerId,
    }
  )

  return response.data

}


// Update Trainer Assignment Status

export async function updateCourseTrainerStatus(
  courseId,
  assignmentId,
  isActive
) {

  const response = await api.patch(
    `courses/${courseId}/trainers/${assignmentId}/status/`,
    {
      is_active: isActive,
    }
  )

  return response.data

}
// Get Course Enrollments

export async function getCourseEnrollments(
  courseId,
  params = {}
) {

  const response = await api.get(
    `courses/${courseId}/enrollments/`,
    { params }
  )

  return response.data

}


// Get Available Students

export async function getAvailableCourseStudents(
  courseId
) {

  const response = await api.get(
    `courses/${courseId}/students/available/`
  )

  return response.data

}


// Enroll Student

export async function enrollCourseStudent(
  courseId,
  data
) {

  const response = await api.post(
    `courses/${courseId}/enrollments/`,
    data
  )

  return response.data

}


// Get Enrollment Details

export async function getCourseEnrollment(
  courseId,
  enrollmentId
) {

  const response = await api.get(
    `courses/${courseId}/enrollments/${enrollmentId}/`
  )

  return response.data

}


// Update Enrollment

export async function updateCourseEnrollment(
  courseId,
  enrollmentId,
  data
) {

  const response = await api.patch(
    `courses/${courseId}/enrollments/${enrollmentId}/`,
    data
  )

  return response.data

}