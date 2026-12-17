import { useState } from "react";
import { Link } from "react-router-dom";
import { useQuery } from "@tanstack/react-query";

import {
    ArrowLeft,
    Eye,
    RefreshCw,
} from "lucide-react";

import { useAuth } from "../../../hooks/useAuth";
import useDebounce from "../../../hooks/useDebounce";

import {
    getLearningProgress,
} from "../../../api/learning";

import PageHeader from "../../../components/common/PageHeader";
import LoadingState from "../../../components/common/LoadingState";
import ErrorState from "../../../components/common/ErrorState";
import Pagination from "../../../components/common/Pagination";


export default function LearningProgress() {

    const { user } = useAuth();

    const basePath = `/${user.role}/learning`;

    const [search, setSearch] = useState("");
    const [course, setCourse] = useState("");
    const [page, setPage] = useState(1);

    const debouncedSearch = useDebounce(search, 400);


    const query = useQuery({

        queryKey: [
            "learning-progress",
            user.id,
            debouncedSearch,
            course,
            page,
        ],

        queryFn: () => getLearningProgress({

            search: debouncedSearch,
            course,
            page,

        }),

        placeholderData: (previous) => previous,

        staleTime: 0,

    });


    if (query.isPending) {

        return <LoadingState message="Loading course progress..." />;

    }


    if (query.isError) {

        return (

            <ErrorState
                title="Unable to load course progress"
                onRetry={() => query.refetch()}
            />

        );

    }


    const data = query.data;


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
                title="Topic Progress"
                description="Track student learning and course completion."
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


            {/* Filters */}

            <div className="grid gap-4 rounded-xl border bg-white p-4 md:grid-cols-3">

                <input
                    type="search"
                    value={search}
                    placeholder={
                        user.role === "student"
                            ? "Search courses..."
                            : "Search student or course..."
                    }
                    onChange={(event) => {

                        setSearch(event.target.value);
                        setPage(1);

                    }}
                    className="rounded-lg border border-slate-300 px-4 py-2"
                />


                <select
                    value={course}
                    onChange={(event) => {

                        setCourse(event.target.value);
                        setPage(1);

                    }}
                    className="rounded-lg border border-slate-300 px-4 py-2"
                >

                    <option value="">All Courses</option>

                    {data.courses.map((item) => (

                        <option
                            key={item.id}
                            value={item.id}
                        >

                            {item.course_name}

                        </option>

                    ))}

                </select>


                <button
                    onClick={() => {

                        setSearch("");
                        setCourse("");
                        setPage(1);

                    }}
                    className="rounded-lg bg-slate-100 px-4 py-2"
                >

                    Reset Filters

                </button>

            </div>


            {/* Progress Cards */}

            <div className="grid gap-5 md:grid-cols-2 xl:grid-cols-3">

                {data.results.map((item) => (

                    <div
                        key={item.enrollment.id}
                        className="rounded-xl border border-slate-200 bg-white p-5"
                    >

                        <div className="mb-4">

                            <h2 className="text-lg font-semibold">

                                {item.enrollment.course_name}

                            </h2>


                            {user.role !== "student" && (

                                <>

                                    <p className="mt-1 font-medium text-slate-700">

                                        {item.enrollment.student_name}

                                    </p>

                                    <p className="text-sm text-slate-500">

                                        {item.enrollment.student_code}

                                    </p>

                                </>

                            )}

                        </div>


                        <div className="mb-2 flex items-center justify-between">

                            <span className="text-sm text-slate-500">

                                Course Completion

                            </span>

                            <span className="font-bold text-green-600">

                                {item.percentage}%

                            </span>

                        </div>


                        <div className="h-3 overflow-hidden rounded-full bg-slate-100">

                            <div
                                className="h-full rounded-full bg-green-500 transition-all"
                                style={{
                                    width: `${item.percentage}%`,
                                }}
                            />

                        </div>


                        <p className="mt-2 text-xs text-slate-500">

                            {item.completed} of {item.total_topics} topics completed

                        </p>


                        <div className="my-5 grid grid-cols-3 gap-2 text-center">

                            <div className="rounded-lg bg-green-50 p-3">

                                <p className="text-xl font-bold text-green-600">

                                    {item.completed}

                                </p>

                                <p className="text-xs text-green-700">

                                    Completed

                                </p>

                            </div>


                            <div className="rounded-lg bg-amber-50 p-3">

                                <p className="text-xl font-bold text-amber-600">

                                    {item.in_progress}

                                </p>

                                <p className="text-xs text-amber-700">

                                    In Progress

                                </p>

                            </div>


                            <div className="rounded-lg bg-slate-100 p-3">

                                <p className="text-xl font-bold text-slate-600">

                                    {item.not_started}

                                </p>

                                <p className="text-xs text-slate-600">

                                    Not Started

                                </p>

                            </div>

                        </div>


                        <Link
                            to={`${basePath}/progress/${item.enrollment.id}`}
                            className="flex items-center justify-center gap-2 rounded-lg bg-blue-600 px-4 py-2 text-sm font-medium text-white hover:bg-blue-700"
                        >

                            <Eye size={17} />

                            View Topic Progress

                        </Link>

                    </div>

                ))}

            </div>


            {!data.results.length && (

                <div className="rounded-xl border bg-white p-12 text-center text-slate-500">

                    No course progress records found.

                </div>

            )}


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