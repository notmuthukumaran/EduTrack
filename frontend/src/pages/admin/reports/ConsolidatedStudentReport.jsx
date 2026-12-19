import { useState } from "react";
import { Link, useParams } from "react-router-dom";
import { useQuery } from "@tanstack/react-query";
import { Download } from "lucide-react";
import { toast } from "sonner";

import {
    getConsolidatedStudentReport,
    exportStudentReport,
} from "../../../api/reports";

import PageHeader from "../../../components/common/PageHeader";
import LoadingState from "../../../components/common/LoadingState";
import ErrorState from "../../../components/common/ErrorState";

import {
    ReportSummary,
    ReportTable,
} from "./ReportComponents";

import { downloadFile } from "./reportUtils";


export default function ConsolidatedStudentReport() {

    const { id } = useParams();

    const [exporting, setExporting] = useState("");

    const query = useQuery({
        queryKey: ["consolidated-student-report", id],
        queryFn: () => getConsolidatedStudentReport(id),
    });


    async function handleExport(format) {

        setExporting(format);

        try {

            const blob = await exportStudentReport(id, format);

            downloadFile(blob, `student-report-${id}.${format}`);

            toast.success("Report downloaded successfully.");

        } catch {

            toast.error("Unable to download report.");

        } finally {

            setExporting("");

        }

    }


    if (query.isPending) {
        return <LoadingState message="Loading student report..." />;
    }

    if (query.isError) {
        return (
            <ErrorState
                title="Unable to load student report"
                onRetry={() => query.refetch()}
            />
        );
    }


    const data = query.data;

    const summary = {
        total_enrollments: data.total_enrollments,
        attendance_percentage: data.attendance_percentage,
        present_days: data.present_days,
        absent_days: data.absent_days,
        leave_days: data.leave_days,
        morning_sessions: data.morning_sessions,
        afternoon_sessions: data.afternoon_sessions,
        approved_leaves: data.approved_leaves,
        pending_leaves: data.pending_leaves,
        rejected_leaves: data.rejected_leaves,
        total_original_fee: data.total_original_fee,
        total_discount: data.total_discount,
        total_payable: data.total_payable,
        total_collected: data.total_collected,
        total_outstanding: data.total_outstanding,
        total_tasks: data.total_tasks,
        completed_tasks: data.completed_tasks,
        average_task_score: data.average_task_score,
        total_presentations: data.total_presentations,
        completed_presentations: data.completed_presentations,
        average_presentation_score: data.average_presentation_score,
    };


    const sections = [

        {
            title: "Course Enrollments",
            rows: data.enrollments,
            columns: [
                ["course.course_name", "Course"],
                ["enrollment_date", "Enrollment Date"],
                ["status", "Status"],
            ],
        },

        {
            title: "Recent Attendance",
            rows: data.recent_attendance,
            columns: [
                ["date", "Date"],
                ["status", "Status"],
                ["check_in", "Check In"],
                ["check_out", "Check Out"],
                ["morning_session", "Morning"],
                ["afternoon_session", "Afternoon"],
            ],
        },

        {
            title: "Leave History",
            rows: data.leaves,
            columns: [
                ["start_date", "From"],
                ["end_date", "To"],
                ["status", "Status"],
            ],
        },

        {
            title: "Fee Accounts",
            rows: data.fee_reports,
            columns: [
                ["course.course_name", "Course"],
                ["original_fee", "Original Fee", "money"],
                ["discount", "Discount", "money"],
                ["payable", "Payable", "money"],
                ["collected", "Collected", "money"],
                ["outstanding", "Outstanding", "money"],
            ],
        },

        {
            title: "Payment History",
            rows: data.payments,
            columns: [
                ["payment_date", "Date"],
                ["fee_account__enrollment__course__course_name", "Course"],
                ["amount", "Amount", "money"],
                ["payment_method", "Method"],
                ["status", "Status"],
            ],
        },

        {
            title: "Practical Tasks",
            rows: data.tasks,
            columns: [
                ["title", "Task"],
                ["enrollment__course__course_name", "Course"],
                ["due_date", "Due Date"],
                ["status", "Status"],
            ],
        },

        {
            title: "Presentations",
            rows: data.presentations,
            columns: [
                ["title", "Presentation"],
                ["enrollment__course__course_name", "Course"],
                ["scheduled_date", "Scheduled Date"],
                ["status", "Status"],
                ["score", "Score"],
                ["trainer_feedback", "Feedback"],
            ],
        },

    ];


    return (

        <div className="space-y-6">

            <PageHeader
                title="Consolidated Student Report"
                description="Complete student academic and financial history."
            >

                <Link
                    to="/admin/reports/students"
                    className="rounded-lg border bg-white px-4 py-2"
                >
                    Back to Students
                </Link>

            </PageHeader>


            <div className="rounded-xl border bg-white p-6">

                <h2 className="text-xl font-bold">
                    {data.student.name}
                </h2>

                <div className="mt-3 flex flex-wrap gap-5 text-sm text-slate-600">

                    <span>Student ID: {data.student.code}</span>

                    <span>Status: {data.student.status}</span>

                    <span>Report Date: {data.report_date}</span>

                </div>

                <div className="mt-5 flex flex-wrap gap-3">

                    {["csv", "pdf"].map((format) => (

                        <button
                            key={format}
                            disabled={!!exporting}
                            onClick={() => handleExport(format)}
                            className="inline-flex items-center gap-2 rounded-lg bg-blue-600 px-4 py-2 text-white disabled:opacity-50"
                        >

                            <Download size={18} />

                            {exporting === format
                                ? "Downloading..."
                                : `Export ${format.toUpperCase()}`}

                        </button>

                    ))}

                </div>

            </div>


            <ReportSummary summary={summary} />


            {sections.map((section) => (

                <section key={section.title} className="space-y-3">

                    <h2 className="text-lg font-semibold">
                        {section.title}
                    </h2>

                    <ReportTable
                        columns={section.columns}
                        rows={section.rows}
                    />

                </section>

            ))}


            <h2 className="text-lg font-semibold">
                Topic-wise Learning Progress
            </h2>


            {data.learning_reports.map((report) => (

                <div
                    key={report.enrollment.id}
                    className="space-y-4 rounded-xl border bg-white p-5"
                >

                    <div className="flex flex-wrap justify-between gap-2">

                        <h3 className="font-semibold">
                            {report.course.course_name}
                        </h3>

                        <span className="font-medium text-blue-600">
                            {report.progress_percentage}%
                        </span>

                    </div>

                    <div className="h-3 overflow-hidden rounded-full bg-slate-200">

                        <div
                            className="h-full rounded-full bg-blue-600"
                            style={{
                                width: `${Math.min(100, Math.max(0, report.progress_percentage))}%`,
                            }}
                        />

                    </div>

                    <p className="text-sm text-slate-500">

                        {report.completed_topics} of {report.total_topics} topics completed

                    </p>

                    <ReportTable
                        columns={[
                            ["topic_name", "Topic"],
                            ["status", "Status"],
                            ["remarks", "Trainer Remarks"],
                        ]}
                        rows={report.topic_details}
                    />

                </div>

            ))}

        </div>

    );

}