import { Link } from "react-router-dom";
import { useQuery } from "@tanstack/react-query";

import {
    Users,
    GraduationCap,
    BookOpen,
    CalendarCheck,
    Wallet,
    ClipboardList,
    Presentation,
    BarChart3,
    ArrowRight,
    FileText,
} from "lucide-react";

import { getReportsDashboard } from "../../../api/reports";

import PageHeader from "../../../components/common/PageHeader";
import LoadingState from "../../../components/common/LoadingState";
import ErrorState from "../../../components/common/ErrorState";


const reports = [
    {
        title: "Student Performance",
        description: "Learning progress, tasks and presentation scores.",
        path: "student-performance",
        icon: GraduationCap,
    },
    {
        title: "Attendance and Leave",
        description: "Attendance percentage, sessions and leave records.",
        path: "attendance-leave",
        icon: CalendarCheck,
    },
    {
        title: "Financial Report",
        description: "Fee collections, discounts and outstanding balances.",
        path: "financial",
        icon: Wallet,
    },
    {
        title: "Course Performance",
        description: "Enrollments, course completion and learning progress.",
        path: "course-performance",
        icon: BookOpen,
    },
    {
        title: "Trainer Performance",
        description: "Trainer assignments, reviews and evaluations.",
        path: "trainer-performance",
        icon: Presentation,
    },
    {
        title: "Consolidated Student Report",
        description: "Complete academic, attendance and financial history.",
        path: "students",
        icon: FileText,
    },
];


export default function ReportsDashboard() {

    const query = useQuery({
        queryKey: ["reports-dashboard"],
        queryFn: getReportsDashboard,
    });

    if (query.isPending) {
        return <LoadingState message="Loading reports..." />;
    }

    if (query.isError) {
        return (
            <ErrorState
                title="Unable to load reports"
                onRetry={() => query.refetch()}
            />
        );
    }

    const data = query.data;

    const money = (value) =>
        Number(value || 0).toLocaleString("en-IN", {
            style: "currency",
            currency: "INR",
        });

    const stats = [
        ["Total Students", data.total_students, Users],
        ["Active Trainers", data.active_trainers, GraduationCap],
        ["Active Courses", data.active_courses, BookOpen],
        ["Present Today", data.present_today, CalendarCheck],
        ["Total Collected", money(data.total_collected), Wallet],
        ["Monthly Collection", money(data.monthly_collected), Wallet],
        ["Pending Leaves", data.pending_leaves, ClipboardList],
        ["Completed Tasks", data.completed_tasks, ClipboardList],
        ["Completed Presentations", data.completed_presentations, Presentation],
        ["Upcoming Presentations", data.upcoming_presentations, BarChart3],
    ];

    return (
        <div className="space-y-6">

            <PageHeader
                title="Reports and Analytics"
                description="Centralized institute performance and management reports."
            />

            <div className="grid grid-cols-2 gap-3 lg:grid-cols-5">

                {stats.map(([label, value, Icon]) => (
                    <div
                        key={label}
                        className="min-w-0 rounded-xl border bg-white p-4"
                    >
                        <Icon className="mb-3 text-blue-600" size={22} />

                        <p className="text-sm text-slate-500">
                            {label}
                        </p>

                        <p className="mt-2 break-words text-xl font-bold">
                            {value}
                        </p>
                    </div>
                ))}

            </div>

            <h2 className="text-lg font-semibold">
                Available Reports
            </h2>

            <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-3">

                {reports.map(({ title, description, path, icon: Icon }) => (

                    <Link
                        key={path}
                        to={`/admin/reports/${path}`}
                        className="rounded-xl border bg-white p-5 transition hover:border-blue-500 hover:shadow-md"
                    >

                        <div className="mb-4 inline-flex rounded-lg bg-blue-50 p-3 text-blue-600">
                            <Icon size={24} />
                        </div>

                        <h3 className="font-semibold">
                            {title}
                        </h3>

                        <p className="mt-2 text-sm text-slate-500">
                            {description}
                        </p>

                        <div className="mt-5 flex items-center gap-2 text-sm font-medium text-blue-600">
                            View Report
                            <ArrowRight size={16} />
                        </div>

                    </Link>

                ))}

            </div>

        </div>
    );
}