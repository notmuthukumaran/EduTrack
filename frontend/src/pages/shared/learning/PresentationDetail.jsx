import { useState } from "react";
import { Link, useParams } from "react-router-dom";

import {
    useQuery,
    useMutation,
    useQueryClient,
} from "@tanstack/react-query";

import { toast } from "sonner";
import { ArrowLeft, ExternalLink } from "lucide-react";

import { useAuth } from "../../../hooks/useAuth";

import {
    getPresentationDetail,
    submitPresentation,
    evaluatePresentation,
    changePresentationStatus,
} from "../../../api/learning";

import PageHeader from "../../../components/common/PageHeader";
import LoadingState from "../../../components/common/LoadingState";
import ErrorState from "../../../components/common/ErrorState";

const inputClass =
    "min-w-0 w-full min-h-11 rounded-lg border border-slate-300 px-3 py-2.5 text-base sm:text-sm";

const buttonClass =
    "min-h-11 w-full rounded-lg bg-blue-600 px-5 py-2 text-white sm:w-auto disabled:opacity-50";

const panelClass =
    "min-w-0 space-y-4 rounded-xl border bg-white p-4 sm:p-5";

function formatDate(value) {

    return value
        ? new Date(value).toLocaleString("en-IN")
        : "—";

}

function Field({
    label,
    name,
    form,
    setForm,
    errors,
    type = "text",
    options,
    ...props
}) {

    const fieldProps = {

        name,

        value: form[name] ?? "",

        onChange: (event) => {

            setForm((previous) => ({
                ...previous,
                [name]: event.target.value,
            }));

        },

        className: inputClass,

        ...props,

    };

    return (

        <div>

            <label className="mb-1 block text-sm font-medium">
                {label}
            </label>

            {type === "textarea" ? (

                <textarea {...fieldProps} />

            ) : type === "select" ? (

                <select {...fieldProps}>

                    {options.map((item) => (

                        <option key={item.value} value={item.value}>
                            {item.label}
                        </option>

                    ))}

                </select>

            ) : (

                <input type={type} {...fieldProps} />

            )}

            {errors[name]?.map((error, index) => (

                <p key={index} className="mt-1 text-sm text-red-600">
                    {error.message || error}
                </p>

            ))}

        </div>

    );

}

function ResourceLink({ url, label }) {

    if (!url) return null;

    return (

        <a
            href={url}
            target="_blank"
            rel="noopener noreferrer"
            className="inline-flex items-center gap-2 break-all text-sm text-blue-600"
        >
            <ExternalLink size={17} />
            {label}
        </a>

    );

}

function PresentationContent({ data, role }) {

    const presentation = data.presentation;

    const queryClient = useQueryClient();

    const [errors, setErrors] = useState({});

    const [submission, setSubmission] = useState({
        presentation_url: "",
        remarks: "",
    });

    const [evaluation, setEvaluation] = useState({
        presented_on: data.today,
        actual_duration: presentation.expected_duration,
        presentation_url: "",
        trainer_feedback: "",
        score: "",
    });

    const [statusForm, setStatusForm] = useState({
        action: "rescheduled",
        scheduled_date: "",
        status_remarks: "",
    });

    const submissions = [...(presentation.submissions || [])].sort(
        (a, b) => b.attempt_number - a.attempt_number
    );

    const latestSubmission = submissions[0];

    const mutation = useMutation({

        mutationFn: ({ action, payload }) => {

            if (action === "submit") {

                return submitPresentation(
                    presentation.id,
                    payload
                );

            }

            if (action === "evaluate") {

                return evaluatePresentation(
                    presentation.id,
                    payload
                );

            }

            return changePresentationStatus(
                presentation.id,
                payload
            );

        },

        onSuccess: async (result) => {

            toast.success(result.message);

            setErrors({});

            setSubmission({
                presentation_url: "",
                remarks: "",
            });

            await Promise.all(

                [
                    "presentations",
                    "presentation-detail",
                    "learning-dashboard",
                    "learning-analytics",
                    "learning-audit",
                    "notifications",
                    "dashboard",
                ].map((key) =>

                    queryClient.invalidateQueries({
                        queryKey: [key],
                    })

                )

            );

        },

        onError: (error) => {

            setErrors(error.response?.data?.errors || {});

            toast.error(
                error.response?.data?.message ||
                error.response?.data?.detail ||
                "Unable to update presentation."
            );

            if (error.response?.status === 409) {

                queryClient.invalidateQueries({
                    queryKey: ["presentation-detail"],
                });

            }

        },

    });

    const handleSubmit = (event) => {

        event.preventDefault();

        if (!data.can_submit || mutation.isPending) return;
        setErrors({});

        mutation.mutate({
            action: "submit",
            payload: submission,
        });

    };

    const handleEvaluation = (event) => {

        event.preventDefault();

        if (!window.confirm(
            "Confirm evaluation and mark this presentation as completed?"
        )) return;

        setErrors({});

        mutation.mutate({

            action: "evaluate",

            payload: {

                ...evaluation,

                actual_duration: Number(evaluation.actual_duration),

                score: evaluation.score === ""
                    ? null
                    : Number(evaluation.score),

                presentation_url: latestSubmission?.presentation_url ||
                    evaluation.presentation_url,

                updated_at: presentation.updated_at,

            },

        });

    };

    const handleStatus = (event) => {

        event.preventDefault();

        if (!window.confirm(
            "Are you sure you want to change the presentation status?"
        )) return;

        setErrors({});

        mutation.mutate({

            action: "status",

            payload: {

                ...statusForm,

                scheduled_date: statusForm.action === "rescheduled"
                    ? statusForm.scheduled_date
                    : "",

                updated_at: presentation.updated_at,

            },

        });

    };

    const generalErrors = errors.__all__ || [];

    return (

        <div className="space-y-6">

            <Link
                to={`/${role}/presentations`}
                className="inline-flex items-center gap-2 text-sm text-blue-600"
            >
                <ArrowLeft size={18} />
                Back to Presentations
            </Link>

            <PageHeader
                title={presentation.title}
                description="Presentation details, submissions and evaluation."
            >

                <span className="rounded-full bg-slate-100 px-4 py-2 text-sm font-medium">
                    {presentation.status_display}
                </span>

            </PageHeader>

            {/* Presentation Information */}

            <div className={panelClass}>

                <div className="grid min-w-0 gap-4 sm:gap-5 sm:grid-cols-2 lg:grid-cols-4">

                    {[
                        ["Student", presentation.student_name],
                        ["Student ID", presentation.student_code],
                        ["Course", presentation.course_name],
                        ["Topic", presentation.topic_name],
                        ["Scheduled Date", presentation.scheduled_date],
                        ["Expected Duration", `${presentation.expected_duration} minutes`],
                        ["Assigned By", presentation.assigned_by_name],
                        ["Presented On", presentation.presented_on],
                    ].map(([label, value]) => (

                        <div key={label}>

                            <p className="text-sm text-slate-500">
                                {label}
                            </p>

                            <p className="mt-1 break-words font-medium">
                                {value || "—"}
                            </p>

                        </div>

                    ))}

                </div>

                {presentation.is_overdue && (

                    <p className="rounded-lg bg-red-50 p-3 text-sm text-red-700">
                        This presentation is overdue.
                    </p>

                )}

                <div className="border-t pt-4">

                    <h2 className="font-semibold">
                        Instructions
                    </h2>

                    <p className="mt-2 whitespace-pre-wrap break-words text-sm text-slate-600">
                        {presentation.instructions || "No instructions provided."}
                    </p>

                </div>

                {presentation.status_remarks && (

                    <div className="border-t pt-4">

                        <h2 className="font-semibold">
                            Status Remarks
                        </h2>

                        <p className="mt-2 whitespace-pre-wrap text-sm text-slate-600">
                            {presentation.status_remarks}
                        </p>

                    </div>

                )}

            </div>

            {generalErrors.length > 0 && (

                <div className="rounded-lg bg-red-50 p-4 text-red-700">

                    {generalErrors.map((error, index) => (

                        <p key={index}>
                            {error.message || error}
                        </p>

                    ))}

                </div>

            )}

            {/* Student Submission */}
            {data.late_submission_blocked && (
                <p className="rounded-lg bg-amber-50 p-4 text-sm text-amber-800">
                    The scheduled date has passed. Your institute does not allow late presentation submissions.
                </p>
            )}

            {data.can_submit && (

                <form onSubmit={handleSubmit} className={panelClass}>

                    <h2 className="text-lg font-semibold">
                        Submit Presentation
                    </h2>

                    <p className="text-sm text-slate-500">
                        Upload your presentation to Google Drive or Google
                        Slides and provide the sharing link. Give your
                        trainer permission to access the file.
                    </p>

                    <fieldset
                        disabled={mutation.isPending}
                        className="space-y-4"
                    >

                        <Field
                            label="Google Drive / Google Slides URL *"
                            name="presentation_url"
                            type="url"
                            form={submission}
                            setForm={setSubmission}
                            errors={errors}
                            required
                            maxLength={1000}
                            placeholder="https://drive.google.com/..."
                        />

                        <Field
                            label="Remarks"
                            name="remarks"
                            type="textarea"
                            form={submission}
                            setForm={setSubmission}
                            errors={errors}
                            rows={4}
                            maxLength={2000}
                        />

                        <button
                            type="submit"
                            className={buttonClass}
                        >
                            {mutation.isPending
                                ? "Submitting..."
                                : "Submit Presentation"}
                        </button>

                    </fieldset>

                </form>

            )}

            {/* Submission History */}

            <div className="space-y-4">

                <h2 className="text-xl font-semibold">
                    Submission History
                </h2>

                {submissions.map((item) => (

                    <div key={item.id} className={panelClass}>

                        <div className="flex flex-wrap justify-between gap-3">

                            <div>

                                <h3 className="font-semibold">
                                    Attempt #{item.attempt_number}
                                </h3>

                                <p className="text-xs text-slate-500">
                                    {formatDate(item.submitted_at)}
                                </p>

                            </div>

                            {item.is_late && (

                                <span className="text-sm text-red-600">
                                    Late Submission
                                </span>

                            )}

                        </div>

                        <ResourceLink
                            url={item.presentation_url}
                            label="Open Submitted Presentation"
                        />

                        <p className="whitespace-pre-wrap break-words text-sm text-slate-600">
                            {item.remarks}
                        </p>

                    </div>

                ))}

                {!submissions.length && (

                    <div className="rounded-xl border bg-white p-8 text-center text-slate-500">
                        No presentation submissions yet.
                    </div>

                )}

            </div>

            {/* Completed Evaluation */}

            {presentation.status === "completed" && (

                <div className={panelClass}>

                    <div className="flex flex-wrap items-center justify-between gap-3">

                        <h2 className="text-lg font-semibold">
                            Trainer Evaluation
                        </h2>

                        <p className="break-words text-2xl font-bold sm:text-3xl text-green-600">

                            {presentation.score == null
                                ? "Not scored"
                                : `${presentation.score}/10`}

                        </p>

                    </div>

                    <div className="grid gap-4 sm:grid-cols-2">

                        <p>
                            Actual Duration: {presentation.actual_duration} minutes
                        </p>

                        <p>
                            Presented On: {presentation.presented_on}
                        </p>

                        <p>
                            Evaluated By: {presentation.evaluated_by_name}
                        </p>

                        <p>
                            Evaluated At: {formatDate(presentation.evaluated_at)}
                        </p>

                    </div>

                    <ResourceLink
                        url={presentation.presentation_url}
                        label="View Evaluated Presentation"
                    />

                    <div className="rounded-lg bg-slate-50 p-4">

                        <h3 className="font-medium">
                            Trainer Feedback
                        </h3>

                        <p className="mt-2 whitespace-pre-wrap break-words text-sm text-slate-600">
                            {presentation.trainer_feedback}
                        </p>

                    </div>

                </div>

            )}

            {/* Trainer Evaluation Form */}

            {data.can_evaluate && (

                <form onSubmit={handleEvaluation} className={panelClass}>

                    <h2 className="text-lg font-semibold">
                        Evaluate Presentation
                    </h2>

                    <fieldset
                        disabled={mutation.isPending}
                        className="space-y-4"
                    >

                        <div className="grid gap-4 sm:grid-cols-2">

                            <Field
                                label="Presented On *"
                                name="presented_on"
                                type="date"
                                form={evaluation}
                                setForm={setEvaluation}
                                errors={errors}
                                max={data.today}
                                required
                            />

                            <Field
                                label="Actual Duration (Minutes) *"
                                name="actual_duration"
                                type="number"
                                form={evaluation}
                                setForm={setEvaluation}
                                errors={errors}
                                min={1}
                                max={180}
                                required
                            />

                        </div>

                        {latestSubmission ? (

                            <div className="rounded-lg bg-slate-50 p-4">

                                <p className="mb-2 text-sm font-medium">
                                    Latest Student Submission
                                </p>

                                <ResourceLink
                                    url={latestSubmission.presentation_url}
                                    label="Open Presentation"
                                />

                            </div>

                        ) : (

                            <Field
                                label="Presentation URL (Optional)"
                                name="presentation_url"
                                type="url"
                                form={evaluation}
                                setForm={setEvaluation}
                                errors={errors}
                                maxLength={1000}
                            />

                        )}

                        <Field
                            label="Marks Out of 10"
                            name="score"
                            type="number"
                            form={evaluation}
                            setForm={setEvaluation}
                            errors={errors}
                            min={0}
                            max={10}
                            step="0.01"
                        />

                        <Field
                            label="Trainer Feedback *"
                            name="trainer_feedback"
                            type="textarea"
                            form={evaluation}
                            setForm={setEvaluation}
                            errors={errors}
                            rows={5}
                            maxLength={3000}
                            required
                        />

                        <button
                            type="submit"
                            className={buttonClass}
                        >
                            {mutation.isPending
                                ? "Saving..."
                                : "Complete Presentation"}
                        </button>

                    </fieldset>

                </form>

            )}

            {/* Reschedule / Cancel / Not Presented */}

            {data.can_change_status && (

                <form onSubmit={handleStatus} className={panelClass}>

                    <h2 className="text-lg font-semibold">
                        Change Presentation Status
                    </h2>

                    <fieldset
                        disabled={mutation.isPending}
                        className="space-y-4"
                    >

                        <Field
                            label="Action *"
                            name="action"
                            type="select"
                            form={statusForm}
                            setForm={setStatusForm}
                            errors={errors}
                            options={[
                                {
                                    value: "rescheduled",
                                    label: "Reschedule Presentation",
                                },
                                ...(presentation.status !== "not_presented"
                                    ? [{
                                        value: "not_presented",
                                        label: "Mark as Not Presented",
                                    }]
                                    : []),
                                {
                                    value: "cancelled",
                                    label: "Cancel Presentation",
                                },
                            ]}
                        />

                        {statusForm.action === "rescheduled" && (

                            <Field
                                label="New Scheduled Date *"
                                name="scheduled_date"
                                type="date"
                                form={statusForm}
                                setForm={setStatusForm}
                                errors={errors}
                                min={data.today}
                                required
                            />

                        )}

                        <Field
                            label="Reason / Remarks *"
                            name="status_remarks"
                            type="textarea"
                            form={statusForm}
                            setForm={setStatusForm}
                            errors={errors}
                            rows={4}
                            maxLength={2000}
                            required
                        />

                        <button
                            type="submit"
                            className={buttonClass}
                        >
                            {mutation.isPending
                                ? "Updating..."
                                : "Update Status"}
                        </button>

                    </fieldset>

                </form>

            )}

        </div>

    );

}

export default function PresentationDetail() {

    const { id } = useParams();

    const { user } = useAuth();

    const query = useQuery({

        queryKey: ["presentation-detail", user.id, id],

        queryFn: () => getPresentationDetail(id),

        staleTime: 0,

    });

    if (query.isPending) {

        return <LoadingState message="Loading presentation..." />;

    }

    if (query.isError) {

        return (

            <ErrorState
                title="Unable to load presentation"
                onRetry={() => query.refetch()}
            />

        );

    }

    return (

        <PresentationContent
            key={`${id}-${query.data.presentation.updated_at}`}
            data={query.data}
            role={user.role}
        />

    );

}