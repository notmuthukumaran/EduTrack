import { useState, useRef } from 'react'
import { Link } from 'react-router-dom'
import {
  useQuery,
  useMutation,
  useQueryClient
} from '@tanstack/react-query'

import {
  CalendarDays,
  MapPin,
  LogIn,
  LogOut,
  Utensils,
  Clock,
  Info,
  RefreshCw,
  LoaderCircle,
  CheckCircle2,
  AlertCircle,
  History,
  ScanLine
} from 'lucide-react'

import { toast } from 'sonner'

import {
  getAttendanceConfig,
  getTodayAttendance,
  checkInAttendance,
  checkOutAttendance,
  lunchOutAttendance,
  lunchReturnAttendance
} from '../../api/attendance'

import {
  getCurrentLocation
} from '../../utils/geolocation'

import PageHeader from '../../components/common/PageHeader'
import LoadingState from '../../components/common/LoadingState'
import ErrorState from '../../components/common/ErrorState'
import AttendanceQrScanner from '../../components/common/AttendanceQrScanner'
import { normalizeAttendanceQr } from '../../utils/attendanceQr'


function formatTime(value) {

  if (!value) return '--:--'

  return new Date(value).toLocaleTimeString(
    'en-IN',
    {
      hour: '2-digit',
      minute: '2-digit',
      hour12: true,
      timeZone: 'Asia/Kolkata'
    }
  )

}


function formatDate(value) {

  if (!value) return 'Today'

  return new Date(
    `${value}T00:00:00+05:30`
  ).toLocaleDateString(
    'en-IN',
    {
      weekday: 'long',
      day: 'numeric',
      month: 'long',
      year: 'numeric',
      timeZone: 'Asia/Kolkata'
    }
  )

}


function formatLunchTime(value) {

  if (!value) return '--:--'

  const [hour, minute] = value.split(':')

  const hours = Number(hour)

  return `${hours % 12 || 12}:${minute} ${
    hours >= 12 ? 'PM' : 'AM'
  }`

}


function getErrorMessage(error) {

  const data = error.response?.data

  if (typeof data?.message === 'string') {

    return data.message

  }

  if (typeof data?.detail === 'string') {

    return data.detail

  }

  if (data && typeof data === 'object') {

    const messages = Object.values(data)
      .flat()
      .filter(value => typeof value === 'string')

    if (messages.length) {

      return messages.join(' ')

    }

  }

  return error.message || 'Something went wrong.'

}


function AttendanceCard({
  title,
  value,
  icon: Icon,
  color
}) {

  return (

    <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm sm:p-5">

      <div className="flex items-center justify-between">

        <div className={`rounded-lg p-3 ${color}`}>

          <Icon size={22} />

        </div>

        {value && (

          <CheckCircle2
            size={20}
            className="text-green-600"
          />

        )}

      </div>

      <p className="mt-4 text-sm text-slate-500">

        {title}

      </p>

      <h3 className="mt-1 text-2xl font-bold text-slate-900">

        {formatTime(value)}

      </h3>

      <p className="mt-2 text-xs text-slate-500">

        {value ? 'Recorded successfully' : 'Not recorded'}

      </p>

    </div>

  )

}


export default function StudentAttendance() {

  const queryClient = useQueryClient()

  const submissionLock = useRef(false)

  const [activeAction, setActiveAction] = useState(null)

  const [qrToken, setQrToken] = useState('')
  const [scanner, setScanner] = useState(null)


  const configQuery = useQuery({

    queryKey: ['attendance-config'],

    queryFn: getAttendanceConfig,

    refetchInterval: 30000

  })


  const attendanceQuery = useQuery({

    queryKey: ['today-attendance'],

    queryFn: getTodayAttendance,

    refetchInterval: 30000

  })


  const mutation = useMutation({

    mutationFn: async ({ action, token, accuracyLimit }) => {

      const location = await getCurrentLocation(accuracyLimit)

      switch (action) {

        case 'check-in':

          return checkInAttendance({

            ...location,

            ...(token ? { qr_token: token } : {})

          })

        case 'check-out':

          return checkOutAttendance({

            ...location,

            ...(token ? { qr_token: token } : {})

          })

        case 'lunch-out':

          return lunchOutAttendance(location)

        case 'lunch-return':

          return lunchReturnAttendance(location)

        default:

          throw new Error('Invalid attendance action.')

      }

    },

    onSuccess: async (data) => {

      toast.success(data.message)

      setQrToken('')

      await Promise.all([
        queryClient.invalidateQueries({ queryKey: ['attendance-config'] }),
        queryClient.invalidateQueries({ queryKey: ['today-attendance'] }),
        queryClient.invalidateQueries({ queryKey: ['dashboard'] }),
        queryClient.invalidateQueries({ queryKey: ['student-attendance-history'] }),
        queryClient.invalidateQueries({ queryKey: ['attendance-analytics'] })
      ])

    },

    onError: (error) => {

      setQrToken('')
      toast.error(getErrorMessage(error))
      // A timeout may occur after the server has saved attendance. Refresh
      // before the next attempt rather than assuming the request failed.
      queryClient.invalidateQueries({ queryKey: ['today-attendance'] })

    },

    onSettled: () => {

      submissionLock.current = false

      setActiveAction(null)

    }

  })


  if (configQuery.isPending || attendanceQuery.isPending) {

    return (

      <LoadingState message="Loading attendance..." />

    )

  }


  if (configQuery.isError || attendanceQuery.isError) {

    return (

      <ErrorState

        title="Unable to load attendance"

        message="Please refresh and try again."

        onRetry={() => {

          configQuery.refetch()

          attendanceQuery.refetch()

        }}

      />

    )

  }


  const config = configQuery.data

  const todayData = attendanceQuery.data

  const attendance = todayData.attendance

  const checkedIn = Boolean(attendance?.check_in)

  const checkedOut = Boolean(attendance?.check_out)

  const lunchOut = Boolean(attendance?.lunch_out)

  const lunchReturned = Boolean(attendance?.lunch_in)

  const approvedLeave = todayData.approved_leave

  const present = attendance?.status === 'present'

  const pendingLunch = lunchOut && !lunchReturned

  const busy = mutation.isPending || activeAction !== null

  const locationConfigured = config.location_configured

  const checkInQRRequired = Boolean(config.check_in_qr_required)
  const checkOutQRRequired = Boolean(config.check_out_qr_required)

  const qrRequired = !checkedIn
    ? checkInQRRequired
    : checkOutQRRequired

  const dateMatches = config.date === todayData.date


  const serverTime = new Date(config.server_time)

  const currentTime = serverTime.toLocaleTimeString(
    'en-GB',
    {
      hour: '2-digit',
      minute: '2-digit',
      second: '2-digit',
      hour12: false,
      timeZone: 'Asia/Kolkata'
    }
  )


  const lunchStart = config.lunch_start_time

  const lunchEnd = config.lunch_end_time


  const withinLunchTime =

    currentTime >= lunchStart &&

    currentTime < lunchEnd


  const canCheckIn =

    !attendance &&

    !approvedLeave &&

    locationConfigured &&

    dateMatches


  const canCheckOut =

    checkedIn &&

    !checkedOut &&

    !pendingLunch &&

    present &&

    !approvedLeave &&

    locationConfigured &&

    dateMatches


  const canLunchOut =

    checkedIn &&

    !checkedOut &&

    !lunchOut &&

    present &&

    !approvedLeave &&

    withinLunchTime &&

    locationConfigured &&

    dateMatches


  const canLunchReturn =

    checkedIn &&

    !checkedOut &&

    pendingLunch &&

    present &&

    !approvedLeave &&

    locationConfigured &&

    dateMatches


  function handleAction(action, scannedToken = qrToken) {

    if (busy || submissionLock.current) return

    const allowed = { 'check-in': canCheckIn, 'check-out': canCheckOut, 'lunch-out': canLunchOut, 'lunch-return': canLunchReturn }
    if (!allowed[action]) return

    const requiresQR =
      (action === 'check-in' && checkInQRRequired) ||
      (action === 'check-out' && checkOutQRRequired)

    const token = requiresQR ? normalizeAttendanceQr(scannedToken) : ''
    if (requiresQR && !token) {
      toast.error('Scan the current attendance QR code or enter its valid token.')
      return
    }

    submissionLock.current = true

    setActiveAction(action)

    mutation.mutate({
      action,
      accuracyLimit: config.maximum_gps_accuracy ?? 50,
      token
    })
  }


  function actionLabel(action, label) {

    if (activeAction === action) {

      return (

        <>

          <LoaderCircle
            size={18}
            className="animate-spin"
          />

          Getting GPS and saving...

        </>

      )

    }

    return label

  }


  const qrAction = checkedIn ? 'check-out' : 'check-in'
  const scannerKey = `${todayData.date}:${qrAction}`
  const scannerOpen = scanner === scannerKey && qrRequired && (canCheckIn || canCheckOut) && !busy

  const buttonClass =

    'flex w-full items-center justify-center gap-2 min-h-12 rounded-lg px-4 py-3 text-sm font-semibold text-white transition disabled:cursor-not-allowed disabled:opacity-50'


  return (

    <div className="space-y-6">

      <PageHeader

        title="My Attendance"

        description={formatDate(todayData.date)}

      >

        <button

          type="button"

          onClick={() => {

            configQuery.refetch()

            attendanceQuery.refetch()

          }}

          disabled={busy}

          className="flex items-center gap-2 rounded-lg border border-slate-200 bg-white px-4 py-2 text-sm font-medium text-slate-700"

        >

          <RefreshCw size={16} />

          Refresh

        </button>
        
        <Link
  to="/student/attendance/history"
  className="flex items-center gap-2 rounded-lg bg-blue-600 px-4 py-2.5 text-sm font-medium text-white hover:bg-blue-700"
>

  <History size={18} />

  Attendance History

</Link>

      </PageHeader>


      {/* Institute Location */}

      <div className="flex flex-wrap items-center justify-between gap-4 rounded-xl border border-slate-200 bg-white p-4 shadow-sm sm:p-5">

        <div className="flex items-center gap-4">

          <div className="rounded-xl bg-blue-50 p-3 text-blue-600">

            <MapPin size={24} />

          </div>

          <div>

            <h3 className="font-semibold text-slate-900">

              {config.institute_name || 'Institute location'}

            </h3>

            <p className="mt-1 text-sm text-slate-500">

              {locationConfigured

                ? `Allowed radius: ${config.radius} meters`

                : 'Location has not been configured'}

            </p>

          </div>

        </div>

        <span className="rounded-full bg-blue-50 px-3 py-1 text-xs font-medium text-blue-700">

          GPS Required · {config.maximum_gps_accuracy ?? 50} m accuracy limit

        </span>

      </div>


      {/* Warning Messages */}

      {!locationConfigured && (

        <div className="flex gap-3 rounded-lg border border-red-200 bg-red-50 p-4 text-sm text-red-700">

          <AlertCircle size={20} />

          Institute location is not configured.
          Please contact the administrator.

        </div>

      )}


      {approvedLeave && (

        <div className="flex gap-3 rounded-lg border border-amber-200 bg-amber-50 p-4 text-sm text-amber-800">

          <CalendarDays size={20} />

          You are on approved leave today.

        </div>

      )}


      {attendance && attendance.status !== 'present' && !approvedLeave && (

        <div className="rounded-lg bg-slate-100 p-4 text-sm text-slate-700">

          Your attendance status is {attendance.status}.
          Contact the administrator for corrections.

        </div>

      )}


      {!dateMatches && (

        <div className="rounded-lg bg-amber-50 p-4 text-sm text-amber-800">

          Attendance date has changed.
          Please refresh the page.

        </div>

      )}


      {!window.isSecureContext && (

        <div className="rounded-lg bg-amber-50 p-4 text-sm text-amber-800">
          GPS requires HTTPS or localhost. Open the secure website on your phone.
        </div>

      )}

      {/* Daily Attendance */}

      <section className="space-y-4">

        <div className="flex items-center justify-between">

          <h2 className="text-lg font-semibold text-slate-900">

            Daily Attendance

          </h2>

          <span className="rounded-full bg-slate-100 px-3 py-1 text-sm font-medium capitalize text-slate-700">

            {attendance?.status || (
              approvedLeave ? 'Leave' : 'Not marked'
            )}

          </span>

        </div>


        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">

          <AttendanceCard

            title="Check-in"

            value={attendance?.check_in}

            icon={LogIn}

            color="bg-green-50 text-green-600"

          />

          <AttendanceCard

            title="Check-out"

            value={attendance?.check_out}

            icon={LogOut}

            color="bg-blue-50 text-blue-600"

          />

        </div>


        {qrRequired && (canCheckIn || canCheckOut) && (

          <div className="rounded-xl border border-slate-200 bg-white p-4">

            <button
              type="button"
              onClick={() => {
                setQrToken('')
                setScanner(scannerKey)
              }}
              disabled={busy || scannerOpen}
              className="mb-3 flex min-h-12 w-full items-center justify-center gap-2 rounded-lg bg-blue-600 px-4 py-3 font-semibold text-white hover:bg-blue-700 disabled:opacity-50"
            >
              <ScanLine size={20} />
              Scan QR and mark {qrAction}
            </button>
            {scannerOpen && (
              <AttendanceQrScanner
                key={scannerKey}
                onClose={() => setScanner(null)}
                onScan={token => handleAction(qrAction, token)}
              />
            )}
            <p className="mb-3 mt-2 text-sm text-slate-500">
              After scanning, GPS is checked and attendance is submitted. If the code expires, scan the latest code.
            </p>
            <label htmlFor="attendance-qr-token" className="mb-2 block text-sm font-medium text-slate-700">

              Or enter the attendance QR token manually

            </label>

            <input

              id="attendance-qr-token"
              type="text"
              maxLength={2048}

              value={qrToken}

              onChange={event => setQrToken(event.target.value)}

              placeholder="Enter scanned QR token"

              disabled={busy || scannerOpen}

              autoComplete="off"
              autoCapitalize="none"
              spellCheck={false}
              className="w-full rounded-lg border border-slate-300 px-4 py-3 text-base outline-none focus:border-blue-500"

            />

            <p className="mt-2 text-xs text-slate-500">

              QR verification is required for {checkedIn ? 'check-out' : 'check-in'}.

            </p>

          </div>

        )}


        <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">

          <button

            type="button"

            disabled={!canCheckIn || busy || scannerOpen}

            onClick={() => handleAction('check-in')}

            className={`${buttonClass} bg-green-600 hover:bg-green-700`}

          >

            {actionLabel('check-in', 'Mark Check-in')}

          </button>


          <button

            type="button"

            disabled={!canCheckOut || busy || scannerOpen}

            onClick={() => handleAction('check-out')}

            className={`${buttonClass} bg-blue-600 hover:bg-blue-700`}

          >

            {actionLabel('check-out', 'Mark Check-out')}

          </button>

        </div>


        {pendingLunch && (

          <div className="rounded-lg bg-amber-50 p-4 text-sm text-amber-800">

            Please mark lunch return before daily check-out.

          </div>

        )}


        {checkedOut && (

          <div className="flex items-center gap-3 rounded-lg bg-green-50 p-4 text-sm font-medium text-green-700">

            <CheckCircle2 size={20} />

            Daily attendance completed successfully.

          </div>

        )}

      </section>


      {/* Lunch Attendance */}

      <section className="space-y-4 rounded-xl border border-slate-200 bg-white p-4 shadow-sm sm:p-5">

        <div className="flex flex-wrap items-center justify-between gap-3">

          <h2 className="flex items-center gap-2 text-lg font-semibold text-slate-900">

            <Utensils size={20} />

            Lunch Attendance

          </h2>

          <span className="flex items-center gap-2 text-sm text-slate-500">

            <Clock size={16} />

            {formatLunchTime(lunchStart)}

            {' - '}

            {formatLunchTime(lunchEnd)}

          </span>

        </div>


        <div className="flex items-start gap-3 rounded-lg bg-blue-50 p-4 text-sm text-blue-800">

          <Info size={20} className="shrink-0" />

          <p>

            Lunch attendance is only for students leaving

            the institute during lunch. If you eat inside,

            you do not need to mark lunch out or lunch return.

          </p>

        </div>


        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">

          <AttendanceCard

            title="Lunch Out"

            value={attendance?.lunch_out}

            icon={Utensils}

            color="bg-amber-50 text-amber-600"

          />

          <AttendanceCard

            title="Lunch Return"

            value={attendance?.lunch_in}

            icon={MapPin}

            color="bg-green-50 text-green-600"

          />

        </div>


        <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">

          <button

            type="button"

            disabled={!canLunchOut || busy || scannerOpen}

            onClick={() => handleAction('lunch-out')}

            className={`${buttonClass} bg-amber-600 hover:bg-amber-700`}

          >

            {actionLabel('lunch-out', 'Mark Lunch Out')}

          </button>


          <button

            type="button"

            disabled={!canLunchReturn || busy || scannerOpen}

            onClick={() => handleAction('lunch-return')}

            className={`${buttonClass} bg-green-600 hover:bg-green-700`}

          >

            {actionLabel('lunch-return', 'Mark Lunch Return')}

          </button>

        </div>


        {!withinLunchTime && !lunchOut && !checkedOut && (

          <p className="text-sm text-slate-500">

            Lunch out is available only during the configured lunch break.

          </p>

        )}


        {pendingLunch && (

          <div className="rounded-lg bg-amber-50 p-3 text-sm font-medium text-amber-800">

            Lunch out recorded. Lunch return is pending.

          </div>

        )}


        {lunchReturned && (

          <div className="rounded-lg bg-green-50 p-3 text-sm font-medium text-green-700">

            Lunch attendance completed.

          </div>

        )}

      </section>


      {/* Session Attendance */}

      <section className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm sm:p-5">

        <h2 className="mb-4 text-lg font-semibold text-slate-900">

          Session Attendance

        </h2>

        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">

          {[

            {

              key: 'morning',
              title: config.morning_session_name || 'Morning Session',

              completed: attendance?.morning_session

            },

            {

              key: 'afternoon',
              title: config.afternoon_session_name || 'Afternoon Session',

              completed: attendance?.afternoon_session

            }

          ].map(session => (

            <div

              key={session.key}

              className="flex items-center justify-between rounded-lg border border-slate-200 p-4"

            >

              <span className="text-sm font-medium text-slate-700">

                {session.title}

              </span>

              <span className={`rounded-full px-3 py-1 text-xs font-medium ${

                session.completed

                  ? 'bg-green-100 text-green-700'

                  : 'bg-slate-100 text-slate-600'

              }`}>

                {session.completed ? 'Attended' : 'Not marked'}

              </span>

            </div>

          ))}

        </div>

        <p className="mt-4 text-xs text-slate-500">

          Session attendance is managed by the administrator.

        </p>

      </section>

    </div>

  )

}