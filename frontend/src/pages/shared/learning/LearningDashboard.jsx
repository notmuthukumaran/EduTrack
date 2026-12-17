import { Link } from "react-router-dom";
import { useQuery } from "@tanstack/react-query";

import {
    BookOpen,
    GraduationCap,
    ClipboardList,
    Presentation,
    ChartNoAxesCombined,
    ArrowRight,
    RefreshCw,
} from "lucide-react";

import {
    ResponsiveContainer,
    PieChart,
    Pie,
    Cell,
    Tooltip,
    Legend,
} from "recharts";

import { useAuth } from "../../../hooks/useAuth";

import {
    getLearningDashboard,
} from "../../../api/learning";

import PageHeader from "../../../components/common/PageHeader";
import LoadingState from "../../../components/common/LoadingState";
import ErrorState from "../../../components/common/ErrorState";


const COLORS = [
    "#16a34a",
    "#2563eb",
    "#f59e0b",
    "#9333ea",
    "#dc2626",
];


function LearningChart({ title, chart }) {

    const data = chart.labels.map((label, index) => ({
        name: label,
        value: chart.values[index],
    }));

    const hasData = data.some((item) => item.value > 0);

    return (

        <div className="min-w-0 rounded-xl border border-slate-200 bg-white p-5">

            <h2 className="mb-4 text-lg font-semibold">
                {title}
            </h2>

            {hasData ? (

                <ResponsiveContainer width="100%" height={280}>

                    <PieChart>

                        <Pie
                            data={data}
                            dataKey="value"
                            nameKey="name"
                            innerRadius={55}
                            outerRadius={90}
                            paddingAngle={3}
                        >

                            {data.map((item, index) => (

                                <Cell
                                    key={item.name}
                                    fill={COLORS[index % COLORS.length]}
                                />

                            ))}

                        </Pie>

                        <Tooltip />

                        <Legend />

                    </PieChart>

                </ResponsiveContainer>

            ) : (

                <div className="flex h-[280px] items-center justify-center text-slate-500">
                    No records available.
                </div>

            )}

        </div>

    );

}


export default function LearningDashboard() {

    const { user } = useAuth();

    const basePath = `/${user.role}/learning`;

    const query = useQuery({

        queryKey: ["learning-dashboard", user.id],

        queryFn: getLearningDashboard,

        staleTime: 0,

    });


    if (query.isPending) {

        return <LoadingState message="Loading learning dashboard..." />;

    }


    if (query.isError) {

        return (

            <ErrorState
                title="Unable to load learning dashboard"
                onRetry={() => query.refetch()}
            />

        );

    }


    const data = query.data.dashboard;


    const cards = [

        {
            title: "Courses",
            value: data.total_courses,
            icon: GraduationCap,
            color: "bg-blue-50 text-blue-600",
        },

        {
            title: "Learning Materials",
            value: data.total_materials,
            icon: BookOpen,
            color: "bg-purple-50 text-purple-600",
        },

        {
            title: "Overall Progress",
            value: `${data.overall_progress}%`,
            icon: ChartNoAxesCombined,
            color: "bg-green-50 text-green-600",
        },

        {
            title: "Practical Tasks",
            value: data.task_summary.total,
            icon: ClipboardList,
            color: "bg-amber-50 text-amber-600",
        },

        {
            title: "Presentations",
            value: data.presentation_summary.total,
            icon: Presentation,
            color: "bg-indigo-50 text-indigo-600",
        },

        {
            title: "Completed Tasks",
            value: data.task_summary.completed,
            icon: ClipboardList,
            color: "bg-green-50 text-green-600",
        },

        {
            title: "Average Task Score",
            value: data.average_task_score == null
                ? "—"
                : `${data.average_task_score}/10`,
            icon: GraduationCap,
            color: "bg-cyan-50 text-cyan-600",
        },

        {
            title: "Average Presentation Score",
            value: data.average_presentation_score == null
                ? "—"
                : `${data.average_presentation_score}/10`,
            icon: Presentation,
            color: "bg-rose-50 text-rose-600",
        },

    ];


    const modules = [

        {
            title: "Learning Materials",
            description: "Access course resources and study materials.",
            icon: BookOpen,
            path: `${basePath}/materials`,
        },

        {
            title: "Topic Progress",
            description: "Track course completion and topic-wise progress.",
            icon: ChartNoAxesCombined,
            path: `${basePath}/progress`,
        },

        {
            title: "Practical Tasks",
            description: "Manage assignments, submissions and feedback.",
            icon: ClipboardList,
            path: `${basePath}/tasks`,
        },

        {
            title: "Presentations",
            description: "Manage presentation schedules and evaluations.",
            icon: Presentation,
            path: `/${user.role}/presentations`,
        },

    ];


    return (

        <div className="space-y-6">

            <PageHeader
                title="Learning Dashboard"
                description="Monitor learning activities and academic performance."
            >

                <button
                    onClick={() => query.refetch()}
                    disabled={query.isFetching}
                    className="inline-flex items-center gap-2 rounded-lg border bg-white px-4 py-2"
                >

                    <RefreshCw
                        size={17}
                        className={query.isFetching ? "animate-spin" : ""}
                    />

                    Refresh

                </button>

            </PageHeader>
            {user.role === "admin" && (

    <div className="flex flex-wrap gap-3">

        <Link
            to="/admin/learning/analytics"
            className="inline-flex items-center gap-2 rounded-lg bg-blue-600 px-4 py-2 text-white"
        >

            <ChartNoAxesCombined size={18} />

            Learning Analytics

        </Link>

        <Link
            to="/admin/learning/audit-history"
            className="inline-flex items-center gap-2 rounded-lg border bg-white px-4 py-2"
        >

            View Audit History

        </Link>

    </div>

)}


            <div className="grid grid-cols-2 gap-4 lg:grid-cols-4">

                {cards.map((card) => (

                    <div
                        key={card.title}
                        className="rounded-xl border border-slate-200 bg-white p-5"
                    >

                        <div className={`mb-3 inline-flex rounded-lg p-3 ${card.color}`}>

                            <card.icon size={22} />

                        </div>

                        <p className="text-sm text-slate-500">
                            {card.title}
                        </p>

                        <p className="mt-2 text-2xl font-bold">
                            {card.value}
                        </p>

                    </div>

                ))}

            </div>


            <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-4">

                {modules.map((module) => (

                    <Link
                        key={module.title}
                        to={module.path}
                        className="rounded-xl border border-slate-200 bg-white p-5 transition hover:border-blue-400 hover:shadow-md"
                    >

                        <module.icon
                            size={28}
                            className="mb-4 text-blue-600"
                        />

                        <h2 className="font-semibold">
                            {module.title}
                        </h2>

                        <p className="mt-2 text-sm text-slate-500">
                            {module.description}
                        </p>

                        <div className="mt-4 flex items-center gap-2 text-sm font-medium text-blue-600">

                            Open Module

                            <ArrowRight size={16} />

                        </div>

                    </Link>

                ))}

            </div>


            <div className="grid gap-5 xl:grid-cols-3">

                <LearningChart
                    title="Topic Progress"
                    chart={data.progress_chart}
                />

                <LearningChart
                    title="Practical Tasks"
                    chart={data.task_chart}
                />

                <LearningChart
                    title="Presentations"
                    chart={data.presentation_chart}
                />

            </div>


            <div className="grid gap-5 lg:grid-cols-2">

                <div className="rounded-xl border border-slate-200 bg-white p-5">

                    <h2 className="mb-4 text-lg font-semibold">
                        Upcoming Presentations
                    </h2>

                    <div className="space-y-3">

                        {data.upcoming_presentations.map((item) => (

                            <Link
                                key={item.id}
                                to={`/${user.role}/presentations/${item.id}`}
                                className="block rounded-lg border p-3 hover:bg-slate-50"
                            >

                                <p className="font-medium">
                                    {item.title}
                                </p>

                                <p className="text-sm text-slate-500">
                                    {item.student_name} · {item.course_name}
                                </p>

                                <p className="mt-1 text-sm text-blue-600">
                                    {item.scheduled_date}
                                </p>

                            </Link>

                        ))}

                        {!data.upcoming_presentations.length && (

                            <p className="text-sm text-slate-500">
                                No upcoming presentations.
                            </p>

                        )}

                    </div>

                </div>


                <div className="rounded-xl border border-slate-200 bg-white p-5">

                    <h2 className="mb-4 text-lg font-semibold">
                        Pending Practical Tasks
                    </h2>

                    <div className="space-y-3">

                        {data.pending_tasks.map((item) => (

                            <Link
                                key={item.id}
                                to={`${basePath}/tasks/${item.id}`}
                                className="block rounded-lg border p-3 hover:bg-slate-50"
                            >

                                <p className="font-medium">
                                    {item.title}
                                </p>

                                <p className="text-sm text-slate-500">
                                    {item.student_name} · {item.course_name}
                                </p>

                                <p className="mt-1 text-sm text-amber-600">
                                    Due: {item.due_date}
                                </p>

                            </Link>

                        ))}

                        {!data.pending_tasks.length && (

                            <p className="text-sm text-slate-500">
                                No pending practical tasks.
                            </p>

                        )}

                    </div>

                </div>

            </div>

        </div>

    );

}