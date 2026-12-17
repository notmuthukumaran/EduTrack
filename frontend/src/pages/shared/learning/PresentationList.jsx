import { useState } from "react";
import { Link } from "react-router-dom";
import { useQuery } from "@tanstack/react-query";
import { ArrowLeft, Plus, Eye } from "lucide-react";

import { useAuth } from "../../../hooks/useAuth";
import useDebounce from "../../../hooks/useDebounce";
import { getPresentations } from "../../../api/learning";

import PageHeader from "../../../components/common/PageHeader";
import LoadingState from "../../../components/common/LoadingState";
import ErrorState from "../../../components/common/ErrorState";
import Pagination from "../../../components/common/Pagination";

const inputClass =
    "w-full rounded-lg border border-slate-300 px-3 py-2";

const statusColors = {
    scheduled: "bg-blue-100 text-blue-700",
    rescheduled: "bg-amber-100 text-amber-700",
    completed: "bg-green-100 text-green-700",
    not_presented: "bg-red-100 text-red-700",
    cancelled: "bg-slate-100 text-slate-600",
};

export default function PresentationList() {

    const { user } = useAuth();

    const basePath = `/${user.role}/presentations`;

    const [search, setSearch] = useState("");
    const [course, setCourse] = useState("");
    const [status, setStatus] = useState("");
    const [page, setPage] = useState(1);

    const debouncedSearch = useDebounce(search, 400);

    const query = useQuery({

        queryKey: [
            "presentations",
            user.id,
            debouncedSearch,
            course,
            status,
            page,
        ],

        queryFn: () => getPresentations({
            search: debouncedSearch,
            course,
            status,
            page,
        }),

        placeholderData: (previous) => previous,
        staleTime: 0,

    });

    if (query.isPending) {
        return <LoadingState message="Loading presentations..." />;
    }

    if (query.isError) {
        return (
            <ErrorState
                title="Unable to load presentations"
                onRetry={() => query.refetch()}
            />
        );
    }

    const data = query.data;

    const cards = [
        ["Total", data.summary.total, "text-blue-600"],
        ["Scheduled", data.summary.scheduled, "text-indigo-600"],
        ["Rescheduled", data.summary.rescheduled, "text-amber-600"],
        ["Completed", data.summary.completed, "text-green-600"],
        ["Not Presented", data.summary.not_presented, "text-red-600"],
        ["Cancelled", data.summary.cancelled, "text-slate-600"],
        ["Overdue", data.summary.overdue, "text-red-600"],
    ];

    return (

        <div className="space-y-6">

            <Link
                to={`/${user.role}/learning`}
                className="inline-flex items-center gap-2 text-sm text-blue-600"
            >
                <ArrowLeft size={18} />
                Back to Learning Dashboard
            </Link>

            <PageHeader
                title="Presentations"
                description="Presentation schedules, submissions and evaluations."
            >

                {data.can_schedule && (

                    <Link
                        to={`${basePath}/schedule`}
                        className="inline-flex items-center gap-2 rounded-lg bg-blue-600 px-4 py-2 text-white"
                    >
                        <Plus size={18} />
                        Schedule Presentation
                    </Link>

                )}

            </PageHeader>

            <div className="grid grid-cols-2 gap-3 md:grid-cols-4 xl:grid-cols-7">

                {cards.map(([label, value, color]) => (

                    <div
                        key={label}
                        className="rounded-xl border bg-white p-4"
                    >
                        <p className="text-sm text-slate-500">
                            {label}
                        </p>

                        <p className={`mt-2 text-2xl font-bold ${color}`}>
                            {value}
                        </p>
                    </div>

                ))}

            </div>

            <div className="grid gap-3 rounded-xl border bg-white p-4 md:grid-cols-4">

                <input
                    type="search"
                    value={search}
                    placeholder="Search presentations..."
                    className={inputClass}
                    onChange={(event) => {
                        setSearch(event.target.value);
                        setPage(1);
                    }}
                />

                <select
                    value={course}
                    className={inputClass}
                    onChange={(event) => {
                        setCourse(event.target.value);
                        setPage(1);
                    }}
                >

                    <option value="">All Courses</option>

                    {data.courses.map((item) => (

                        <option key={item.id} value={item.id}>
                            {item.course_name}
                        </option>

                    ))}

                </select>

                <select
                    value={status}
                    className={inputClass}
                    onChange={(event) => {
                        setStatus(event.target.value);
                        setPage(1);
                    }}
                >

                    <option value="">All Statuses</option>

                    {data.status_choices.map((item) => (

                        <option key={item.value} value={item.value}>
                            {item.label}
                        </option>

                    ))}

                </select>

                <button
                    onClick={() => {
                        setSearch("");
                        setCourse("");
                        setStatus("");
                        setPage(1);
                    }}
                    className="rounded-lg bg-slate-100 px-4 py-2"
                >
                    Reset Filters
                </button>

            </div>

            <div className="overflow-x-auto rounded-xl border bg-white">

                <table className="w-full whitespace-nowrap text-left text-sm">

                    <thead className="bg-slate-50 text-slate-600">

                        <tr>
                            <th className="p-4">Presentation</th>

                            {user.role !== "student" && (
                                <th className="p-4">Student</th>
                            )}

                            <th className="p-4">Course</th>
                            <th className="p-4">Scheduled Date</th>
                            <th className="p-4">Duration</th>
                            <th className="p-4">Status</th>
                            <th className="p-4">Marks</th>
                            <th className="p-4">Action</th>
                        </tr>

                    </thead>

                    <tbody className="divide-y">

                        {data.results.map((item) => (

                            <tr key={item.id} className="hover:bg-slate-50">

                                <td className="p-4">

                                    <p className="font-medium">
                                        {item.title}
                                    </p>

                                    <p className="text-xs text-slate-500">
                                        {item.topic_name}
                                    </p>

                                </td>

                                {user.role !== "student" && (

                                    <td className="p-4">
                                        {item.student_name}

                                        <p className="text-xs text-slate-500">
                                            {item.student_code}
                                        </p>
                                    </td>

                                )}

                                <td className="p-4">
                                    {item.course_name}
                                </td>

                                <td className="p-4">

                                    {item.scheduled_date}

                                    {item.is_overdue && (
                                        <p className="text-xs text-red-600">
                                            Overdue
                                        </p>
                                    )}

                                </td>

                                <td className="p-4">
                                    {item.expected_duration} min
                                </td>

                                <td className="p-4">

                                    <span className={`rounded-full px-3 py-1 text-xs ${
                                        statusColors[item.status] ||
                                        "bg-slate-100"
                                    }`}>
                                        {item.status_display}
                                    </span>

                                </td>

                                <td className="p-4">
                                    {item.score == null
                                        ? "—"
                                        : `${item.score}/10`}
                                </td>

                                <td className="p-4">

                                    <Link
                                        to={`${basePath}/${item.id}`}
                                        className="inline-flex items-center gap-2 text-blue-600"
                                    >
                                        <Eye size={17} />
                                        View Details
                                    </Link>

                                </td>

                            </tr>

                        ))}

                        {!data.results.length && (

                            <tr>

                                <td
                                    colSpan={user.role === "student" ? 7 : 8}
                                    className="p-10 text-center text-slate-500"
                                >
                                    No presentations found.
                                </td>

                            </tr>

                        )}

                    </tbody>

                </table>

            </div>

            <Pagination
                page={page}
                count={data.count}
                pageSize={10}
                onPageChange={setPage}
                disabled={query.isFetching}
            />

        </div>

    );

}