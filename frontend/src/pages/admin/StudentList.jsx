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
  getStudents,
  updateStudentStatus,
} from '../../api/students'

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

  { value: 'completed', label: 'Completed' },

  { value: 'discontinued', label: 'Discontinued' },

]


export default function StudentList() {

  const queryClient = useQueryClient()

  const [search, setSearch] = useState('')
  const [status, setStatus] = useState('')
  const [page, setPage] = useState(1)

  const [selectedStudent, setSelectedStudent] = useState(null)
  const [newStatus, setNewStatus] = useState('')

  const debouncedSearch = useDebounce(search, 400)


  // Fetch Students

  const {
    data,
    error,
    isPending,
    isError,
    isFetching,
    refetch,
  } = useQuery({

    queryKey: [
      'students',
      debouncedSearch,
      status,
      page,
    ],

    queryFn: () => getStudents({

      search: debouncedSearch,

      status,

      page,

    }),

  })


  // Update Student Status

  const statusMutation = useMutation({

    mutationFn: ({ id, status }) =>
      updateStudentStatus(id, status),

    onSuccess: async (response) => {

      toast.success(
        response.message || 'Student status updated.'
      )

      setSelectedStudent(null)
      setNewStatus('')
      setPage(1)

      await Promise.all([

        queryClient.invalidateQueries({
          queryKey: ['students'],
        }),

        queryClient.invalidateQueries({
          queryKey: ['student'],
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


  // Search Handler

  function handleSearch(value) {

    setSearch(value)

    setPage(1)

  }


  // Filter Handler

  function handleFilter(value) {

    setStatus(value)

    setPage(1)

  }


  // Open Status Confirmation

  function handleStatusChange(student, value) {

    if (!value || value === student.status) return

    setSelectedStudent(student)

    setNewStatus(value)

  }


  // Confirm Status Change

  function confirmStatusChange() {

    if (!selectedStudent || !newStatus) return

    if (statusMutation.isPending) return

    statusMutation.mutate({

      id: selectedStudent.id,

      status: newStatus,

    })

  }


  // Cancel Status Change

  function cancelStatusChange() {

    if (statusMutation.isPending) return

    setSelectedStudent(null)

    setNewStatus('')

  }


  // Table Columns

  const columns = [

    {
      key: 'student_id',
      label: 'Student ID',

      render: (student) => (

        <span className="whitespace-nowrap font-semibold text-blue-600">

          {student.student_id}

        </span>

      ),
    },

    {
      key: 'full_name',
      label: 'Student',

      render: (student) => {

        const name = student.full_name || student.username

        return (

          <div className="flex items-center gap-3">

            <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-full bg-blue-100 font-semibold text-blue-700">

              {name.charAt(0).toUpperCase()}

            </div>

            <div>

              <p className="whitespace-nowrap font-semibold text-slate-800">

                {name}

              </p>

              <p className="text-xs text-slate-500">

                @{student.username}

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
      key: 'qualification',
      label: 'Qualification',
    },

    {
      key: 'joining_date',
      label: 'Joining Date',

      render: (student) => (

        <span className="whitespace-nowrap">

          {student.joining_date
            ? new Date(
                `${student.joining_date}T00:00:00`
              ).toLocaleDateString('en-IN')
            : '—'}

        </span>

      ),
    },

    {
      key: 'status',
      label: 'Status',

      render: (student) => (

        <StatusBadge status={student.status} />

      ),
    },

    {
      key: 'actions',
      label: 'Actions',

      render: (student) => (

        <div className="flex items-center gap-2">

          {/* View Profile — Enabled in Step 100.7 */}

          <button
            type="button"
            disabled
            title="Profile page — coming next"
            aria-label="View student profile"
            className="rounded-lg bg-blue-50 p-2 text-blue-600 disabled:cursor-not-allowed disabled:opacity-50"
          >

            <Link
  to={`/admin/students/${student.id}`}
  title="View Profile"
  aria-label="View student profile"
  className="rounded-lg bg-blue-50 p-2 text-blue-600 hover:bg-blue-100"
>

  <Eye size={17} />

</Link>

          </button>


          {/* Edit Student — Enabled in Step 100.7 */}

          <button
            type="button"
            disabled
            title="Edit page — coming next"
            aria-label="Edit student"
            className="rounded-lg bg-slate-100 p-2 text-slate-600 disabled:cursor-not-allowed disabled:opacity-50"
          >

            <Link
  to={`/admin/students/${student.id}/edit`}
  title="Edit Student"
  aria-label="Edit student"
  className="rounded-lg bg-slate-100 p-2 text-slate-600 hover:bg-slate-200"
>

  <Pencil size={17} />

</Link>

          </button>


          {/* Change Status */}

          <select
            aria-label={`Change status of ${student.student_id}`}
            value={student.status}
            disabled={statusMutation.isPending}
            onChange={(e) =>
              handleStatusChange(
                student,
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

      {/* Page Header */}

      <PageHeader
        title="Students"
        description="Manage student records, accounts and enrollment status."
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


        <button
          type="button"
          disabled
          title="Add student form — coming next"
          className="flex items-center gap-2 rounded-xl bg-blue-600 px-4 py-2.5 text-sm font-semibold text-white disabled:cursor-not-allowed disabled:opacity-50"
        >

          <Link
  to="/admin/students/add"
  className="flex items-center gap-2 rounded-xl bg-blue-600 px-4 py-2.5 text-sm font-semibold text-white hover:bg-blue-700"
>

  <Plus size={19} />

  Add Student

</Link>

          Add Student

        </button>

      </PageHeader>


      {/* Student Count */}

      <div className="flex items-center gap-4 rounded-xl border border-slate-200 bg-white p-5">

        <div className="rounded-xl bg-blue-50 p-3 text-blue-600">

          <Users size={26} />

        </div>

        <div>

          <p className="text-sm text-slate-500">

            Matching Students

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
          onChange={handleSearch}
          placeholder="Search students..."
        />

        <div className="flex flex-wrap items-center gap-3">

          <SelectFilter
            value={status}
            onChange={handleFilter}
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


      {/* Student Table */}

      {isPending ? (

        <LoadingState message="Loading students..." />

      ) : isError ? (

        <ErrorState
          title="Unable to load students"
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
            emptyMessage="No students match your search."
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


      {/* Status Confirmation Dialog */}

      <ConfirmDialog

        open={Boolean(selectedStudent)}

        title="Change Student Status?"

        message={
          selectedStudent
            ? `Change ${selectedStudent.full_name || selectedStudent.username}'s status to ${newStatus}? ${
                newStatus === 'active'
                  ? 'The student will be allowed to log in.'
                  : 'The student will no longer be able to log in. Existing records will be preserved.'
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