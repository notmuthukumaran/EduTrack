import { useState } from "react";
import { Link, useParams } from "react-router-dom";

import {
    useQuery,
    useMutation,
    useQueryClient,
} from "@tanstack/react-query";

import {
    ArrowLeft,
    ExternalLink,
    Send,
    Save,
    ClipboardList,
} from "lucide-react";

import { toast } from "sonner";

import { useAuth } from "../../../hooks/useAuth";

import {
    getPracticalTaskDetail,
    submitPracticalTask,
    reviewPracticalTask,
} from "../../../api/learning";

import PageHeader from "../../../components/common/PageHeader";
import LoadingState from "../../../components/common/LoadingState";
import ErrorState from "../../../components/common/ErrorState";


const inputClass =
    "min-w-0 w-full min-h-11 rounded-lg border border-slate-300 px-3 py-2.5 text-base sm:text-sm outline-none focus:border-blue-500";

const statusColors = {
    assigned: "bg-blue-100 text-blue-700",
    submitted: "bg-purple-100 text-purple-700",
    revision_required: "bg-amber-100 text-amber-700",
    completed: "bg-green-100 text-green-700",
    accepted: "bg-green-100 text-green-700",
    pending: "bg-purple-100 text-purple-700",
};


function formatDate(value) {

    return value
        ? new Date(value).toLocaleString("en-IN")
        : "—";

}


function StatusBadge({ status, label }) {

    return (

        <span className={`rounded-full px-3 py-1 text-xs font-medium ${
            statusColors[status] ||
            "bg-slate-100 text-slate-600"
        }`}>

            {label}

        </span>

    );

}


export default function PracticalTaskDetail() {

    const { id } = useParams();

    const { user } = useAuth();

    const queryClient = useQueryClient();

    const basePath = `/${user.role}/learning`;

    const [submissionForm, setSubmissionForm] = useState({
        submission_text: "",
        submission_url: "",
    });

    const [reviewForm, setReviewForm] = useState({
        decision: "accepted",
        trainer_feedback: "",
        score: "",
    });

    const [submissionErrors, setSubmissionErrors] = useState({});

    const [reviewErrors, setReviewErrors] = useState({});


    const query = useQuery({

        queryKey: ["practical-task-detail", user.id, id],

        queryFn: () => getPracticalTaskDetail(id),

        staleTime: 0,

    });


    const refreshQueries = () => {

        [
            "practical-tasks",
            "practical-task-detail",
            "learning-dashboard",
            "learning-analytics",
            "learning-audit",
            "dashboard",
            "notifications",
        ].forEach((key) => {

            queryClient.invalidateQueries({
                queryKey: [key],
            });

        });

    };


    const submissionMutation = useMutation({

        mutationFn: (payload) =>
            submitPracticalTask(id, payload),

        onSuccess: (data) => {

            toast.success(data.message);

            setSubmissionForm({
                submission_text: "",
                submission_url: "",
            });

            setSubmissionErrors({});

            refreshQueries();

        },

        onError: (error) => {

            setSubmissionErrors(
                error.response?.data?.errors || {}
            );

            toast.error(
                error.response?.data?.message ||
                "Unable to submit practical task."
            );

            query.refetch();

        },

    });


    const reviewMutation = useMutation({

        mutationFn: (payload) =>
            reviewPracticalTask(id, payload),

        onSuccess: (data) => {

            toast.success(data.message);

            setReviewForm({
                decision: "accepted",
                trainer_feedback: "",
                score: "",
            });

            setReviewErrors({});

            refreshQueries();

        },

        onError: (error) => {

            setReviewErrors(
                error.response?.data?.errors || {}
            );

            toast.error(
                error.response?.data?.message ||
                "Unable to review submission."
            );

            if (error.response?.status === 409) {
                query.refetch();
            }

        },

    });


    const fieldError = (errors, name) => (

        errors[name]?.map((error, index) => (

            <p key={index} className="mt-1 text-sm text-red-600">
                {error.message || error}
            </p>

        ))

    );


    if (query.isPending) {
        return <LoadingState message="Loading practical task..." />;
    }

    if (query.isError) {
        return (
            <ErrorState
                title="Unable to load practical task"
                onRetry={() => query.refetch()}
            />
        );
    }


    const data = query.data;

    const task = data.task;

    const lateSubmissionBlocked = (
        user.role === "student" &&
        data.can_submit === false &&
        task.is_overdue &&
        ["assigned", "revision_required"].includes(task.status)
    );

    const submissions = [...(task.submissions || [])].sort(
        (a, b) => b.attempt_number - a.attempt_number
    );

    const pendingSubmission = submissions.find(
        (item) => item.review_status === "pending"
    );


    const handleSubmission = (event) => {

        event.preventDefault();

        if (!data.can_submit || submissionMutation.isPending) return;

        setSubmissionErrors({});

        if (
            !submissionForm.submission_text.trim() &&
            !submissionForm.submission_url.trim()
        ) {

            toast.error("Enter an answer or submission link.");

            return;

        }

        submissionMutation.mutate(submissionForm);

    };


    const handleReview = (event) => {

        event.preventDefault();

        if (!pendingSubmission) return;

        setReviewErrors({});

        if (!window.confirm(
            "Are you sure you want to submit this evaluation?"
        )) return;

        reviewMutation.mutate({

            ...reviewForm,

            submission_id: pendingSubmission.id,

            score: reviewForm.score === ""
                ? null
                : Number(reviewForm.score),

        });

    };


    return (

        <div className="space-y-6">

            <Link
                to={`${basePath}/tasks`}
                className="inline-flex items-center gap-2 text-sm text-blue-600"
            >
                <ArrowLeft size={18} />
                Back to Practical Tasks
            </Link>


            <PageHeader
                title={task.title}
                description="Assignment details, submissions and trainer evaluation."
            >

                <StatusBadge
                    status={task.status}
                    label={task.status_display}
                />

            </PageHeader>


            {/* Task Information */}

            <div className="rounded-xl border bg-white p-4 sm:p-6">

                <div className="grid min-w-0 gap-4 sm:gap-5 sm:grid-cols-2 lg:grid-cols-4">

                    {[
                        ["Student", task.student_name],
                        ["Student ID", task.student_code],
                        ["Course", task.course_name],
                        ["Topic", task.topic_name],
                        ["Assigned By", task.assigned_by_name],
                        ["Assigned At", formatDate(task.assigned_at)],
                        ["Due Date", task.due_date],
                        ["Completed At", formatDate(task.completed_at)],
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


                {task.is_overdue && (

                    <div className="mt-5 rounded-lg bg-red-50 p-3 text-sm text-red-700">
                        {lateSubmissionBlocked
                            ? "This task is overdue and submissions are currently closed. Contact your trainer if you need assistance."
                            : "This task is overdue."}
                    </div>

                )}


                <div className="mt-6 border-t pt-5">

                    <h2 className="font-semibold">
                        Task Instructions
                    </h2>

                    <p className="mt-3 whitespace-pre-wrap break-words text-sm text-slate-600">
                        {task.instructions}
                    </p>

                </div>


                {task.reference_url && (

                    <a
                        href={task.reference_url}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="mt-4 inline-flex items-center gap-2 text-sm text-blue-600"
                    >
                        <ExternalLink size={17} />
                        Open Reference Resource
                    </a>

                )}

            </div>


            {/* Student Submission Form */}

            {user.role === "student" && data.can_submit && (

                <form
                    onSubmit={handleSubmission}
                    className="space-y-5 rounded-xl border bg-white p-4 sm:p-6"
                >

                    <h2 className="text-lg font-semibold">

                        {task.status === "revision_required"
                            ? "Submit Revised Task"
                            : "Submit Practical Task"}

                    </h2>


                    {task.status === "revision_required" && (

                        <div className="rounded-lg bg-amber-50 p-3 text-sm text-amber-700">

                            Review your trainer's feedback before resubmitting.

                        </div>

                    )}


                    {fieldError(submissionErrors, "__all__")}


                    <div>

                        <label className="mb-1 block text-sm font-medium">
                            Answer / Submission Notes
                        </label>

                        <textarea
                            value={submissionForm.submission_text}
                            onChange={(event) => {

                                setSubmissionForm((previous) => ({
                                    ...previous,
                                    submission_text: event.target.value,
                                }));

                            }}
                            rows={6}
                            maxLength={10000}
                            className={inputClass}
                            placeholder="Enter your answer, explanation or completed work..."
                        />

                        {fieldError(submissionErrors, "submission_text")}

                    </div>


                    <div>

                        <label className="mb-1 block text-sm font-medium">
                            Submission URL
                        </label>

                        <input
                            type="url"
                            value={submissionForm.submission_url}
                            onChange={(event) => {

                                setSubmissionForm((previous) => ({
                                    ...previous,
                                    submission_url: event.target.value,
                                }));

                            }}
                            maxLength={1000}
                            className={inputClass}
                            placeholder="GitHub repository or Google Drive link"
                        />

                        {fieldError(submissionErrors, "submission_url")}

                        <p className="mt-2 text-xs text-slate-500">
                            Provide an answer, a link, or both. Make sure your trainer can access the link.
                        </p>

                    </div>


                    <button
                        type="submit"
                        disabled={submissionMutation.isPending}
                        className="inline-flex items-center gap-2 rounded-lg bg-blue-600 px-5 py-2 text-white disabled:opacity-50"
                    >

                        <Send size={17} />

                        {submissionMutation.isPending
                            ? "Submitting..."
                            : "Submit Task"}

                    </button>

                </form>

            )}


            {/* Submission History */}

            <div className="space-y-4">

                <h2 className="flex items-center gap-2 text-xl font-semibold">
                    <ClipboardList size={22} />
                    Submission History
                </h2>


                {submissions.map((submission) => (

                    <div
                        key={submission.id}
                        className="rounded-xl border bg-white p-4 sm:p-5"
                    >

                        <div className="flex flex-wrap items-center justify-between gap-3">

                            <div>

                                <h3 className="font-semibold">
                                    Attempt #{submission.attempt_number}
                                </h3>

                                <p className="mt-1 text-xs text-slate-500">
                                    {formatDate(submission.submitted_at)}
                                </p>

                            </div>


                            <div className="flex items-center gap-2">

                                {submission.is_late && (

                                    <span className="rounded-full bg-red-100 px-3 py-1 text-xs text-red-700">
                                        Late Submission
                                    </span>

                                )}

                                <StatusBadge
                                    status={submission.review_status}
                                    label={submission.review_status_display}
                                />

                            </div>

                        </div>


                        {submission.submission_text && (

                            <div className="mt-4 rounded-lg bg-slate-50 p-4">

                                <p className="text-sm font-medium">
                                    Student Answer
                                </p>

                                <p className="mt-2 whitespace-pre-wrap break-words text-sm text-slate-600">
                                    {submission.submission_text}
                                </p>

                            </div>

                        )}


                        {submission.submission_url && (

                            <a
                                href={submission.submission_url}
                                target="_blank"
                                rel="noopener noreferrer"
                                className="mt-4 inline-flex items-center gap-2 text-sm text-blue-600"
                            >
                                <ExternalLink size={17} />
                                Open Submitted Work
                            </a>

                        )}


                        {submission.review_status !== "pending" && (

                            <div className="mt-5 rounded-lg border bg-slate-50 p-4">

                                <div className="flex items-center justify-between gap-3">

                                    <h3 className="font-semibold">
                                        Trainer Evaluation
                                    </h3>

                                    <p className="text-xl font-bold text-green-600">

                                        {submission.score == null
                                            ? "Not scored"
                                            : `${submission.score}/10`}

                                    </p>

                                </div>


                                <p className="mt-3 text-sm font-medium">
                                    Feedback
                                </p>

                                <p className="mt-1 whitespace-pre-wrap break-words text-sm text-slate-600">
                                    {submission.trainer_feedback}
                                </p>

                                <p className="mt-4 text-xs text-slate-500">
                                    Reviewed by: {submission.reviewed_by_name || "—"}
                                </p>

                                <p className="mt-1 text-xs text-slate-500">
                                    Reviewed at: {formatDate(submission.reviewed_at)}
                                </p>

                            </div>

                        )}

                    </div>

                ))}


                {!submissions.length && (

                    <div className="rounded-xl border bg-white p-10 text-center text-slate-500">
                        No submissions yet.
                    </div>

                )}

            </div>


            {/* Trainer Review Form */}

            {data.can_review && pendingSubmission && (

                <form
                    onSubmit={handleReview}
                    className="space-y-5 rounded-xl border border-blue-200 bg-white p-4 sm:p-6"
                >

                    <h2 className="text-lg font-semibold">
                        Review Submission
                    </h2>

                    <p className="text-sm text-slate-500">
                        Evaluating attempt #{pendingSubmission.attempt_number}
                    </p>


                    {fieldError(reviewErrors, "__all__")}


                    <div>

                        <label className="mb-1 block text-sm font-medium">
                            Review Decision *
                        </label>

                        <select
                            value={reviewForm.decision}
                            onChange={(event) => {

                                setReviewForm((previous) => ({
                                    ...previous,
                                    decision: event.target.value,
                                }));

                            }}
                            className={inputClass}
                        >

                            <option value="accepted">
                                Accept and Complete Task
                            </option>

                            <option value="revision_required">
                                Request Revision
                            </option>

                        </select>

                        {fieldError(reviewErrors, "decision")}

                    </div>


                    <div>

                        <label className="mb-1 block text-sm font-medium">
                            Marks (Out of 10)
                        </label>

                        <input
                            type="number"
                            min="0"
                            max="10"
                            step="0.01"
                            value={reviewForm.score}
                            onChange={(event) => {

                                setReviewForm((previous) => ({
                                    ...previous,
                                    score: event.target.value,
                                }));

                            }}
                            className={inputClass}
                            placeholder="Example: 8.5"
                        />

                        {fieldError(reviewErrors, "score")}

                    </div>


                    <div>

                        <label className="mb-1 block text-sm font-medium">
                            Trainer Feedback *
                        </label>

                        <textarea
                            value={reviewForm.trainer_feedback}
                            onChange={(event) => {

                                setReviewForm((previous) => ({
                                    ...previous,
                                    trainer_feedback: event.target.value,
                                }));

                            }}
                            rows={5}
                            maxLength={3000}
                            required
                            className={inputClass}
                            placeholder="Explain strengths, mistakes and improvements..."
                        />

                        {fieldError(reviewErrors, "trainer_feedback")}

                    </div>


                    <button
                        type="submit"
                        disabled={reviewMutation.isPending}
                        className="inline-flex items-center gap-2 rounded-lg bg-blue-600 px-5 py-2 text-white disabled:opacity-50"
                    >

                        <Save size={17} />

                        {reviewMutation.isPending
                            ? "Saving Evaluation..."
                            : "Submit Evaluation"}

                    </button>

                </form>

            )}

        </div>

    );

}