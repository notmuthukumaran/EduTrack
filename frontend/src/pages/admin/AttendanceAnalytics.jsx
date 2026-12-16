import { useState } from 'react'
import { Link } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'

import {
  ArrowLeft,
  Users,
  UserCheck,
  UserX,
  CalendarDays,
  Percent,
  Utensils,
  RefreshCw,
  Search,
  ChevronLeft,
  ChevronRight
} from 'lucide-react'

import {
  ResponsiveContainer,
  PieChart,
  Pie,
  Cell,
  BarChart,
  Bar,
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend
} from 'recharts'

import {
  getAttendanceAnalytics
} from '../../api/attendance'

import useDebounce from '../../hooks/useDebounce'

import PageHeader from '../../components/common/PageHeader'
import LoadingState from '../../components/common/LoadingState'
import ErrorState from '../../components/common/ErrorState'


const COLORS = [
  '#16a34a',
  '#dc2626',
  '#d97706'
]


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


function SummaryCard({ title, value, icon: Icon, color }) {

  return (

    <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">

      <div className="flex items-center justify-between gap-3">

        <p className="text-sm text-slate-500">
          {title}
        </p>

        <div className={`rounded-lg p-3 ${color}`}>

          <Icon size={22} />

        </div>

      </div>

      <h3 className="mt-3 text-3xl font-bold text-slate-900">

        {value}

      </h3>

    </div>

  )

}


function ChartPanel({ title, description, children, hasData }) {

  return (

    <section className="min-w-0 rounded-xl border border-slate-200 bg-white p-5 shadow-sm">

      <h2 className="font-semibold text-slate-900">

        {title}

      </h2>

      <p className="mt-1 text-sm text-slate-500">

        {description}

      </p>

      <div className="mt-5 h-72">

        {hasData ? children : (

          <div className="flex h-full items-center justify-center text-sm text-slate-500">

            No attendance data available.

          </div>

        )}

      </div>

    </section>

  )

}


function AttendancePercentage({ value }) {

  if (value == null) {

    return (

      <span className="text-sm text-slate-400">

        N/A

      </span>

    )

  }

  const percentage = Math.min(
    100,
    Math.max(0, Number(value))
  )

  const color = percentage >= 90

    ? 'bg-green-500'

    : percentage >= 75

      ? 'bg-amber-500'

      : 'bg-red-500'


  return (

    <div className="min-w-28 space-y-2">

      <span className="text-sm font-semibold text-slate-900">

        {percentage.toFixed(2)}%

      </span>

      <div className="h-2 overflow-hidden rounded-full bg-slate-100">

        <div

          className={`h-full rounded-full ${color}`}

          style={{
            width: `${percentage}%`
          }}

        />

      </div>

    </div>

  )

}


export default function AttendanceAnalytics() {

  const [month, setMonth] = useState(getCurrentMonth)

  const [search, setSearch] = useState('')

  const [studentStatus, setStudentStatus] = useState('')

  const [page, setPage] = useState(1)

  const debouncedSearch = useDebounce(search, 400)


  const analyticsQuery = useQuery({

    queryKey: [

      'attendance-analytics',

      month,

      debouncedSearch,

      studentStatus,

      page

    ],

    queryFn: () => getAttendanceAnalytics({

      month,

      search: debouncedSearch,

      student_status: studentStatus,

      page

    })

  })


  const data = analyticsQuery.data

  const summary = data?.summary || {}

  const charts = data?.charts || {}

  const students = data?.results || []

  const totalPages = Math.max(

    1,

    Math.ceil((data?.count || 0) / 10)

  )


  const cards = [

    {
      title: 'Total Students',
      value: summary.total_students || 0,
      icon: Users,
      color: 'bg-blue-50 text-blue-600'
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
      title: 'Present Records',
      value: summary.present_days || 0,
      icon: UserCheck,
      color: 'bg-green-50 text-green-600'
    },

    {
      title: 'Absent Records',
      value: summary.absent_days || 0,
      icon: UserX,
      color: 'bg-red-50 text-red-600'
    },

    {
      title: 'Leave Records',
      value: summary.leave_days || 0,
      icon: CalendarDays,
      color: 'bg-amber-50 text-amber-600'
    },

    {
      title: 'Pending Lunch Returns',
      value: summary.pending_lunch_returns || 0,
      icon: Utensils,
      color: 'bg-orange-50 text-orange-600'
    },

    {
      title: 'Students With Records',
      value: summary.students_with_attendance || 0,
      icon: UserCheck,
      color: 'bg-teal-50 text-teal-600'
    },

    {
      title: 'Students Without Records',
      value: summary.students_without_attendance || 0,
      icon: Users,
      color: 'bg-slate-100 text-slate-600'
    }

  ]


  return (

    <div className="space-y-6">

      <PageHeader

        title="Attendance Analytics"

        description="Monitor monthly attendance and student performance"

      >

        <div className="flex flex-wrap gap-2">

          <Link

            to="/admin/attendance"

            className="flex items-center gap-2 rounded-lg border border-slate-300 bg-white px-4 py-2.5 text-sm font-medium text-slate-700"

          >

            <ArrowLeft size={18} />

            Back to Attendance

          </Link>


          <button

            type="button"

            disabled={analyticsQuery.isFetching}

            onClick={() => analyticsQuery.refetch()}

            className="flex items-center gap-2 rounded-lg bg-blue-600 px-4 py-2.5 text-sm font-medium text-white disabled:opacity-50"

          >

            <RefreshCw

              size={18}

              className={
                analyticsQuery.isFetching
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

        <div className="grid grid-cols-1 gap-4 md:grid-cols-3">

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

                placeholder="Name or student ID"

                onChange={event => {

                  setSearch(event.target.value)

                  setPage(1)

                }}

                className="w-full rounded-lg border border-slate-300 py-2.5 pl-10 pr-3 text-sm outline-none focus:border-blue-500"

              />

            </div>

          </div>


          <div>

            <label className="mb-2 block text-sm font-medium text-slate-700">

              Student Status

            </label>

            <select

              value={studentStatus}

              onChange={event => {

                setStudentStatus(event.target.value)

                setPage(1)

              }}

              className="w-full rounded-lg border border-slate-300 px-3 py-2.5 text-sm outline-none focus:border-blue-500"

            >

              <option value="">All Students</option>

              <option value="active">Active</option>

              <option value="inactive">Inactive</option>

              <option value="completed">Completed</option>

              <option value="discontinued">Discontinued</option>

            </select>

          </div>

        </div>

      </section>


      {analyticsQuery.isPending ? (

        <LoadingState message="Loading attendance analytics..." />

      ) : analyticsQuery.isError ? (

        <ErrorState

          title="Unable to load attendance analytics"

          message={
            analyticsQuery.error?.response?.data?.message ||
            'Please try again.'
          }

          onRetry={() => analyticsQuery.refetch()}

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


          {/* Analytics Charts */}

          <div className="grid grid-cols-1 gap-6 xl:grid-cols-2">

            {/* Attendance Distribution */}

            <ChartPanel

              title="Attendance Distribution"

              description="Present, absent and leave records"

              hasData={summary.total_records > 0}

            >

              <ResponsiveContainer width="100%" height="100%">

                <PieChart>

                  <Pie

                    data={charts.attendance_distribution || []}

                    dataKey="value"

                    nameKey="name"

                    innerRadius={65}

                    outerRadius={100}

                    paddingAngle={2}

                  >

                    {(charts.attendance_distribution || []).map(

                      (item, index) => (

                        <Cell

                          key={item.name}

                          fill={COLORS[index % COLORS.length]}

                        />

                      )

                    )}

                  </Pie>

                  <Tooltip />

                  <Legend />

                </PieChart>

              </ResponsiveContainer>

            </ChartPanel>


            {/* Daily Attendance Trend */}

            <ChartPanel

              title="Daily Attendance Trend"

              description="Attendance records across the selected month"

              hasData={(charts.daily_trend || []).length > 0}

            >

              <ResponsiveContainer width="100%" height="100%">

                <LineChart data={charts.daily_trend || []}>

                  <CartesianGrid strokeDasharray="3 3" />

                  <XAxis

                    dataKey="date"

                    tickFormatter={value => value.slice(-2)}

                  />

                  <YAxis allowDecimals={false} />

                  <Tooltip />

                  <Legend />

                  <Line

                    type="monotone"

                    dataKey="present"

                    name="Present"

                    stroke="#16a34a"

                    strokeWidth={2}

                  />

                  <Line

                    type="monotone"

                    dataKey="absent"

                    name="Absent"

                    stroke="#dc2626"

                    strokeWidth={2}

                  />

                  <Line

                    type="monotone"

                    dataKey="leave"

                    name="Leave"

                    stroke="#d97706"

                    strokeWidth={2}

                  />

                </LineChart>

              </ResponsiveContainer>

            </ChartPanel>


            {/* Session Distribution */}

            <ChartPanel

              title="Session-wise Attendance"

              description="Morning and afternoon session participation"

              hasData={
                (summary.morning_sessions || 0) +
                (summary.afternoon_sessions || 0) > 0
              }

            >

              <ResponsiveContainer width="100%" height="100%">

                <BarChart data={charts.session_distribution || []}>

                  <CartesianGrid strokeDasharray="3 3" />

                  <XAxis dataKey="name" />

                  <YAxis allowDecimals={false} />

                  <Tooltip />

                  <Bar

                    dataKey="value"

                    name="Attended Sessions"

                    radius={[6, 6, 0, 0]}

                  >

                    {(charts.session_distribution || []).map(

                      (item, index) => (

                        <Cell

                          key={item.name}

                          fill={index === 0 ? '#f97316' : '#8b5cf6'}

                        />

                      )

                    )}

                  </Bar>

                </BarChart>

              </ResponsiveContainer>

            </ChartPanel>


            {/* Lunch Distribution */}

            <ChartPanel

              title="Lunch Attendance"

              description="Lunch movement records for present days"

              hasData={summary.present_days > 0}

            >

              <ResponsiveContainer width="100%" height="100%">

                <PieChart>

                  <Pie

                    data={charts.lunch_distribution || []}

                    dataKey="value"

                    nameKey="name"

                    innerRadius={55}

                    outerRadius={90}

                  >

                    {(charts.lunch_distribution || []).map(

                      (item, index) => (

                        <Cell

                          key={item.name}

                          fill={
                            ['#16a34a', '#f59e0b', '#94a3b8'][index % 3]
                          }

                        />

                      )

                    )}

                  </Pie>

                  <Tooltip />

                  <Legend />

                </PieChart>

              </ResponsiveContainer>

            </ChartPanel>

          </div>


          {/* Individual Student Performance */}

          <section className="overflow-hidden rounded-xl border border-slate-200 bg-white shadow-sm">

            <div className="border-b border-slate-200 p-5">

              <h2 className="font-semibold text-slate-900">

                Individual Student Performance

              </h2>

              <p className="mt-1 text-sm text-slate-500">

                {data?.count || 0} matching students

              </p>

            </div>


            <div className="overflow-x-auto">

              <table className="w-full whitespace-nowrap text-left text-sm">

                <thead className="bg-slate-50 text-xs uppercase text-slate-600">

                  <tr>

                    {[

                      'Student',

                      'Status',

                      'Total Days',

                      'Present',

                      'Absent',

                      'Leave',

                      'Morning',

                      'Afternoon',

                      'Completed',

                      'Pending Lunch',

                      'Attendance %'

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

                  {students.length === 0 ? (

                    <tr>

                      <td

                        colSpan={11}

                        className="px-4 py-12 text-center text-slate-500"

                      >

                        No students found.

                      </td>

                    </tr>

                  ) : (

                    students.map(student => (

                      <tr

                        key={student.id}

                        className="hover:bg-slate-50"

                      >

                        <td className="px-4 py-4">

                          <p className="font-medium text-slate-900">

                            {student.full_name}

                          </p>

                          <p className="mt-1 text-xs text-slate-500">

                            {student.student_id}

                          </p>

                        </td>


                        <td className="px-4 py-4 capitalize">

                          {student.status}

                        </td>


                        <td className="px-4 py-4">

                          {student.total_days}

                        </td>


                        <td className="px-4 py-4 font-medium text-green-600">

                          {student.present_days}

                        </td>


                        <td className="px-4 py-4 font-medium text-red-600">

                          {student.absent_days}

                        </td>


                        <td className="px-4 py-4 font-medium text-amber-600">

                          {student.leave_days}

                        </td>


                        <td className="px-4 py-4">

                          {student.morning_sessions}

                        </td>


                        <td className="px-4 py-4">

                          {student.afternoon_sessions}

                        </td>


                        <td className="px-4 py-4">

                          {student.completed_attendance_days}

                        </td>


                        <td className="px-4 py-4">

                          {student.pending_lunch_returns}

                        </td>


                        <td className="px-4 py-4">

                          <AttendancePercentage

                            value={student.attendance_percentage}

                          />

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
                    analyticsQuery.isFetching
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
                    analyticsQuery.isFetching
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

            Attendance percentage is based on recorded days,
            including leave days. Unrecorded days are not
            automatically considered absent. Lunch attendance
            does not affect the attendance percentage.

          </div>

        </>

      )}

    </div>

  )

}