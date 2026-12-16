import { Link } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'

import {
  BookOpen,
  Clock,
  ListChecks,
  ArrowRight,
  RefreshCw,
} from 'lucide-react'

import { getStudentCourses } from '../../api/portalCourses'

import PageHeader from '../../components/common/PageHeader'
import LoadingState from '../../components/common/LoadingState'
import ErrorState from '../../components/common/ErrorState'
import StatusBadge from '../../components/common/StatusBadge'

import { formatCurrency } from '../../utils/formatters'
import { getApiError } from '../../utils/apiError'


export default function StudentCourses() {

  const coursesQuery = useQuery({

    queryKey: ['student-courses'],

    queryFn: getStudentCourses,

  })


  const courses = coursesQuery.data?.courses || []


  if (coursesQuery.isLoading) {

    return (
      <LoadingState message="Loading your courses..." />
    )

  }


  if (coursesQuery.isError) {

    return (

      <ErrorState
        title="Unable to load courses"
        message={getApiError(coursesQuery.error)}
        onRetry={coursesQuery.refetch}
      />

    )

  }


  return (

    <div className="space-y-6">

      <PageHeader

        title="My Courses"

        description="View your enrolled courses and syllabus."

      >

        <button

          onClick={() => coursesQuery.refetch()}

          disabled={coursesQuery.isFetching}

          className="flex items-center gap-2 rounded-lg border border-slate-200 bg-white px-4 py-2 text-sm"

        >

          <RefreshCw

            size={16}

            className={
              coursesQuery.isFetching
                ? 'animate-spin'
                : ''
            }

          />

          Refresh

        </button>

      </PageHeader>


      {/* Course Summary */}

      <div className="grid grid-cols-1 gap-4 md:grid-cols-3">

        <div className="rounded-xl border border-slate-200 bg-white p-5">

          <p className="text-sm text-slate-500">
            Total Courses
          </p>

          <h2 className="mt-2 text-3xl font-bold text-blue-600">
            {courses.length}
          </h2>

        </div>


        <div className="rounded-xl border border-slate-200 bg-white p-5">

          <p className="text-sm text-slate-500">
            Active Courses
          </p>

          <h2 className="mt-2 text-3xl font-bold text-green-600">

            {courses.filter(
              (course) =>
                course.enrollment_status === 'active'
            ).length}

          </h2>

        </div>


        <div className="rounded-xl border border-slate-200 bg-white p-5">

          <p className="text-sm text-slate-500">
            Completed Courses
          </p>

          <h2 className="mt-2 text-3xl font-bold text-purple-600">

            {courses.filter(
              (course) =>
                course.enrollment_status === 'completed'
            ).length}

          </h2>

        </div>

      </div>


      {/* Course Cards */}

      {courses.length === 0 ? (

        <div className="rounded-xl border border-slate-200 bg-white py-16 text-center">

          <BookOpen
            size={48}
            className="mx-auto text-slate-300"
          />

          <h2 className="mt-4 font-semibold text-slate-900">
            No courses available
          </h2>

          <p className="mt-2 text-sm text-slate-500">
            Contact your administrator for course enrollment.
          </p>

        </div>

      ) : (

        <div className="grid grid-cols-1 gap-6 md:grid-cols-2 xl:grid-cols-3">

          {courses.map((course) => (

            <div

              key={course.enrollment_id}

              className="flex flex-col overflow-hidden rounded-xl border border-slate-200 bg-white shadow-sm"

            >

              {/* Course Poster */}

              {course.poster_url ? (

                <img

                  src={course.poster_url}

                  alt={course.course_name}

                  className="h-48 w-full object-cover"

                />

              ) : (

                <div className="flex h-48 items-center justify-center bg-blue-50">

                  <BookOpen
                    size={52}
                    className="text-blue-300"
                  />

                </div>

              )}


              <div className="flex flex-1 flex-col p-5">

                <div className="flex items-center justify-between gap-2">

                  <span className="text-xs font-semibold text-blue-600">

                    {course.course_code}

                  </span>

                  <StatusBadge
                    status={course.enrollment_status}
                  />

                </div>


                <h2 className="mt-3 text-xl font-bold text-slate-900">

                  {course.course_name}

                </h2>


                <p className="mt-2 line-clamp-2 text-sm text-slate-500">

                  {course.description ||
                    'No description available.'}

                </p>


                <div className="mt-5 space-y-3 text-sm text-slate-600">

                  <div className="flex items-center gap-2">

                    <Clock size={17} />

                    {course.duration_months} Months

                  </div>

                  <div className="flex items-center gap-2">

                    <ListChecks size={17} />

                    {course.total_topics} Syllabus Topics

                  </div>

                </div>


                <div className="my-5 border-t border-slate-100" />


                <div className="mb-5">

                  <p className="text-xs text-slate-500">
                    Agreed Course Fee
                  </p>

                  <p className="mt-1 text-lg font-bold text-slate-900">

                    {formatCurrency(course.agreed_fee)}

                  </p>

                </div>


                <Link

                  to={`/student/courses/${course.id}`}

                  className="mt-auto flex items-center justify-center gap-2 rounded-lg bg-blue-600 px-4 py-3 text-sm font-medium text-white hover:bg-blue-700"

                >

                  View Course

                  <ArrowRight size={16} />

                </Link>

              </div>

            </div>

          ))}

        </div>

      )}

    </div>

  )

}