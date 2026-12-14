import {
  Routes,
  Route,
  Navigate,
} from 'react-router-dom'

import {
  AuthProvider,
  useAuth,
} from './context/AuthContext'

import ProtectedRoute from './routes/ProtectedRoute'

import DashboardLayout from './layouts/DashboardLayout'

import Login from './pages/auth/Login'
import Dashboard from './pages/Dashboard'
import ComingSoon from './pages/ComingSoon'

import LoadingScreen from './components/LoadingScreen'

import { navigation } from './utils/navigation'


function HomeRedirect() {

  const { user, loading } = useAuth()

  if (loading) {

    return <LoadingScreen />

  }

  if (!user) {

    return <Navigate to="/login" replace />

  }

  return (

    <Navigate
      to={`/${user.role}/dashboard`}
      replace
    />

  )

}


function AppRoutes() {

  return (

    <Routes>

      <Route
        path="/"
        element={<HomeRedirect />}
      />

      <Route
        path="/login"
        element={<Login />}
      />


      {['admin', 'trainer', 'student'].map((role) => (

        <Route
          key={role}
          element={
            <ProtectedRoute allowedRoles={[role]} />
          }
        >

          <Route
            path={`/${role}`}
            element={<DashboardLayout />}
          >

            <Route
              index
              element={<Navigate to="dashboard" replace />}
            />

            <Route
              path="dashboard"
              element={<Dashboard />}
            />


            {navigation[role]
              .filter((item) => item.path !== 'dashboard')
              .map((item) => (

                <Route
                  key={item.path}
                  path={item.path}
                  element={
                    <ComingSoon title={item.name} />
                  }
                />

              ))}

          </Route>

        </Route>

      ))}


      <Route
        path="*"
        element={<Navigate to="/" replace />}
      />

    </Routes>

  )

}


export default function App() {

  return (

    <AuthProvider>

      <AppRoutes />

    </AuthProvider>

  )

}