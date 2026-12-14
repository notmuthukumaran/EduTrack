export function getApiError(error) {

  if (!error.response) {

    return 'Unable to connect to the server.'

  }

  const { status, data } = error.response

  if (data?.message) {

    return data.message

  }

  if (typeof data?.detail === 'string') {

    return data.detail

  }

  switch (status) {

    case 400:
      return 'Invalid request.'

    case 401:
      return 'Please log in again.'

    case 403:
      return 'Access denied or session expired.'

    case 404:
      return 'Requested resource not found.'

    case 429:
      return 'Too many requests. Please try again later.'

    case 500:
      return 'Internal server error.'

    default:
      return 'Something went wrong.'

  }

}