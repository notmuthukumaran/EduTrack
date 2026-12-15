import { useState } from 'react'
import { Link } from 'react-router-dom'

import {
  useQuery,
  useMutation,
  useQueryClient,
} from '@tanstack/react-query'

import {
  Plus,
  Eye,
  Pencil,
  RefreshCw,
  Users,
} from 'lucide-react'

import { toast } from 'sonner'

import {
  getTrainers,
  updateTrainerStatus,
} from '../../api/trainers'

import { getApiError } from '../../utils/apiError'
import useDebounce from '../../hooks/useDebounce'

import PageHeader from '../../components/common/PageHeader'
import SearchBar from '../../components/common/SearchBar'
import SelectFilter from '../../components/common/SelectFilter'
import DataTable from '../../components/common/DataTable'
import Pagination from '../../components/common/Pagination'
import StatusBadge from '../../components/common/StatusBadge'
import ConfirmDialog from '../../components/common/ConfirmDialog'
import LoadingState from '../../components/common/LoadingState'
import ErrorState from '../../components/common/ErrorState'


const statusOptions = [
  { value: 'active', label: 'Active' },
  { value: 'inactive', label: 'Inactive' },
]


export default function TrainerList() {

  const queryClient = useQueryClient()

  const [search, setSearch] = useState('')
  const [status, setStatus] = useState('')
  const [page, setPage] = useState(1)

  const [selectedTrainer, setSelectedTrainer] = useState(null)
  const [newStatus, setNewStatus] = useState('')

  const debouncedSearch = useDebounce(search, 400)


  // Fetch Trainers

  const {
    data,
    error,
    isPending,
    isError,
    isFetching,
    refetch,
  } = useQuery({

    queryKey: [
      'trainers',
      debouncedSearch,
      status,
      page,
    ],

    queryFn: () => getTrainers({
      search: debouncedSearch,
      status,
      page,
    }),

  })


  // Update Trainer Status

  const statusMutation = useMutation({

    mutationFn: ({ id, status }) =>
      updateTrainerStatus(id, status),

    onSuccess: async (response) => {

      toast.success(
        response.message || 'Trainer status updated.'
      )

      setSelectedTrainer(null)
      setNewStatus('')
      setPage(1)

      await Promise.all([

        queryClient.invalidateQueries({
          queryKey: ['trainers'],
        }),

        queryClient.invalidateQueries({
          queryKey: ['trainer'],
        }),

        queryClient.invalidateQueries({
          queryKey: ['dashboard'],
        }),

      ])

    },

    onError: (error) => {

      toast.error(getApiError(error))

    },

  })


  function handleStatusChange(trainer, value) {

    if (!value || value === trainer.status) return

    setSelectedTrainer(trainer)
    setNewStatus(value)

  }


  function confirmStatusChange() {

    if (
      !selectedTrainer ||
      !newStatus ||
      statusMutation.isPending
    ) return

    statusMutation.mutate({

      id: selectedTrainer.id,

      status: newStatus,

    })

  }


  function cancelStatusChange() {

    if (statusMutation.isPending) return

    setSelectedTrainer(null)
    setNewStatus('')

  }


  // Table Columns

  const columns = [

    {
      key: 'trainer_id',
      label: 'Trainer ID',

      render: (trainer) => (

        <span className="whitespace-nowrap font-semibold text-blue-600">
          {trainer.trainer_id}
        </span>

      ),
    },

    {
      key: 'full_name',
      label: 'Trainer',

      render: (trainer) => {

        const name = trainer.full_name || trainer.username

        return (

          <div className="flex items-center gap-3">

            <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-full bg-violet-100 font-semibold text-violet-700">

              {name.charAt(0).toUpperCase()}

            </div>

            <div>

              <p className="whitespace-nowrap font-semibold text-slate-800">
                {name}
              </p>

              <p className="text-xs text-slate-500">
                @{trainer.username}
              </p>

            </div>

          </div>

        )

      },
    },

    {
      key: 'email',
      label: 'Email',
    },

    {
      key: 'phone',
      label: 'Phone',
      className: 'whitespace-nowrap',
    },

    {
      key: 'specialization',
      label: 'Specialization',
    },

    {
      key: 'experience',
      label: 'Experience',

      render: (trainer) => (

        <span className="whitespace-nowrap">
          {trainer.experience} years
        </span>

      ),
    },

    {
      key: 'joining_date',
      label: 'Joining Date',

      render: (trainer) => (

        <span className="whitespace-nowrap">

          {trainer.joining_date
            ? new Date(
                `${trainer.joining_date}T00:00:00`
              ).toLocaleDateString('en-IN')
            : '—'}

        </span>

      ),
    },

    {
      key: 'status',
      label: 'Status',

      render: (trainer) => (
        <StatusBadge status={trainer.status} />
      ),
    },

    {
      key: 'actions',
      label: 'Actions',

      render: (trainer) => (

        <div className="flex items-center gap-2">

          <Link
            to={`/admin/trainers/${trainer.id}`}
            title="View Profile"
            aria-label="View trainer profile"
            className="rounded-lg bg-blue-50 p-2 text-blue-600 hover:bg-blue-100"
          >
            <Eye size={17} />
          </Link>


          <Link
            to={`/admin/trainers/${trainer.id}/edit`}
            title="Edit Trainer"
            aria-label="Edit trainer"
            className="rounded-lg bg-slate-100 p-2 text-slate-600 hover:bg-slate-200"
          >
            <Pencil size={17} />
          </Link>


          <select
            aria-label={`Change status of ${trainer.trainer_id}`}
            value={trainer.status}
            disabled={statusMutation.isPending}
            onChange={(e) =>
              handleStatusChange(
                trainer,
                e.target.value
              )
            }
            className="rounded-lg border border-slate-200 bg-white px-2 py-2 text-xs outline-none focus:border-blue-500 disabled:opacity-50"
          >

            {statusOptions.map((option) => (

              <option
                key={option.value}
                value={option.value}
              >
                {option.label}
              </option>

            ))}

          </select>

        </div>

      ),
    },

  ]


  return (

    <div className="space-y-6">

      <PageHeader
        title="Trainers"
        description="Manage trainer profiles, specialization and login accounts."
      >

        <button
          type="button"
          onClick={() => refetch()}
          disabled={isFetching}
          className="flex items-center gap-2 rounded-xl border border-slate-200 bg-white px-4 py-2.5 text-sm font-medium text-slate-600 hover:bg-slate-100 disabled:opacity-50"
        >

          <RefreshCw
            size={17}
            className={isFetching ? 'animate-spin' : ''}
          />

          Refresh

        </button>


        <Link
          to="/admin/trainers/add"
          className="flex items-center gap-2 rounded-xl bg-blue-600 px-4 py-2.5 text-sm font-semibold text-white hover:bg-blue-700"
        >

          <Plus size={19} />

          Add Trainer

        </Link>

      </PageHeader>


      {/* Trainer Count */}

      <div className="flex items-center gap-4 rounded-xl border border-slate-200 bg-white p-5">

        <div className="rounded-xl bg-violet-50 p-3 text-violet-600">
          <Users size={26} />
        </div>

        <div>

          <p className="text-sm text-slate-500">
            Matching Trainers
          </p>

          <h2 className="mt-1 text-2xl font-bold text-slate-900">
            {isPending || isError ? '—' : data.count}
          </h2>

        </div>

      </div>


      {/* Search and Filters */}

      <div className="flex flex-wrap items-center justify-between gap-4 rounded-xl border border-slate-200 bg-white p-4">

        <SearchBar
          value={search}
          onChange={(value) => {
            setSearch(value)
            setPage(1)
          }}
          placeholder="Search trainers..."
        />

        <div className="flex flex-wrap items-center gap-3">

          <SelectFilter
            value={status}
            onChange={(value) => {
              setStatus(value)
              setPage(1)
            }}
            options={statusOptions}
            placeholder="All Statuses"
          />

          {(search || status) && (

            <button
              type="button"
              onClick={() => {
                setSearch('')
                setStatus('')
                setPage(1)
              }}
              className="text-sm font-medium text-blue-600 hover:underline"
            >
              Clear Filters
            </button>

          )}

        </div>

      </div>


      {/* Trainer Table */}

      {isPending ? (

        <LoadingState message="Loading trainers..." />

      ) : isError ? (

        <ErrorState
          title="Unable to load trainers"
          message={getApiError(error)}
          onRetry={() => {

            if (error.response?.status === 404 && page > 1) {
              setPage(1)
            } else {
              refetch()
            }

          }}
        />

      ) : (

        <>

          <DataTable
            columns={columns}
            data={data.results}
            emptyMessage="No trainers match your search."
          />

          <Pagination
            page={page}
            count={data.count}
            pageSize={10}
            onPageChange={setPage}
            disabled={isFetching}
          />

        </>

      )}


      {/* Confirmation Dialog */}

      <ConfirmDialog

        open={Boolean(selectedTrainer)}

        title="Change Trainer Status?"

        message={
          selectedTrainer
            ? `Change ${selectedTrainer.full_name || selectedTrainer.username}'s status to ${newStatus}? ${
                newStatus === 'active'
                  ? 'The trainer will be allowed to log in.'
                  : 'The trainer will no longer be able to log in. Existing records will be preserved.'
              }`
            : ''
        }

        confirmText="Update Status"

        onConfirm={confirmStatusChange}

        onCancel={cancelStatusChange}

        loading={statusMutation.isPending}

        danger={newStatus !== 'active'}

      />

    </div>

  )

}