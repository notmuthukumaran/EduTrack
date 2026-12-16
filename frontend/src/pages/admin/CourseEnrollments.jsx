import { useState } from 'react'
import { Link, useParams } from 'react-router-dom'

import {
  useQuery,
  useMutation,
  useQueryClient,
} from '@tanstack/react-query'

import {
  ArrowLeft,
  UserPlus,
  GraduationCap,
  RefreshCw,
  Pencil,
  Save,
  X,
} from 'lucide-react'

import { toast } from 'sonner'

import {
  getCourse,
  getCourseEnrollments,
  getAvailableCourseStudents,
  enrollCourseStudent,
  updateCourseEnrollment,
} from '../../api/courses'

import PageHeader from '../../components/common/PageHeader'
import LoadingState from '../../components/common/LoadingState'
import ErrorState from '../../components/common/ErrorState'
import StatusBadge from '../../components/common/StatusBadge'
import FormField from '../../components/common/FormField'
import SearchBar from '../../components/common/SearchBar'
import SelectFilter from '../../components/common/SelectFilter'
import Pagination from '../../components/common/Pagination'

import useDebounce from '../../hooks/useDebounce'

import { formatCurrency } from '../../utils/formatters'
import { getApiError } from '../../utils/apiError'


const INITIAL_FORM = {
  student: '',
  enrollment_date: '',
  agreed_fee: '',
  status: 'active',
}


function getToday() {

  const date = new Date()

  const year = date.getFullYear()

  const month = String(
    date.getMonth() + 1
  ).padStart(2, '0')

  const day = String(
    date.getDate()
  ).padStart(2, '0')

  return `${year}-${month}-${day}`

}


export default function CourseEnrollments() {

  const { id } = useParams()

  const queryClient = useQueryClient()

  const [search, setSearch] = useState('')

  const [status, setStatus] = useState('')

  const [page, setPage] = useState(1)

  const [showForm, setShowForm] = useState(false)

  const [editingEnrollment, setEditingEnrollment] =
    useState(null)

  const [form, setForm] = useState(INITIAL_FORM)

  const [errors, setErrors] = useState({})

  const debouncedSearch = useDebounce(search, 400)


  // Fetch Course

  const courseQuery = useQuery({

    queryKey: ['course', id],

    queryFn: () => getCourse(id),

  })


  // Fetch Enrollments

  const enrollmentsQuery = useQuery({

    queryKey: [
      'course-enrollments',
      id,
      debouncedSearch,
      status,
      page,
    ],

    queryFn: () => getCourseEnrollments(id, {

      search: debouncedSearch,

      status,

      page,

    }),

    enabled: courseQuery.isSuccess,

  })


  // Fetch Available Students

  const availableQuery = useQuery({

    queryKey: ['available-course-students', id],

    queryFn: () => getAvailableCourseStudents(id),

    enabled:
      courseQuery.isSuccess &&
      showForm &&
      !editingEnrollment,

  })


  const course = courseQuery.data

  const enrollments =
    enrollmentsQuery.data?.results || []

  const totalEnrollments =
    enrollmentsQuery.data?.count ?? 0

  const availableData = availableQuery.data

  const availableStudents = Array.isArray(availableData)

    ? availableData

    : availableData?.students ||
      availableData?.available_students ||
      availableData?.results ||
      []


  // Open Enrollment Form

  function openAddForm() {

    setEditingEnrollment(null)

    setForm({

      ...INITIAL_FORM,

      enrollment_date: getToday(),

      agreed_fee: course?.course_fee ?? '',

    })

    setErrors({})

    setShowForm(true)

  }


  // Open Edit Form

  function openEditForm(enrollment) {

    setEditingEnrollment(enrollment)

    setForm({

      student: enrollment.student,

      enrollment_date: enrollment.enrollment_date,

      agreed_fee: enrollment.agreed_fee,

      status: enrollment.status,

    })

    setErrors({})

    setShowForm(true)

  }


  function closeForm() {

    setShowForm(false)

    setEditingEnrollment(null)

    setForm(INITIAL_FORM)

    setErrors({})

  }


  // Handle Input Changes

  function handleChange(event) {

    const { name, value } = event.target

    setForm((previous) => ({

      ...previous,

      [name]: value,

    }))

    setErrors((previous) => ({

      ...previous,

      [name]: '',

    }))

  }


  // Validate Enrollment

  function validateForm() {

    const newErrors = {}

    if (!form.student) {

      newErrors.student = 'Please select a student.'

    }

    if (!form.enrollment_date) {

      newErrors.enrollment_date =
        'Enrollment date is required.'

    } else if (form.enrollment_date > getToday()) {

      newErrors.enrollment_date =
        'Enrollment date cannot be in the future.'

    }

    const fee = Number(form.agreed_fee)

    if (
      String(form.agreed_fee).trim() === '' ||
      !Number.isFinite(fee) ||
      fee < 0
    ) {

      newErrors.agreed_fee =
        'Enter a valid agreed fee.'

    }

    setErrors(newErrors)

    return Object.keys(newErrors).length === 0

  }


  // Save Enrollment

  const saveMutation = useMutation({

    mutationFn: (data) => {

      return editingEnrollment

        ? updateCourseEnrollment(
            id,
            editingEnrollment.id,
            data
          )

        : enrollCourseStudent(id, data)

    },

    onSuccess: (response) => {

      toast.success(
        response.message ||
        'Enrollment saved successfully.'
      )

      queryClient.invalidateQueries({

        queryKey: ['course-enrollments', id],

      })

      queryClient.invalidateQueries({

        queryKey: ['available-course-students', id],

      })

      queryClient.invalidateQueries({

        queryKey: ['dashboard'],

      })

      setPage(1)

      closeForm()

    },

    onError: (error) => {

      const responseData = error.response?.data

      const fieldErrors = {}

      if (
        responseData &&
        typeof responseData === 'object'
      ) {

        Object.entries(responseData).forEach(
          ([key, value]) => {

            if (Array.isArray(value)) {

              fieldErrors[key] = value.join(' ')

            } else if (typeof value === 'string') {

              fieldErrors[key] = value

            }

          }
        )

      }

      setErrors(fieldErrors)

      toast.error(getApiError(error))

    },

  })


  // Submit Enrollment

  function handleSubmit(event) {

    event.preventDefault()

    if (saveMutation.isPending) return

    if (!validateForm()) return

    const data = {

      enrollment_date: form.enrollment_date,

    }

    if (!editingEnrollment?.has_fee_account) {

      data.agreed_fee = form.agreed_fee

    }

    if (editingEnrollment) {

      data.status = form.status

    } else {

      data.student = Number(form.student)

    }

    saveMutation.mutate(data)

  }


  // Loading State

  if (courseQuery.isLoading) {

    return (

      <LoadingState message="Loading course..." />

    )

  }


  // Error State

  if (courseQuery.isError) {

    return (

      <ErrorState

        title="Unable to load course"

        message={getApiError(courseQuery.error)}

        onRetry={courseQuery.refetch}

      />

    )

  }


  return (

    <div className="space-y-6">

      {/* Page Header */}

      <PageHeader

        title="Student Enrollments"

        description={`Manage student enrollments for ${course?.course_name}.`}

      >

        <Link

          to={`/admin/courses/${id}`}

          className="flex items-center gap-2 rounded-lg border border-slate-200 bg-white px-4 py-2 text-sm font-medium text-slate-700 hover:bg-slate-50"

        >

          <ArrowLeft size={16} />

          Back to Course

        </Link>

        <button

          type="button"

          onClick={() => enrollmentsQuery.refetch()}

          disabled={enrollmentsQuery.isFetching}

          className="flex items-center gap-2 rounded-lg border border-slate-200 bg-white px-4 py-2 text-sm"

        >

          <RefreshCw

            size={16}

            className={
              enrollmentsQuery.isFetching
                ? 'animate-spin'
                : ''
            }

          />

          Refresh

        </button>

        <button

          type="button"

          onClick={openAddForm}

          disabled={
            course?.status !== 'active' ||
            saveMutation.isPending
          }

          className="flex items-center gap-2 rounded-lg bg-blue-600 px-4 py-2 text-sm font-medium text-white hover:bg-blue-700 disabled:opacity-50"

        >

          <UserPlus size={17} />

          Enroll Student

        </button>

      </PageHeader>


      {/* Summary Cards */}

      <div className="grid grid-cols-1 gap-4 md:grid-cols-3">

        <div className="rounded-xl border border-slate-200 bg-white p-5">

          <p className="text-sm text-slate-500">

            Matching Enrollments

          </p>

          <h2 className="mt-2 text-3xl font-bold text-blue-600">

            {enrollmentsQuery.isPending
              ? '...'
              : enrollmentsQuery.isError
                ? '—'
                : totalEnrollments}

          </h2>

        </div>


        <div className="rounded-xl border border-slate-200 bg-white p-5">

          <p className="text-sm text-slate-500">

            Standard Course Fee

          </p>

          <h2 className="mt-2 text-2xl font-bold text-slate-900">

            {formatCurrency(course?.course_fee)}

          </h2>

        </div>


        <div className="rounded-xl border border-slate-200 bg-white p-5">

          <p className="text-sm text-slate-500">

            Course Status

          </p>

          <div className="mt-3">

            <StatusBadge status={course?.status} />

          </div>

        </div>

      </div>


      {/* Enrollment Form */}

      {showForm && (

        <div className="rounded-xl border border-blue-200 bg-white p-6">

          <div className="flex items-center justify-between">

            <h2 className="text-lg font-semibold text-slate-900">

              {editingEnrollment

                ? 'Edit Enrollment'

                : 'Enroll New Student'}

            </h2>

            <button

              type="button"

              onClick={closeForm}

              disabled={saveMutation.isPending}

              aria-label="Close enrollment form"

              className="rounded-lg p-2 text-slate-500 hover:bg-slate-100"

            >

              <X size={20} />

            </button>

          </div>


          <form

            onSubmit={handleSubmit}

            className="mt-6 space-y-5"

          >

            {/* Student Selection */}

            {editingEnrollment ? (

              <div className="rounded-lg bg-slate-50 p-4">

                <p className="text-xs text-slate-500">

                  Student

                </p>

                <p className="mt-1 font-semibold text-slate-900">

                  {editingEnrollment.student_name}

                </p>

                <p className="text-sm text-slate-500">

                  {editingEnrollment.student_code}

                </p>

              </div>

            ) : (

              <div>

                <label

                  htmlFor="enrollment-student"

                  className="mb-2 block text-sm font-medium text-slate-700"

                >

                  Select Student *

                </label>

                {availableQuery.isError ? (

                  <ErrorState

                    title="Unable to load students"

                    message={getApiError(availableQuery.error)}

                    onRetry={availableQuery.refetch}

                  />

                ) : (

                  <select

                    id="enrollment-student"

                    name="student"

                    value={form.student}

                    onChange={handleChange}

                    disabled={
                      availableQuery.isPending ||
                      saveMutation.isPending
                    }

                    required

                    className="w-full rounded-lg border border-slate-200 bg-white px-4 py-3 text-sm"

                  >

                    <option value="">

                      {availableQuery.isPending

                        ? 'Loading students...'

                        : availableStudents.length === 0

                          ? 'No available students'

                          : 'Select Student'}

                    </option>

                    {availableStudents.map((student) => (

                      <option

                        key={student.id}

                        value={student.id}

                      >

                        {student.student_id || student.student_code}

                        {' — '}

                        {student.full_name || student.student_name}

                      </option>

                    ))}

                  </select>

                )}

                {errors.student && (

                  <p className="mt-2 text-sm text-red-600">

                    {errors.student}

                  </p>

                )}

              </div>

            )}


            <div className="grid grid-cols-1 gap-5 md:grid-cols-2">

              <FormField

                label="Enrollment Date"

                name="enrollment_date"

                type="date"

                value={form.enrollment_date}

                onChange={handleChange}

                error={errors.enrollment_date}

                max={getToday()}

                required

                disabled={saveMutation.isPending}

              />

              <FormField

                label="Agreed Course Fee (₹)"

                name="agreed_fee"

                type="number"

                value={form.agreed_fee}

                onChange={handleChange}

                error={errors.agreed_fee}

                min={0}

                step="0.01"

                required

                disabled={
                  saveMutation.isPending ||
                  Boolean(editingEnrollment?.has_fee_account)
                }

              />

            </div>


            {/* Fee Account Protection */}

            {editingEnrollment?.has_fee_account && (

              <div className="rounded-lg bg-amber-50 p-4 text-sm text-amber-700">

                A fee account has already been configured
                for this enrollment.

                The agreed fee cannot be changed here.
                Use Fees Management for financial adjustments.

              </div>

            )}


            {/* Enrollment Status */}

            {editingEnrollment && (

              <FormField

                label="Enrollment Status"

                name="status"

                type="select"

                value={form.status}

                onChange={handleChange}

                error={errors.status}

                disabled={saveMutation.isPending}

                options={[

                  {
                    value: 'active',
                    label: 'Active',
                  },

                  {
                    value: 'completed',
                    label: 'Completed',
                  },

                  {
                    value: 'discontinued',
                    label: 'Discontinued',
                  },

                ]}

              />

            )}


            {errors.non_field_errors && (

              <div className="rounded-lg bg-red-50 p-4 text-sm text-red-600">

                {errors.non_field_errors}

              </div>

            )}


            <div className="flex justify-end gap-3">

              <button

                type="button"

                onClick={closeForm}

                disabled={saveMutation.isPending}

                className="rounded-lg border border-slate-200 px-5 py-2.5 text-sm font-medium text-slate-700"

              >

                Cancel

              </button>

              <button

                type="submit"

                disabled={
                  saveMutation.isPending ||
                  (
                    !editingEnrollment &&
                    (
                      availableQuery.isPending ||
                      availableQuery.isError ||
                      !form.student ||
                      course?.status !== 'active'
                    )
                  )
                }

                className="flex items-center gap-2 rounded-lg bg-blue-600 px-5 py-2.5 text-sm font-medium text-white hover:bg-blue-700 disabled:opacity-50"

              >

                <Save size={16} />

                {saveMutation.isPending

                  ? 'Saving...'

                  : editingEnrollment

                    ? 'Update Enrollment'

                    : 'Enroll Student'}

              </button>

            </div>

          </form>

        </div>

      )}


      {/* Search and Filters */}

      <div className="flex flex-col gap-4 rounded-xl border border-slate-200 bg-white p-5 md:flex-row">

        <div className="flex-1">

          <SearchBar

            value={search}

            onChange={(value) => {

              setSearch(value)

              setPage(1)

            }}

            placeholder="Search student name or ID..."

          />

        </div>

        <SelectFilter

          value={status}

          onChange={(value) => {

            setStatus(value)

            setPage(1)

          }}

          placeholder="All Statuses"

          options={[

            {
              value: 'active',
              label: 'Active',
            },

            {
              value: 'completed',
              label: 'Completed',
            },

            {
              value: 'discontinued',
              label: 'Discontinued',
            },

          ]}

        />

      </div>


      {/* Enrollment List */}

      <div className="rounded-xl border border-slate-200 bg-white p-5">

        <h2 className="font-semibold text-slate-900">

          Enrolled Students

        </h2>


        {enrollmentsQuery.isPending ? (

          <LoadingState message="Loading enrollments..." />

        ) : enrollmentsQuery.isError ? (

          <ErrorState

            title="Unable to load enrollments"

            message={getApiError(enrollmentsQuery.error)}

            onRetry={enrollmentsQuery.refetch}

          />

        ) : enrollments.length === 0 ? (

          <div className="py-14 text-center">

            <GraduationCap

              size={48}

              className="mx-auto text-slate-300"

            />

            <p className="mt-4 text-sm text-slate-500">

              No matching student enrollments found.

            </p>

          </div>

        ) : (

          <div className="mt-5 overflow-x-auto">

            <table className="w-full whitespace-nowrap text-left text-sm">

              <thead className="bg-slate-50 text-slate-500">

                <tr>

                  <th className="px-4 py-3">
                    Student
                  </th>

                  <th className="px-4 py-3">
                    Enrollment Date
                  </th>

                  <th className="px-4 py-3">
                    Agreed Fee
                  </th>

                  <th className="px-4 py-3">
                    Fee Account
                  </th>

                  <th className="px-4 py-3">
                    Status
                  </th>

                  <th className="px-4 py-3">
                    Actions
                  </th>

                </tr>

              </thead>


              <tbody className="divide-y divide-slate-100">

                {enrollments.map((enrollment) => (

                  <tr

                    key={enrollment.id}

                    className="hover:bg-slate-50"

                  >

                    <td className="px-4 py-4">

                      <Link

                        to={`/admin/students/${enrollment.student}`}

                        className="font-medium text-blue-600"

                      >

                        {enrollment.student_name}

                      </Link>

                      <p className="mt-1 text-xs text-slate-500">

                        {enrollment.student_code}

                      </p>

                    </td>


                    <td className="px-4 py-4 text-slate-600">

                      {enrollment.enrollment_date

                        ?.split('-')

                        .reverse()

                        .join('/')}

                    </td>


                    <td className="px-4 py-4 font-medium">

                      {formatCurrency(enrollment.agreed_fee)}

                    </td>


                    <td className="px-4 py-4">

                      <span

                        className={`rounded-full px-3 py-1 text-xs font-medium ${
                          enrollment.has_fee_account

                            ? 'bg-green-50 text-green-700'

                            : 'bg-amber-50 text-amber-700'
                        }`}

                      >

                        {enrollment.has_fee_account

                          ? 'Configured'

                          : 'Not Configured'}

                      </span>

                    </td>


                    <td className="px-4 py-4">

                      <StatusBadge

                        status={enrollment.status}

                      />

                    </td>


                    <td className="px-4 py-4">

                      <button

                        type="button"

                        onClick={() => openEditForm(enrollment)}

                        disabled={saveMutation.isPending}

                        className="flex items-center gap-2 rounded-lg border border-slate-200 px-3 py-2 text-sm font-medium text-slate-700 hover:bg-slate-100"

                      >

                        <Pencil size={15} />

                        Edit

                      </button>

                    </td>

                  </tr>

                ))}

              </tbody>

            </table>

          </div>

        )}


        {!enrollmentsQuery.isPending &&
          !enrollmentsQuery.isError && (

          <div className="mt-5">

            <Pagination

              page={page}

              count={totalEnrollments}

              pageSize={10}

              onPageChange={setPage}

              disabled={enrollmentsQuery.isFetching}

            />

          </div>

        )}

      </div>


      {/* Information */}

      <div className="rounded-xl border border-blue-100 bg-blue-50 p-4 text-sm leading-6 text-blue-700">

        Student enrollments are connected to fee accounts,
        learning materials, topic progress, practical tasks
        and presentations.

        Enrollment records are preserved to protect
        academic and financial history.

      </div>

    </div>

  )

}