import { useState, useEffect } from 'react'

import { Link } from 'react-router-dom'

import { useQuery } from '@tanstack/react-query'

import {
  ArrowLeft,
  QrCode,
  RefreshCw,
  MapPin,
  ShieldCheck,
  Clock,
  Maximize,
  Minimize,
  AlertCircle
} from 'lucide-react'

import {
  getAttendanceQR,
  getAttendanceLocation
} from '../../api/attendance'

import PageHeader from '../../components/common/PageHeader'
import LoadingState from '../../components/common/LoadingState'
import ErrorState from '../../components/common/ErrorState'


function QRDisplay({ data, updatedAt }) {

  const [now, setNow] = useState(Date.now)

  const [fullscreen, setFullscreen] = useState(false)


  useEffect(() => {

    const timer = setInterval(() => {

      setNow(Date.now())

    }, 250)

    return () => clearInterval(timer)

  }, [])


  const interval = Number(data.interval) || 30

  const expiresAt = updatedAt +
    Number(data.remaining_seconds || 0) * 1000

  const remaining = Math.max(
    0,
    Math.ceil((expiresAt - now) / 1000)
  )

  const progress = Math.min(
    100,
    (remaining / interval) * 100
  )

  const expired = remaining === 0


  const imageSource = data.image

    ? data.image.startsWith('data:image/')

      ? data.image

      : `data:image/png;base64,${data.image}`

    : null


  useEffect(() => {

    function handleEscape(event) {

      if (event.key === 'Escape') {

        setFullscreen(false)

      }

    }

    window.addEventListener(
      'keydown',
      handleEscape
    )

    return () => window.removeEventListener(
      'keydown',
      handleEscape
    )

  }, [])


  return (

    <div className={fullscreen

      ? 'fixed inset-0 z-50 flex items-center justify-center overflow-auto bg-slate-950 p-3 sm:p-6'

      : ''

    }>

      <section className="w-full max-w-xl rounded-2xl border border-slate-200 bg-white p-4 text-center sm:p-6 shadow-sm">

        <div className="mb-5 flex items-center justify-between">

          <div className="flex items-center gap-2 text-slate-700">

            <QrCode size={22} />

            <span className="font-semibold">

              Attendance QR Code

            </span>

          </div>


          <button

            type="button"

            onClick={() => setFullscreen(
              previous => !previous
            )}

            title={fullscreen
              ? 'Exit full screen'
              : 'Full screen'}

            className="rounded-lg bg-slate-100 p-2 text-slate-600 hover:bg-slate-200"

          >

            {fullscreen

              ? <Minimize size={20} />

              : <Maximize size={20} />

            }

          </button>

        </div>


        <div className="mx-auto flex aspect-square w-full max-w-sm items-center justify-center rounded-xl border-2 border-dashed border-slate-200 bg-white p-2 sm:p-5">

          {expired ? (

            <div className="text-center">

              <RefreshCw

                size={40}

                className="mx-auto mb-3 animate-spin text-blue-600"

              />

              <p className="text-sm text-slate-600">

                Waiting for a new QR code...

              </p>

            </div>

          ) : imageSource ? (

            <img

              src={imageSource}

              alt="Student attendance QR code"

              className="h-full w-full object-contain"

            />

          ) : (

            <p className="text-sm text-red-600">

              QR image unavailable.

            </p>

          )}

        </div>


        {/* Expiry Countdown */}

        <div className="mt-6">

          <p className="flex items-center justify-center gap-2 text-sm text-slate-500">

            <Clock size={16} />

            QR Code Expires In

          </p>


          <h2 className={`mt-2 text-4xl font-bold ${

            remaining <= 5

              ? 'text-red-600'

              : 'text-blue-600'

          }`}>

            {remaining}s

          </h2>


          <div className="mt-4 h-2 overflow-hidden rounded-full bg-slate-100">

            <div

              className={`h-full rounded-full transition-all duration-300 ${

                remaining <= 5

                  ? 'bg-red-500'

                  : 'bg-blue-600'

              }`}

              style={{
                width: `${progress}%`
              }}

            />

          </div>

        </div>


        <p className="mt-5 text-sm text-slate-500">

          The QR code refreshes automatically. Manual refresh retrieves the current valid code.

        </p>


        <div className="mt-4 flex items-center justify-center gap-2 text-sm font-medium text-green-600">

          <ShieldCheck size={18} />

          GPS verification is also required

        </div>

      </section>

    </div>

  )

}


export default function AttendanceQR() {

  const qrQuery = useQuery({

    queryKey: ['admin-attendance-qr'],

    queryFn: getAttendanceQR,

    staleTime: 0,

    refetchOnMount: 'always',

    refetchOnWindowFocus: true,

    refetchIntervalInBackground: false,

    refetchInterval: query => {

      if (query.state.status === 'error') {

        return 5000

      }

      const remaining = Number(
        query.state.data?.remaining_seconds
      )

      if (!Number.isFinite(remaining)) {

        return 3000

      }

      return Math.max(
        1000,
        remaining * 1000 + 250
      )

    }

  })


  const locationQuery = useQuery({

    queryKey: ['admin-attendance-location'],

    queryFn: getAttendanceLocation

  })


  const location = locationQuery.data


  return (

    <div className="space-y-6">

      <PageHeader

        title="Attendance QR Code"

        description="Display the rotating QR code for student attendance"

      >

        <div className="flex flex-wrap gap-2">

          <Link

            to="/admin/attendance"

            className="flex min-h-11 items-center gap-2 rounded-lg border border-slate-300 bg-white px-4 py-2.5 text-sm font-medium text-slate-700"

          >

            <ArrowLeft size={18} />

            Back to Attendance

          </Link>


          <button

            type="button"

            disabled={qrQuery.isFetching}

            onClick={() => qrQuery.refetch()}

            className="flex min-h-11 items-center gap-2 rounded-lg bg-blue-600 px-4 py-2.5 text-sm font-medium text-white hover:bg-blue-700 disabled:opacity-50"

          >

            <RefreshCw

              size={18}

              className={qrQuery.isFetching
                ? 'animate-spin'
                : ''}

            />

            Refresh QR

          </button>

        </div>

      </PageHeader>


      <div className="grid grid-cols-1 items-start gap-6 xl:grid-cols-2">

        {/* QR Display */}

        {qrQuery.isPending ? (

          <LoadingState message="Generating QR code..." />

        ) : qrQuery.isError ? (

          <ErrorState

            title="Unable to generate QR code"

            message={
              qrQuery.error?.response?.data?.message ||
              'Please try again.'
            }

            onRetry={() => qrQuery.refetch()}

          />

        ) : (

          <QRDisplay

            data={qrQuery.data}

            updatedAt={qrQuery.dataUpdatedAt}

          />

        )}


        <div className="space-y-6">

          {/* Institute Location */}

          <section className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm sm:p-6">

            <div className="mb-5 flex items-center gap-3">

              <div className="rounded-lg bg-blue-50 p-3 text-blue-600">

                <MapPin size={24} />

              </div>

              <div>

                <h2 className="font-semibold text-slate-900">

                  Institute Location

                </h2>

                <p className="text-xs text-slate-500">

                  GPS attendance configuration

                </p>

              </div>

            </div>


            {locationQuery.isPending ? (

              <p className="text-sm text-slate-500">

                Loading institute location...

              </p>

            ) : locationQuery.isError ? (

              <div className="flex items-start gap-2 rounded-lg bg-amber-50 p-4 text-sm text-amber-700">

                <AlertCircle

                  size={18}

                  className="shrink-0"

                />

                <p>

                  {locationQuery.error?.response?.data?.message ||

                    'Unable to load institute location.'}

                </p>

              </div>

            ) : location ? (

              <div className="space-y-4">

                {[

                  {
                    label: 'Institute Name',
                    value: location.institute_name
                  },

                  {
                    label: 'Latitude',
                    value: location.latitude
                  },

                  {
                    label: 'Longitude',
                    value: location.longitude
                  },

                  {
                    label: 'Allowed Radius',
                    value: `${location.radius} metres`
                  },

                  {
                    label: 'Location Status',
                    value: location.is_active
                      ? 'Active'
                      : 'Inactive'
                  }

                ].map(item => (

                  <div

                    key={item.label}

                    className="flex items-center justify-between gap-4 border-b border-slate-100 pb-3"

                  >

                    <span className="text-sm text-slate-500">

                      {item.label}

                    </span>

                    <span className="min-w-0 break-words text-right text-sm font-medium text-slate-900">

                      {item.value}

                    </span>

                  </div>

                ))}

              </div>

            ) : (

              <p className="text-sm text-amber-700">

                No institute location configured.

              </p>

            )}

          </section>


          {/* Attendance Instructions */}

          <section className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm sm:p-6">

            <div className="mb-4 flex items-center gap-3">

              <ShieldCheck

                size={24}

                className="text-green-600"

              />

              <h2 className="font-semibold text-slate-900">

                Attendance Rules

              </h2>

            </div>


            <div className="space-y-4">

              {[

                'Students must be logged into their own account.',

                'Students must be within the configured institute radius.',

                'QR verification is required only when enabled in attendance settings.',

                'Expired QR codes are rejected by the backend.',

                'Only one daily attendance record is allowed per student.',

                'Lunch out and lunch return use GPS verification without QR.',

                'Students eating inside the institute do not need to mark lunch attendance.'

              ].map(rule => (

                <div

                  key={rule}

                  className="flex items-start gap-3"

                >

                  <ShieldCheck

                    size={17}

                    className="mt-0.5 shrink-0 text-green-600"

                  />

                  <p className="text-sm text-slate-600">

                    {rule}

                  </p>

                </div>

              ))}

            </div>

          </section>

        </div>

      </div>

    </div>

  )

}