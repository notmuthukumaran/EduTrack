import { useState } from 'react'
import { Link } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'

import {
  Users,
  UserCheck,
  UserX,
  CalendarDays,
  Utensils,
  Plus,
  Search,
  Pencil,
  History,
  RefreshCw,
  QrCode,
  BarChart3
} from 'lucide-react'

import {
  getAttendanceRecords
} from '../../api/attendance'

import PageHeader from '../../components/common/PageHeader'
import LoadingState from '../../components/common/LoadingState'
import ErrorState from '../../components/common/ErrorState'

import useDebounce from '../../hooks/useDebounce'


function todayDate() {

  return new Intl.DateTimeFormat('en-CA', {
    timeZone: 'Asia/Kolkata',
    year: 'numeric',
    month: '2-digit',
    day: '2-digit'
  }).format(new Date())

}


function formatTime(value) {

  if (!value) return '—'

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


function SummaryCard({ title, value, icon: Icon, color }) {

  return (

    <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">

      <div className="flex items-center justify-between">

        <p className="text-sm text-slate-500">
          {title}
        </p>

        <div className={`rounded-lg p-3 ${color}`}>
          <Icon size={20} />
        </div>

      </div>

      <h3 className="mt-3 text-3xl font-bold text-slate-900">
        {value ?? 0}
      </h3>

    </div>

  )

}


function AttendanceStatus({ status }) {

  const colors = {

    present: 'bg-green-100 text-green-700',

    absent: 'bg-red-100 text-red-700',

    leave: 'bg-amber-100 text-amber-700'

  }

  return (

    <span className={`rounded-full px-3 py-1 text-xs font-medium capitalize ${
      colors[status] || 'bg-slate-100 text-slate-600'
    }`}>

      {status}

    </span>

  )

}


function LunchStatus({ record }) {

  if (record.lunch_out && record.lunch_in) {

    return (

      <span className="rounded-full bg-green-100 px-3 py-1 text-xs font-medium text-green-700">

        Returned

      </span>

    )

  }

  if (record.lunch_out && !record.lunch_in) {

    return (

      <span className="rounded-full bg-amber-100 px-3 py-1 text-xs font-medium text-amber-700">

        Return pending

      </span>

    )

  }

  return (

    <span className="text-xs text-slate-500">

      {record.status === 'present' && record.check_in
        ? 'Not marked'
        : '—'}

    </span>

  )

}


export default function AttendanceList() {

  const [search, setSearch] = useState('')

  const [date, setDate] = useState(todayDate)

  const [status, setStatus] = useState('')

  const [lunchStatus, setLunchStatus] = useState('')

  const [page, setPage] = useState(1)

  const debouncedSearch = useDebounce(search, 400)


  const attendanceQuery = useQuery({

    queryKey: [

      'admin-attendance',

      debouncedSearch,

      date,

      status,

      lunchStatus,

      page

    ],

    queryFn: () => getAttendanceRecords({

      search: debouncedSearch,

      date,

      status,

      lunch_status: lunchStatus,

      page

    }),

    refetchInterval: 30000

  })


  const data = attendanceQuery.data

  const records = data?.results || []

  const summary = data?.summary || {}

  const totalPages = Math.max(
    1,
    Math.ceil((data?.count || 0) / 10)
  )


  function resetFilters() {

    setSearch('')

    setDate(todayDate())

    setStatus('')

    setLunchStatus('')

    setPage(1)

  }


  const inputClass =

    'rounded-lg border border-slate-300 bg-white px-3 py-2.5 text-sm outline-none focus:border-blue-500'


  return (

    <div className="space-y-6">

      <PageHeader

        title="Attendance Management"

        description="Monitor and manage student attendance"

      >

        <div className="flex flex-wrap gap-2">

          <Link

            to="/admin/attendance/qr"

            className="flex items-center gap-2 rounded-lg border border-slate-300 bg-white px-4 py-2.5 text-sm font-medium text-slate-700"

          >

            <QrCode size={18} />

            Attendance QR

          </Link>


          <Link

            to="/admin/attendance/add"

            className="flex items-center gap-2 rounded-lg bg-blue-600 px-4 py-2.5 text-sm font-medium text-white hover:bg-blue-700"

          >

            <Plus size={18} />

            Add Attendance

          </Link>
          <Link
  to="/admin/attendance/analytics"
  className="flex items-center gap-2 rounded-lg bg-indigo-600 px-4 py-2.5 text-sm font-medium text-white hover:bg-indigo-700"
>

  <BarChart3 size={18} />

  Analytics

</Link>

        </div>

      </PageHeader>


      {/* Attendance Summary */}

      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-5">

        <SummaryCard

          title="Total Records"

          value={summary.total_records}

          icon={Users}

          color="bg-blue-50 text-blue-600"

        />

        <SummaryCard

          title="Present"

          value={summary.present_count}

          icon={UserCheck}

          color="bg-green-50 text-green-600"

        />

        <SummaryCard

          title="Absent"

          value={summary.absent_count}

          icon={UserX}

          color="bg-red-50 text-red-600"

        />

        <SummaryCard

          title="On Leave"

          value={summary.leave_count}

          icon={CalendarDays}

          color="bg-purple-50 text-purple-600"

        />

        <SummaryCard

          title="Lunch Return Pending"

          value={summary.pending_lunch_count}

          icon={Utensils}

          color="bg-amber-50 text-amber-600"

        />

      </div>


      {/* Filters */}

      <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">

        <div className="grid grid-cols-1 gap-4 md:grid-cols-2 xl:grid-cols-4">

          <div>

            <label className="mb-2 block text-sm font-medium text-slate-700">

              Search Student

            </label>

            <div className="relative">

              <Search

                size={18}

                className="absolute left-3 top-3 text-slate-400"

              />

              <input

                type="text"

                value={search}

                placeholder="Student name or ID"

                onChange={event => {

                  setSearch(event.target.value)

                  setPage(1)

                }}

                className={`${inputClass} w-full pl-10`}

              />

            </div>

          </div>


          <div>

            <label className="mb-2 block text-sm font-medium text-slate-700">

              Attendance Date

            </label>

            <input

              type="date"

              value={date}

              max={todayDate()}

              onChange={event => {

                setDate(event.target.value)

                setPage(1)

              }}

              className={`${inputClass} w-full`}

            />

          </div>


          <div>

            <label className="mb-2 block text-sm font-medium text-slate-700">

              Attendance Status

            </label>

            <select

              value={status}

              onChange={event => {

                setStatus(event.target.value)

                setPage(1)

              }}

              className={`${inputClass} w-full`}

            >

              <option value="">All Statuses</option>

              <option value="present">Present</option>

              <option value="absent">Absent</option>

              <option value="leave">Leave</option>

            </select>

          </div>


          <div>

            <label className="mb-2 block text-sm font-medium text-slate-700">

              Lunch Status

            </label>

            <select

              value={lunchStatus}

              onChange={event => {

                setLunchStatus(event.target.value)

                setPage(1)

              }}

              className={`${inputClass} w-full`}

            >

              <option value="">All Lunch Statuses</option>

              <option value="pending">Return Pending</option>

              <option value="completed">Returned</option>

              <option value="not_required">Not Marked</option>

            </select>

          </div>

        </div>


        <div className="mt-4 flex flex-wrap gap-3">

          <button

            type="button"

            onClick={() => {

              setDate('')

              setPage(1)

            }}

            className="rounded-lg border border-slate-300 px-4 py-2 text-sm text-slate-700"

          >

            All Dates

          </button>


          <button

            type="button"

            onClick={resetFilters}

            className="rounded-lg border border-slate-300 px-4 py-2 text-sm text-slate-700"

          >

            Reset Filters

          </button>


          <button

            type="button"

            onClick={() => attendanceQuery.refetch()}

            className="flex items-center gap-2 rounded-lg border border-slate-300 px-4 py-2 text-sm text-slate-700"

          >

            <RefreshCw

              size={16}

              className={attendanceQuery.isFetching
                ? 'animate-spin'
                : ''}

            />

            Refresh

          </button>

        </div>

      </div>


      {/* Attendance Table */}

      {attendanceQuery.isPending ? (

        <LoadingState message="Loading attendance records..." />

      ) : attendanceQuery.isError ? (

        <ErrorState

          title="Unable to load attendance"

          message="Please try again."

          onRetry={() => attendanceQuery.refetch()}

        />

      ) : (

        <div className="overflow-hidden rounded-xl border border-slate-200 bg-white shadow-sm">

          <div className="overflow-x-auto">

            <table className="w-full whitespace-nowrap text-left text-sm">

              <thead className="border-b border-slate-200 bg-slate-50 text-xs uppercase text-slate-600">

                <tr>

                  {[

                    'Student',

                    'Date',

                    'Check-in',

                    'Lunch Out',

                    'Lunch Return',

                    'Check-out',

                    'Morning',

                    'Afternoon',

                    'Lunch Status',

                    'Status',

                    'Actions'

                  ].map(heading => (

                    <th

                      key={heading}

                      className="px-4 py-4 font-semibold"

                    >

                      {heading}

                    </th>

                  ))}

                </tr>

              </thead>


              <tbody className="divide-y divide-slate-100">

                {records.length === 0 ? (

                  <tr>

                    <td

                      colSpan={11}

                      className="px-4 py-12 text-center text-slate-500"

                    >

                      No attendance records found.

                    </td>

                  </tr>

                ) : records.map(record => (

                  <tr

                    key={record.id}

                    className="hover:bg-slate-50"

                  >

                    <td className="px-4 py-4">

                      <p className="font-medium text-slate-900">

                        {record.student_name || record.student_code}

                      </p>

                      <p className="mt-1 text-xs text-slate-500">

                        {record.student_code}

                      </p>

                    </td>


                    <td className="px-4 py-4">

                      {record.date}

                    </td>


                    <td className="px-4 py-4">

                      {formatTime(record.check_in)}

                    </td>


                    <td className="px-4 py-4">

                      {formatTime(record.lunch_out)}

                    </td>


                    <td className="px-4 py-4">

                      {formatTime(record.lunch_in)}

                    </td>


                    <td className="px-4 py-4">

                      {formatTime(record.check_out)}

                    </td>


                    <td className="px-4 py-4">

                      <span className={record.morning_session
                        ? 'text-green-600'
                        : 'text-slate-400'}>

                        {record.morning_session
                          ? 'Attended'
                          : 'Not marked'}

                      </span>

                    </td>


                    <td className="px-4 py-4">

                      <span className={record.afternoon_session
                        ? 'text-green-600'
                        : 'text-slate-400'}>

                        {record.afternoon_session
                          ? 'Attended'
                          : 'Not marked'}

                      </span>

                    </td>


                    <td className="px-4 py-4">

                      <LunchStatus record={record} />

                    </td>


                    <td className="px-4 py-4">

                      <AttendanceStatus status={record.status} />

                    </td>


                    <td className="px-4 py-4">

                      <div className="flex items-center gap-2">

                        <Link

                          to={`/admin/attendance/${record.id}/edit`}

                          title="Correct attendance"

                          className="rounded-lg bg-blue-50 p-2 text-blue-600 hover:bg-blue-100"

                        >

                          <Pencil size={16} />

                        </Link>


                        <Link

                          to={`/admin/attendance/${record.id}/corrections`}

                          title="Correction history"

                          className="rounded-lg bg-slate-100 p-2 text-slate-600 hover:bg-slate-200"

                        >

                          <History size={16} />

                        </Link>

                      </div>

                    </td>

                  </tr>

                ))}

              </tbody>

            </table>

          </div>


          {/* Pagination */}

          <div className="flex flex-wrap items-center justify-between gap-4 border-t border-slate-200 p-4">

            <p className="text-sm text-slate-500">

              Total: {data?.count || 0} records

            </p>


            <div className="flex items-center gap-3">

              <button

                type="button"

                disabled={page <= 1}

                onClick={() => setPage(previous => previous - 1)}

                className="rounded-lg border border-slate-300 px-3 py-2 text-sm disabled:opacity-40"

              >

                Previous

              </button>


              <span className="text-sm text-slate-600">

                Page {page} of {totalPages}

              </span>


              <button

                type="button"

                disabled={page >= totalPages}

                onClick={() => setPage(previous => previous + 1)}

                className="rounded-lg border border-slate-300 px-3 py-2 text-sm disabled:opacity-40"

              >

                Next

              </button>

            </div>

          </div>

        </div>

      )}


      <div className="rounded-lg border border-blue-100 bg-blue-50 p-4 text-sm text-blue-800">

        Lunch attendance is optional for students eating inside

        the institute. Students who have not marked lunch out

        can complete daily attendance normally.

      </div>

    </div>

  )

}