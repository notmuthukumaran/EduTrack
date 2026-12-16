import { Link, useParams } from 'react-router-dom'

import { useQuery } from '@tanstack/react-query'

import {
  ArrowLeft,
  Pencil,
  BookOpen,
  Clock,
  IndianRupee,
  Users,
  GraduationCap,
  ListChecks,
  ArrowRight,
  RefreshCw,
  CalendarDays,
} from 'lucide-react'

import {
  getCourse,
  getCourseTopics,
  getCourseTrainers,
  getCourseEnrollments,
} from '../../api/courses'

import PageHeader from '../../components/common/PageHeader'
import LoadingState from '../../components/common/LoadingState'
import ErrorState from '../../components/common/ErrorState'
import StatusBadge from '../../components/common/StatusBadge'

import { formatCurrency } from '../../utils/formatters'
import { getApiError } from '../../utils/apiError'


function formatDate(value) {

  if (!value) return 'Not available'

  return new Date(value).toLocaleDateString('en-IN', {
    day: 'numeric',
    month: 'short',
    year: 'numeric',
  })

}


function ManagementCard({
  title,
  description,
  count,
  icon: Icon,
  color,
  link,
  buttonText,
  loading,
  error,
  onRetry,
}) {

  const colors = {

    blue: 'bg-blue-50 text-blue-600',

    green: 'bg-green-50 text-green-600',

    purple: 'bg-purple-50 text-purple-600',

  }

  return (

    <div className="flex flex-col rounded-xl border border-slate-200 bg-white p-5 shadow-sm">

      <div className="flex items-center justify-between">

        <div className={`rounded-xl p-3 ${colors[color]}`}>

          <Icon size={24} />

        </div>

        <span className="text-3xl font-bold text-slate-900">

          {loading ? '...' : error ? '—' : count}

        </span>

      </div>

      <h3 className="mt-5 font-semibold text-slate-900">

        {title}

      </h3>

      <p className="mt-2 text-sm text-slate-500">

        {description}

      </p>

      {error && (

        <button
          type="button"
          onClick={onRetry}
          className="mt-3 text-left text-sm text-red-600"
        >

          Unable to load count. Retry

        </button>

      )}

      <div className="mt-auto pt-5">

        <Link
          to={link}
          className="flex items-center justify-between rounded-lg bg-slate-50 px-4 py-3 text-sm font-medium text-blue-600 hover:bg-blue-50"
        >

          {buttonText}

          <ArrowRight size={16} />

        </Link>

      </div>

    </div>

  )

}


export default function CourseDetail() {

  const { id } = useParams()


  // Fetch Course Information

  const courseQuery = useQuery({

    queryKey: ['course', id],

    queryFn: () => getCourse(id),

  })


  // Fetch Course Topics

  const topicsQuery = useQuery({

    queryKey: ['course-topics', id],

    queryFn: () => getCourseTopics(id),

    enabled: courseQuery.isSuccess,

  })


  // Fetch Assigned Trainers

  const trainersQuery = useQuery({

    queryKey: ['course-trainers', id],

    queryFn: () => getCourseTrainers(id),

    enabled: courseQuery.isSuccess,

  })


  // Fetch Enrolled Students

  const enrollmentsQuery = useQuery({

    queryKey: ['course-enrollments', id, 'summary'],

    queryFn: () => getCourseEnrollments(id),

    enabled: courseQuery.isSuccess,

  })


  function refreshAll() {

    courseQuery.refetch()

    topicsQuery.refetch()

    trainersQuery.refetch()

    enrollmentsQuery.refetch()

  }


  if (courseQuery.isLoading) {

    return (

      <LoadingState message="Loading course details..." />

    )

  }


  if (courseQuery.isError) {

    return (

      <ErrorState
        title="Unable to load course"
        message={getApiError(courseQuery.error)}
        onRetry={courseQuery.refetch}
      />

    )

  }


  const course = courseQuery.data

  const topics = topicsQuery.data?.topics || []

  const assignments =
    trainersQuery.data?.assignments || []

  const activeAssignments = assignments.filter(
    (assignment) =>
      assignment.is_active &&
      assignment.trainer_status === 'active'
  )

  const enrollments =
    enrollmentsQuery.data?.results || []

  const isRefreshing = [

    courseQuery,
    topicsQuery,
    trainersQuery,
    enrollmentsQuery,

  ].some((query) => query.isFetching)


  return (

    <div className="space-y-6">

      {/* Page Header */}

      <PageHeader
        title="Course Details"
        description="View and manage course information."
      >

        <Link
          to="/admin/courses"
          className="flex items-center gap-2 rounded-lg border border-slate-200 bg-white px-4 py-2 text-sm font-medium text-slate-700 hover:bg-slate-50"
        >

          <ArrowLeft size={16} />

          Back

        </Link>

        <button
          type="button"
          onClick={refreshAll}
          disabled={isRefreshing}
          className="flex items-center gap-2 rounded-lg border border-slate-200 bg-white px-4 py-2 text-sm font-medium text-slate-700 hover:bg-slate-50 disabled:opacity-50"
        >

          <RefreshCw
            size={16}
            className={isRefreshing ? 'animate-spin' : ''}
          />

          Refresh

        </button>

        <Link
          to={`/admin/courses/${id}/edit`}
          className="flex items-center gap-2 rounded-lg bg-blue-600 px-4 py-2 text-sm font-medium text-white hover:bg-blue-700"
        >

          <Pencil size={16} />

          Edit Course

        </Link>

      </PageHeader>


      {/* Course Overview */}

      <div className="overflow-hidden rounded-xl border border-slate-200 bg-white">

        <div className="grid grid-cols-1 lg:grid-cols-3">

          {/* Course Poster */}

          <div className="flex min-h-64 items-center justify-center bg-slate-100">

            {course.poster_url ? (

              <img
                src={course.poster_url}
                alt={course.course_name}
                className="h-full max-h-80 w-full object-contain"
              />

            ) : (

              <BookOpen
                size={80}
                className="text-slate-300"
              />

            )}

          </div>


          {/* Course Information */}

          <div className="p-6 lg:col-span-2">

            <div className="flex flex-wrap items-center gap-3">

              <span className="text-sm font-semibold text-blue-600">

                {course.course_code}

              </span>

              <StatusBadge status={course.status} />

            </div>

            <h1 className="mt-3 text-2xl font-bold text-slate-900">

              {course.course_name}

            </h1>

            <p className="mt-3 whitespace-pre-wrap text-sm leading-6 text-slate-500">

              {course.description ||
                'No course description available.'}

            </p>


            {/* Duration and Fee */}

            <div className="mt-6 grid grid-cols-1 gap-4 sm:grid-cols-2">

              <div className="rounded-xl bg-slate-50 p-4">

                <div className="flex items-center gap-2 text-sm text-slate-500">

                  <Clock size={17} />

                  Course Duration

                </div>

                <p className="mt-2 text-xl font-bold text-slate-900">

                  {course.duration_months} months

                </p>

              </div>

              <div className="rounded-xl bg-slate-50 p-4">

                <div className="flex items-center gap-2 text-sm text-slate-500">

                  <IndianRupee size={17} />

                  Standard Course Fee

                </div>

                <p className="mt-2 text-xl font-bold text-slate-900">

                  {formatCurrency(course.course_fee)}

                </p>

              </div>

            </div>


            {/* Created and Updated Dates */}

            <div className="mt-6 flex flex-wrap gap-5 border-t border-slate-100 pt-4 text-xs text-slate-500">

              <div className="flex items-center gap-2">

                <CalendarDays size={15} />

                Created: {formatDate(course.created_at)}

              </div>

              <div className="flex items-center gap-2">

                <RefreshCw size={15} />

                Updated: {formatDate(course.updated_at)}

              </div>

            </div>

          </div>

        </div>

      </div>


      {/* Management Cards */}

      <div className="grid grid-cols-1 gap-5 md:grid-cols-2 xl:grid-cols-3">

        <ManagementCard
          title="Course Syllabus"
          description="Add and update course topics and syllabus order."
          count={topicsQuery.data?.total_topics ?? 0}
          icon={ListChecks}
          color="blue"
          link={`/admin/courses/${id}/topics`}
          buttonText="Manage Syllabus"
          loading={topicsQuery.isPending}
          error={topicsQuery.isError}
          onRetry={topicsQuery.refetch}
        />

        <ManagementCard
          title="Active Trainers"
          description="Assign trainers and manage existing assignments."
          count={trainersQuery.data?.active_trainers ?? 0}
          icon={Users}
          color="green"
          link={`/admin/courses/${id}/trainers`}
          buttonText="Manage Trainers"
          loading={trainersQuery.isPending}
          error={trainersQuery.isError}
          onRetry={trainersQuery.refetch}
        />

        <ManagementCard
          title="Total Enrollments"
          description="Enroll students and manage enrollment information."
          count={enrollmentsQuery.data?.count ?? 0}
          icon={GraduationCap}
          color="purple"
          link={`/admin/courses/${id}/enrollments`}
          buttonText="Manage Enrollments"
          loading={enrollmentsQuery.isPending}
          error={enrollmentsQuery.isError}
          onRetry={enrollmentsQuery.refetch}
        />

      </div>


      <div className="grid grid-cols-1 gap-6 xl:grid-cols-2">

        {/* Syllabus Preview */}

        <div className="rounded-xl border border-slate-200 bg-white p-5">

          <div className="flex items-center justify-between gap-3">

            <h2 className="font-semibold text-slate-900">

              Course Syllabus

            </h2>

            <Link
              to={`/admin/courses/${id}/topics`}
              className="text-sm font-medium text-blue-600"
            >

              View All

            </Link>

          </div>

          {topicsQuery.isPending ? (

            <p className="py-8 text-center text-sm text-slate-500">

              Loading syllabus...

            </p>

          ) : topicsQuery.isError ? (

            <p className="py-8 text-center text-sm text-red-600">

              Unable to load syllabus.

            </p>

          ) : topics.length === 0 ? (

            <p className="py-8 text-center text-sm text-slate-500">

              No topics added yet.

            </p>

          ) : (

            <div className="mt-4 divide-y divide-slate-100">

              {topics.slice(0, 5).map((topic) => (

                <div
                  key={topic.id}
                  className="flex items-center gap-3 py-4"
                >

                  <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-lg bg-blue-50 text-sm font-semibold text-blue-600">

                    {topic.order}

                  </div>

                  <div className="min-w-0">

                    <p className="font-medium text-slate-800">

                      {topic.topic_name}

                    </p>

                    <p className="line-clamp-1 text-xs text-slate-500">

                      {topic.description || 'No description'}

                    </p>

                  </div>

                </div>

              ))}

            </div>

          )}

        </div>


        {/* Trainer Preview */}

        <div className="rounded-xl border border-slate-200 bg-white p-5">

          <div className="flex items-center justify-between gap-3">

            <h2 className="font-semibold text-slate-900">

              Assigned Trainers

            </h2>

            <Link
              to={`/admin/courses/${id}/trainers`}
              className="text-sm font-medium text-blue-600"
            >

              View All

            </Link>

          </div>

          {trainersQuery.isPending ? (

            <p className="py-8 text-center text-sm text-slate-500">

              Loading trainers...

            </p>

          ) : trainersQuery.isError ? (

            <p className="py-8 text-center text-sm text-red-600">

              Unable to load trainers.

            </p>

          ) : activeAssignments.length === 0 ? (

            <p className="py-8 text-center text-sm text-slate-500">

              No active trainer assignments.

            </p>

          ) : (

            <div className="mt-4 divide-y divide-slate-100">

              {activeAssignments.slice(0, 5).map((trainer) => (

                <div
                  key={trainer.id}
                  className="flex items-center gap-3 py-4"
                >

                  <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-full bg-green-50 font-semibold text-green-600">

                    {(trainer.trainer_name ||
                      trainer.trainer_code ||
                      'T').charAt(0).toUpperCase()}

                  </div>

                  <div className="min-w-0 flex-1">

                    <p className="font-medium text-slate-800">

                      {trainer.trainer_name ||
                        trainer.trainer_code}

                    </p>

                    <p className="text-xs text-slate-500">

                      {trainer.trainer_code} · {trainer.specialization}

                    </p>

                  </div>

                  <StatusBadge status={trainer.trainer_status} />

                </div>

              ))}

            </div>

          )}

        </div>

      </div>


      {/* Student Enrollment Preview */}

      <div className="rounded-xl border border-slate-200 bg-white p-5">

        <div className="flex items-center justify-between gap-3">

          <div>

            <h2 className="font-semibold text-slate-900">

              Recent Student Enrollments

            </h2>

            <p className="mt-1 text-xs text-slate-500">

              Latest five enrollment records.

            </p>

          </div>

          <Link
            to={`/admin/courses/${id}/enrollments`}
            className="text-sm font-medium text-blue-600"
          >

            View All

          </Link>

        </div>

        {enrollmentsQuery.isPending ? (

          <p className="py-8 text-center text-sm text-slate-500">

            Loading enrollments...

          </p>

        ) : enrollmentsQuery.isError ? (

          <p className="py-8 text-center text-sm text-red-600">

            Unable to load enrollments.

          </p>

        ) : enrollments.length === 0 ? (

          <p className="py-8 text-center text-sm text-slate-500">

            No students enrolled in this course.

          </p>

        ) : (

          <div className="mt-5 overflow-x-auto">

            <table className="w-full whitespace-nowrap text-left text-sm">

              <thead className="bg-slate-50 text-slate-500">

                <tr>

                  <th className="px-4 py-3 font-medium">
                    Student
                  </th>

                  <th className="px-4 py-3 font-medium">
                    Enrollment Date
                  </th>

                  <th className="px-4 py-3 font-medium">
                    Agreed Fee
                  </th>

                  <th className="px-4 py-3 font-medium">
                    Status
                  </th>

                </tr>

              </thead>

              <tbody className="divide-y divide-slate-100">

                {enrollments.slice(0, 5).map((enrollment) => (

                  <tr
                    key={enrollment.id}
                    className="hover:bg-slate-50"
                  >

                    <td className="px-4 py-4">

                      <Link
                        to={`/admin/students/${enrollment.student}`}
                        className="font-medium text-blue-600"
                      >

                        {enrollment.student_name ||
                          enrollment.student_code}

                      </Link>

                      <p className="mt-1 text-xs text-slate-500">

                        {enrollment.student_code}

                      </p>

                    </td>

                    <td className="px-4 py-4 text-slate-600">

                      {formatDate(enrollment.enrollment_date)}

                    </td>

                    <td className="px-4 py-4 font-medium text-slate-800">

                      {formatCurrency(enrollment.agreed_fee)}

                    </td>

                    <td className="px-4 py-4">

                      <StatusBadge status={enrollment.status} />

                    </td>

                  </tr>

                ))}

              </tbody>

            </table>

          </div>

        )}

      </div>

    </div>

  )

}