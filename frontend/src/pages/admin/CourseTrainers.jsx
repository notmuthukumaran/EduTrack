import { useState } from 'react'
import { Link, useParams } from 'react-router-dom'

import {
  useQuery,
  useMutation,
  useQueryClient,
} from '@tanstack/react-query'

import {
  ArrowLeft,
  Users,
  UserPlus,
  RefreshCw,
} from 'lucide-react'

import { toast } from 'sonner'

import {
  getCourseTrainers,
  getAvailableCourseTrainers,
  assignCourseTrainer,
  updateCourseTrainerStatus,
} from '../../api/courses'

import PageHeader from '../../components/common/PageHeader'
import LoadingState from '../../components/common/LoadingState'
import ErrorState from '../../components/common/ErrorState'
import StatusBadge from '../../components/common/StatusBadge'
import ConfirmDialog from '../../components/common/ConfirmDialog'

import { getApiError } from '../../utils/apiError'


export default function CourseTrainers() {

  const { id } = useParams()

  const queryClient = useQueryClient()

  const [trainerId, setTrainerId] = useState('')

  const [selectedAssignment, setSelectedAssignment] =
    useState(null)


  // Fetch Assigned Trainers

  const assignmentsQuery = useQuery({

    queryKey: ['course-trainers', id],

    queryFn: () => getCourseTrainers(id),

  })


  // Fetch Available Trainers

  const availableQuery = useQuery({

    queryKey: ['available-course-trainers', id],

    queryFn: () => getAvailableCourseTrainers(id),

    enabled: assignmentsQuery.isSuccess,

  })


  const course = assignmentsQuery.data?.course

  const assignments =
    assignmentsQuery.data?.assignments || []

  const availableTrainers =
    availableQuery.data || []


  // Refresh Queries

  function refreshQueries() {

    queryClient.invalidateQueries({
      queryKey: ['course-trainers', id],
    })

    queryClient.invalidateQueries({
      queryKey: ['available-course-trainers', id],
    })

    queryClient.invalidateQueries({
      queryKey: ['dashboard'],
    })

  }


  // Assign Trainer

  const assignMutation = useMutation({

    mutationFn: () =>
      assignCourseTrainer(id, Number(trainerId)),

    onSuccess: (response) => {

      toast.success(response.message)

      setTrainerId('')

      refreshQueries()

    },

    onError: (error) => {

      toast.error(getApiError(error))

    },

  })


  // Activate or Deactivate Assignment

  const statusMutation = useMutation({

    mutationFn: ({ assignmentId, isActive }) =>
      updateCourseTrainerStatus(
        id,
        assignmentId,
        isActive
      ),

    onSuccess: (response) => {

      toast.success(response.message)

      setSelectedAssignment(null)

      setTrainerId('')

      refreshQueries()

    },

    onError: (error) => {

      toast.error(getApiError(error))

    },

  })


  function handleAssign(event) {

    event.preventDefault()

    if (assignMutation.isPending ||
        statusMutation.isPending) return

    if (!trainerId) {

      toast.error('Please select a trainer.')

      return

    }

    assignMutation.mutate()

  }


  function confirmStatusChange() {

    if (!selectedAssignment) return

    statusMutation.mutate({

      assignmentId: selectedAssignment.id,

      isActive: !selectedAssignment.is_active,

    })

  }


  if (assignmentsQuery.isLoading) {

    return (
      <LoadingState message="Loading trainers..." />
    )

  }


  if (assignmentsQuery.isError) {

    return (

      <ErrorState
        title="Unable to load trainer assignments"
        message={getApiError(assignmentsQuery.error)}
        onRetry={assignmentsQuery.refetch}
      />

    )

  }


  const busy =
    assignMutation.isPending ||
    statusMutation.isPending

  const refreshing =
    assignmentsQuery.isFetching ||
    availableQuery.isFetching


  return (

    <div className="space-y-6">

      <PageHeader
        title="Trainer Assignments"
        description={`Manage trainers for ${course?.course_name}.`}
      >

        <Link
          to={`/admin/courses/${id}`}
          className="flex items-center gap-2 rounded-lg border border-slate-200 bg-white px-4 py-2 text-sm font-medium text-slate-700"
        >
          <ArrowLeft size={16} />
          Back to Course
        </Link>

        <button
          type="button"
          disabled={refreshing || busy}
          onClick={() => {
            assignmentsQuery.refetch()
            availableQuery.refetch()
          }}
          className="flex items-center gap-2 rounded-lg border border-slate-200 bg-white px-4 py-2 text-sm disabled:opacity-50"
        >
          <RefreshCw
            size={16}
            className={refreshing ? 'animate-spin' : ''}
          />
          Refresh
        </button>

      </PageHeader>


      {/* Summary Cards */}

      <div className="grid grid-cols-1 gap-4 md:grid-cols-3">

        <div className="rounded-xl border border-slate-200 bg-white p-5">

          <p className="text-sm text-slate-500">
            Total Assignments
          </p>

          <h2 className="mt-2 text-3xl font-bold text-slate-900">
            {assignments.length}
          </h2>

        </div>

        <div className="rounded-xl border border-slate-200 bg-white p-5">

          <p className="text-sm text-slate-500">
            Active Trainers
          </p>

          <h2 className="mt-2 text-3xl font-bold text-green-600">
            {assignmentsQuery.data?.active_trainers ?? 0}
          </h2>

        </div>

        <div className="rounded-xl border border-slate-200 bg-white p-5">

          <p className="text-sm text-slate-500">
            Removed Assignments
          </p>

          <h2 className="mt-2 text-3xl font-bold text-red-600">
            {assignments.filter(
              (item) => !item.is_active
            ).length}
          </h2>

        </div>

      </div>


      {/* Assign Trainer Form */}

      <div className="rounded-xl border border-slate-200 bg-white p-6">

        <div className="flex items-center gap-2">

          <UserPlus
            size={22}
            className="text-blue-600"
          />

          <h2 className="font-semibold text-slate-900">
            Assign Trainer
          </h2>

        </div>

        <p className="mt-2 text-sm text-slate-500">
          Select an available trainer for this course.
        </p>


        {course?.status !== 'active' ? (

          <div className="mt-5 rounded-lg bg-amber-50 p-4 text-sm text-amber-700">
            Activate this course before assigning trainers.
          </div>

        ) : availableQuery.isError ? (

          <ErrorState
            title="Unable to load available trainers"
            message={getApiError(availableQuery.error)}
            onRetry={availableQuery.refetch}
          />

        ) : (

          <form
            onSubmit={handleAssign}
            className="mt-5 flex flex-col gap-3 md:flex-row"
          >

            <select
              value={trainerId}
              onChange={(event) =>
                setTrainerId(event.target.value)
              }
              disabled={availableQuery.isPending || busy}
              required
              aria-label="Select trainer"
              className="flex-1 rounded-lg border border-slate-200 bg-white px-4 py-3 text-sm"
            >

              <option value="">

                {availableQuery.isPending
                  ? 'Loading trainers...'
                  : availableTrainers.length === 0
                    ? 'No available trainers'
                    : 'Select Trainer'}

              </option>

              {availableTrainers.map((trainer) => (

                <option
                  key={trainer.id}
                  value={trainer.id}
                >

                  {trainer.trainer_id} — {trainer.full_name}
                  {' — '}
                  {trainer.specialization}

                </option>

              ))}

            </select>

            <button
              type="submit"
              disabled={!trainerId || busy || refreshing}
              className="flex items-center justify-center gap-2 rounded-lg bg-blue-600 px-5 py-3 text-sm font-medium text-white hover:bg-blue-700 disabled:opacity-50"
            >

              <UserPlus size={17} />

              {assignMutation.isPending
                ? 'Assigning...'
                : 'Assign Trainer'}

            </button>

          </form>

        )}

      </div>


      {/* Assigned Trainer List */}

      <div className="rounded-xl border border-slate-200 bg-white p-6">

        <h2 className="font-semibold text-slate-900">
          Assigned Trainers
        </h2>

        <p className="mt-1 text-sm text-slate-500">
          Manage existing trainer assignments.
        </p>


        {assignments.length === 0 ? (

          <div className="py-12 text-center">

            <Users
              size={48}
              className="mx-auto text-slate-300"
            />

            <p className="mt-4 text-sm text-slate-500">
              No trainers assigned yet.
            </p>

          </div>

        ) : (

          <div className="mt-5 space-y-3">

            {assignments.map((assignment) => (

              <div
                key={assignment.id}
                className="flex flex-wrap items-center gap-4 rounded-xl border border-slate-200 p-4"
              >

                <div className="flex h-12 w-12 shrink-0 items-center justify-center rounded-full bg-blue-50 font-bold text-blue-600">

                  {(assignment.trainer_name ||
                    assignment.trainer_code ||
                    'T').charAt(0).toUpperCase()}

                </div>


                <div className="min-w-0 flex-1">

                  <Link
                    to={`/admin/trainers/${assignment.trainer}`}
                    className="font-semibold text-slate-900 hover:text-blue-600"
                  >

                    {assignment.trainer_name ||
                      assignment.trainer_code}

                  </Link>

                  <p className="mt-1 text-sm text-slate-500">

                    {assignment.trainer_code}
                    {' · '}
                    {assignment.specialization}

                  </p>

                  <p className="mt-1 text-xs text-slate-400">

                    Assigned: {
                      new Date(
                        assignment.assigned_at
                      ).toLocaleDateString('en-IN')
                    }

                  </p>

                  {assignment.trainer_status !== 'active' && (

                    <p className="mt-1 text-xs text-red-600">
                      Trainer account is inactive.
                    </p>

                  )}

                </div>


                <StatusBadge
                  status={
                    assignment.is_active
                      ? 'active'
                      : 'inactive'
                  }
                />


                <button
                  type="button"
                  disabled={
                    busy ||
                    (
                      !assignment.is_active &&
                      (
                        course?.status !== 'active' ||
                        assignment.trainer_status !== 'active'
                      )
                    )
                  }
                  onClick={() =>
                    setSelectedAssignment(assignment)
                  }
                  className={`rounded-lg px-4 py-2 text-sm font-medium disabled:opacity-50 ${
                    assignment.is_active
                      ? 'bg-red-50 text-red-600 hover:bg-red-100'
                      : 'bg-green-50 text-green-700 hover:bg-green-100'
                  }`}
                >

                  {assignment.is_active
                    ? 'Remove'
                    : 'Reactivate'}

                </button>

              </div>

            ))}

          </div>

        )}

      </div>


      {/* Confirmation Dialog */}

      <ConfirmDialog

        open={Boolean(selectedAssignment)}

        title={
          selectedAssignment?.is_active
            ? 'Remove Trainer'
            : 'Reactivate Trainer'
        }

        message={
          selectedAssignment?.is_active
            ? `Remove ${selectedAssignment.trainer_name || selectedAssignment.trainer_code} from this course? Existing academic records will be preserved.`
            : `Reactivate ${selectedAssignment?.trainer_name || selectedAssignment?.trainer_code} for this course?`
        }

        confirmText={
          selectedAssignment?.is_active
            ? 'Remove'
            : 'Reactivate'
        }

        danger={Boolean(selectedAssignment?.is_active)}

        loading={statusMutation.isPending}

        onConfirm={confirmStatusChange}

        onCancel={() => {

          if (!statusMutation.isPending) {

            setSelectedAssignment(null)

          }

        }}

      />

    </div>

  )

}