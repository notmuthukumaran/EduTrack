import { useState } from "react";
import { Link } from "react-router-dom";
import { useQuery } from "@tanstack/react-query";

import {
    ArrowLeft,
    Download,
    History,
} from "lucide-react";

import {
    ResponsiveContainer,
    BarChart,
    Bar,
    XAxis,
    YAxis,
    CartesianGrid,
    Tooltip,
    PieChart,
    Pie,
    Cell,
    Legend,
} from "recharts";

import { toast } from "sonner";

import { useAuth } from "../../hooks/useAuth";
import useDebounce from "../../hooks/useDebounce";

import {
    getLearningAnalytics,
    exportLearningAnalytics,
} from "../../api/learning";

import PageHeader from "../../components/common/PageHeader";
import LoadingState from "../../components/common/LoadingState";
import ErrorState from "../../components/common/ErrorState";


const inputClass =
    "w-full rounded-lg border border-slate-300 px-3 py-2";

const tableClass =
    "w-full whitespace-nowrap text-left text-sm";


function Progress({ value }) {

    return (

        <div className="min-w-28">

            <p className="mb-1 font-medium text-green-600">
                {value}%
            </p>

            <div className="h-2 overflow-hidden rounded-full bg-slate-100">

                <div
                    className="h-full rounded-full bg-green-500"
                    style={{ width: `${value}%` }}
                />

            </div>

        </div>

    );

}


export default function LearningAnalytics() {

    const { user } = useAuth();

    const [search, setSearch] = useState("");
    const [course, setCourse] = useState("");
    const [exporting, setExporting] = useState(false);

    const debouncedSearch = useDebounce(search, 400);

    const query = useQuery({

        queryKey: [
            "learning-analytics",
            user.id,
            debouncedSearch,
            course,
        ],

        queryFn: () => getLearningAnalytics({
            search: debouncedSearch,
            course,
        }),

        placeholderData: (previous) => previous,

        staleTime: 0,

    });


    const handleExport = async () => {

        setExporting(true);

        try {

            const filters = query.data.filters;

            const blob = await exportLearningAnalytics({

                search: filters.search,

                course: filters.course || "",

            });

            const url = URL.createObjectURL(blob);

            const link = document.createElement("a");

            link.href = url;

            link.download =
                `learning_report_${query.data.today}.csv`;

            document.body.appendChild(link);

            link.click();

            link.remove();

            setTimeout(() => URL.revokeObjectURL(url), 1000);

            toast.success("Learning report downloaded.");

        } catch {

            toast.error("Unable to export learning report.");

        } finally {

            setExporting(false);

        }

    };


    if (query.isPending) {

        return <LoadingState message="Loading learning analytics..." />;

    }


    if (query.isError) {

        return (

            <ErrorState
                title="Unable to load learning analytics"
                onRetry={() => query.refetch()}
            />

        );

    }


    const data = query.data;

    const analytics = data.analytics;

    const cards = [

        ["Total Students", analytics.total_students],
        ["Total Enrollments", analytics.total_enrollments],
        ["Total Courses", analytics.total_courses],
        ["Total Topics", analytics.total_topics],
        ["Completed Topics", analytics.completed_topics],
        ["Overall Progress", `${analytics.overall_progress}%`],

    ];


    const courseChart = analytics.course_report.map(
        (item) => ({

            name: item.course_name,

            progress: item.progress_percentage,

        })
    );


    const progressChart = [

        {
            name: "Completed",
            value: analytics.completed_topics,
        },

        {
            name: "Remaining",
            value: analytics.total_topics -
                analytics.completed_topics,
        },

    ];


    return (

        <div className="space-y-6">

            <Link
                to="/admin/learning"
                className="inline-flex items-center gap-2 text-sm text-blue-600"
            >
                <ArrowLeft size={18} />
                Back to Learning Dashboard
            </Link>


            <PageHeader
                title="Learning Analytics"
                description="Monitor student performance and course completion."
            >

                <div className="flex flex-wrap gap-2">

                    <Link
                        to="/admin/learning/audit-history"
                        className="inline-flex items-center gap-2 rounded-lg border bg-white px-4 py-2"
                    >
                        <History size={18} />
                        Audit History
                    </Link>

                    <button
                        onClick={handleExport}
                        disabled={
                            exporting ||
                            query.isFetching ||
                            search !== debouncedSearch
                        }
                        className="inline-flex items-center gap-2 rounded-lg bg-green-600 px-4 py-2 text-white disabled:opacity-50"
                    >

                        <Download size={18} />

                        {exporting
                            ? "Exporting..."
                            : "Export CSV"}

                    </button>

                </div>

            </PageHeader>


            {/* Filters */}

            <div className="grid gap-3 rounded-xl border bg-white p-4 md:grid-cols-3">

                <input
                    type="search"
                    value={search}
                    placeholder="Search student..."
                    className={inputClass}
                    onChange={(event) =>
                        setSearch(event.target.value)
                    }
                />

                <select
                    value={course}
                    className={inputClass}
                    onChange={(event) =>
                        setCourse(event.target.value)
                    }
                >

                    <option value="">All Courses</option>

                    {data.courses.map((item) => (

                        <option key={item.id} value={item.id}>
                            {item.course_name}
                        </option>

                    ))}

                </select>

                <button
                    onClick={() => {
                        setSearch("");
                        setCourse("");
                    }}
                    className="rounded-lg bg-slate-100 px-4 py-2"
                >
                    Reset Filters
                </button>

            </div>


            {/* Summary Cards */}

            <div className="grid grid-cols-2 gap-4 md:grid-cols-3 xl:grid-cols-6">

                {cards.map(([label, value]) => (

                    <div
                        key={label}
                        className="rounded-xl border bg-white p-5"
                    >

                        <p className="text-sm text-slate-500">
                            {label}
                        </p>

                        <p className="mt-2 text-2xl font-bold text-blue-600">
                            {value}
                        </p>

                    </div>

                ))}

            </div>


            {/* Charts */}

            <div className="grid gap-5 lg:grid-cols-2">

                <div className="min-w-0 rounded-xl border bg-white p-5">

                    <h2 className="mb-5 text-lg font-semibold">
                        Course Completion
                    </h2>

                    {courseChart.length ? (

                        <ResponsiveContainer width="100%" height={300}>

                            <BarChart data={courseChart}>

                                <CartesianGrid strokeDasharray="3 3" />

                                <XAxis dataKey="name" />

                                <YAxis domain={[0, 100]} />

                                <Tooltip
                                    formatter={(value) => [
                                        `${value}%`,
                                        "Progress",
                                    ]}
                                />

                                <Bar
                                    dataKey="progress"
                                    fill="#2563eb"
                                    radius={[5, 5, 0, 0]}
                                />

                            </BarChart>

                        </ResponsiveContainer>

                    ) : (

                        <p className="py-20 text-center text-slate-500">
                            No course records available.
                        </p>

                    )}

                </div>


                <div className="min-w-0 rounded-xl border bg-white p-5">

                    <h2 className="mb-5 text-lg font-semibold">
                        Overall Topic Completion
                    </h2>

                    {analytics.total_topics > 0 ? (

                        <ResponsiveContainer width="100%" height={300}>

                            <PieChart>

                                <Pie
                                    data={progressChart}
                                    dataKey="value"
                                    nameKey="name"
                                    innerRadius={65}
                                    outerRadius={100}
                                >

                                    <Cell fill="#16a34a" />
                                    <Cell fill="#cbd5e1" />

                                </Pie>

                                <Tooltip />
                                <Legend />

                            </PieChart>

                        </ResponsiveContainer>

                    ) : (

                        <p className="py-20 text-center text-slate-500">
                            No topics available.
                        </p>

                    )}

                </div>

            </div>


            {/* Student Performance Report */}

            <div className="overflow-hidden rounded-xl border bg-white">

                <h2 className="border-b p-5 text-lg font-semibold">
                    Student Performance Report
                </h2>

                <div className="overflow-x-auto">

                    <table className={tableClass}>

                        <thead className="bg-slate-50">

                            <tr>

                                {[
                                    "Student",
                                    "Course",
                                    "Topics",
                                    "Progress",
                                    "Tasks",
                                    "Presentations",
                                    "Avg. Task Marks",
                                    "Avg. Presentation Marks",
                                ].map((label) => (

                                    <th key={label} className="p-4">
                                        {label}
                                    </th>

                                ))}

                            </tr>

                        </thead>

                        <tbody className="divide-y">

                            {analytics.student_report.map((row) => (

                                <tr
                                    key={row.enrollment_id}
                                    className="hover:bg-slate-50"
                                >

                                    <td className="p-4">

                                        <Link
                                            to={`/admin/learning/progress/${row.enrollment_id}`}
                                            className="font-medium text-blue-600"
                                        >
                                            {row.student_name}
                                        </Link>

                                        <p className="text-xs text-slate-500">
                                            {row.student_id}
                                        </p>

                                    </td>

                                    <td className="p-4">
                                        {row.course_name}
                                    </td>

                                    <td className="p-4">
                                        {row.completed_topics}/{row.total_topics}
                                    </td>

                                    <td className="p-4">

                                        <Progress
                                            value={row.progress_percentage}
                                        />

                                    </td>

                                    <td className="p-4">
                                        {row.completed_tasks}/{row.total_tasks}
                                    </td>

                                    <td className="p-4">
                                        {row.completed_presentations}/{row.total_presentations}
                                    </td>

                                    <td className="p-4">
                                        {row.task_average == null
                                            ? "—"
                                            : `${row.task_average}/10`}
                                    </td>

                                    <td className="p-4">
                                        {row.presentation_average == null
                                            ? "—"
                                            : `${row.presentation_average}/10`}
                                    </td>

                                </tr>

                            ))}

                            {!analytics.student_report.length && (

                                <tr>

                                    <td
                                        colSpan={8}
                                        className="p-10 text-center text-slate-500"
                                    >
                                        No student records found.
                                    </td>

                                </tr>

                            )}

                        </tbody>

                    </table>

                </div>

            </div>


            {/* Course Performance Report */}

            <div className="overflow-hidden rounded-xl border bg-white">

                <h2 className="border-b p-5 text-lg font-semibold">
                    Course Performance Report
                </h2>

                <div className="overflow-x-auto">

                    <table className={tableClass}>

                        <thead className="bg-slate-50">

                            <tr>

                                {[
                                    "Course",
                                    "Students",
                                    "Topics",
                                    "Progress",
                                    "Tasks",
                                    "Presentations",
                                ].map((label) => (

                                    <th key={label} className="p-4">
                                        {label}
                                    </th>

                                ))}

                            </tr>

                        </thead>

                        <tbody className="divide-y">

                            {analytics.course_report.map((row, index) => (

                                <tr key={index}>

                                    <td className="p-4 font-medium">
                                        {row.course_name}
                                    </td>

                                    <td className="p-4">
                                        {row.students}
                                    </td>

                                    <td className="p-4">
                                        {row.completed_topics}/{row.total_topics}
                                    </td>

                                    <td className="p-4">

                                        <Progress
                                            value={row.progress_percentage}
                                        />

                                    </td>

                                    <td className="p-4">
                                        {row.completed_tasks}/{row.total_tasks}
                                    </td>

                                    <td className="p-4">
                                        {row.completed_presentations}/{row.total_presentations}
                                    </td>

                                </tr>

                            ))}

                            {!analytics.course_report.length && (

                                <tr>

                                    <td
                                        colSpan={6}
                                        className="p-10 text-center text-slate-500"
                                    >
                                        No course records found.
                                    </td>

                                </tr>

                            )}

                        </tbody>

                    </table>

                </div>

            </div>

            <p className="text-xs text-slate-500">
                Progress is calculated from completed topics across
                enrollments. Average marks include only scored,
                accepted tasks and scored, completed presentations.
            </p>

        </div>

    );

}