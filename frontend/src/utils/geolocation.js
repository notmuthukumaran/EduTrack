export function getCurrentLocation() {

  return new Promise((resolve, reject) => {

    if (!window.isSecureContext) {

      reject(
        new Error(
          'GPS requires HTTPS or localhost.'
        )
      )

      return

    }

    if (!navigator.geolocation) {

      reject(
        new Error(
          'Geolocation is not supported by your browser.'
        )
      )

      return

    }

    navigator.geolocation.getCurrentPosition(

      (position) => {

        const {
          latitude,
          longitude,
          accuracy
        } = position.coords

        if (
          !Number.isFinite(accuracy) ||
          accuracy <= 0 ||
          accuracy > 50
        ) {

          reject(
            new Error(
              'GPS accuracy is too low. Enable precise location and try again.'
            )
          )

          return

        }

        resolve({

          latitude: Number(latitude.toFixed(6)),

          longitude: Number(longitude.toFixed(6)),

          accuracy

        })

      },

      (error) => {

        let message = 'Unable to retrieve your location.'

        switch (error.code) {

          case 1:

            message = 'Location permission denied. Allow location access.'

            break

          case 2:

            message = 'Location unavailable. Enable GPS and try again.'

            break

          case 3:

            message = 'Location request timed out. Please try again.'

            break

          default:

            break

        }

        reject(new Error(message))

      },

      {

        enableHighAccuracy: true,

        timeout: 20000,

        maximumAge: 0

      }

    )

  })

}