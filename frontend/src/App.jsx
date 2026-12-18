import {
  Routes,
  Route,
  Navigate,
} from 'react-router-dom'
import LeaveAnalytics from "./pages/admin/LeaveAnalytics";
import AnnouncementList from "./pages/shared/AnnouncementList";
import AnnouncementDetail from "./pages/shared/AnnouncementDetail";
import AnnouncementForm from "./pages/admin/AnnouncementForm";
import LearningDashboard from "./pages/shared/learning/LearningDashboard";
import PracticalTaskList from "./pages/shared/learning/PracticalTaskList";
import PresentationList from "./pages/shared/learning/PresentationList";
import LearningAnalytics from "./pages/admin/LearningAnalytics";
import NotificationList from "./pages/shared/NotificationList";
import LearningAuditHistory from "./pages/admin/LearningAuditHistory";
import PresentationForm from "./pages/shared/learning/PresentationForm";
import ReportsDashboard from "./pages/admin/reports/ReportsDashboard";
import InstituteSettings from "./pages/admin/settings/InstituteSettings";
import ReportPage from "./pages/admin/reports/ReportPage";
import BrandingManager from "./components/common/BrandingManager";
import ConsolidatedStudentReport from "./pages/admin/reports/ConsolidatedStudentReport";
import PresentationDetail from "./pages/shared/learning/PresentationDetail";
import PracticalTaskForm from "./pages/shared/learning/PracticalTaskForm";

import PracticalTaskDetail from "./pages/shared/learning/PracticalTaskDetail";
import LearningMaterials from "./pages/shared/learning/LearningMaterials";
import LearningProgress from "./pages/shared/learning/LearningProgress";

import LearningProgressDetail from "./pages/shared/learning/LearningProgressDetail";
import LearningMaterialForm from "./pages/shared/learning/LearningMaterialForm";
import AttendanceList from './pages/admin/AttendanceList'
import FeeList from './pages/admin/FeeList'
import LeaveList from "./pages/shared/LeaveList";
import LeaveDetail from "./pages/shared/LeaveDetail";
import FeeInstallments from './pages/admin/FeeInstallments'
import FeeForm from './pages/admin/FeeForm'
import StudentFees from './pages/student/StudentFees'
import StudentFeeDetail from './pages/student/StudentFeeDetail'
import FeePaymentForm from './pages/admin/FeePaymentForm'
import FeePaymentHistory from './pages/admin/FeePaymentHistory'
import FeePaymentCancellation from './pages/admin/FeePaymentCancellation'
import FeeReceipt from './pages/shared/FeeReceipt'
import FeeAuditHistory from './pages/admin/FeeAuditHistory'
import FeeAnalytics from './pages/admin/FeeAnalytics'
import PendingFees from './pages/admin/PendingFees'
import FeeInstallmentTracking from './pages/admin/FeeInstallmentTracking'
import FeeDetail from './pages/admin/FeeDetail'
import AttendanceAnalytics from './pages/admin/AttendanceAnalytics'
import AttendanceForm from './pages/admin/AttendanceForm'
import { AuthProvider } from './context/AuthContext'
import { useAuth } from './hooks/useAuth'
import AttendanceCorrections from './pages/admin/AttendanceCorrections'
import ProtectedRoute from './routes/ProtectedRoute'
import DashboardLayout from './layouts/DashboardLayout'
import Login from './pages/auth/Login'
import Dashboard from './pages/Dashboard'
import ComingSoon from './pages/ComingSoon'
import AttendanceQR from './pages/admin/AttendanceQR'
// Student Management
import StudentAttendanceHistory from './pages/student/StudentAttendanceHistory'

import StudentList from './pages/admin/StudentList'
import StudentForm from './pages/admin/StudentForm'
import StudentDetail from './pages/admin/StudentDetail'

// Trainer Management

import TrainerList from './pages/admin/TrainerList'
import TrainerForm from './pages/admin/TrainerForm'
import TrainerDetail from './pages/admin/TrainerDetail'

// Course Management

import CourseList from './pages/admin/CourseList'
import CourseForm from './pages/admin/CourseForm'
import CourseDetail from './pages/admin/CourseDetail'
import CourseTopics from './pages/admin/CourseTopics'
import CourseTrainers from './pages/admin/CourseTrainers'
import CourseEnrollments from './pages/admin/CourseEnrollments'

// Student Course Portal

import StudentCourses from './pages/student/StudentCourses'
import StudentCourseDetail from './pages/student/StudentCourseDetail'

// Trainer Course Portal

import TrainerCourses from './pages/trainer/TrainerCourses'
import TrainerCourseDetail from './pages/trainer/TrainerCourseDetail'

// Student Attendance

import StudentAttendance from './pages/student/StudentAttendance'

// Personal Profile

import PersonalProfile from './pages/shared/PersonalProfile'

// Common Components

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
            {/* Shared Learning Progress Routes */}

<Route
    path="learning/progress"
    element={<LearningProgress />}
/>

<Route
    path="learning/progress/:enrollmentId"
    element={<LearningProgressDetail />}
/>
{/* Shared Practical Task Routes */}

<Route
    path="learning/tasks"
    element={<PracticalTaskList />}
/>

<Route
    path="learning/tasks/:id"
    element={<PracticalTaskDetail />}
/>
{/* Shared Presentation Routes */}

<Route
    path="presentations"
    element={<PresentationList />}
/>

<Route
    path="presentations/:id"
    element={<PresentationDetail />}
/>

{/* Trainer Presentation Scheduling */}

{role === "trainer" && (

    <Route
        path="presentations/schedule"
        element={<PresentationForm />}
    />

)}

{/* Shared Notification Route */}

<Route
    path="notifications"
    element={<NotificationList />}
/>
{/* Shared Announcement Routes */}

<Route
    path="announcements"
    element={
        <AnnouncementList
            key={`${role}-announcements`}
        />
    }
/>

<Route
    path="announcements/inbox"
    element={
        <AnnouncementList
            key={`${role}-inbox`}
            inbox
        />
    }
/>

<Route
    path="announcements/inbox/:id"
    element={<AnnouncementDetail inbox />}
/>


{/* Admin Announcement Management */}

{role === "admin" && (

    <>

        <Route
            path="announcements/create"
            element={<AnnouncementForm />}
        />

        <Route
            path="announcements/:id"
            element={<AnnouncementDetail />}
        />

        <Route
            path="announcements/:id/edit"
            element={<AnnouncementForm />}
        />

    </>

)}

{/* Trainer Task Assignment */}

{role === "trainer" && (

    <Route
        path="learning/tasks/assign"
        element={<PracticalTaskForm />}
    />
    

)}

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


                {/* Course Management */}

                <Route
                  path="courses"
                  element={<CourseList />}
                />

                <Route
                  path="courses/add"
                  element={<CourseForm key="add-course" />}
                />

                <Route
                  path="courses/:id"
                  element={<CourseDetail />}
                />

                <Route
                  path="courses/:id/edit"
                  element={<CourseForm key="edit-course" />}
                />

                <Route
                  path="courses/:id/topics"
                  element={<CourseTopics />}
                />

                <Route
                  path="courses/:id/trainers"
                  element={<CourseTrainers />}
                />

                <Route
                  path="courses/:id/enrollments"
                  element={<CourseEnrollments />}
                />
                {/* Attendance Management */}

<Route
  path="attendance"
  element={<AttendanceList />}
/>

<Route
  path="attendance/add"
  element={<AttendanceForm key="add-attendance" />}
/>

<Route
  path="attendance/:id/edit"
  element={<AttendanceForm key="edit-attendance" />}
/>

<Route
  path="attendance/:id/corrections"
  element={<AttendanceCorrections />}
/>

<Route
  path="attendance/qr"
  element={<AttendanceQR />}
/>

<Route
  path="attendance/analytics"
  element={<AttendanceAnalytics />}
/>            
              {/* Fee Management */}

<Route
    path="fees"
    element={<FeeList />}
/>
<Route
    path="fees/analytics"
    element={<FeeAnalytics />}
/>
<Route
    path="fees/pending"
    element={<PendingFees />}
/>

<Route
    path="fees/accounts/:id/tracking"
    element={<FeeInstallmentTracking />}
/>

<Route
    path="fees/configure/:enrollmentId"
    element={<FeeForm key="configure-fee" />}
/>

<Route
    path="fees/accounts/:id"
    element={<FeeDetail />}
/>

<Route
    path="fees/accounts/:id/edit"
    element={<FeeForm key="edit-fee" />}
/>
<Route
    path="fees/accounts/:id/installments"
    element={<FeeInstallments />}
/>
<Route
    path="fees/accounts/:id/payments/add"
    element={<FeePaymentForm />}
/>
<Route
    path="fees/accounts/:id/payments"
    element={<FeePaymentHistory />}
/>
<Route
    path="fees/payments/:paymentId/cancel"
    element={<FeePaymentCancellation />}
/>
<Route
    path="fees/payments/:paymentId/receipt"
    element={<FeeReceipt />}
/>
<Route
    path="fees/accounts/:id/audit"
    element={<FeeAuditHistory />}
/>
<Route path="leaves" element={<LeaveList />} />

<Route
    path="leaves/analytics"
    element={<LeaveAnalytics />}
/>

<Route path="leaves/:id" element={<LeaveDetail />} />
<Route
    path="learning"
    element={<LearningDashboard />}
/>

<Route
    path="learning/materials"
    element={<LearningMaterials />}
/>

<Route
    path="learning/materials/add"
    element={<LearningMaterialForm />}
/>

<Route
    path="learning/materials/:id/edit"
    element={<LearningMaterialForm />}
/>
<Route
    path="learning/analytics"
    element={<LearningAnalytics />}
/>

<Route
    path="learning/audit-history"
    element={<LearningAuditHistory />}
/>
{/* Reports Management */}

<Route
    path="reports"
    element={<ReportsDashboard />}
/>

<Route
    path="reports/:type"
    element={<ReportPage />}
/>

<Route
    path="reports/students/:id"
    element={<ConsolidatedStudentReport />}
/>
<Route
  path="settings"
  element={<InstituteSettings />}
/>
                

              </>

            )}


            {/* Student Portal */}

            {role === 'student' && (

              <>

                {/* Student Courses */}

                <Route
                  path="courses"
                  element={<StudentCourses />}
                />

                <Route
                  path="courses/:id"
                  element={<StudentCourseDetail />}
                />


                {/* Student Attendance */}

                <Route
                  path="attendance"
                  element={<StudentAttendance />}
                />
                <Route
  path="attendance/history"
  element={<StudentAttendanceHistory />}
/>
<Route
    path="fees"
    element={<StudentFees />}
/>
<Route
    path="fees/:id"
    element={<StudentFeeDetail />}
/>

<Route
    path="fees/payments/:paymentId/receipt"
    element={<FeeReceipt />}
/>
<Route path="leaves" element={<LeaveList />} />

<Route path="leaves/:id" element={<LeaveDetail />} />
<Route
    path="learning"
    element={<LearningDashboard />}
/>

<Route
    path="learning/materials"
    element={<LearningMaterials />}
/>
              </>

            )}


            {/* Trainer Course Portal */}

            {role === 'trainer' && (

              <>

                <Route
                  path="courses"
                  element={<TrainerCourses />}
                />

                <Route
                  path="courses/:id"
                  element={<TrainerCourseDetail />}
                />
                <Route
    path="learning"
    element={<LearningDashboard />}
/>

<Route
    path="learning/materials"
    element={<LearningMaterials />}
/>

<Route
    path="learning/materials/add"
    element={<LearningMaterialForm />}
/>

<Route
    path="learning/materials/:id/edit"
    element={<LearningMaterialForm />}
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

                if (
    [
        "dashboard",
        "learning",
        "presentations",
        "notifications",
        "announcements",
        "reports",
        "settings",
    ].includes(item.path)
) {
    return false
}

                if (
    role === "admin" &&
    [
        "students",
        "trainers",
        "courses",
        "attendance",
        "fees",
        "leaves",
    ].includes(item.path)
) {
    return false;
}

                if (
                  ['student', 'trainer'].includes(role) &&
                  ['profile', 'courses'].includes(item.path)
                ) {
                  return false
                }

                if (
    role === "student" &&
    ["attendance", "fees", "leaves"].includes(item.path)
) {
    return false;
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


      {/* Invalid URL Redirect */}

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

      <BrandingManager />

      <AppRoutes />

    </AuthProvider>

  );

}