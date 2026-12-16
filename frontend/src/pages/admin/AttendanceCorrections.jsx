import { Link, useParams } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'

import {
  ArrowLeft,
  History,
  User,
  Clock,
  FileText,
  Pencil,
  PlusCircle,
  RefreshCw
} from 'lucide-react'

import {
  getAttendanceCorrections
} from '../../api/attendance'

import PageHeader from '../../components/common/PageHeader'
import LoadingState from '../../components/common/LoadingState'
import ErrorState from '../../components/common/ErrorState'


const fieldLabels = {

  student_id: 'Student ID',

  date: 'Attendance Date',

  status: 'Attendance Status',

  check_in: 'Check-in',

  check_out: 'Check-out',

  lunch_out: 'Lunch Out',

  lunch_in: 'Lunch Return',

  morning_session: 'Morning Session',

  afternoon_session: 'Afternoon Session',

  check_in_latitude: 'Check-in Latitude',

  check_in_longitude: 'Check-in Longitude',

  check_out_latitude: 'Check-out Latitude',

  check_out_longitude: 'Check-out Longitude',

  remarks: 'Remarks'

}


const dateTimeFields = [

  'check_in',

  'check_out',

  'lunch_out',

  'lunch_in'

]


function formatDateTime(value) {

  if (!value) return '—'

  const date = new Date(value)

  if (Number.isNaN(date.getTime())) {

    return String(value)

  }

  return date.toLocaleString('en-IN', {

    day: '2-digit',

    month: 'short',

    year: 'numeric',

    hour: '2-digit',

    minute: '2-digit',

    second: '2-digit',

    hour12: true,

    timeZone: 'Asia/Kolkata'

  })

}


function formatValue(field, value) {

  if (
    value === null ||
    value === undefined ||
    value === ''
  ) {

    return '—'

  }

  if (typeof value === 'boolean') {

    return value ? 'Attended' : 'Not marked'

  }

  if (dateTimeFields.includes(field)) {

    return formatDateTime(value)

  }

  if (field === 'status') {

    return (
      value.charAt(0).toUpperCase() +
      value.slice(1)
    )

  }

  if (typeof value === 'object') {

    return JSON.stringify(value)

  }

  return String(value)

}


function getChanges(previousData, updatedData) {

  const previous = previousData || {}

  const updated = updatedData || {}

  const fields = new Set([

    ...Object.keys(previous),

    ...Object.keys(updated)

  ])

  return Array.from(fields)

    .filter(field =>

      JSON.stringify(previous[field] ?? null) !==

      JSON.stringify(updated[field] ?? null)

    )

    .map(field => ({

      field,

      label: fieldLabels[field] || field,

      previous: previous[field],

      updated: updated[field]

    }))

}


function CorrectionCard({ correction }) {

  const isCreation =

    Object.keys(
      correction.previous_data || {}
    ).length === 0

  const changes = getChanges(

    correction.previous_data,

    correction.updated_data

  )


  return (

    <article className="overflow-hidden rounded-xl border border-slate-200 bg-white shadow-sm">

      {/* Correction Header */}

      <div className="flex flex-wrap items-center justify-between gap-4 border-b border-slate-200 bg-slate-50 p-5">

        <div className="flex items-center gap-3">

          <div className={`rounded-lg p-3 ${

            isCreation

              ? 'bg-green-100 text-green-600'

              : 'bg-blue-100 text-blue-600'

          }`}>

            {isCreation

              ? <PlusCircle size={22} />

              : <Pencil size={22} />

            }

          </div>


          <div>

            <h3 className="font-semibold text-slate-900">

              {isCreation

                ? 'Attendance Created Manually'

                : 'Attendance Corrected'}

            </h3>

            <p className="mt-1 text-xs text-slate-500">

              Audit Record #{correction.id}

            </p>

          </div>

        </div>


        <span className={`rounded-full px-3 py-1 text-xs font-medium ${

          isCreation

            ? 'bg-green-100 text-green-700'

            : 'bg-blue-100 text-blue-700'

        }`}>

          {isCreation ? 'Created' : 'Corrected'}

        </span>

      </div>


      <div className="space-y-5 p-5">

        {/* Admin Information */}

        <div className="grid grid-cols-1 gap-4 md:grid-cols-2">

          <div className="flex items-start gap-3">

            <User
              size={18}
              className="mt-1 text-slate-400"
            />

            <div>

              <p className="text-xs text-slate-500">

                Performed By

              </p>

              <p className="mt-1 text-sm font-medium text-slate-900">

                {correction.corrected_by_name ||

                  correction.corrected_by_username ||

                  'Administrator'}

              </p>

            </div>

          </div>


          <div className="flex items-start gap-3">

            <Clock
              size={18}
              className="mt-1 text-slate-400"
            />

            <div>

              <p className="text-xs text-slate-500">

                Date and Time

              </p>

              <p className="mt-1 text-sm font-medium text-slate-900">

                {formatDateTime(
                  correction.corrected_at
                )}

              </p>

            </div>

          </div>

        </div>


        {/* Correction Reason */}

        <div className="rounded-lg border border-amber-100 bg-amber-50 p-4">

          <div className="flex items-center gap-2 text-sm font-semibold text-amber-800">

            <FileText size={16} />

            Reason for {isCreation
              ? 'Manual Addition'
              : 'Correction'}

          </div>

          <p className="mt-2 whitespace-pre-wrap break-words text-sm text-amber-900">

            {correction.reason || 'No reason recorded.'}

          </p>

        </div>


        {/* Changed Values */}

        <div>

          <h4 className="mb-3 text-sm font-semibold text-slate-900">

            {isCreation
              ? 'Initial Attendance Values'
              : 'Changes Made'}

          </h4>


          {changes.length === 0 ? (

            <p className="text-sm text-slate-500">

              No field changes recorded.

            </p>

          ) : (

            <div className="overflow-x-auto rounded-lg border border-slate-200">

              <table className="w-full text-left text-sm">

                <thead className="bg-slate-50 text-xs uppercase text-slate-600">

                  <tr>

                    <th className="px-4 py-3">

                      Field

                    </th>

                    {!isCreation && (

                      <th className="px-4 py-3">

                        Previous Value

                      </th>

                    )}

                    <th className="px-4 py-3">

                      {isCreation
                        ? 'Recorded Value'
                        : 'Updated Value'}

                    </th>

                  </tr>

                </thead>


                <tbody className="divide-y divide-slate-100">

                  {changes.map(change => (

                    <tr key={change.field}>

                      <td className="px-4 py-3 font-medium text-slate-700">

                        {change.label}

                      </td>


                      {!isCreation && (

                        <td className="whitespace-pre-wrap break-words bg-red-50/50 px-4 py-3 text-red-700">

                          {formatValue(

                            change.field,

                            change.previous

                          )}

                        </td>

                      )}


                      <td className="whitespace-pre-wrap break-words bg-green-50/50 px-4 py-3 text-green-700">

                        {formatValue(

                          change.field,

                          change.updated

                        )}

                      </td>

                    </tr>

                  ))}

                </tbody>

              </table>

            </div>

          )}

        </div>

      </div>

    </article>

  )

}


export default function AttendanceCorrections() {

  const { id } = useParams()


  const correctionsQuery = useQuery({

    queryKey: ['attendance-corrections', id],

    queryFn: () => getAttendanceCorrections(id)

  })


  if (correctionsQuery.isPending) {

    return (

      <LoadingState message="Loading correction history..." />

    )

  }


  if (correctionsQuery.isError) {

    return (

      <ErrorState

        title="Unable to load correction history"

        message="Please try again."

        onRetry={() => correctionsQuery.refetch()}

      />

    )

  }


  const data = correctionsQuery.data

  const attendance = data.attendance

  const corrections = data.corrections || []


  return (

    <div className="space-y-6">

      <PageHeader

        title="Attendance Correction History"

        description="View manual attendance changes and audit records"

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

            onClick={() => correctionsQuery.refetch()}

            disabled={correctionsQuery.isFetching}

            className="flex items-center gap-2 rounded-lg border border-slate-300 bg-white px-4 py-2.5 text-sm font-medium text-slate-700 disabled:opacity-50"

          >

            <RefreshCw

              size={18}

              className={correctionsQuery.isFetching
                ? 'animate-spin'
                : ''}

            />

            Refresh

          </button>

        </div>

      </PageHeader>


      {/* Attendance Information */}

      <section className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm">

        <div className="mb-5 flex items-center justify-between gap-3">

          <h2 className="text-lg font-semibold text-slate-900">

            Attendance Information

          </h2>

          <Link

            to={`/admin/attendance/${id}/edit`}

            className="flex items-center gap-2 rounded-lg bg-blue-50 px-3 py-2 text-sm font-medium text-blue-700"

          >

            <Pencil size={16} />

            Correct Attendance

          </Link>

        </div>


        <div className="grid grid-cols-1 gap-5 sm:grid-cols-2 xl:grid-cols-4">

          <div>

            <p className="text-sm text-slate-500">

              Student Name

            </p>

            <p className="mt-1 font-semibold text-slate-900">

              {attendance.student_name ||

                attendance.student_code}

            </p>

          </div>


          <div>

            <p className="text-sm text-slate-500">

              Student ID

            </p>

            <p className="mt-1 font-semibold text-slate-900">

              {attendance.student_code}

            </p>

          </div>


          <div>

            <p className="text-sm text-slate-500">

              Attendance Date

            </p>

            <p className="mt-1 font-semibold text-slate-900">

              {attendance.date}

            </p>

          </div>


          <div>

            <p className="text-sm text-slate-500">

              Current Status

            </p>

            <p className="mt-1 font-semibold capitalize text-slate-900">

              {attendance.status}

            </p>

          </div>

        </div>

      </section>


      {/* Audit Summary */}

      <div className="flex items-center gap-4 rounded-xl border border-slate-200 bg-white p-5 shadow-sm">

        <div className="rounded-xl bg-blue-50 p-4 text-blue-600">

          <History size={28} />

        </div>

        <div>

          <p className="text-sm text-slate-500">

            Total Audit Records

          </p>

          <h3 className="text-3xl font-bold text-slate-900">

            {data.total_corrections ?? corrections.length}

          </h3>

        </div>

      </div>


      {/* Audit History */}

      <section className="space-y-4">

        <div className="flex items-center justify-between">

          <h2 className="text-lg font-semibold text-slate-900">

            Audit History

          </h2>

          <span className="text-xs text-slate-500">

            Latest changes first

          </span>

        </div>


        {corrections.length === 0 ? (

          <div className="rounded-xl border border-slate-200 bg-white p-12 text-center">

            <History

              size={40}

              className="mx-auto mb-4 text-slate-300"

            />

            <h3 className="font-semibold text-slate-900">

              No Correction History

            </h3>

            <p className="mt-2 text-sm text-slate-500">

              This attendance record has not been

              manually added or corrected.

            </p>

          </div>

        ) : (

          corrections.map(correction => (

            <CorrectionCard

              key={correction.id}

              correction={correction}

            />

          ))

        )}

      </section>


      <div className="rounded-lg border border-blue-100 bg-blue-50 p-4 text-sm text-blue-800">

        Audit records are read-only in this portal.

        They help maintain accountability and transparency

        for manual attendance changes.

      </div>

    </div>

  )

}