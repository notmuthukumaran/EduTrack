import {
  Navigate,
  Outlet,
} from 'react-router-dom'

import { useAuth } from '../hooks/useAuth'

import LoadingScreen from '../components/LoadingScreen'

import ChangePassword from '../pages/shared/ChangePassword'


export default function ProtectedRoute({ allowedRoles }) {

  const {
    user,
    loading,
    sessionError,
    restoreSession,
    logout,
  } = useAuth()


  if (loading) {

    return <LoadingScreen />

  }


  if (sessionError) {

    return (

      <div className="flex min-h-screen flex-col items-center justify-center gap-4">

        <p>Unable to connect to EduTrack.</p>

        <button
          onClick={restoreSession}
          className="rounded-lg bg-blue-600 px-5 py-2 text-white"
        >

          Try Again

        </button>

      </div>

    )

  }


  if (!user) {

    return <Navigate to="/login" replace />

  }


  if (
    allowedRoles &&
    !allowedRoles.includes(user.role)
  ) {

    return <Navigate to="/" replace />

  }


  // Mandatory Password Change

  if (user.must_change_password) {

    return (

      <div className="min-h-screen bg-slate-50 py-8">

        <ChangePassword />

        <div className="mt-4 text-center">

          <button
            type="button"
            onClick={logout}
            className="text-sm font-medium text-red-600"
          >

            Logout

          </button>

        </div>

      </div>

    )

  }


  return <Outlet />

}