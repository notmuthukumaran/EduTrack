import { useState } from 'react'

import { Link } from 'react-router-dom'

import {
  useQuery,
  useMutation,
  useQueryClient,
} from '@tanstack/react-query'

import {
  Plus,
  RefreshCw,
  BookOpen,
  Clock,
  Pencil,
  Eye,
  IndianRupee,
} from 'lucide-react'

import { toast } from 'sonner'

import {
  getCourses,
  updateCourseStatus,
} from '../../api/courses'

import PageHeader from '../../components/common/PageHeader'
import SearchBar from '../../components/common/SearchBar'
import SelectFilter from '../../components/common/SelectFilter'
import Pagination from '../../components/common/Pagination'
import StatusBadge from '../../components/common/StatusBadge'
import LoadingState from '../../components/common/LoadingState'
import ErrorState from '../../components/common/ErrorState'
import ConfirmDialog from '../../components/common/ConfirmDialog'

import useDebounce from '../../hooks/useDebounce'

import { formatCurrency } from '../../utils/formatters'
import { getApiError } from '../../utils/apiError'


const PAGE_SIZE = 10


export default function CourseList() {

  const queryClient = useQueryClient()

  const [search, setSearch] = useState('')
  const [status, setStatus] = useState('')
  const [page, setPage] = useState(1)

  const [selectedCourse, setSelectedCourse] =
    useState(null)

  const debouncedSearch = useDebounce(search, 400)


  // Fetch Courses

  const {
    data,
    isLoading,
    isError,
    error,
    refetch,
    isFetching,
  } = useQuery({

    queryKey: [
      'courses',
      debouncedSearch,
      status,
      page,
    ],

    queryFn: () =>
      getCourses({
        search: debouncedSearch,
        status,
        page,
      }),

  })


  // Update Course Status

  const statusMutation = useMutation({

    mutationFn: ({ id, newStatus }) =>
      updateCourseStatus(id, newStatus),

    onSuccess: (response) => {

      toast.success(response.message)

      queryClient.invalidateQueries({
        queryKey: ['courses'],
      })

      queryClient.invalidateQueries({
        queryKey: ['course'],
      })

      queryClient.invalidateQueries({
        queryKey: ['dashboard'],
      })

      setSelectedCourse(null)
      setPage(1)

    },

    onError: (error) => {

      toast.error(getApiError(error))

    },

  })


  const courses = data?.results || []

  const totalCourses = data?.count || 0


  function handleStatusChange(course) {

    setSelectedCourse(course)

  }


  function confirmStatusChange() {

    if (!selectedCourse) return

    const newStatus =
      selectedCourse.status === 'active'
        ? 'inactive'
        : 'active'

    statusMutation.mutate({

      id: selectedCourse.id,
      newStatus,

    })

  }


  return (

    <div className="space-y-6">

      {/* Page Header */}

      <PageHeader
        title="Course Management"
        description="Manage courses, syllabus, trainers and student enrollments."
      >

        <button
          type="button"
          onClick={() => refetch()}
          disabled={isFetching}
          className="flex items-center gap-2 rounded-lg border border-slate-200 bg-white px-4 py-2 text-sm font-medium text-slate-700 hover:bg-slate-50 disabled:opacity-50"
        >

          <RefreshCw
            size={16}
            className={
              isFetching ? 'animate-spin' : ''
            }
          />

          Refresh

        </button>

        <Link
          to="/admin/courses/add"
          className="flex items-center gap-2 rounded-lg bg-blue-600 px-4 py-2 text-sm font-medium text-white hover:bg-blue-700"
        >

          <Plus size={18} />

          Add Course

        </Link>

      </PageHeader>


      {/* Course Summary */}

      <div className="rounded-xl border border-slate-200 bg-white p-5">

        <div className="flex items-center gap-4">

          <div className="rounded-xl bg-blue-50 p-3 text-blue-600">

            <BookOpen size={26} />

          </div>

          <div>

            <p className="text-sm text-slate-500">
              Matching Courses
            </p>

            <h2 className="text-2xl font-bold text-slate-900">

              {totalCourses}

            </h2>

          </div>

        </div>

      </div>


      {/* Search and Filters */}

      <div className="rounded-xl border border-slate-200 bg-white p-4">

        <div className="flex flex-col gap-4 md:flex-row">

          <div className="flex-1">

            <SearchBar
              value={search}
              placeholder="Search by course name or code..."
              onChange={(value) => {

                setSearch(value)
                setPage(1)

              }}
            />

          </div>

          <div className="w-full md:w-52">

            <SelectFilter
              value={status}
              placeholder="All Statuses"
              options={[
                {
                  value: 'active',
                  label: 'Active',
                },
                {
                  value: 'inactive',
                  label: 'Inactive',
                },
              ]}
              onChange={(value) => {

                setStatus(value)
                setPage(1)

              }}
            />

          </div>

        </div>

      </div>


      {/* Loading */}

      {isLoading && (

        <LoadingState message="Loading courses..." />

      )}


      {/* Error */}

      {isError && (

        <ErrorState
          title="Unable to load courses"
          message={getApiError(error)}
          onRetry={refetch}
        />

      )}


      {/* Empty State */}

      {!isLoading &&
        !isError &&
        courses.length === 0 && (

          <div className="rounded-xl border border-slate-200 bg-white py-16 text-center">

            <BookOpen
              size={48}
              className="mx-auto mb-4 text-slate-300"
            />

            <h3 className="font-semibold text-slate-800">

              No courses found

            </h3>

            <p className="mt-2 text-sm text-slate-500">

              Add a new course or change your search filters.

            </p>

          </div>

        )}


      {/* Course Cards */}

      {!isLoading &&
        !isError &&
        courses.length > 0 && (

          <>

            <div className="grid grid-cols-1 gap-6 md:grid-cols-2 xl:grid-cols-3">

              {courses.map((course) => (

                <div
                  key={course.id}
                  className="flex flex-col overflow-hidden rounded-xl border border-slate-200 bg-white shadow-sm transition hover:shadow-md"
                >

                  {/* Course Poster */}

                  <div className="relative flex h-48 items-center justify-center overflow-hidden bg-slate-100">

                    {course.poster_url ? (

                      <img
                        src={course.poster_url}
                        alt={course.course_name}
                        loading="lazy"
                        className="h-full w-full object-cover"
                      />

                    ) : (

                      <BookOpen
                        size={64}
                        className="text-slate-300"
                      />

                    )}

                    <div className="absolute right-3 top-3">

                      <StatusBadge status={course.status} />

                    </div>

                  </div>


                  {/* Course Information */}

                  <div className="flex flex-1 flex-col p-5">

                    <p className="text-xs font-semibold uppercase tracking-wider text-blue-600">

                      {course.course_code}

                    </p>

                    <h2 className="mt-2 text-lg font-bold text-slate-900">

                      {course.course_name}

                    </h2>

                    <p className="mt-2 line-clamp-2 min-h-10 text-sm text-slate-500">

                      {course.description ||
                        'No description available.'}

                    </p>


                    {/* Duration and Fee */}

                    <div className="mt-5 grid grid-cols-2 gap-3">

                      <div className="rounded-lg bg-slate-50 p-3">

                        <div className="flex items-center gap-2 text-slate-500">

                          <Clock size={15} />

                          <span className="text-xs">
                            Duration
                          </span>

                        </div>

                        <p className="mt-2 text-sm font-semibold text-slate-800">

                          {course.duration_months} months

                        </p>

                      </div>

                      <div className="rounded-lg bg-slate-50 p-3">

                        <div className="flex items-center gap-2 text-slate-500">

                          <IndianRupee size={15} />

                          <span className="text-xs">
                            Course Fee
                          </span>

                        </div>

                        <p className="mt-2 text-sm font-semibold text-slate-800">

                          {formatCurrency(course.course_fee)}

                        </p>

                      </div>

                    </div>


                    {/* Action Buttons */}

                    <div className="mt-auto pt-5">

                      <div className="grid grid-cols-2 gap-2">

                        <Link
                          to={`/admin/courses/${course.id}`}
                          className="flex items-center justify-center gap-2 rounded-lg bg-blue-50 px-3 py-2 text-sm font-medium text-blue-700 hover:bg-blue-100"
                        >

                          <Eye size={16} />

                          View Details

                        </Link>

                        <Link
                          to={`/admin/courses/${course.id}/edit`}
                          className="flex items-center justify-center gap-2 rounded-lg border border-slate-200 px-3 py-2 text-sm font-medium text-slate-700 hover:bg-slate-50"
                        >

                          <Pencil size={15} />

                          Edit

                        </Link>

                      </div>

                      <button
                        type="button"
                        disabled={statusMutation.isPending}
                        onClick={() =>
                          handleStatusChange(course)
                        }
                        className={`mt-3 w-full rounded-lg px-3 py-2 text-sm font-medium disabled:opacity-50 ${
                          course.status === 'active'
                            ? 'bg-red-50 text-red-600 hover:bg-red-100'
                            : 'bg-green-50 text-green-700 hover:bg-green-100'
                        }`}
                      >

                        {course.status === 'active'
                          ? 'Deactivate Course'
                          : 'Activate Course'}

                      </button>

                    </div>

                  </div>

                </div>

              ))}

            </div>


            {/* Pagination */}

            <Pagination
              page={page}
              count={totalCourses}
              pageSize={PAGE_SIZE}
              onPageChange={setPage}
              disabled={isFetching}
            />

          </>

        )}


      {/* Confirmation Dialog */}

      <ConfirmDialog

        open={Boolean(selectedCourse)}

        title={
          selectedCourse?.status === 'active'
            ? 'Deactivate Course'
            : 'Activate Course'
        }

        message={
          selectedCourse?.status === 'active'
            ? `Deactivate ${selectedCourse?.course_name}? Existing records will be preserved, but course access and new enrollments will be restricted.`
            : `Activate ${selectedCourse?.course_name}?`
        }

        confirmText={
          selectedCourse?.status === 'active'
            ? 'Deactivate'
            : 'Activate'
        }

        danger={
          selectedCourse?.status === 'active'
        }

        loading={statusMutation.isPending}

        onConfirm={confirmStatusChange}

        onCancel={() => {

          if (!statusMutation.isPending) {

            setSelectedCourse(null)

          }

        }}

      />

    </div>

  )

}