import { useQuery } from '@tanstack/react-query'

import {
  RefreshCw,
  LoaderCircle,
  AlertCircle,
} from 'lucide-react'

import { useAuth } from '../context/AuthContext'

import { getDashboard } from '../api/dashboard'

import { getApiError } from '../utils/apiError'

import AdminDashboard from './admin/AdminDashboard'
import TrainerDashboard from './trainer/TrainerDashboard'
import StudentDashboard from './student/StudentDashboard'


export default function Dashboard() {

  const { user } = useAuth()


  const {
    data,
    error,
    isPending,
    isError,
    isFetching,
    refetch,
  } = useQuery({

    queryKey: [
      'dashboard',
      user.id,
      user.role,
    ],

    queryFn: getDashboard,

    refetchInterval: 60000,

  })


  if (isPending) {

    return (

      <div className="flex min-h-96 items-center justify-center gap-3">

        <LoaderCircle className="animate-spin text-blue-600" />

        <span className="text-slate-500">

          Loading dashboard...

        </span>

      </div>

    )

  }


  if (isError) {

    return (

      <div className="rounded-xl border border-red-200 bg-red-50 p-6">

        <AlertCircle className="text-red-600" />

        <h2 className="mt-3 font-semibold text-red-700">

          Unable to load dashboard

        </h2>

        <p className="mt-2 text-sm text-red-600">

          {getApiError(error)}

        </p>

        <button
          onClick={() => refetch()}
          className="mt-4 rounded-lg bg-red-600 px-4 py-2 text-sm text-white"
        >

          Try Again

        </button>

      </div>

    )

  }


  if (data.role !== user.role) {

    return (

      <p className="rounded-xl bg-red-50 p-5 text-red-700">

        Your session has changed. Please log in again.

      </p>

    )

  }


  return (

    <div className="space-y-6">

      <div className="flex flex-wrap items-center justify-between gap-4">

        <div>

          <h1 className="text-2xl font-bold text-slate-900 sm:text-3xl">

            Welcome, {user.first_name || user.username}!

          </h1>

          <p className="mt-2 text-sm text-slate-500">

            {new Date(
              `${data.date}T00:00:00`
            ).toLocaleDateString('en-IN', {

              weekday: 'long',

              day: 'numeric',

              month: 'long',

              year: 'numeric',

            })}

          </p>

        </div>


        <button
          onClick={() => refetch()}
          disabled={isFetching}
          className="flex items-center gap-2 rounded-lg border border-slate-200 bg-white px-4 py-2.5 text-sm font-medium text-slate-600 hover:bg-slate-100 disabled:opacity-50"
        >

          <RefreshCw
            size={16}
            className={isFetching ? 'animate-spin' : ''}
          />

          Refresh

        </button>

      </div>


      {user.role === 'admin' && (

        <AdminDashboard data={data.statistics} />

      )}


      {user.role === 'trainer' && (

        <TrainerDashboard data={data.statistics} />

      )}


      {user.role === 'student' && (

        <StudentDashboard data={data.statistics} />

      )}

    </div>

  )

}