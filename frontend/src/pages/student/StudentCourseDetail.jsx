import { Link, useParams } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'

import {
  ArrowLeft,
  BookOpen,
  Clock,
  CalendarDays,
  Users,
  ListChecks,
} from 'lucide-react'

import { getStudentCourse } from '../../api/portalCourses'

import PageHeader from '../../components/common/PageHeader'
import LoadingState from '../../components/common/LoadingState'
import ErrorState from '../../components/common/ErrorState'
import StatusBadge from '../../components/common/StatusBadge'

import { formatCurrency } from '../../utils/formatters'
import { getApiError } from '../../utils/apiError'


export default function StudentCourseDetail() {

  const { id } = useParams()


  const courseQuery = useQuery({

    queryKey: ['student-course', id],

    queryFn: () => getStudentCourse(id),

  })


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


  const {
    course,
    enrollment,
    topics = [],
    trainers = [],
  } = courseQuery.data


  return (

    <div className="space-y-6">

      <PageHeader

        title={course.course_name}

        description="Course information and syllabus."

      >

        <Link

          to="/student/courses"

          className="flex items-center gap-2 rounded-lg border border-slate-200 bg-white px-4 py-2 text-sm"

        >

          <ArrowLeft size={16} />

          Back to Courses

        </Link>

      </PageHeader>


      {/* Course Information */}

      <div className="overflow-hidden rounded-xl border border-slate-200 bg-white">

        <div className="grid grid-cols-1 md:grid-cols-3">

          {course.poster_url ? (

            <img

              src={course.poster_url}

              alt={course.course_name}

              className="h-64 w-full object-cover md:h-full"

            />

          ) : (

            <div className="flex min-h-56 items-center justify-center bg-blue-50">

              <BookOpen
                size={64}
                className="text-blue-300"
              />

            </div>

          )}


          <div className="space-y-4 p-6 md:col-span-2">

            <div className="flex flex-wrap items-center gap-3">

              <span className="text-sm font-semibold text-blue-600">

                {course.course_code}

              </span>

              <StatusBadge status={enrollment.status} />

            </div>


            <h2 className="text-2xl font-bold text-slate-900">

              {course.course_name}

            </h2>


            <p className="whitespace-pre-wrap text-sm leading-6 text-slate-600">

              {course.description ||
                'No description available.'}

            </p>


            <div className="flex flex-wrap gap-5 text-sm text-slate-600">

              <div className="flex items-center gap-2">

                <Clock size={18} />

                {course.duration_months} Months

              </div>


              <div className="flex items-center gap-2">

                <CalendarDays size={18} />

                Enrolled: {

                  enrollment.enrollment_date
                    ?.split('-')
                    .reverse()
                    .join('/')

                }

              </div>

            </div>


            <div className="border-t border-slate-100 pt-4">

              <p className="text-sm text-slate-500">

                Agreed Course Fee

              </p>

              <h3 className="mt-1 text-xl font-bold text-slate-900">

                {formatCurrency(enrollment.agreed_fee)}

              </h3>

            </div>

          </div>

        </div>

      </div>


      {/* Summary Cards */}

      <div className="grid grid-cols-1 gap-4 md:grid-cols-2">

        <div className="flex items-center gap-4 rounded-xl border border-slate-200 bg-white p-5">

          <div className="rounded-xl bg-blue-50 p-3 text-blue-600">

            <ListChecks size={26} />

          </div>

          <div>

            <p className="text-sm text-slate-500">
              Syllabus Topics
            </p>

            <h2 className="text-2xl font-bold">
              {topics.length}
            </h2>

          </div>

        </div>


        <div className="flex items-center gap-4 rounded-xl border border-slate-200 bg-white p-5">

          <div className="rounded-xl bg-purple-50 p-3 text-purple-600">

            <Users size={26} />

          </div>

          <div>

            <p className="text-sm text-slate-500">
              Assigned Trainers
            </p>

            <h2 className="text-2xl font-bold">
              {trainers.length}
            </h2>

          </div>

        </div>

      </div>


      {/* Course Syllabus */}

      <div className="rounded-xl border border-slate-200 bg-white p-6">

        <h2 className="text-lg font-semibold text-slate-900">

          Course Syllabus

        </h2>

        <p className="mt-1 text-sm text-slate-500">

          Topics included in your course.

        </p>


        {topics.length === 0 ? (

          <p className="py-8 text-center text-sm text-slate-500">

            No syllabus topics available yet.

          </p>

        ) : (

          <div className="mt-5 space-y-3">

            {topics.map((topic) => (

              <div

                key={topic.id}

                className="flex items-start gap-4 rounded-xl border border-slate-200 p-4"

              >

                <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-lg bg-blue-50 font-bold text-blue-600">

                  {String(topic.order).padStart(2, '0')}

                </div>


                <div className="min-w-0 flex-1">

                  <h3 className="font-semibold text-slate-900">

                    {topic.topic_name}

                  </h3>

                  <p className="mt-1 whitespace-pre-wrap break-words text-sm leading-6 text-slate-500">

                    {topic.description ||
                      'No description available.'}

                  </p>

                </div>

              </div>

            ))}

          </div>

        )}

      </div>


      {/* Assigned Trainers */}

      <div className="rounded-xl border border-slate-200 bg-white p-6">

        <h2 className="text-lg font-semibold text-slate-900">

          Your Trainers

        </h2>


        {trainers.length === 0 ? (

          <p className="py-8 text-center text-sm text-slate-500">

            No trainers assigned yet.

          </p>

        ) : (

          <div className="mt-5 grid grid-cols-1 gap-4 md:grid-cols-2">

            {trainers.map((trainer) => (

              <div

                key={trainer.id}

                className="flex items-center gap-4 rounded-xl border border-slate-200 p-4"

              >

                <div className="flex h-12 w-12 shrink-0 items-center justify-center rounded-full bg-purple-50 font-bold text-purple-600">

                  {trainer.trainer_name
                    ?.charAt(0)
                    .toUpperCase() || 'T'}

                </div>


                <div>

                  <h3 className="font-semibold text-slate-900">

                    {trainer.trainer_name}

                  </h3>

                  <p className="mt-1 text-sm text-slate-500">

                    {trainer.specialization}

                  </p>

                  <p className="mt-1 text-xs text-slate-400">

                    {trainer.trainer_code}

                  </p>

                </div>

              </div>

            ))}

          </div>

        )}

      </div>

    </div>

  )

}