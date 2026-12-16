import { useState } from 'react'
import { Link } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'

import {
  ArrowLeft,
  CalendarDays,
  UserCheck,
  UserX,
  CalendarOff,
  Percent,
  Sunrise,
  Sunset,
  RefreshCw,
  ChevronLeft,
  ChevronRight
} from 'lucide-react'

import {
  PieChart,
  Pie,
  Cell,
  ResponsiveContainer,
  Tooltip,
  Legend
} from 'recharts'

import {
  getStudentAttendanceHistory
} from '../../api/attendance'

import PageHeader from '../../components/common/PageHeader'
import LoadingState from '../../components/common/LoadingState'
import ErrorState from '../../components/common/ErrorState'


function getCurrentMonth() {

  const parts = new Intl.DateTimeFormat('en-GB', {
    year: 'numeric',
    month: '2-digit',
    timeZone: 'Asia/Kolkata'
  }).formatToParts(new Date())

  const year = parts.find(p => p.type === 'year').value
  const month = parts.find(p => p.type === 'month').value

  return `${year}-${month}`

}


function formatTime(value) {

  if (!value) return '—'

  return new Date(value).toLocaleTimeString('en-IN', {

    hour: '2-digit',
    minute: '2-digit',
    hour12: true,
    timeZone: 'Asia/Kolkata'

  })

}


function formatDate(value) {

  if (!value) return '—'

  return new Date(`${value}T00:00:00Z`).toLocaleDateString('en-IN', {

    day: '2-digit',
    month: 'short',
    year: 'numeric',
    timeZone: 'Asia/Kolkata'

  })

}


function SummaryCard({ title, value, icon: Icon, color }) {

  return (

    <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">

      <div className="flex items-center justify-between gap-3">

        <p className="text-sm text-slate-500">
          {title}
        </p>

        <div className={`rounded-lg p-2 ${color}`}>
          <Icon size={20} />
        </div>

      </div>

      <h3 className="mt-3 text-2xl font-bold text-slate-900">
        {value}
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


function SessionStatus({ attended }) {

  return (

    <span className={`text-xs font-medium ${
      attended ? 'text-green-600' : 'text-slate-400'
    }`}>

      {attended ? 'Attended' : 'Not marked'}

    </span>

  )

}


export default function StudentAttendanceHistory() {

  const [month, setMonth] = useState(getCurrentMonth)

  const [status, setStatus] = useState('')

  const [page, setPage] = useState(1)


  const historyQuery = useQuery({

    queryKey: [
      'student-attendance-history',
      month,
      status,
      page
    ],

    queryFn: () => getStudentAttendanceHistory({

      month,
      status,
      page

    })

  })


  const data = historyQuery.data

  const summary = data?.summary || {}

  const records = data?.results || []

  const totalPages = Math.max(
    1,
    Math.ceil((data?.count || 0) / 10)
  )


  const chartData = [

    {
      name: 'Present',
      value: summary.present_days || 0,
      color: '#16a34a'
    },

    {
      name: 'Absent',
      value: summary.absent_days || 0,
      color: '#dc2626'
    },

    {
      name: 'Leave',
      value: summary.leave_days || 0,
      color: '#d97706'
    }

  ]


  const cards = [

    {
      title: 'Total Recorded Days',
      value: summary.total_days || 0,
      icon: CalendarDays,
      color: 'bg-blue-50 text-blue-600'
    },

    {
      title: 'Present Days',
      value: summary.present_days || 0,
      icon: UserCheck,
      color: 'bg-green-50 text-green-600'
    },

    {
      title: 'Absent Days',
      value: summary.absent_days || 0,
      icon: UserX,
      color: 'bg-red-50 text-red-600'
    },

    {
      title: 'Leave Days',
      value: summary.leave_days || 0,
      icon: CalendarOff,
      color: 'bg-amber-50 text-amber-600'
    },

    {
      title: 'Attendance Percentage',
      value: summary.attendance_percentage == null
        ? 'N/A'
        : `${summary.attendance_percentage}%`,
      icon: Percent,
      color: 'bg-indigo-50 text-indigo-600'
    },

    {
      title: 'Morning Sessions',
      value: summary.morning_sessions || 0,
      icon: Sunrise,
      color: 'bg-orange-50 text-orange-600'
    },

    {
      title: 'Afternoon Sessions',
      value: summary.afternoon_sessions || 0,
      icon: Sunset,
      color: 'bg-purple-50 text-purple-600'
    },

    {
      title: 'Completed Attendance',
      value: summary.completed_attendance_days || 0,
      icon: UserCheck,
      color: 'bg-teal-50 text-teal-600'
    }

  ]


  return (

    <div className="space-y-6">

      <PageHeader

        title="Attendance History"

        description="View your monthly attendance and session records"

      >

        <div className="flex flex-wrap gap-2">

          <Link
            to="/student/attendance"
            className="flex items-center gap-2 rounded-lg border border-slate-300 bg-white px-4 py-2.5 text-sm font-medium text-slate-700"
          >

            <ArrowLeft size={18} />

            Back to Attendance

          </Link>

          <button
            type="button"
            disabled={historyQuery.isFetching}
            onClick={() => historyQuery.refetch()}
            className="flex items-center gap-2 rounded-lg bg-blue-600 px-4 py-2.5 text-sm font-medium text-white disabled:opacity-50"
          >

            <RefreshCw
              size={18}
              className={
                historyQuery.isFetching
                  ? 'animate-spin'
                  : ''
              }
            />

            Refresh

          </button>

        </div>

      </PageHeader>


      {/* Filters */}

      <section className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">

        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">

          <div>

            <label className="mb-2 block text-sm font-medium text-slate-700">

              Select Month

            </label>

            <input
              type="month"
              value={month}
              max={getCurrentMonth()}
              onChange={event => {

                setMonth(
                  event.target.value || getCurrentMonth()
                )

                setPage(1)

              }}
              className="w-full rounded-lg border border-slate-300 px-3 py-2.5 text-sm outline-none focus:border-blue-500"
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
              className="w-full rounded-lg border border-slate-300 px-3 py-2.5 text-sm outline-none focus:border-blue-500"
            >

              <option value="">All Statuses</option>

              <option value="present">Present</option>

              <option value="absent">Absent</option>

              <option value="leave">Leave</option>

            </select>

          </div>

        </div>

      </section>


      {historyQuery.isPending ? (

        <LoadingState message="Loading attendance history..." />

      ) : historyQuery.isError ? (

        <ErrorState
          title="Unable to load attendance history"
          message={
            historyQuery.error?.response?.data?.message ||
            'Please try again.'
          }
          onRetry={() => historyQuery.refetch()}
        />

      ) : (

        <>

          {/* Summary Cards */}

          <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">

            {cards.map(card => (

              <SummaryCard
                key={card.title}
                {...card}
              />

            ))}

          </div>


          {/* Charts and Lunch Summary */}

          <div className="grid grid-cols-1 gap-6 xl:grid-cols-2">

            <section className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">

              <h2 className="font-semibold text-slate-900">

                Attendance Distribution

              </h2>

              <p className="mt-1 text-sm text-slate-500">

                Monthly attendance overview

              </p>

              {summary.total_days > 0 ? (

                <div className="mt-4 h-72">

                  <ResponsiveContainer
                    width="100%"
                    height="100%"
                  >

                    <PieChart>

                      <Pie
                        data={chartData}
                        dataKey="value"
                        nameKey="name"
                        innerRadius={65}
                        outerRadius={100}
                        paddingAngle={2}
                      >

                        {chartData.map(item => (

                          <Cell
                            key={item.name}
                            fill={item.color}
                          />

                        ))}

                      </Pie>

                      <Tooltip />

                      <Legend />

                    </PieChart>

                  </ResponsiveContainer>

                </div>

              ) : (

                <div className="flex h-72 items-center justify-center text-sm text-slate-500">

                  No attendance records for this month.

                </div>

              )}

            </section>


            <section className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">

              <h2 className="font-semibold text-slate-900">

                Lunch Attendance Summary

              </h2>

              <p className="mt-1 text-sm text-slate-500">

                Lunch movement records for the selected month

              </p>

              <div className="mt-6 space-y-4">

                {[

                  {
                    label: 'Lunch Out Recorded',
                    value: summary.lunch_out_days || 0,
                    color: 'bg-blue-50 text-blue-700'
                  },

                  {
                    label: 'Lunch Return Completed',
                    value: summary.lunch_return_days || 0,
                    color: 'bg-green-50 text-green-700'
                  },

                  {
                    label: 'Pending Lunch Returns',
                    value: summary.pending_lunch_returns || 0,
                    color: 'bg-amber-50 text-amber-700'
                  }

                ].map(item => (

                  <div
                    key={item.label}
                    className={`flex items-center justify-between rounded-lg p-4 ${item.color}`}
                  >

                    <span className="text-sm font-medium">

                      {item.label}

                    </span>

                    <span className="text-xl font-bold">

                      {item.value}

                    </span>

                  </div>

                ))}

              </div>

              <p className="mt-5 text-xs leading-relaxed text-slate-500">

                Lunch attendance is required only when
                leaving the institute. It does not affect
                your daily attendance percentage.

              </p>

            </section>

          </div>


          {/* Attendance Records */}

          <section className="overflow-hidden rounded-xl border border-slate-200 bg-white shadow-sm">

            <div className="border-b border-slate-200 p-5">

              <h2 className="font-semibold text-slate-900">

                Daily Attendance Records

              </h2>

              <p className="mt-1 text-sm text-slate-500">

                {data?.count || 0} matching records

              </p>

            </div>


            <div className="overflow-x-auto">

              <table className="w-full whitespace-nowrap text-left text-sm">

                <thead className="bg-slate-50 text-xs uppercase text-slate-600">

                  <tr>

                    {[
                      'Date',
                      'Check-in',
                      'Lunch Out',
                      'Lunch Return',
                      'Check-out',
                      'Morning',
                      'Afternoon',
                      'Status',
                      'Remarks'
                    ].map(heading => (

                      <th
                        key={heading}
                        className="px-4 py-4"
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
                        colSpan={9}
                        className="px-4 py-12 text-center text-slate-500"
                      >

                        No attendance records found.

                      </td>

                    </tr>

                  ) : (

                    records.map(record => (

                      <tr
                        key={record.id}
                        className="hover:bg-slate-50"
                      >

                        <td className="px-4 py-4 font-medium text-slate-900">

                          {formatDate(record.date)}

                        </td>

                        <td className="px-4 py-4">

                          {formatTime(record.check_in)}

                        </td>

                        <td className="px-4 py-4">

                          {formatTime(record.lunch_out)}

                        </td>

                        <td className="px-4 py-4">

                          {record.lunch_out && !record.lunch_in

                            ? <span className="text-amber-600">Pending</span>

                            : formatTime(record.lunch_in)

                          }

                        </td>

                        <td className="px-4 py-4">

                          {formatTime(record.check_out)}

                        </td>

                        <td className="px-4 py-4">

                          <SessionStatus
                            attended={record.morning_session}
                          />

                        </td>

                        <td className="px-4 py-4">

                          <SessionStatus
                            attended={record.afternoon_session}
                          />

                        </td>

                        <td className="px-4 py-4">

                          <AttendanceStatus
                            status={record.status}
                          />

                        </td>

                        <td className="max-w-xs whitespace-normal break-words px-4 py-4 text-slate-600">

                          {record.remarks || '—'}

                        </td>

                      </tr>

                    ))

                  )}

                </tbody>

              </table>

            </div>


            {/* Pagination */}

            <div className="flex flex-wrap items-center justify-between gap-3 border-t border-slate-200 p-4">

              <p className="text-sm text-slate-500">

                Page {page} of {totalPages}

              </p>

              <div className="flex gap-2">

                <button
                  type="button"
                  disabled={
                    !data?.previous ||
                    historyQuery.isFetching
                  }
                  onClick={() => setPage(p => Math.max(1, p - 1))}
                  className="flex items-center gap-1 rounded-lg border border-slate-300 px-3 py-2 text-sm disabled:opacity-40"
                >

                  <ChevronLeft size={16} />

                  Previous

                </button>

                <button
                  type="button"
                  disabled={
                    !data?.next ||
                    historyQuery.isFetching
                  }
                  onClick={() => setPage(p => p + 1)}
                  className="flex items-center gap-1 rounded-lg border border-slate-300 px-3 py-2 text-sm disabled:opacity-40"
                >

                  Next

                  <ChevronRight size={16} />

                </button>

              </div>

            </div>

          </section>


          <div className="rounded-lg border border-blue-100 bg-blue-50 p-4 text-sm text-blue-800">

            Attendance percentage is calculated using
            present days divided by total recorded days.
            Leave days are included in the total.
            Contact the administrator for attendance corrections.

          </div>

        </>

      )}

    </div>

  )

}