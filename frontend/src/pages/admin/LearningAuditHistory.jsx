import { useState } from "react";
import { Link } from "react-router-dom";
import { useQuery } from "@tanstack/react-query";

import {
    ArrowLeft,
    History,
    ChevronDown,
    ChevronUp,
} from "lucide-react";

import { useAuth } from "../../hooks/useAuth";
import useDebounce from "../../hooks/useDebounce";

import {
    getLearningAuditHistory,
} from "../../api/learning";

import PageHeader from "../../components/common/PageHeader";
import LoadingState from "../../components/common/LoadingState";
import ErrorState from "../../components/common/ErrorState";
import Pagination from "../../components/common/Pagination";


const inputClass =
    "w-full rounded-lg border border-slate-300 px-3 py-2";


function formatLabel(value) {

    return String(value || "")
        .replaceAll("_", " ")
        .replace(/\b\w/g, (letter) => letter.toUpperCase());

}


function formatValue(value) {

    if (value === null || value === undefined || value === "") {

        return "—";

    }

    if (typeof value === "boolean") {

        return value ? "Yes" : "No";

    }

    if (typeof value === "object") {

        return JSON.stringify(value, null, 2);

    }

    return String(value);

}


function AuditChanges({ previous, updated }) {

    const before = previous || {};
    const after = updated || {};

    const keys = [

        ...new Set([
            ...Object.keys(before),
            ...Object.keys(after),
        ]),

    ];

    const changes = keys.filter(

        (key) => JSON.stringify(before[key]) !==
            JSON.stringify(after[key])

    );


    if (!changes.length) {

        return (

            <p className="text-sm text-slate-500">
                No changed field values recorded.
            </p>

        );

    }


    return (

        <div className="overflow-x-auto rounded-lg border">

            <table className="w-full text-left text-sm">

                <thead className="bg-slate-50">

                    <tr>
                        <th className="p-3">Field</th>
                        <th className="p-3">Previous Value</th>
                        <th className="p-3">Updated Value</th>
                    </tr>

                </thead>

                <tbody className="divide-y">

                    {changes.map((key) => (

                        <tr key={key}>

                            <td className="p-3 font-medium">
                                {formatLabel(key)}
                            </td>

                            <td className="max-w-xs whitespace-pre-wrap break-all bg-red-50/50 p-3 text-red-700">
                                {formatValue(before[key])}
                            </td>

                            <td className="max-w-xs whitespace-pre-wrap break-all bg-green-50/50 p-3 text-green-700">
                                {formatValue(after[key])}
                            </td>

                        </tr>

                    ))}

                </tbody>

            </table>

        </div>

    );

}


export default function LearningAuditHistory() {

    const { user } = useAuth();

    const [search, setSearch] = useState("");
    const [module, setModule] = useState("");
    const [action, setAction] = useState("");
    const [page, setPage] = useState(1);
    const [expandedId, setExpandedId] = useState(null);

    const debouncedSearch = useDebounce(search, 400);


    const query = useQuery({

        queryKey: [
            "learning-audit",
            user.id,
            debouncedSearch,
            module,
            action,
            page,
        ],

        queryFn: () => getLearningAuditHistory({

            search: debouncedSearch,
            module,
            action,
            page,

        }),

        placeholderData: (previous) => previous,

        staleTime: 0,

    });


    if (query.isPending) {

        return <LoadingState message="Loading learning audit history..." />;

    }


    if (query.isError) {

        return (

            <ErrorState
                title="Unable to load audit history"
                onRetry={() => query.refetch()}
            />

        );

    }


    const data = query.data;


    return (

        <div className="space-y-6">

            <Link
                to="/admin/learning/analytics"
                className="inline-flex items-center gap-2 text-sm text-blue-600"
            >

                <ArrowLeft size={18} />

                Back to Learning Analytics

            </Link>


            <PageHeader
                title="Learning Audit History"
                description="Track learning activities and changes made by users."
            />


            <div className="rounded-xl border bg-white p-5">

                <p className="text-sm text-slate-500">
                    Total Matching Audit Records
                </p>

                <p className="mt-2 text-3xl font-bold text-blue-600">
                    {data.count}
                </p>

            </div>


            {/* Filters */}

            <div className="grid gap-3 rounded-xl border bg-white p-4 md:grid-cols-4">

                <input
                    type="search"
                    value={search}
                    placeholder="Search audit history..."
                    className={inputClass}
                    onChange={(event) => {

                        setSearch(event.target.value);
                        setPage(1);

                    }}
                />

                <select
                    value={module}
                    className={inputClass}
                    onChange={(event) => {

                        setModule(event.target.value);
                        setPage(1);

                    }}
                >

                    <option value="">All Modules</option>

                    {data.modules.map((item) => (

                        <option key={item.value} value={item.value}>
                            {item.label}
                        </option>

                    ))}

                </select>


                <select
                    value={action}
                    className={inputClass}
                    onChange={(event) => {

                        setAction(event.target.value);
                        setPage(1);

                    }}
                >

                    <option value="">All Actions</option>

                    {data.actions.map((item) => (

                        <option key={item} value={item}>
                            {formatLabel(item)}
                        </option>

                    ))}

                </select>


                <button
                    onClick={() => {

                        setSearch("");
                        setModule("");
                        setAction("");
                        setPage(1);
                        setExpandedId(null);

                    }}
                    className="rounded-lg bg-slate-100 px-4 py-2"
                >

                    Reset Filters

                </button>

            </div>


            {/* Audit Records */}

            <div className="space-y-4">

                {data.results.map((log) => {

                    const expanded = expandedId === log.id;

                    const enrollment = log.enrollment_details;

                    return (

                        <div
                            key={log.id}
                            className="rounded-xl border bg-white p-5"
                        >

                            <div className="flex flex-wrap items-start justify-between gap-4">

                                <div className="flex items-start gap-3">

                                    <div className="rounded-lg bg-blue-50 p-3 text-blue-600">

                                        <History size={22} />

                                    </div>

                                    <div>

                                        <h2 className="font-semibold">

                                            {formatLabel(log.action)}

                                        </h2>

                                        <p className="mt-1 text-sm text-slate-500">

                                            {log.module_display}
                                            {" · "}
                                            Record #{log.object_id}

                                        </p>

                                        <p className="mt-1 text-sm text-slate-500">

                                            Performed by: {log.performed_by_name || "—"}

                                        </p>

                                        <p className="mt-1 text-xs text-slate-500">

                                            {new Date(log.created_at).toLocaleString("en-IN")}

                                        </p>

                                    </div>

                                </div>


                                <button
                                    onClick={() =>
                                        setExpandedId(
                                            expanded ? null : log.id
                                        )
                                    }
                                    className="inline-flex items-center gap-2 rounded-lg border px-3 py-2 text-sm text-blue-600"
                                >

                                    {expanded
                                        ? <ChevronUp size={17} />
                                        : <ChevronDown size={17} />}

                                    {expanded
                                        ? "Hide Changes"
                                        : "View Changes"}

                                </button>

                            </div>


                            {enrollment && (

                                <div className="mt-4 rounded-lg bg-slate-50 p-3 text-sm">

                                    <p>

                                        Student: {enrollment.student_name}
                                        {" "}
                                        ({enrollment.student_code})

                                    </p>

                                    <p className="mt-1">

                                        Course: {enrollment.course_name}

                                    </p>

                                </div>

                            )}


                            {log.remarks && (

                                <p className="mt-4 whitespace-pre-wrap break-words text-sm text-slate-600">

                                    {log.remarks}

                                </p>

                            )}


                            {expanded && (

                                <div className="mt-5 border-t pt-5">

                                    <h3 className="mb-3 font-semibold">

                                        Recorded Changes

                                    </h3>

                                    <AuditChanges
                                        previous={log.previous_data}
                                        updated={log.updated_data}
                                    />

                                </div>

                            )}

                        </div>

                    );

                })}


                {!data.results.length && (

                    <div className="rounded-xl border bg-white p-10 text-center text-slate-500">

                        No audit records found.

                    </div>

                )}

            </div>


            <Pagination
                page={page}
                count={data.count}
                pageSize={10}
                onPageChange={(value) => {

                    setPage(value);
                    setExpandedId(null);

                }}
                disabled={query.isFetching}
            />

        </div>

    );

}