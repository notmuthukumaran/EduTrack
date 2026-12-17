import {
    getStudentPerformance,
    getAttendanceLeaveReport,
    getFinancialReport,
    getCoursePerformance,
    getTrainerPerformance,
    getConsolidatedStudents,
} from "../../../api/reports";


export const reportConfig = {

    "student-performance": {
        title: "Student Performance Report",
        fetch: getStudentPerformance,
        filters: ["course", "status", "progress_level"],
        statuses: ["active", "completed", "discontinued"],
        columns: [
            ["student.code", "Student ID"],
            ["student.name", "Student"],
            ["course.course_name", "Course"],
            ["enrollment.status", "Enrollment Status"],
            ["completed_topics", "Completed Topics"],
            ["total_topics", "Total Topics"],
            ["topic_percentage", "Topic Progress (%)"],
            ["completed_tasks", "Completed Tasks"],
            ["total_tasks", "Total Tasks"],
            ["average_task_score", "Average Task Score"],
            ["completed_presentations", "Completed Presentations"],
            ["total_presentations", "Total Presentations"],
            ["average_presentation_score", "Presentation Score"],
            ["overall_progress", "Overall Progress (%)"],
            ["progress_level", "Performance"],
        ],
    },

    "attendance-leave": {
        title: "Attendance and Leave Report",
        fetch: getAttendanceLeaveReport,
        filters: ["course", "year", "month"],
        columns: [
            ["student.code", "Student ID"],
            ["student.name", "Student"],
            ["present_days", "Present"],
            ["absent_days", "Absent"],
            ["recorded_leave_days", "Recorded Leave"],
            ["approved_leave_days", "Approved Leave Days"],
            ["pending_leaves", "Pending Leaves"],
            ["morning_sessions", "Morning Sessions"],
            ["afternoon_sessions", "Afternoon Sessions"],
            ["total_recorded_days", "Recorded Days"],
            ["attendance_percentage", "Attendance (%)"],
        ],
    },

    financial: {
        title: "Financial Report",
        fetch: getFinancialReport,
        filters: ["course", "year", "month", "payment_status"],
        columns: [
            ["student.code", "Student ID"],
            ["student.name", "Student"],
            ["course.course_name", "Course"],
            ["original_fee", "Original Fee", "money"],
            ["discount", "Discount", "money"],
            ["payable", "Payable", "money"],
            ["collected", "Collected", "money"],
            ["outstanding", "Outstanding", "money"],
            ["payment_status", "Payment Status"],
        ],
    },

    "course-performance": {
        title: "Course Performance Report",
        fetch: getCoursePerformance,
        filters: ["status"],
        statuses: ["active", "inactive"],
        columns: [
            ["course.course_code", "Course Code"],
            ["course.course_name", "Course"],
            ["course.status", "Status"],
            ["total_enrollments", "Enrollments"],
            ["active_enrollments", "Active"],
            ["completed_enrollments", "Completed"],
            ["discontinued_enrollments", "Discontinued"],
            ["active_trainers", "Trainers"],
            ["topic_progress", "Topic Progress (%)"],
            ["task_completion", "Task Completion (%)"],
            ["presentation_completion", "Presentation Completion (%)"],
            ["course_completion", "Course Completion (%)"],
        ],
    },

    "trainer-performance": {
        title: "Trainer Performance Report",
        fetch: getTrainerPerformance,
        filters: ["status"],
        statuses: ["active", "inactive"],
        columns: [
            ["trainer.code", "Trainer ID"],
            ["trainer.name", "Trainer"],
            ["trainer.status", "Status"],
            ["assigned_courses", "Assigned Courses"],
            ["assigned_students", "Students"],
            ["total_tasks_assigned", "Assigned Tasks"],
            ["completed_tasks", "Completed Tasks"],
            ["pending_reviews", "Pending Reviews"],
            ["total_reviews", "Reviews"],
            ["total_evaluations", "Evaluations"],
            ["average_presentation_score", "Average Presentation Score"],
            ["topic_updates", "Topic Updates"],
        ],
    },

    students: {
        title: "Consolidated Student Reports",
        fetch: getConsolidatedStudents,
        filters: ["status"],
        statuses: [
            "active",
            "inactive",
            "completed",
            "discontinued",
        ],
        columns: [
            ["student.code", "Student ID"],
            ["student.name", "Student Name"],
            ["student.status", "Status"],
        ],
    },

};