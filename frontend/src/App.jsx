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

// Student Management

import StudentList from './pages/admin/StudentList'
import StudentForm from './pages/admin/StudentForm'
import StudentDetail from './pages/admin/StudentDetail'

// Trainer Management

import TrainerList from './pages/admin/TrainerList'
import TrainerForm from './pages/admin/TrainerForm'
import TrainerDetail from './pages/admin/TrainerDetail'

// Personal Profile

import PersonalProfile from './pages/shared/PersonalProfile'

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


            {/* Admin Management Routes */}

            {role === 'admin' && (

              <>

                {/* Student Management */}

                <Route
                  path="students"
                  element={<StudentList />}
                />

                <Route
                  path="students/add"
                  element={<StudentForm />}
                />

                <Route
                  path="students/:id"
                  element={<StudentDetail />}
                />

                <Route
                  path="students/:id/edit"
                  element={<StudentForm />}
                />


                {/* Trainer Management */}

                <Route
                  path="trainers"
                  element={<TrainerList />}
                />

                <Route
                  path="trainers/add"
                  element={<TrainerForm />}
                />

                <Route
                  path="trainers/:id"
                  element={<TrainerDetail />}
                />

                <Route
                  path="trainers/:id/edit"
                  element={<TrainerForm />}
                />

              </>

            )}


            {/* Student and Trainer Personal Profiles */}

            {['student', 'trainer'].includes(role) && (

              <Route
                path="profile"
                element={<PersonalProfile />}
              />

            )}


            {/* Remaining Module Routes */}

            {navigation[role]

              .filter((item) => {

                if (item.path === 'dashboard') {
                  return false
                }

                if (
                  role === 'admin' &&
                  ['students', 'trainers'].includes(item.path)
                ) {
                  return false
                }

                if (
                  ['student', 'trainer'].includes(role) &&
                  item.path === 'profile'
                ) {
                  return false
                }

                return true

              })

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