import {
  Navigate,
  Outlet,
} from 'react-router-dom'

import { useAuth } from '../context/AuthContext'

import LoadingScreen from '../components/LoadingScreen'


export default function ProtectedRoute({ allowedRoles }) {

  const {
    user,
    loading,
    sessionError,
    restoreSession,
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


  return <Outlet />

}