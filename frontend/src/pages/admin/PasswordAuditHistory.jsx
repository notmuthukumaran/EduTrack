import { useState } from 'react'

import { useQuery } from '@tanstack/react-query'

import {
  ShieldCheck,
  KeyRound,
  RefreshCw,
  Search,
  ChevronLeft,
  ChevronRight,
  History,
} from 'lucide-react'

import { getPasswordAuditHistory } from '../../api/auth'

import { getApiError } from '../../utils/apiError'

import PageHeader from '../../components/common/PageHeader'
import LoadingState from '../../components/common/LoadingState'
import ErrorState from '../../components/common/ErrorState'


function AuditSummaryCard({
  title,
  value,
  icon: Icon,
  color,
}) {

  return (

    <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">

      <div className="flex items-center justify-between gap-3">

        <div>

          <p className="text-sm font-medium text-slate-500">

            {title}

          </p>

          <p className="mt-2 text-3xl font-bold text-slate-900">

            {value}

          </p>

        </div>


        <div className={`rounded-xl p-3 ${color}`}>

          <Icon size={24} />

        </div>

      </div>

    </div>

  )

}


function formatDateTime(value) {

  if (!value) return '—'

  return new Intl.DateTimeFormat('en-IN', {

    dateStyle: 'medium',

    timeStyle: 'short',

    timeZone: 'Asia/Kolkata',

  }).format(new Date(value))

}


export default function PasswordAuditHistory() {

  const [search, setSearch] = useState('')
  const [role, setRole] = useState('')
  const [action, setAction] = useState('')
  const [page, setPage] = useState(1)


  const {

    data,

    isPending,

    isError,

    isFetching,

    error,

    refetch,

  } = useQuery({

    queryKey: [

      'password-audit-history',

      search,

      role,

      action,

      page,

    ],

    queryFn: () => getPasswordAuditHistory({

      search,

      role,

      action,

      page,

    }),

    staleTime: 0,

  })


  function handleSearch(event) {

    setSearch(event.target.value)

    setPage(1)

  }


  function handleRoleChange(event) {

    setRole(event.target.value)

    setPage(1)

  }


  function handleActionChange(event) {

    setAction(event.target.value)

    setPage(1)

  }


  function clearFilters() {

    setSearch('')
    setRole('')
    setAction('')
    setPage(1)

  }


  const summary = data?.summary || {}

  const records = data?.results || []

  const pagination = data?.pagination


  return (

    <div className="space-y-6">

      <PageHeader

        title="Password Audit History"

        description="Monitor account security and password management activity."

      >

        <button

          type="button"

          onClick={() => refetch()}

          disabled={isFetching}

          className="inline-flex min-h-11 items-center gap-2 rounded-xl border border-slate-200 bg-white px-4 py-2 text-sm font-medium hover:bg-slate-50 disabled:opacity-50"

        >

          <RefreshCw

            size={17}

            className={isFetching ? 'animate-spin' : ''}

          />

          Refresh

        </button>

      </PageHeader>


      {/* Summary Cards */}

      <div className="grid grid-cols-1 gap-4 sm:grid-cols-3">

        <AuditSummaryCard

          title="Total Activity"

          value={summary.total ?? '—'}

          icon={ShieldCheck}

          color="bg-blue-50 text-blue-600"

        />


        <AuditSummaryCard

          title="Password Changes"

          value={summary.changed ?? '—'}

          icon={KeyRound}

          color="bg-emerald-50 text-emerald-600"

        />


        <AuditSummaryCard

          title="Password Resets"

          value={summary.reset ?? '—'}

          icon={History}

          color="bg-amber-50 text-amber-600"

        />

      </div>


      {/* Filters */}

      <section className="rounded-2xl border border-slate-200 bg-white p-4 shadow-sm">

        <div className="grid grid-cols-1 gap-3 md:grid-cols-2 xl:grid-cols-4">

          <div className="relative">

            <Search

              size={18}

              className="absolute left-3 top-3.5 text-slate-400"

            />

            <input

              type="search"

              aria-label="Search password activity"

              value={search}

              onChange={handleSearch}

              placeholder="Search username or name"

              className="min-h-11 w-full rounded-xl border border-slate-200 py-3 pl-10 pr-3 text-sm outline-none focus:border-blue-500"

            />

          </div>


          <select

            aria-label="Filter by role"

            value={role}

            onChange={handleRoleChange}

            className="min-h-11 rounded-xl border border-slate-200 bg-white px-3 text-sm"

          >

            <option value="">All Roles</option>

            <option value="admin">Admin</option>

            <option value="trainer">Trainer</option>

            <option value="student">Student</option>

          </select>


          <select

            aria-label="Filter by action"

            value={action}

            onChange={handleActionChange}

            className="min-h-11 rounded-xl border border-slate-200 bg-white px-3 text-sm"

          >

            <option value="">All Actions</option>

            <option value="changed">Password Changed</option>

            <option value="reset">Password Reset</option>

          </select>


          <button

            type="button"

            onClick={clearFilters}

            className="min-h-11 rounded-xl border border-slate-200 px-4 text-sm font-medium hover:bg-slate-50"

          >

            Clear Filters

          </button>

        </div>

      </section>


      {/* Loading State */}

      {isPending && (

        <LoadingState message="Loading password history..." />

      )}


      {/* Error State */}

      {isError && (

        <ErrorState

          title="Unable to load password history"

          message={getApiError(error)}

          onRetry={refetch}

        />

      )}


      {/* Audit Records */}

      {!isPending && !isError && (

        <section className="overflow-hidden rounded-2xl border border-slate-200 bg-white shadow-sm">

          <div className="border-b border-slate-200 p-5">

            <h2 className="font-semibold text-slate-900">

              Security Activity

            </h2>

            <p className="mt-1 text-sm text-slate-500">

              {pagination?.total_records ?? 0} matching records

            </p>

          </div>


          <div className="overflow-x-auto">

            <table className="w-full min-w-[800px] text-left text-sm">

              <thead className="bg-slate-50 text-slate-600">

                <tr>

                  <th className="px-5 py-4 font-semibold">

                    Account

                  </th>

                  <th className="px-5 py-4 font-semibold">

                    Role

                  </th>

                  <th className="px-5 py-4 font-semibold">

                    Action

                  </th>

                  <th className="px-5 py-4 font-semibold">

                    Performed By

                  </th>

                  <th className="px-5 py-4 font-semibold">

                    Date & Time (IST)

                  </th>

                </tr>

              </thead>


              <tbody className="divide-y divide-slate-100">

                {records.map(record => (

                  <tr

                    key={record.id}

                    className="hover:bg-slate-50"

                  >

                    <td className="px-5 py-4">

                      <p className="font-semibold text-slate-900">

                        {record.full_name}

                      </p>

                      <p className="mt-1 text-xs text-slate-500">

                        @{record.username}

                      </p>

                    </td>


                    <td className="px-5 py-4 capitalize text-slate-600">

                      {record.role}

                    </td>


                    <td className="px-5 py-4">

                      <span

                        className={`inline-flex whitespace-nowrap rounded-full px-3 py-1 text-xs font-semibold ${

                          record.action === 'reset'

                            ? 'bg-amber-50 text-amber-700'

                            : 'bg-emerald-50 text-emerald-700'

                        }`}

                      >

                        {record.action_display}

                      </span>

                    </td>


                    <td className="px-5 py-4">

                      <p className="font-medium text-slate-700">

                        {record.performed_by}

                      </p>

                      <p className="mt-1 text-xs text-slate-500">

                        @{record.performed_by_username}

                      </p>

                    </td>


                    <td className="whitespace-nowrap px-5 py-4 text-slate-600">

                      {formatDateTime(record.created_at)}

                    </td>

                  </tr>

                ))}


                {records.length === 0 && (

                  <tr>

                    <td

                      colSpan={5}

                      className="px-5 py-12 text-center text-slate-500"

                    >

                      No password activity found.

                    </td>

                  </tr>

                )}

              </tbody>

            </table>

          </div>


          {/* Pagination */}

          {pagination && (

            <div className="flex flex-wrap items-center justify-between gap-3 border-t border-slate-200 p-4">

              <p className="text-sm text-slate-500">

                Page {pagination.current_page} of {pagination.total_pages}

              </p>


              <div className="flex items-center gap-2">

                <button

                  type="button"

                  disabled={!pagination.has_previous || isFetching}

                  onClick={() => setPage(

                    pagination.current_page - 1

                  )}

                  className="flex min-h-11 items-center gap-1 rounded-lg border px-3 text-sm disabled:opacity-40"

                >

                  <ChevronLeft size={17} />

                  Previous

                </button>


                <button

                  type="button"

                  disabled={!pagination.has_next || isFetching}

                  onClick={() => setPage(

                    pagination.current_page + 1

                  )}

                  className="flex min-h-11 items-center gap-1 rounded-lg border px-3 text-sm disabled:opacity-40"

                >

                  Next

                  <ChevronRight size={17} />

                </button>

              </div>

            </div>

          )}

        </section>

      )}


      {/* Security Information */}

      <div className="flex items-start gap-3 rounded-xl border border-blue-100 bg-blue-50 p-4 text-sm text-blue-800">

        <ShieldCheck size={20} className="shrink-0" />

        <p>

          Password audit records contain account activity only.

          Actual passwords and password hashes are never displayed.

        </p>

      </div>

    </div>

  )

}