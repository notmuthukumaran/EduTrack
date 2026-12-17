import { useState } from "react";
import { Link, useParams } from "react-router-dom";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { toast } from "sonner";

import {
    ArrowLeft,
    CalendarDays,
    CircleCheck,
    CircleX,
    Ban,
    History,
    User,
} from "lucide-react";

import {
    getAdminLeaveDetail,
    getStudentLeaveDetail,
    reviewLeave,
    cancelAdminLeave,
    cancelStudentLeave,
    getLeaveAuditHistory,
} from "../../api/leaves";

import { useAuth } from "../../hooks/useAuth";

import PageHeader from "../../components/common/PageHeader";
import LoadingState from "../../components/common/LoadingState";
import ErrorState from "../../components/common/ErrorState";


const buttonClass =
    "inline-flex items-center justify-center gap-2 rounded-lg px-4 py-2 text-sm font-medium disabled:opacity-50";


const statusColors = {
    pending: "bg-amber-100 text-amber-700",
    approved: "bg-green-100 text-green-700",
    rejected: "bg-red-100 text-red-700",
    cancelled: "bg-slate-200 text-slate-700",
};


function formatDateTime(value) {

    if (!value) return "—";

    return new Date(value).toLocaleString("en-IN", {
        dateStyle: "medium",
        timeStyle: "short",
    });

}


function DetailItem({ label, value }) {

    return (

        <div>

            <p className="mb-1 text-sm text-slate-500">
                {label}
            </p>

            <p className="break-words font-medium text-slate-900">
                {value || "—"}
            </p>

        </div>

    );

}


function LeaveAuditHistory({ id }) {

    const [page, setPage] = useState(1);

    const [action, setAction] = useState("");


    const query = useQuery({

        queryKey: ["leave-audit", id, action, page],

        queryFn: () => getLeaveAuditHistory(id, {
            action,
            page,
        }),

        staleTime: 0,

    });


    if (query.isPending) {

        return <LoadingState message="Loading audit history..." />;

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

        <div className="space-y-4 rounded-xl border border-slate-200 bg-white p-6">

            <div className="flex flex-wrap items-center justify-between gap-3">

                <h2 className="flex items-center gap-2 text-lg font-semibold">

                    <History size={20} />

                    Leave Audit History

                </h2>

                <select
                    value={action}
                    onChange={(event) => {
                        setAction(event.target.value);
                        setPage(1);
                    }}
                    className="rounded-lg border border-slate-300 px-3 py-2 text-sm"
                >

                    <option value="">All Actions</option>

                    {data.action_choices.map((item) => (

                        <option key={item.value} value={item.value}>
                            {item.label}
                        </option>

                    ))}

                </select>

            </div>

            {data.results.map((log) => {

                const previous = log.previous_data || {};

                const updated = log.updated_data || {};

                const changedFields = [
                    ...new Set([
                        ...Object.keys(previous),
                        ...Object.keys(updated),
                    ]),
                ].filter(
                    (key) =>
                        JSON.stringify(previous[key]) !==
                        JSON.stringify(updated[key])
                );


                return (

                    <div
                        key={log.id}
                        className="rounded-lg border border-slate-200 p-4"
                    >

                        <div className="flex flex-wrap justify-between gap-2">

                            <p className="font-semibold">
                                {log.action_display}
                            </p>

                            <span className="text-xs text-slate-500">
                                {formatDateTime(log.created_at)}
                            </span>

                        </div>

                        <p className="mt-1 text-sm text-slate-600">

                            Performed by: {log.performed_by_name}

                        </p>

                        {log.remarks && (

                            <p className="mt-2 whitespace-pre-wrap text-sm">
                                {log.remarks}
                            </p>

                        )}

                        <details className="mt-3">

                            <summary className="cursor-pointer text-sm font-medium text-blue-600">

                                View Changes ({changedFields.length})

                            </summary>

                            <div className="mt-3 overflow-x-auto">

                                <table className="w-full text-left text-sm">

                                    <thead className="bg-slate-50">

                                        <tr>

                                            <th className="p-2">Field</th>
                                            <th className="p-2">Previous</th>
                                            <th className="p-2">Updated</th>

                                        </tr>

                                    </thead>

                                    <tbody>

                                        {changedFields.map((key) => (

                                            <tr key={key} className="border-t">

                                                <td className="p-2 capitalize">
                                                    {key.replaceAll("_", " ")}
                                                </td>

                                                <td className="break-words p-2 text-red-600">
                                                    {String(previous[key] ?? "—")}
                                                </td>

                                                <td className="break-words p-2 text-green-700">
                                                    {String(updated[key] ?? "—")}
                                                </td>

                                            </tr>

                                        ))}

                                    </tbody>

                                </table>

                            </div>

                        </details>

                    </div>

                );

            })}

            {!data.results.length && (

                <p className="py-6 text-center text-sm text-slate-500">
                    No audit records found.
                </p>

            )}

            <div className="flex items-center justify-between">

                <span className="text-sm text-slate-500">
                    {data.count} audit records
                </span>

                <div className="flex items-center gap-3">

                    <button
                        disabled={!data.previous}
                        onClick={() => setPage(page - 1)}
                        className={`${buttonClass} border`}
                    >
                        Previous
                    </button>

                    <span className="text-sm">{page}</span>

                    <button
                        disabled={!data.next}
                        onClick={() => setPage(page + 1)}
                        className={`${buttonClass} border`}
                    >
                        Next
                    </button>

                </div>

            </div>

        </div>

    );

}


export default function LeaveDetail() {

    const { id } = useParams();

    const { user } = useAuth();

    const queryClient = useQueryClient();

    const isAdmin = user?.role === "admin";

    const [action, setAction] = useState("");

    const [remarks, setRemarks] = useState("");

    const [errors, setErrors] = useState({});

    const [confirmed, setConfirmed] = useState(false);

    const [showAudit, setShowAudit] = useState(false);


    const basePath = isAdmin
        ? "/admin/leaves"
        : "/student/leaves";


    const query = useQuery({

        queryKey: [
            "leave-detail",
            user?.id,
            id,
        ],

        queryFn: () =>
            isAdmin
                ? getAdminLeaveDetail(id)
                : getStudentLeaveDetail(id),

        enabled: Boolean(user),

        staleTime: 0,

    });


    const mutation = useMutation({

        mutationFn: ({ selectedAction, text }) => {

            if (selectedAction === "cancelled") {

                const payload = {
                    cancellation_reason: text,
                };

                return isAdmin
                    ? cancelAdminLeave(id, payload)
                    : cancelStudentLeave(id, payload);

            }

            return reviewLeave(id, {

                decision: selectedAction,

                admin_remarks: text,

            });

        },


        onSuccess: async (data) => {

            toast.success(data.message);

            queryClient.setQueryData(
                ["leave-detail", user?.id, id],
                (previous) => ({
                    ...previous,
                    leave: data.leave,
                })
            );

            setAction("");
            setRemarks("");
            setErrors({});
            setConfirmed(false);

            const keys = [

                "admin-leaves",
                "student-leaves",
                "leave-detail",
                "leave-audit",
                "leave-analytics",
                "attendance",
                "admin-attendance",
                "student-attendance",
                "attendance-history",
                "dashboard",
                "notifications",

            ];

            await Promise.all(

                keys.map((key) =>

                    queryClient.invalidateQueries({
                        queryKey: [key],
                    })

                )

            );

        },


        onError: (error) => {

            const data = error.response?.data;

            setErrors(data?.errors || {});

            toast.error(
                data?.message ||
                data?.detail ||
                "Unable to process application."
            );

            if (error.response?.status === 409) {

                query.refetch();

            }

        },

    });


    const selectAction = (value) => {

        mutation.reset();

        setAction(value);
        setRemarks("");
        setErrors({});
        setConfirmed(false);

    };


    const handleSubmit = (event) => {

        event.preventDefault();

        if (!confirmed || mutation.isPending || mutation.isSuccess) return;

        mutation.mutate({

            selectedAction: action,

            text: remarks.trim(),

        });

    };


    if (query.isPending) {

        return <LoadingState message="Loading leave details..." />;

    }


    if (query.isError) {

        return (

            <ErrorState
                title="Unable to load leave details"
                message={
                    query.error?.response?.data?.detail ||
                    "Please try again."
                }
                onRetry={() => query.refetch()}
            />

        );

    }


    const leave = query.data.leave;

    const remarksRequired =
        action === "rejected" ||
        action === "cancelled";


    const actionAllowed =
        action === "cancelled"
            ? leave.can_cancel
            : isAdmin && leave.can_review;


    const actionLabel = {

        approved: "Approve Leave",

        rejected: "Reject Leave",

        cancelled: "Cancel Leave",

    }[action];


    return (

        <div className="space-y-6">

            <Link
                to={basePath}
                className="inline-flex items-center gap-2 text-sm font-medium text-blue-600"
            >

                <ArrowLeft size={18} />

                Back to Leave Applications

            </Link>


            <PageHeader
                title={`Leave Application ${leave.application_number}`}
                description="View application information and status."
            >

                <span className={`rounded-full px-4 py-2 text-sm font-semibold ${statusColors[leave.status] || ""}`}>

                    {leave.status_display}

                </span>

            </PageHeader>


            {isAdmin && (

                <div className="rounded-xl border border-slate-200 bg-white p-6">

                    <h2 className="mb-4 flex items-center gap-2 text-lg font-semibold">

                        <User size={20} />

                        Student Information

                    </h2>

                    <div className="grid gap-4 md:grid-cols-3">

                        <DetailItem
                            label="Student Name"
                            value={leave.student_name}
                        />

                        <DetailItem
                            label="Student ID"
                            value={leave.student_code}
                        />

                        <DetailItem
                            label="Student Status"
                            value={leave.student_status}
                        />

                    </div>

                </div>

            )}


            <div className="rounded-xl border border-slate-200 bg-white p-6">

                <h2 className="mb-5 flex items-center gap-2 text-lg font-semibold">

                    <CalendarDays size={20} />

                    Leave Information

                </h2>

                <div className="grid gap-6 sm:grid-cols-2 lg:grid-cols-4">

                    <DetailItem
                        label="Leave Type"
                        value={leave.leave_type_display}
                    />

                    <DetailItem
                        label="Start Date"
                        value={leave.start_date}
                    />

                    <DetailItem
                        label="End Date"
                        value={leave.end_date}
                    />

                    <DetailItem
                        label="Total Days"
                        value={leave.total_days}
                    />

                    <DetailItem
                        label="Applied At"
                        value={formatDateTime(leave.applied_at)}
                    />

                    <DetailItem
                        label="Status"
                        value={leave.status_display}
                    />

                </div>

                <div className="mt-6 border-t border-slate-200 pt-4">

                    <p className="mb-2 text-sm font-medium text-slate-500">
                        Leave Reason
                    </p>

                    <p className="whitespace-pre-wrap break-words rounded-lg bg-slate-50 p-4">

                        {leave.reason}

                    </p>

                </div>

            </div>


            {leave.reviewed_at && (

                <div className="rounded-xl border border-slate-200 bg-white p-6">

                    <h2 className="mb-4 text-lg font-semibold">
                        Review Information
                    </h2>

                    <div className="grid gap-4 md:grid-cols-2">

                        {isAdmin && (

                            <DetailItem
                                label="Reviewed By"
                                value={leave.reviewed_by_name}
                            />

                        )}

                        <DetailItem
                            label="Reviewed At"
                            value={formatDateTime(leave.reviewed_at)}
                        />

                    </div>

                    <p className="mt-4 text-sm text-slate-500">
                        Administrator Remarks
                    </p>

                    <p className="mt-2 whitespace-pre-wrap break-words rounded-lg bg-slate-50 p-4">

                        {leave.admin_remarks || "No remarks provided."}

                    </p>

                </div>

            )}


            {leave.status === "cancelled" && (

                <div className="rounded-xl border border-slate-300 bg-slate-50 p-6">

                    <h2 className="mb-4 text-lg font-semibold">
                        Cancellation Information
                    </h2>

                    <div className="grid gap-4 md:grid-cols-2">

                        {isAdmin && (

                            <DetailItem
                                label="Cancelled By"
                                value={leave.cancelled_by_name}
                            />

                        )}

                        <DetailItem
                            label="Cancelled At"
                            value={formatDateTime(leave.cancelled_at)}
                        />

                    </div>

                    <p className="mt-4 text-sm text-slate-500">
                        Cancellation Reason
                    </p>

                    <p className="mt-2 whitespace-pre-wrap break-words">

                        {leave.cancellation_reason}

                    </p>

                </div>

            )}


            <div className="flex flex-wrap gap-3">

                {isAdmin && leave.can_review && (

                    <>

                        <button
                            disabled={mutation.isPending}
                            onClick={() => selectAction("approved")}
                            className={`${buttonClass} bg-green-600 text-white`}
                        >

                            <CircleCheck size={18} />

                            Approve Leave

                        </button>

                        <button
                            disabled={mutation.isPending}
                            onClick={() => selectAction("rejected")}
                            className={`${buttonClass} bg-red-600 text-white`}
                        >

                            <CircleX size={18} />

                            Reject Leave

                        </button>

                    </>

                )}

                {leave.can_cancel && (

                    <button
                        disabled={mutation.isPending}
                        onClick={() => selectAction("cancelled")}
                        className={`${buttonClass} border border-red-300 text-red-600`}
                    >

                        <Ban size={18} />

                        Cancel Leave

                    </button>

                )}

                {isAdmin && (

                    <button
                        onClick={() => setShowAudit(!showAudit)}
                        className={`${buttonClass} border border-slate-300 bg-white`}
                    >

                        <History size={18} />

                        {showAudit ? "Hide Audit History" : "View Audit History"}

                    </button>

                )}

            </div>


            {action && actionAllowed && (

                <div className="rounded-xl border border-slate-200 bg-white p-6">

                    <h2 className="mb-4 text-lg font-semibold">

                        {actionLabel}

                    </h2>

                    <form onSubmit={handleSubmit} className="space-y-4">

                        <label className="block text-sm font-medium">

                            {action === "cancelled"
                                ? "Cancellation Reason"
                                : "Administrator Remarks"}

                            {remarksRequired && " *"}

                        </label>

                        <textarea
                            rows={5}
                            value={remarks}
                            onChange={(event) => setRemarks(event.target.value)}
                            maxLength={1000}
                            required={remarksRequired}
                            className="w-full rounded-lg border border-slate-300 p-3 outline-none focus:border-blue-500"
                            placeholder="Enter your remarks..."
                        />

                        <p className="text-right text-xs text-slate-500">

                            {remarks.length}/1000

                        </p>

                        {Object.entries(errors).map(([field, messages]) => (

                            <div key={field} className="text-sm text-red-600">

                                {messages.map((item, index) => (

                                    <p key={index}>{item.message}</p>

                                ))}

                            </div>

                        ))}

                        {action === "approved" && (

                            <p className="rounded-lg bg-blue-50 p-3 text-sm text-blue-700">

                                Eligible absent attendance records will be updated
                                automatically.

                            </p>

                        )}

                        {action === "cancelled" && leave.status === "approved" && (

                            <p className="rounded-lg bg-amber-50 p-3 text-sm text-amber-700">

                                Eligible attendance records will be restored.
                                Existing manual corrections will be preserved.

                            </p>

                        )}

                        <label className="flex items-center gap-2 text-sm">

                            <input
                                type="checkbox"
                                checked={confirmed}
                                onChange={(event) => setConfirmed(event.target.checked)}
                            />

                            I confirm this action.

                        </label>

                        <div className="flex flex-wrap gap-3">

                            <button
                                type="submit"
                                disabled={
                                    !confirmed ||
                                    mutation.isPending ||
                                    mutation.isSuccess ||
                                    (remarksRequired && !remarks.trim())
                                }
                                className={`${buttonClass} ${
                                    action === "approved"
                                        ? "bg-green-600"
                                        : "bg-red-600"
                                } text-white`}
                            >

                                {mutation.isPending
                                    ? "Processing..."
                                    : actionLabel}

                            </button>

                            <button
                                type="button"
                                disabled={mutation.isPending}
                                onClick={() => selectAction("")}
                                className={`${buttonClass} border border-slate-300`}
                            >

                                Close

                            </button>

                        </div>

                    </form>

                </div>

            )}


            {isAdmin && showAudit && (

                <LeaveAuditHistory id={id} />

            )}

        </div>

    );

}