import { useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'

import {
  ArrowLeft,
  BookOpen,
  Users,
  Clock,
  CalendarDays,
  ListChecks,
  GraduationCap,
  RefreshCw,
} from 'lucide-react'

import { getTrainerCourse } from '../../api/portalCourses'

import PageHeader from '../../components/common/PageHeader'
import LoadingState from '../../components/common/LoadingState'
import ErrorState from '../../components/common/ErrorState'
import StatusBadge from '../../components/common/StatusBadge'
import SearchBar from '../../components/common/SearchBar'

import { getApiError } from '../../utils/apiError'


export default function TrainerCourseDetail() {

  const { id } = useParams()

  const [search, setSearch] = useState('')


  const courseQuery = useQuery({

    queryKey: ['trainer-course', id],

    queryFn: () => getTrainerCourse(id),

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
    assignment,
    topics = [],
    students = [],
  } = courseQuery.data


  const searchTerm = search.trim().toLowerCase()

  const filteredStudents = students.filter(
    (student) =>

      student.student_name
        ?.toLowerCase()
        .includes(searchTerm) ||

      student.student_code
        ?.toLowerCase()
        .includes(searchTerm)

  )


  return (

    <div className="space-y-6">

      <PageHeader
        title={course.course_name}
        description="View course syllabus and enrolled students."
      >

        <Link
          to="/trainer/courses"
          className="flex items-center gap-2 rounded-lg border border-slate-200 bg-white px-4 py-2 text-sm"
        >

          <ArrowLeft size={16} />

          Back to Courses

        </Link>


        <button
          type="button"
          onClick={() => courseQuery.refetch()}
          disabled={courseQuery.isFetching}
          className="flex items-center gap-2 rounded-lg border border-slate-200 bg-white px-4 py-2 text-sm disabled:opacity-50"
        >

          <RefreshCw
            size={16}
            className={
              courseQuery.isFetching
                ? 'animate-spin'
                : ''
            }
          />

          Refresh

        </button>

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

            <div className="flex items-center gap-3">

              <span className="text-sm font-semibold text-blue-600">
                {course.course_code}
              </span>

              <StatusBadge status={course.status} />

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

                Assigned: {

                  assignment?.assigned_at

                    ? new Date(
                        assignment.assigned_at
                      ).toLocaleDateString('en-IN')

                    : 'Not available'

                }

              </div>

            </div>

          </div>

        </div>

      </div>


      {/* Summary Cards */}

      <div className="grid grid-cols-1 gap-4 md:grid-cols-2">

        <div className="flex items-center gap-4 rounded-xl border border-slate-200 bg-white p-5">

          <div className="rounded-xl bg-green-50 p-3 text-green-600">

            <Users size={26} />

          </div>

          <div>

            <p className="text-sm text-slate-500">
              Enrolled Students
            </p>

            <h2 className="text-2xl font-bold">
              {students.length}
            </h2>

          </div>

        </div>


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

      </div>


      {/* Enrolled Students */}

      <div className="rounded-xl border border-slate-200 bg-white p-6">

        <h2 className="text-lg font-semibold text-slate-900">
          Enrolled Students
        </h2>

        <p className="mt-1 text-sm text-slate-500">
          Active students enrolled in this course.
        </p>


        <div className="mt-5 max-w-md">

          <SearchBar
            value={search}
            onChange={setSearch}
            placeholder="Search student name or ID..."
          />

        </div>


        {filteredStudents.length === 0 ? (

          <div className="py-12 text-center">

            <GraduationCap
              size={48}
              className="mx-auto text-slate-300"
            />

            <p className="mt-4 text-sm text-slate-500">
              No matching students found.
            </p>

          </div>

        ) : (

          <div className="mt-5 overflow-x-auto">

            <table className="w-full whitespace-nowrap text-left text-sm">

              <thead className="bg-slate-50 text-slate-500">

                <tr>

                  <th className="px-4 py-3">
                    Student ID
                  </th>

                  <th className="px-4 py-3">
                    Student Name
                  </th>

                  <th className="px-4 py-3">
                    Enrollment Date
                  </th>

                  <th className="px-4 py-3">
                    Status
                  </th>

                </tr>

              </thead>


              <tbody className="divide-y divide-slate-100">

                {filteredStudents.map((student) => (

                  <tr
                    key={student.enrollment_id}
                    className="hover:bg-slate-50"
                  >

                    <td className="px-4 py-4 font-medium text-blue-600">
                      {student.student_code}
                    </td>


                    <td className="px-4 py-4">

                      <div className="flex items-center gap-3">

                        <div className="flex h-9 w-9 items-center justify-center rounded-full bg-blue-50 font-semibold text-blue-600">

                          {student.student_name
                            ?.charAt(0)
                            .toUpperCase() || 'S'}

                        </div>

                        <span className="font-medium text-slate-900">
                          {student.student_name}
                        </span>

                      </div>

                    </td>


                    <td className="px-4 py-4 text-slate-600">

                      {student.enrollment_date
                        ?.split('-')
                        .reverse()
                        .join('/')}

                    </td>


                    <td className="px-4 py-4">

                      <StatusBadge status={student.status} />

                    </td>

                  </tr>

                ))}

              </tbody>

            </table>

          </div>

        )}

      </div>


      {/* Course Syllabus */}

      <div className="rounded-xl border border-slate-200 bg-white p-6">

        <h2 className="text-lg font-semibold text-slate-900">
          Course Syllabus
        </h2>

        <p className="mt-1 text-sm text-slate-500">
          Topics included in the assigned course.
        </p>


        {topics.length === 0 ? (

          <p className="py-10 text-center text-sm text-slate-500">
            No syllabus topics available.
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

                  <p className="mt-2 whitespace-pre-wrap break-words text-sm leading-6 text-slate-500">

                    {topic.description ||
                      'No description available.'}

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