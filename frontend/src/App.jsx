import { lazy, Suspense } from "react";
import {
  Routes,
  Route,
  Navigate,
} from 'react-router-dom'

import BrandingManager from "./components/common/BrandingManager";

import { AuthProvider } from './context/AuthContext'
import { useAuth } from './hooks/useAuth'
import ChangePassword from './pages/shared/ChangePassword'
import ProtectedRoute from './routes/ProtectedRoute'
import DashboardLayout from './layouts/DashboardLayout'

// Student Management

// Trainer Management

// Course Management

// Student Course Portal

// Trainer Course Portal

// Student Attendance

// Personal Profile

// Common Components

import LoadingScreen from './components/LoadingScreen'

import { navigation } from './utils/navigation'

// Route-based lazy loading
const LeaveAnalytics = lazy(() => import("./pages/admin/LeaveAnalytics"));
const PasswordAuditHistory = lazy(() => import("./pages/admin/PasswordAuditHistory"));

const ResetPassword = lazy(() => import("./pages/admin/ResetPassword"));
const AnnouncementList = lazy(() => import("./pages/shared/AnnouncementList"));
const AnnouncementDetail = lazy(() => import("./pages/shared/AnnouncementDetail"));
const AnnouncementForm = lazy(() => import("./pages/admin/AnnouncementForm"));
const LearningDashboard = lazy(() => import("./pages/shared/learning/LearningDashboard"));
const PracticalTaskList = lazy(() => import("./pages/shared/learning/PracticalTaskList"));
const PresentationList = lazy(() => import("./pages/shared/learning/PresentationList"));
const LearningAnalytics = lazy(() => import("./pages/admin/LearningAnalytics"));
const NotificationList = lazy(() => import("./pages/shared/NotificationList"));
const LearningAuditHistory = lazy(() => import("./pages/admin/LearningAuditHistory"));
const PresentationForm = lazy(() => import("./pages/shared/learning/PresentationForm"));
const ReportsDashboard = lazy(() => import("./pages/admin/reports/ReportsDashboard"));
const InstituteSettings = lazy(() => import("./pages/admin/settings/InstituteSettings"));
const ReportPage = lazy(() => import("./pages/admin/reports/ReportPage"));
const ConsolidatedStudentReport = lazy(() => import("./pages/admin/reports/ConsolidatedStudentReport"));
const PresentationDetail = lazy(() => import("./pages/shared/learning/PresentationDetail"));
const PracticalTaskForm = lazy(() => import("./pages/shared/learning/PracticalTaskForm"));
const PracticalTaskDetail = lazy(() => import("./pages/shared/learning/PracticalTaskDetail"));
const LearningMaterials = lazy(() => import("./pages/shared/learning/LearningMaterials"));
const LearningProgress = lazy(() => import("./pages/shared/learning/LearningProgress"));
const LearningProgressDetail = lazy(() => import("./pages/shared/learning/LearningProgressDetail"));
const LearningMaterialForm = lazy(() => import("./pages/shared/learning/LearningMaterialForm"));
const AttendanceList = lazy(() => import("./pages/admin/AttendanceList"));
const FeeList = lazy(() => import("./pages/admin/FeeList"));
const LeaveList = lazy(() => import("./pages/shared/LeaveList"));
const LeaveDetail = lazy(() => import("./pages/shared/LeaveDetail"));
const FeeInstallments = lazy(() => import("./pages/admin/FeeInstallments"));
const FeeForm = lazy(() => import("./pages/admin/FeeForm"));
const StudentFees = lazy(() => import("./pages/student/StudentFees"));
const StudentFeeDetail = lazy(() => import("./pages/student/StudentFeeDetail"));
const FeePaymentForm = lazy(() => import("./pages/admin/FeePaymentForm"));
const FeePaymentHistory = lazy(() => import("./pages/admin/FeePaymentHistory"));
const FeePaymentCancellation = lazy(() => import("./pages/admin/FeePaymentCancellation"));
const FeeReceipt = lazy(() => import("./pages/shared/FeeReceipt"));
const FeeAuditHistory = lazy(() => import("./pages/admin/FeeAuditHistory"));
const FeeAnalytics = lazy(() => import("./pages/admin/FeeAnalytics"));
const PendingFees = lazy(() => import("./pages/admin/PendingFees"));
const FeeInstallmentTracking = lazy(() => import("./pages/admin/FeeInstallmentTracking"));
const FeeDetail = lazy(() => import("./pages/admin/FeeDetail"));
const AttendanceAnalytics = lazy(() => import("./pages/admin/AttendanceAnalytics"));
const AttendanceForm = lazy(() => import("./pages/admin/AttendanceForm"));
const AttendanceCorrections = lazy(() => import("./pages/admin/AttendanceCorrections"));
const Login = lazy(() => import("./pages/auth/Login"));
const Dashboard = lazy(() => import("./pages/Dashboard"));
const ComingSoon = lazy(() => import("./pages/ComingSoon"));
const AttendanceQR = lazy(() => import("./pages/admin/AttendanceQR"));
const StudentAttendanceHistory = lazy(() => import("./pages/student/StudentAttendanceHistory"));
const StudentList = lazy(() => import("./pages/admin/StudentList"));
const StudentForm = lazy(() => import("./pages/admin/StudentForm"));
const StudentDetail = lazy(() => import("./pages/admin/StudentDetail"));
const TrainerList = lazy(() => import("./pages/admin/TrainerList"));
const TrainerForm = lazy(() => import("./pages/admin/TrainerForm"));
const TrainerDetail = lazy(() => import("./pages/admin/TrainerDetail"));
const CourseList = lazy(() => import("./pages/admin/CourseList"));
const CourseForm = lazy(() => import("./pages/admin/CourseForm"));
const CourseDetail = lazy(() => import("./pages/admin/CourseDetail"));
const CourseTopics = lazy(() => import("./pages/admin/CourseTopics"));
const CourseTrainers = lazy(() => import("./pages/admin/CourseTrainers"));
const CourseEnrollments = lazy(() => import("./pages/admin/CourseEnrollments"));
const StudentCourses = lazy(() => import("./pages/student/StudentCourses"));
const StudentCourseDetail = lazy(() => import("./pages/student/StudentCourseDetail"));
const TrainerCourses = lazy(() => import("./pages/trainer/TrainerCourses"));
const TrainerCourseDetail = lazy(() => import("./pages/trainer/TrainerCourseDetail"));
const StudentAttendance = lazy(() => import("./pages/student/StudentAttendance"));
const PersonalProfile = lazy(() => import("./pages/shared/PersonalProfile"));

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
            <Route
  path="change-password"
  element={<ChangePassword />}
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
                <Route
  path="students/:id/reset-password"
  element={<ResetPassword role="student" />}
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
                <Route
  path="trainers/:id/reset-password"
  element={<ResetPassword role="trainer" />}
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
<Route
  path="password-audit"
  element={<PasswordAuditHistory />}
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

      <Suspense fallback={<LoadingScreen />}>
        <AppRoutes />
      </Suspense>

    </AuthProvider>

  );

}