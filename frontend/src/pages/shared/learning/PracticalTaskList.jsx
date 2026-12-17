import { useState } from "react";
import { Link } from "react-router-dom";
import { useQuery } from "@tanstack/react-query";
import { ArrowLeft, Plus, Eye, RefreshCw } from "lucide-react";

import { useAuth } from "../../../hooks/useAuth";
import useDebounce from "../../../hooks/useDebounce";

import { getPracticalTasks } from "../../../api/learning";

import PageHeader from "../../../components/common/PageHeader";
import LoadingState from "../../../components/common/LoadingState";
import ErrorState from "../../../components/common/ErrorState";
import Pagination from "../../../components/common/Pagination";


const inputClass =
    "w-full rounded-lg border border-slate-300 px-3 py-2";

const statusColors = {
    assigned: "bg-blue-100 text-blue-700",
    submitted: "bg-purple-100 text-purple-700",
    revision_required: "bg-amber-100 text-amber-700",
    completed: "bg-green-100 text-green-700",
};


export default function PracticalTaskList() {

    const { user } = useAuth();

    const basePath = `/${user.role}/learning`;

    const [search, setSearch] = useState("");
    const [course, setCourse] = useState("");
    const [status, setStatus] = useState("");
    const [page, setPage] = useState(1);

    const debouncedSearch = useDebounce(search, 400);

    const query = useQuery({

        queryKey: [
            "practical-tasks",
            user.id,
            debouncedSearch,
            course,
            status,
            page,
        ],

        queryFn: () => getPracticalTasks({
            search: debouncedSearch,
            course,
            status,
            page,
        }),

        placeholderData: (previous) => previous,

        staleTime: 0,

    });


    if (query.isPending) {
        return <LoadingState message="Loading practical tasks..." />;
    }

    if (query.isError) {
        return (
            <ErrorState
                title="Unable to load practical tasks"
                onRetry={() => query.refetch()}
            />
        );
    }


    const data = query.data;

    const cards = [
        ["Total Tasks", data.summary.total, "text-blue-600"],
        ["Assigned", data.summary.assigned, "text-indigo-600"],
        ["Submitted", data.summary.submitted, "text-purple-600"],
        ["Revision Required", data.summary.revision_required, "text-amber-600"],
        ["Completed", data.summary.completed, "text-green-600"],
        ["Overdue", data.summary.overdue, "text-red-600"],
    ];


    return (

        <div className="space-y-6">

            <Link
                to={basePath}
                className="inline-flex items-center gap-2 text-sm text-blue-600"
            >
                <ArrowLeft size={18} />
                Back to Learning Dashboard
            </Link>


            <PageHeader
                title="Practical Tasks"
                description="Manage practical assignments, submissions and evaluations."
            >

                <div className="flex flex-wrap gap-2">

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

                    {data.can_assign && (

                        <Link
                            to={`${basePath}/tasks/assign`}
                            className="inline-flex items-center gap-2 rounded-lg bg-blue-600 px-4 py-2 text-white"
                        >
                            <Plus size={18} />
                            Assign Task
                        </Link>

                    )}

                </div>

            </PageHeader>


            {/* Summary Cards */}

            <div className="grid grid-cols-2 gap-4 md:grid-cols-3 xl:grid-cols-6">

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


            {/* Filters */}

            <div className="grid gap-3 rounded-xl border bg-white p-4 md:grid-cols-4">

                <input
                    type="search"
                    value={search}
                    placeholder="Search tasks..."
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


            {/* Task Table */}

            <div className="overflow-x-auto rounded-xl border bg-white">

                <table className="w-full whitespace-nowrap text-left text-sm">

                    <thead className="bg-slate-50 text-slate-600">

                        <tr>

                            <th className="p-4">Task</th>

                            {user.role !== "student" && (
                                <th className="p-4">Student</th>
                            )}

                            <th className="p-4">Course</th>
                            <th className="p-4">Due Date</th>
                            <th className="p-4">Status</th>
                            <th className="p-4">Action</th>

                        </tr>

                    </thead>


                    <tbody className="divide-y">

                        {data.results.map((task) => (

                            <tr key={task.id} className="hover:bg-slate-50">

                                <td className="p-4">

                                    <p className="font-medium">
                                        {task.title}
                                    </p>

                                    <p className="mt-1 text-xs text-slate-500">
                                        {task.topic_name}
                                    </p>

                                </td>


                                {user.role !== "student" && (

                                    <td className="p-4">

                                        <p>{task.student_name}</p>

                                        <p className="text-xs text-slate-500">
                                            {task.student_code}
                                        </p>

                                    </td>

                                )}


                                <td className="p-4">
                                    {task.course_name}
                                </td>


                                <td className="p-4">

                                    <p>{task.due_date}</p>

                                    {task.is_overdue && (
                                        <p className="text-xs font-medium text-red-600">
                                            Overdue
                                        </p>
                                    )}

                                </td>


                                <td className="p-4">

                                    <span className={`rounded-full px-3 py-1 text-xs font-medium ${
                                        statusColors[task.status] ||
                                        "bg-slate-100 text-slate-600"
                                    }`}>

                                        {task.status_display}

                                    </span>

                                </td>


                                <td className="p-4">

                                    <Link
                                        to={`${basePath}/tasks/${task.id}`}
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
                                    colSpan={user.role === "student" ? 5 : 6}
                                    className="p-12 text-center text-slate-500"
                                >
                                    No practical tasks found.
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