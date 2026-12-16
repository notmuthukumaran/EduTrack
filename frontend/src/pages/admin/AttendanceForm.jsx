import { useState } from 'react'

import {
  Link,
  useNavigate,
  useParams
} from 'react-router-dom'

import {
  useQuery,
  useMutation,
  useQueryClient
} from '@tanstack/react-query'

import {
  ArrowLeft,
  Save,
  LoaderCircle,
  Info,
  AlertCircle
} from 'lucide-react'

import { toast } from 'sonner'

import {
  getAttendanceRecord,
  createAttendanceRecord,
  updateAttendanceRecord,
  getAvailableAttendanceStudents
} from '../../api/attendance'

import PageHeader from '../../components/common/PageHeader'
import LoadingState from '../../components/common/LoadingState'
import ErrorState from '../../components/common/ErrorState'


function todayDate() {

  const parts = new Intl.DateTimeFormat('en-GB', {
    timeZone: 'Asia/Kolkata',
    year: 'numeric',
    month: '2-digit',
    day: '2-digit'
  }).formatToParts(new Date())

  const values = Object.fromEntries(
    parts.map(part => [part.type, part.value])
  )

  return `${values.year}-${values.month}-${values.day}`

}


function formatDateTime(value) {

  if (!value) return ''

  const parts = new Intl.DateTimeFormat('en-GB', {

    timeZone: 'Asia/Kolkata',

    year: 'numeric',

    month: '2-digit',

    day: '2-digit',

    hour: '2-digit',

    minute: '2-digit',

    second: '2-digit',

    hourCycle: 'h23'

  }).formatToParts(new Date(value))

  const values = Object.fromEntries(
    parts.map(part => [part.type, part.value])
  )

  return (
    `${values.year}-${values.month}-${values.day}` +
    `T${values.hour}:${values.minute}:${values.second}`
  )

}


function getInitialData(record) {

  return {

    student: record?.student || '',

    date: record?.date || todayDate(),

    status: record?.status || 'present',

    check_in: formatDateTime(record?.check_in),

    check_out: formatDateTime(record?.check_out),

    lunch_out: formatDateTime(record?.lunch_out),

    lunch_in: formatDateTime(record?.lunch_in),

    morning_session: record?.morning_session || false,

    afternoon_session: record?.afternoon_session || false,

    remarks: record?.remarks || '',

    reason: ''

  }

}


function AttendanceFormContent({ record, id }) {

  const navigate = useNavigate()

  const queryClient = useQueryClient()

  const isEdit = Boolean(id)

  const [formData, setFormData] = useState(
    () => getInitialData(record)
  )

  const [errors, setErrors] = useState({})


  // Available students for selected date

  const studentsQuery = useQuery({

    queryKey: [
      'available-attendance-students',
      formData.date
    ],

    queryFn: () => getAvailableAttendanceStudents(
      formData.date
    ),

    enabled: !isEdit && Boolean(formData.date)

  })


  const students = studentsQuery.data || []


  // Create or update attendance

  const mutation = useMutation({

    mutationFn: data => {

      if (isEdit) {

        return updateAttendanceRecord(id, data)

      }

      return createAttendanceRecord(data)

    },

    onSuccess: async data => {

      toast.success(data.message)

      await Promise.all([

        queryClient.invalidateQueries({
          queryKey: ['admin-attendance']
        }),

        queryClient.invalidateQueries({
          queryKey: ['attendance-record']
        }),

        queryClient.invalidateQueries({
          queryKey: ['attendance-corrections']
        }),

        queryClient.invalidateQueries({
          queryKey: ['available-attendance-students']
        }),

        queryClient.invalidateQueries({
          queryKey: ['today-attendance']
        }),

        queryClient.invalidateQueries({
          queryKey: ['dashboard']
        }),

        queryClient.invalidateQueries({
          queryKey: ['student-attendance-history']
        }),
        queryClient.invalidateQueries({
  queryKey: ['attendance-analytics']
})

      ])

      navigate('/admin/attendance')

    },

    onError: error => {

      const data = error.response?.data

      if (data && typeof data === 'object') {

        setErrors(data)

      }

      toast.error(

        data?.message ||

        data?.detail ||

        'Unable to save attendance. Check the form.'

      )

    }

  })


  function handleChange(event) {

    const {
      name,
      value,
      type,
      checked
    } = event.target

    setFormData(previous => {

      const updated = {

        ...previous,

        [name]: type === 'checkbox'
          ? checked
          : value

      }

      // Reset selected student when date changes

      if (name === 'date' && !isEdit) {

        updated.student = ''

        updated.check_in = ''

        updated.check_out = ''

        updated.lunch_out = ''

        updated.lunch_in = ''

      }

      // Absent and leave cannot contain attendance times

      if (
        name === 'status' &&
        value !== 'present'
      ) {

        updated.check_in = ''

        updated.check_out = ''

        updated.lunch_out = ''

        updated.lunch_in = ''

        updated.morning_session = false

        updated.afternoon_session = false

      }

      return updated

    })

    setErrors(previous => ({

      ...previous,

      [name]: undefined

    }))

  }


  function getFieldError(field) {

    const value = errors[field]

    if (!value) return null

    if (typeof value === 'string') {

      return value

    }

    if (Array.isArray(value)) {

      return value.map(item =>

        typeof item === 'string'
          ? item
          : item.message

      ).filter(Boolean).join(' ')

    }

    return null

  }


  function handleSubmit(event) {

    event.preventDefault()

    if (mutation.isPending) return

    setErrors({})

    const validationErrors = {}

    if (!formData.student) {

      validationErrors.student = 'Select a student.'

    }

    if (!formData.date) {

      validationErrors.date = 'Select an attendance date.'

    }

    if (!formData.reason.trim()) {

      validationErrors.reason = 'Reason is required.'

    }

    if (Object.keys(validationErrors).length) {

      setErrors(validationErrors)

      toast.error('Complete the required fields.')

      return

    }

    const payload = {

      ...formData,

      student: Number(formData.student),

      reason: formData.reason.trim(),

      remarks: formData.remarks.trim()

    }

    // Preserve unchanged timestamps during corrections

    if (isEdit) {

      const original = getInitialData(record)

      const timeFields = [

        'check_in',

        'check_out',

        'lunch_out',

        'lunch_in'

      ]

      timeFields.forEach(field => {

        if (payload[field] === original[field]) {

          delete payload[field]

        }

      })

      delete payload.student

      delete payload.date

    }

    mutation.mutate(payload)

  }


  const busy = mutation.isPending

  const isPresent = formData.status === 'present'

  const inputClass =

    'w-full rounded-lg border border-slate-300 bg-white px-4 py-3 text-sm outline-none focus:border-blue-500 disabled:cursor-not-allowed disabled:bg-slate-100'


  const labelClass =

    'mb-2 block text-sm font-medium text-slate-700'


  const timeFields = [

    {
      name: 'check_in',
      label: 'Check-in'
    },

    {
      name: 'lunch_out',
      label: 'Lunch Out (Optional)'
    },

    {
      name: 'lunch_in',
      label: 'Lunch Return (Optional)'
    },

    {
      name: 'check_out',
      label: 'Check-out'
    }

  ]


  return (

    <div className="space-y-6">

      <PageHeader

        title={
          isEdit
            ? 'Correct Attendance'
            : 'Add Attendance'
        }

        description={
          isEdit
            ? 'Update an existing attendance record'
            : 'Manually create a student attendance record'
        }

      >

        <Link

          to="/admin/attendance"

          className="flex items-center gap-2 rounded-lg border border-slate-300 bg-white px-4 py-2.5 text-sm font-medium text-slate-700"

        >

          <ArrowLeft size={18} />

          Back to Attendance

        </Link>

      </PageHeader>


      {/* General Information */}

      <div className="flex items-start gap-3 rounded-lg border border-blue-100 bg-blue-50 p-4 text-sm text-blue-800">

        <Info size={20} className="shrink-0" />

        <p>

          Every manual attendance addition or correction

          requires a reason and will be recorded in the

          attendance audit history.

        </p>

      </div>


      {/* General Errors */}

      {(getFieldError('__all__') ||
        getFieldError('message') ||
        getFieldError('detail')) && (

        <div className="flex items-start gap-3 rounded-lg bg-red-50 p-4 text-sm text-red-700">

          <AlertCircle size={20} />

          <p>

            {getFieldError('__all__') ||

              getFieldError('message') ||

              getFieldError('detail')}

          </p>

        </div>

      )}


      <form

        onSubmit={handleSubmit}

        className="space-y-6"

      >

        {/* Student Information */}

        <section className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm">

          <h2 className="mb-5 text-lg font-semibold text-slate-900">

            Student Information

          </h2>


          <div className="grid grid-cols-1 gap-5 md:grid-cols-2">

            <div>

              <label className={labelClass}>

                Attendance Date *

              </label>

              <input

                type="date"

                name="date"

                value={formData.date}

                onChange={handleChange}

                max={todayDate()}

                disabled={isEdit || busy}

                required

                className={inputClass}

              />

              {getFieldError('date') && (

                <p className="mt-1 text-sm text-red-600">

                  {getFieldError('date')}

                </p>

              )}

            </div>


            <div>

              <label className={labelClass}>

                Student *

              </label>

              {isEdit ? (

                <input

                  type="text"

                  value={`${record.student_code} - ${record.student_name}`}

                  disabled

                  className={inputClass}

                />

              ) : (

                <select

                  name="student"

                  value={formData.student}

                  onChange={handleChange}

                  disabled={
                    busy ||
                    studentsQuery.isFetching ||
                    studentsQuery.isError ||
                    !formData.date
                  }

                  required

                  className={inputClass}

                >

                  <option value="">

                    {studentsQuery.isFetching
                      ? 'Loading students...'
                      : 'Select Student'}

                  </option>

                  {students.map(student => (

                    <option

                      key={student.id}

                      value={student.id}

                    >

                      {student.student_id}

                      {' - '}

                      {student.full_name}

                    </option>

                  ))}

                </select>

              )}


              {!isEdit && studentsQuery.isError && (

                <button

                  type="button"

                  onClick={() => studentsQuery.refetch()}

                  className="mt-2 text-sm text-red-600"

                >

                  Unable to load students. Retry.

                </button>

              )}


              {!isEdit &&
                studentsQuery.isSuccess &&
                students.length === 0 && (

                <p className="mt-2 text-xs text-amber-600">

                  No available students for this date.

                </p>

              )}


              {getFieldError('student') && (

                <p className="mt-1 text-sm text-red-600">

                  {getFieldError('student')}

                </p>

              )}

            </div>


            <div>

              <label className={labelClass}>

                Attendance Status *

              </label>

              <select

                name="status"

                value={formData.status}

                onChange={handleChange}

                disabled={busy}

                className={inputClass}

              >

                <option value="present">Present</option>

                <option value="absent">Absent</option>

                <option value="leave">Leave</option>

              </select>


              {getFieldError('status') && (

                <p className="mt-1 text-sm text-red-600">

                  {getFieldError('status')}

                </p>

              )}

            </div>

          </div>

        </section>


        {/* Attendance Times */}

        <section className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm">

          <h2 className="mb-5 text-lg font-semibold text-slate-900">

            Attendance Timings

          </h2>


          {!isPresent && (

            <div className="mb-5 rounded-lg bg-slate-100 p-3 text-sm text-slate-600">

              Attendance timings are disabled for absent

              and leave records.

            </div>

          )}


          <div className="grid grid-cols-1 gap-5 md:grid-cols-2">

            {timeFields.map(field => (

              <div key={field.name}>

                <label className={labelClass}>

                  {field.label}

                </label>

                <input

                  type="datetime-local"

                  name={field.name}

                  value={formData[field.name]}

                  onChange={handleChange}

                  step="1"

                  min={`${formData.date}T00:00:00`}

                  max={`${formData.date}T23:59:59`}

                  disabled={!isPresent || busy}

                  className={inputClass}

                />


                {getFieldError(field.name) && (

                  <p className="mt-1 text-sm text-red-600">

                    {getFieldError(field.name)}

                  </p>

                )}

              </div>

            ))}

          </div>


          <div className="mt-5 rounded-lg bg-blue-50 p-4 text-sm text-blue-800">

            Lunch timings are optional. Leave both lunch

            fields empty if the student did not leave

            the institute during lunch.

          </div>

        </section>


        {/* Session Attendance */}

        <section className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm">

          <h2 className="mb-5 text-lg font-semibold text-slate-900">

            Session Attendance

          </h2>


          <div className="grid grid-cols-1 gap-4 md:grid-cols-2">

            {[

              {
                name: 'morning_session',
                label: 'Morning Session'
              },

              {
                name: 'afternoon_session',
                label: 'Afternoon Session'
              }

            ].map(session => (

              <label

                key={session.name}

                className="flex items-center gap-3 rounded-lg border border-slate-200 p-4"

              >

                <input

                  type="checkbox"

                  name={session.name}

                  checked={formData[session.name]}

                  onChange={handleChange}

                  disabled={!isPresent || busy}

                  className="h-5 w-5 accent-blue-600"

                />

                <span className="text-sm font-medium text-slate-700">

                  {session.label}

                </span>

              </label>

            ))}

          </div>

        </section>


        {/* Remarks and Audit Reason */}

        <section className="space-y-5 rounded-xl border border-slate-200 bg-white p-6 shadow-sm">

          <h2 className="text-lg font-semibold text-slate-900">

            Remarks and Audit Information

          </h2>


          <div>

            <label className={labelClass}>

              Remarks (Optional)

            </label>

            <textarea

              name="remarks"

              value={formData.remarks}

              onChange={handleChange}

              disabled={busy}

              rows={3}

              placeholder="Additional attendance information"

              className={inputClass}

            />

            {getFieldError('remarks') && (

              <p className="mt-1 text-sm text-red-600">

                {getFieldError('remarks')}

              </p>

            )}

          </div>


          <div>

            <label className={labelClass}>

              Reason for {isEdit ? 'Correction' : 'Manual Addition'} *

            </label>

            <textarea

              name="reason"

              value={formData.reason}

              onChange={handleChange}

              disabled={busy}

              rows={4}

              required

              placeholder="Explain why this attendance record is being added or corrected"

              className={inputClass}

            />


            {getFieldError('reason') && (

              <p className="mt-1 text-sm text-red-600">

                {getFieldError('reason')}

              </p>

            )}


            <p className="mt-2 text-xs text-slate-500">

              This reason will be permanently stored

              in the attendance correction history.

            </p>

          </div>

        </section>


        {/* Form Actions */}

        <div className="flex flex-wrap justify-end gap-3">

          <button

            type="button"

            disabled={busy}

            onClick={() => navigate('/admin/attendance')}

            className="rounded-lg border border-slate-300 bg-white px-5 py-3 text-sm font-medium text-slate-700 disabled:opacity-50"

          >

            Cancel

          </button>


          <button

            type="submit"

            disabled={busy}

            className="flex items-center gap-2 rounded-lg bg-blue-600 px-5 py-3 text-sm font-semibold text-white hover:bg-blue-700 disabled:opacity-50"

          >

            {busy ? (

              <LoaderCircle

                size={18}

                className="animate-spin"

              />

            ) : (

              <Save size={18} />

            )}

            {busy

              ? 'Saving...'

              : isEdit

                ? 'Save Correction'

                : 'Add Attendance'}

          </button>

        </div>

      </form>

    </div>

  )

}


export default function AttendanceForm() {

  const { id } = useParams()

  const isEdit = Boolean(id)

  const attendanceQuery = useQuery({

    queryKey: ['attendance-record', id],

    queryFn: () => getAttendanceRecord(id),

    enabled: isEdit

  })


  if (isEdit && attendanceQuery.isPending) {

    return (

      <LoadingState message="Loading attendance record..." />

    )

  }


  if (isEdit && attendanceQuery.isError) {

    return (

      <ErrorState

        title="Unable to load attendance"

        message="Please try again."

        onRetry={() => attendanceQuery.refetch()}

      />

    )

  }


  return (

    <AttendanceFormContent

      key={id || 'new-attendance'}

      id={id}

      record={isEdit ? attendanceQuery.data : null}

    />

  )

}