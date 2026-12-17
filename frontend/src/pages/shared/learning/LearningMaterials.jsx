import { useState } from "react";
import { Link } from "react-router-dom";

import {
    useQuery,
    useMutation,
    useQueryClient,
} from "@tanstack/react-query";

import { toast } from "sonner";

import {
    ArrowLeft,
    Plus,
    ExternalLink,
    Pencil,
    RefreshCw,
    BookOpen,
} from "lucide-react";

import { useAuth } from "../../../hooks/useAuth";
import useDebounce from "../../../hooks/useDebounce";

import {
    getLearningMaterials,
    changeLearningMaterialStatus,
} from "../../../api/learning";

import PageHeader from "../../../components/common/PageHeader";
import LoadingState from "../../../components/common/LoadingState";
import ErrorState from "../../../components/common/ErrorState";
import Pagination from "../../../components/common/Pagination";


const inputClass =
    "w-full rounded-lg border border-slate-300 px-3 py-2 outline-none focus:border-blue-500";


export default function LearningMaterials() {

    const { user } = useAuth();

    const queryClient = useQueryClient();

    const basePath = `/${user.role}/learning`;

    const [search, setSearch] = useState("");
    const [course, setCourse] = useState("");
    const [type, setType] = useState("");
    const [status, setStatus] = useState("");
    const [page, setPage] = useState(1);

    const debouncedSearch = useDebounce(search, 400);


    const query = useQuery({

        queryKey: [
            "learning-materials",
            user.id,
            debouncedSearch,
            course,
            type,
            status,
            page,
        ],

        queryFn: () => getLearningMaterials({

            search: debouncedSearch,
            course,
            type,
            status,
            page,

        }),

        staleTime: 0,

        placeholderData: (previous) => previous,

    });


    const statusMutation = useMutation({

        mutationFn: ({ id, action }) =>
            changeLearningMaterialStatus(id, action),

        onSuccess: (data) => {

            toast.success(data.message);

            queryClient.invalidateQueries({
                queryKey: ["learning-materials"],
            });

            queryClient.invalidateQueries({
                queryKey: ["learning-dashboard"],
            });

        },

        onError: (error) => {

            toast.error(
                error.response?.data?.message ||
                "Unable to update material."
            );

        },

    });


    const resetFilters = () => {

        setSearch("");
        setCourse("");
        setType("");
        setStatus("");
        setPage(1);

    };


    if (query.isPending) {

        return <LoadingState message="Loading learning materials..." />;

    }


    if (query.isError) {

        return (

            <ErrorState
                title="Unable to load learning materials"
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
                title="Learning Materials"
                description="Course resources, documentation, videos and practice materials."
            >

                <div className="flex flex-wrap gap-2">

                    <button
                        onClick={() => query.refetch()}
                        className="inline-flex items-center gap-2 rounded-lg border bg-white px-4 py-2"
                    >

                        <RefreshCw size={17} />

                        Refresh

                    </button>

                    {data.can_manage && (

                        <Link
                            to={`${basePath}/materials/add`}
                            className="inline-flex items-center gap-2 rounded-lg bg-blue-600 px-4 py-2 text-white"
                        >

                            <Plus size={18} />

                            Add Material

                        </Link>

                    )}

                </div>

            </PageHeader>


            <div className="grid gap-4 sm:grid-cols-3">

                {[
                    ["Total Materials", data.summary.total],
                    ["Active Materials", data.summary.active],
                    ["Inactive Materials", data.summary.inactive],
                ].filter((item, index) =>
                    data.can_manage || index === 0
                ).map(([label, value]) => (

                    <div
                        key={label}
                        className="rounded-xl border bg-white p-5"
                    >

                        <p className="text-sm text-slate-500">
                            {label}
                        </p>

                        <p className="mt-2 text-2xl font-bold">
                            {value}
                        </p>

                    </div>

                ))}

            </div>


            <div className="grid gap-3 rounded-xl border bg-white p-4 md:grid-cols-5">

                <input
                    type="search"
                    value={search}
                    placeholder="Search materials..."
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
                    value={type}
                    className={inputClass}
                    onChange={(event) => {
                        setType(event.target.value);
                        setPage(1);
                    }}
                >

                    <option value="">All Types</option>

                    {data.material_types.map((item) => (

                        <option key={item.value} value={item.value}>
                            {item.label}
                        </option>

                    ))}

                </select>


                {data.can_manage && (

                    <select
                        value={status}
                        className={inputClass}
                        onChange={(event) => {
                            setStatus(event.target.value);
                            setPage(1);
                        }}
                    >

                        <option value="">All Statuses</option>
                        <option value="active">Active</option>
                        <option value="inactive">Inactive</option>

                    </select>

                )}


                <button
                    onClick={resetFilters}
                    className="rounded-lg bg-slate-100 px-4 py-2 text-sm"
                >

                    Reset Filters

                </button>

            </div>


            <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-3">

                {data.results.map((material) => (

                    <div
                        key={material.id}
                        className="flex flex-col rounded-xl border border-slate-200 bg-white p-5"
                    >

                        <div className="mb-4 flex items-center justify-between">

                            <BookOpen
                                size={25}
                                className="text-blue-600"
                            />

                            <span className="rounded-full bg-blue-50 px-3 py-1 text-xs text-blue-700">

                                {material.material_type_display}

                            </span>

                        </div>

                        <h2 className="text-lg font-semibold">
                            {material.title}
                        </h2>

                        <p className="mt-1 text-sm text-slate-500">
                            {material.course_name}
                        </p>

                        <p className="text-sm text-slate-500">
                            {material.topic_name || "General Course Material"}
                        </p>

                        <p className="mt-3 flex-1 whitespace-pre-wrap break-words text-sm text-slate-600">
                            {material.description || "No description provided."}
                        </p>


                        <div className="mt-4 flex flex-wrap items-center gap-2">

                            <a
                                href={material.resource_url}
                                target="_blank"
                                rel="noopener noreferrer"
                                className="inline-flex items-center gap-2 rounded-lg bg-blue-600 px-3 py-2 text-sm text-white"
                            >

                                <ExternalLink size={16} />

                                Open Resource

                            </a>

                            {data.can_manage && (

                                <>

                                    <Link
                                        to={`${basePath}/materials/${material.id}/edit`}
                                        className="inline-flex items-center gap-2 rounded-lg border px-3 py-2 text-sm"
                                    >

                                        <Pencil size={16} />

                                        Edit

                                    </Link>

                                    <button
                                        disabled={statusMutation.isPending}
                                        onClick={() => {

                                            const action = material.is_active
                                                ? "deactivate"
                                                : "activate";

                                            if (window.confirm(
                                                `Do you want to ${action} this material?`
                                            )) {

                                                statusMutation.mutate({
                                                    id: material.id,
                                                    action,
                                                });

                                            }

                                        }}
                                        className="rounded-lg border px-3 py-2 text-sm"
                                    >

                                        {material.is_active
                                            ? "Deactivate"
                                            : "Activate"}

                                    </button>

                                </>

                            )}

                        </div>


                        {data.can_manage && (

                            <p className={`mt-3 text-xs font-medium ${
                                material.is_active
                                    ? "text-green-600"
                                    : "text-red-600"
                            }`}>

                                {material.status_display}

                            </p>

                        )}

                    </div>

                ))}

            </div>


            {!data.results.length && (

                <div className="rounded-xl border bg-white p-12 text-center text-slate-500">

                    No learning materials found.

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