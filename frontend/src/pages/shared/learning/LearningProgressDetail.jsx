import { useState } from "react";

import {
    Link,
    useParams,
} from "react-router-dom";

import {
    useQuery,
    useMutation,
    useQueryClient,
} from "@tanstack/react-query";

import {
    ArrowLeft,
    CheckCircle2,
    Clock,
    Circle,
    Pencil,
    Save,
    X,
} from "lucide-react";

import { toast } from "sonner";

import { useAuth } from "../../../hooks/useAuth";

import {
    getLearningProgressDetail,
    updateTopicProgress,
} from "../../../api/learning";

import PageHeader from "../../../components/common/PageHeader";
import LoadingState from "../../../components/common/LoadingState";
import ErrorState from "../../../components/common/ErrorState";


const statusStyles = {

    completed: "bg-green-100 text-green-700",

    in_progress: "bg-amber-100 text-amber-700",

    not_started: "bg-slate-100 text-slate-600",

};


const statusIcons = {

    completed: CheckCircle2,

    in_progress: Clock,

    not_started: Circle,

};


function formatDate(value) {

    if (!value) return "—";

    return new Date(value).toLocaleString("en-IN");

}


export default function LearningProgressDetail() {

    const { enrollmentId } = useParams();

    const { user } = useAuth();

    const queryClient = useQueryClient();

    const basePath = `/${user.role}/learning`;

    const [editingTopic, setEditingTopic] = useState(null);

    const [form, setForm] = useState({

        status: "not_started",

        trainer_remarks: "",

    });

    const [errors, setErrors] = useState({});


    const query = useQuery({

        queryKey: [
            "learning-progress-detail",
            user.id,
            enrollmentId,
        ],

        queryFn: () =>
            getLearningProgressDetail(enrollmentId),

        staleTime: 0,

    });


    const mutation = useMutation({

        mutationFn: ({ topicId, payload }) =>
            updateTopicProgress(
                enrollmentId,
                topicId,
                payload
            ),


        onSuccess: (data) => {

            toast.success(data.message);

            setEditingTopic(null);

            setErrors({});


            const queryKeys = [

                "learning-progress",

                "learning-progress-detail",

                "learning-dashboard",

                "learning-analytics",

                "learning-audit",

                "dashboard",

                "notifications",

            ];


            queryKeys.forEach((key) => {

                queryClient.invalidateQueries({

                    queryKey: [key],

                });

            });

        },


        onError: (error) => {

            setErrors(
                error.response?.data?.errors || {}
            );

            toast.error(

                error.response?.data?.message ||

                error.response?.data?.detail ||

                "Unable to update topic progress."

            );

        },

    });


    const openEditor = (row) => {

        setEditingTopic(row.topic.id);

        setForm({

            status: row.status,

            trainer_remarks:
                row.progress?.trainer_remarks || "",

        });

        setErrors({});

    };


    const handleSubmit = (event, topicId) => {

        event.preventDefault();

        setErrors({});

        mutation.mutate({

            topicId,

            payload: form,

        });

    };


    const fieldError = (name) => (

        errors[name]?.map((error, index) => (

            <p
                key={index}
                className="mt-1 text-sm text-red-600"
            >

                {error.message || error}

            </p>

        ))

    );


    if (query.isPending) {

        return <LoadingState message="Loading topic progress..." />;

    }


    if (query.isError) {

        return (

            <ErrorState
                title="Unable to load topic progress"
                onRetry={() => query.refetch()}
            />

        );

    }


    const data = query.data;

    const progress = data.progress;

    const enrollment = progress.enrollment;


    return (

        <div className="space-y-6">

            <Link
                to={`${basePath}/progress`}
                className="inline-flex items-center gap-2 text-sm text-blue-600"
            >

                <ArrowLeft size={18} />

                Back to Course Progress

            </Link>


            <PageHeader
                title={enrollment.course_name}
                description="Topic-wise learning progress and trainer feedback."
            />


            {/* Enrollment Information */}

            <div className="grid gap-4 rounded-xl border bg-white p-5 sm:grid-cols-2 lg:grid-cols-4">

                <div>

                    <p className="text-sm text-slate-500">

                        Student Name

                    </p>

                    <p className="mt-1 font-semibold">

                        {enrollment.student_name}

                    </p>

                </div>


                <div>

                    <p className="text-sm text-slate-500">

                        Student ID

                    </p>

                    <p className="mt-1 font-semibold">

                        {enrollment.student_code}

                    </p>

                </div>


                <div>

                    <p className="text-sm text-slate-500">

                        Course Code

                    </p>

                    <p className="mt-1 font-semibold">

                        {enrollment.course_code}

                    </p>

                </div>


                <div>

                    <p className="text-sm text-slate-500">

                        Enrollment Status

                    </p>

                    <p className="mt-1 font-semibold">

                        {enrollment.status_display}

                    </p>

                </div>

            </div>


            {/* Progress Summary */}

            <div className="rounded-xl border bg-white p-6">

                <div className="mb-4 flex items-center justify-between">

                    <h2 className="text-lg font-semibold">

                        Overall Course Progress

                    </h2>

                    <span className="text-3xl font-bold text-green-600">

                        {progress.percentage}%

                    </span>

                </div>


                <div className="h-4 overflow-hidden rounded-full bg-slate-100">

                    <div
                        className="h-full rounded-full bg-green-500"
                        style={{
                            width: `${progress.percentage}%`,
                        }}
                    />

                </div>


                <div className="mt-5 grid grid-cols-2 gap-4 md:grid-cols-4">

                    {[

                        [
                            "Total Topics",
                            progress.total_topics,
                            "bg-blue-50 text-blue-700",
                        ],

                        [
                            "Completed",
                            progress.completed,
                            "bg-green-50 text-green-700",
                        ],

                        [
                            "In Progress",
                            progress.in_progress,
                            "bg-amber-50 text-amber-700",
                        ],

                        [
                            "Not Started",
                            progress.not_started,
                            "bg-slate-100 text-slate-700",
                        ],

                    ].map(([label, value, color]) => (

                        <div
                            key={label}
                            className={`rounded-lg p-4 ${color}`}
                        >

                            <p className="text-sm">

                                {label}

                            </p>

                            <p className="mt-2 text-2xl font-bold">

                                {value}

                            </p>

                        </div>

                    ))}

                </div>

            </div>


            {/* Topic List */}

            <div className="space-y-4">

                <h2 className="text-xl font-semibold">

                    Course Topics

                </h2>


                {progress.topic_rows.map((row, index) => {

                    const StatusIcon =
                        statusIcons[row.status] || Circle;

                    const isEditing =
                        editingTopic === row.topic.id;


                    return (

                        <div
                            key={row.topic.id}
                            className="rounded-xl border border-slate-200 bg-white p-5"
                        >

                            <div className="flex flex-wrap items-start justify-between gap-4">

                                <div className="flex items-start gap-3">

                                    <div className={`rounded-lg p-3 ${
                                        statusStyles[row.status] ||
                                        statusStyles.not_started
                                    }`}>

                                        <StatusIcon size={22} />

                                    </div>


                                    <div>

                                        <h3 className="font-semibold">

                                            {index + 1}. {row.topic.topic_name}

                                        </h3>

                                        <p className="mt-1 whitespace-pre-wrap text-sm text-slate-500">

                                            {row.topic.description}

                                        </p>

                                    </div>

                                </div>


                                <div className="flex items-center gap-3">

                                    <span className={`rounded-full px-3 py-1 text-xs font-medium ${
                                        statusStyles[row.status] ||
                                        statusStyles.not_started
                                    }`}>

                                        {row.status_label}

                                    </span>


                                    {data.can_update && !isEditing && (

                                        <button
                                            disabled={mutation.isPending}
                                            onClick={() => openEditor(row)}
                                            className="inline-flex items-center gap-2 rounded-lg border px-3 py-2 text-sm text-blue-600"
                                        >

                                            <Pencil size={15} />

                                            Update

                                        </button>

                                    )}

                                </div>

                            </div>


                            {/* Existing Progress Details */}

                            {row.progress && (

                                <div className="mt-4 rounded-lg bg-slate-50 p-4">

                                    <div className="grid gap-3 text-sm md:grid-cols-3">

                                        <div>

                                            <p className="text-slate-500">

                                                Started At

                                            </p>

                                            <p className="mt-1 font-medium">

                                                {formatDate(row.progress.started_at)}

                                            </p>

                                        </div>


                                        <div>

                                            <p className="text-slate-500">

                                                Completed At

                                            </p>

                                            <p className="mt-1 font-medium">

                                                {formatDate(row.progress.completed_at)}

                                            </p>

                                        </div>


                                        <div>

                                            <p className="text-slate-500">

                                                Updated By

                                            </p>

                                            <p className="mt-1 font-medium">

                                                {row.progress.updated_by_name || "—"}

                                            </p>

                                        </div>

                                    </div>


                                    {row.progress.trainer_remarks && (

                                        <div className="mt-4 border-t pt-3">

                                            <p className="text-sm font-medium">

                                                Trainer Remarks

                                            </p>

                                            <p className="mt-1 whitespace-pre-wrap break-words text-sm text-slate-600">

                                                {row.progress.trainer_remarks}

                                            </p>

                                        </div>

                                    )}

                                </div>

                            )}


                            {/* Trainer Update Form */}

                            {data.can_update && isEditing && (

                                <form
                                    onSubmit={(event) =>
                                        handleSubmit(event, row.topic.id)
                                    }
                                    className="mt-5 space-y-4 rounded-lg border border-blue-200 bg-blue-50/40 p-4"
                                >

                                    {fieldError("__all__")}


                                    <div>

                                        <label className="mb-1 block text-sm font-medium">

                                            Progress Status

                                        </label>


                                        <select
                                            value={form.status}
                                            disabled={mutation.isPending}
                                            onChange={(event) => {

                                                setForm((previous) => ({

                                                    ...previous,

                                                    status: event.target.value,

                                                }));

                                            }}
                                            className="w-full rounded-lg border bg-white px-3 py-2"
                                        >

                                            {data.status_choices.map((item) => (

                                                <option
                                                    key={item.value}
                                                    value={item.value}
                                                >

                                                    {item.label}

                                                </option>

                                            ))}

                                        </select>

                                        {fieldError("status")}

                                    </div>


                                    <div>

                                        <label className="mb-1 block text-sm font-medium">

                                            Trainer Remarks

                                        </label>


                                        <textarea
                                            value={form.trainer_remarks}
                                            disabled={mutation.isPending}
                                            onChange={(event) => {

                                                setForm((previous) => ({

                                                    ...previous,

                                                    trainer_remarks:
                                                        event.target.value,

                                                }));

                                            }}
                                            rows={4}
                                            maxLength={2000}
                                            placeholder="Enter feedback or learning observations..."
                                            className="w-full rounded-lg border bg-white px-3 py-2"
                                        />

                                        {fieldError("trainer_remarks")}

                                    </div>


                                    <div className="flex gap-3">

                                        <button
                                            type="submit"
                                            disabled={mutation.isPending}
                                            className="inline-flex items-center gap-2 rounded-lg bg-blue-600 px-4 py-2 text-white disabled:opacity-50"
                                        >

                                            <Save size={17} />

                                            {mutation.isPending
                                                ? "Saving..."
                                                : "Save Progress"}

                                        </button>


                                        <button
                                            type="button"
                                            disabled={mutation.isPending}
                                            onClick={() => {

                                                setEditingTopic(null);

                                                setErrors({});

                                            }}
                                            className="inline-flex items-center gap-2 rounded-lg border bg-white px-4 py-2"
                                        >

                                            <X size={17} />

                                            Cancel

                                        </button>

                                    </div>

                                </form>

                            )}

                        </div>

                    );

                })}


                {!progress.topic_rows.length && (

                    <div className="rounded-xl border bg-white p-10 text-center text-slate-500">

                        No topics have been added to this course.

                    </div>

                )}

            </div>

        </div>

    );

}