import api from './axios'


// Student Courses

export async function getStudentCourses() {

  const response = await api.get(
    'student/courses/'
  )

  return response.data

}


// Student Course Details

export async function getStudentCourse(courseId) {

  const response = await api.get(
    `student/courses/${courseId}/`
  )

  return response.data

}


// Trainer Courses

export async function getTrainerCourses() {

  const response = await api.get(
    'trainer/courses/'
  )

  return response.data

}


// Trainer Course Details

export async function getTrainerCourse(courseId) {

  const response = await api.get(
    `trainer/courses/${courseId}/`
  )

  return response.data

}