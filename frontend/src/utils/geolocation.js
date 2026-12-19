export function getCurrentLocation(accuracyLimit = 50) {

  return new Promise((resolve, reject) => {

    if (!window.isSecureContext) {
      reject(new Error('GPS requires HTTPS or localhost.'))
      return
    }

    if (!navigator.geolocation) {
      reject(new Error('Geolocation is not supported by your browser.'))
      return
    }

    const configuredLimit = Number(accuracyLimit)

    const limit = Number.isFinite(configuredLimit) && configuredLimit > 0
      ? configuredLimit
      : 50

    let watchId
    let timer
    let finished = false
    let bestAccuracy = Infinity

    function finish(error, location) {

      if (finished) return

      finished = true

      clearTimeout(timer)

      if (watchId !== undefined) {
        navigator.geolocation.clearWatch(watchId)
      }

      if (error) {
        reject(error)
      } else {
        resolve(location)
      }

    }

    // Wait briefly for a sufficiently accurate GPS reading.

    timer = setTimeout(() => {

      const message = Number.isFinite(bestAccuracy)
        ? `GPS accuracy is ${Math.round(bestAccuracy)} m. Required: ${limit} m or better. Enable precise location and try again.`
        : 'Location request timed out. Enable GPS and try again.'

      finish(new Error(message))

    }, 20000)

    try {

      watchId = navigator.geolocation.watchPosition(

        (position) => {

          const { latitude, longitude, accuracy } = position.coords

          if (!Number.isFinite(accuracy) || accuracy <= 0) return

          bestAccuracy = Math.min(bestAccuracy, accuracy)

          if (accuracy > limit) return

          if (!Number.isFinite(latitude) || !Number.isFinite(longitude)) return

          finish(null, {
            latitude: Number(latitude.toFixed(6)),
            longitude: Number(longitude.toFixed(6)),
            accuracy,
          })

        },

        (error) => {

          if (error.code === 1) {
            finish(new Error('Location permission denied. Allow precise location in your browser and phone settings.'))
          }

          // Temporary unavailable/timeout errors may recover before the deadline.

        },

        {
          enableHighAccuracy: true,
          timeout: 20000,
          maximumAge: 0,
        }

      )

      if (finished) navigator.geolocation.clearWatch(watchId)

    } catch (error) {

      finish(error)

    }

  })

}
