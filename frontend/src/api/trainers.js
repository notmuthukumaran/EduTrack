import api from './axios'


// Get Trainers

export async function getTrainers(params = {}) {

  const response = await api.get('trainers/', {
    params,
  })

  return response.data

}


// Get Trainer Details

export async function getTrainer(id) {

  const response = await api.get(
    `trainers/${id}/`
  )

  return response.data

}


// Create Trainer

export async function createTrainer(data) {

  const response = await api.post(
    'trainers/',
    data
  )

  return response.data

}


// Update Trainer

export async function updateTrainer(id, data) {

  const response = await api.patch(
    `trainers/${id}/`,
    data
  )

  return response.data

}


// Update Trainer Status

export async function updateTrainerStatus(id, status) {

  const response = await api.patch(

    `trainers/${id}/status/`,

    { status }

  )

  return response.data

}


// Get Personal Profile

export async function getTrainerProfile() {

  const response = await api.get(
    'trainers/profile/'
  )

  return response.data

}