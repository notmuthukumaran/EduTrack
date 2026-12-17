import { useState } from "react";
import { Link } from "react-router-dom";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { toast } from "sonner";

import {
    CalendarDays,
    Clock,
    CircleCheck,
    CircleX,
    Ban,
    Plus,
    RefreshCw,
    Eye,
    X,
    BarChart3,
} from "lucide-react";

import {
    getAdminLeaves,
    getStudentLeaves,
    applyStudentLeave,
} from "../../api/leaves";

import { useAuth } from "../../hooks/useAuth";
import useDebounce from "../../hooks/useDebounce";

import PageHeader from "../../components/common/PageHeader";
import LoadingState from "../../components/common/LoadingState";
import ErrorState from "../../components/common/ErrorState";


const inputClass =
    "w-full rounded-lg border border-slate-300 px-3 py-2 outline-none focus:border-blue-500";

const buttonClass =
    "inline-flex items-center justify-center gap-2 rounded-lg px-4 py-2 text-sm font-medium";


const statusColors = {
    pending: "bg-amber-100 text-amber-700",
    approved: "bg-green-100 text-green-700",
    rejected: "bg-red-100 text-red-700",
    cancelled: "bg-slate-200 text-slate-700",
};


function LeaveApplicationForm({ today, leaveTypes, onClose }) {

    const queryClient = useQueryClient();

    const [form, setForm] = useState({
        leave_type: "",
        start_date: today,
        end_date: today,
        reason: "",
    });

    const [errors, setErrors] = useState({});

    const mutation = useMutation({

        mutationFn: applyStudentLeave,

        onSuccess: async (data) => {

            toast.success(data.message);

            await Promise.all([
                queryClient.invalidateQueries({
                    queryKey: ["student-leaves"],
                }),
                queryClient.invalidateQueries({
                    queryKey: ["admin-leaves"],
                }),
                queryClient.invalidateQueries({
                    queryKey: ["dashboard"],
                }),
            ]);

            onClose();

        },

        onError: (error) => {

            const data = error.response?.data;

            setErrors(data?.errors || {});

            toast.error(
                data?.message ||
                data?.detail ||
                "Unable to submit leave."
            );

        },

    });


    const handleChange = (event) => {

        const { name, value } = event.target;

        setForm((previous) => ({

            ...previous,

            [name]: value,

            ...(name === "start_date" &&
                value > previous.end_date
                ? { end_date: value }
                : {}),

        }));

        setErrors((previous) => ({
            ...previous,
            [name]: undefined,
            __all__: undefined,
        }));

    };


    const handleSubmit = (event) => {

        event.preventDefault();

        if (mutation.isPending || mutation.isSuccess) return;

        mutation.mutate({
            ...form,
            reason: form.reason.trim(),
        });

    };


    const fieldError = (name) =>
        errors[name]?.map((item) => item.message).join(" ");


    const totalDays =
        form.start_date && form.end_date
            ? Math.max(
                0,
                Math.round(
                    (
                        new Date(form.end_date) -
                        new Date(form.start_date)
                    ) / 86400000
                ) + 1
            )
            : 0;


    return (

        <div className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm">

            <div className="mb-5 flex items-center justify-between">

                <h2 className="text-lg font-semibold">
                    Apply for Leave
                </h2>

                <button
                    type="button"
                    disabled={mutation.isPending}
                    onClick={onClose}
                    aria-label="Close application form"
                >
                    <X size={20} />
                </button>

            </div>

            <form onSubmit={handleSubmit} className="space-y-4">

                {fieldError("__all__") && (
                    <p className="rounded-lg bg-red-50 p-3 text-sm text-red-600">
                        {fieldError("__all__")}
                    </p>
                )}

                <div>

                    <label className="mb-1 block text-sm font-medium">
                        Leave Type
                    </label>

                    <select
                        name="leave_type"
                        value={form.leave_type}
                        onChange={handleChange}
                        className={inputClass}
                        required
                    >

                        <option value="">Select leave type</option>

                        {leaveTypes.map((item) => (
                            <option key={item.value} value={item.value}>
                                {item.label}
                            </option>
                        ))}

                    </select>

                    <p className="text-sm text-red-600">
                        {fieldError("leave_type")}
                    </p>

                </div>

                <div className="grid gap-4 md:grid-cols-2">

                    <div>

                        <label className="mb-1 block text-sm font-medium">
                            Start Date
                        </label>

                        <input
                            type="date"
                            name="start_date"
                            min={today}
                            value={form.start_date}
                            onChange={handleChange}
                            className={inputClass}
                            required
                        />

                        <p className="text-sm text-red-600">
                            {fieldError("start_date")}
                        </p>

                    </div>

                    <div>

                        <label className="mb-1 block text-sm font-medium">
                            End Date
                        </label>

                        <input
                            type="date"
                            name="end_date"
                            min={form.start_date || today}
                            value={form.end_date}
                            onChange={handleChange}
                            className={inputClass}
                            required
                        />

                        <p className="text-sm text-red-600">
                            {fieldError("end_date")}
                        </p>

                    </div>

                </div>

                <div className="rounded-lg bg-blue-50 p-3 text-blue-700">

                    Total Leave Days: <strong>{totalDays}</strong>

                </div>

                <div>

                    <label className="mb-1 block text-sm font-medium">
                        Reason
                    </label>

                    <textarea
                        name="reason"
                        value={form.reason}
                        onChange={handleChange}
                        rows={5}
                        maxLength={1000}
                        className={inputClass}
                        placeholder="Enter your reason for leave"
                        required
                    />

                    <div className="flex justify-between">

                        <p className="text-sm text-red-600">
                            {fieldError("reason")}
                        </p>

                        <p className="text-xs text-slate-500">
                            {form.reason.length}/1000
                        </p>

                    </div>

                </div>

                <button
                    type="submit"
                    disabled={
                        mutation.isPending ||
                        mutation.isSuccess ||
                        !form.reason.trim()
                    }
                    className={`${buttonClass} bg-blue-600 text-white disabled:opacity-50`}
                >

                    {mutation.isPending
                        ? "Submitting..."
                        : "Submit Application"}

                </button>

            </form>

        </div>

    );

}


export default function LeaveList() {

    const { user } = useAuth();

    const isAdmin = user?.role === "admin";

    const [search, setSearch] = useState("");
    const [status, setStatus] = useState("");
    const [leaveType, setLeaveType] = useState("");
    const [year, setYear] = useState("");
    const [page, setPage] = useState(1);
    const [showForm, setShowForm] = useState(false);

    const debouncedSearch = useDebounce(search, 400);

    const basePath = isAdmin
        ? "/admin/leaves"
        : "/student/leaves";


    const query = useQuery({

        queryKey: [
            isAdmin ? "admin-leaves" : "student-leaves",
            user?.id,
            debouncedSearch,
            status,
            leaveType,
            year,
            page,
        ],

        queryFn: () => {

            const params = {
                status,
                leave_type: leaveType,
                page,
            };

            return isAdmin
                ? getAdminLeaves({
                    ...params,
                    search: debouncedSearch,
                })
                : getStudentLeaves({
                    ...params,
                    year,
                });

        },

        enabled: Boolean(user),

        staleTime: 0,

    });


    const resetFilters = () => {

        setSearch("");
        setStatus("");
        setLeaveType("");
        setYear("");
        setPage(1);

    };


    if (query.isPending) {

        return <LoadingState message="Loading leave applications..." />;

    }


    if (query.isError) {

        return (

            <ErrorState
                title="Unable to load leaves"
                message={
                    query.error?.response?.data?.detail ||
                    query.error?.response?.data?.message ||
                    "Please try again."
                }
                onRetry={() => query.refetch()}
            />

        );

    }


    const data = query.data;

    const summary = data.summary;

    const cards = [

        {
            label: "Total Applications",
            value: summary.total,
            icon: CalendarDays,
            color: "text-blue-600 bg-blue-50",
        },

        {
            label: "Pending",
            value: summary.pending,
            icon: Clock,
            color: "text-amber-600 bg-amber-50",
        },

        {
            label: "Approved",
            value: summary.approved,
            icon: CircleCheck,
            color: "text-green-600 bg-green-50",
        },

        {
            label: "Rejected",
            value: summary.rejected,
            icon: CircleX,
            color: "text-red-600 bg-red-50",
        },

        {
            label: "Cancelled",
            value: summary.cancelled,
            icon: Ban,
            color: "text-slate-600 bg-slate-100",
        },

    ];


    if (!isAdmin) {

        cards.push({
            label: "Approved Leave Days",
            value: data.approved_days,
            icon: CalendarDays,
            color: "text-purple-600 bg-purple-50",
        });

    }


    return (

        <div className="space-y-6">

            <PageHeader
                title={isAdmin ? "Leave Management" : "My Leave Applications"}
                description={
                    isAdmin
                        ? "Manage student leave requests and approvals."
                        : "Apply for leave and track your applications."
                }
            >

                <div className="flex flex-wrap gap-2">
                    {isAdmin && (

    <Link
        to="/admin/leaves/analytics"
        className={`${buttonClass} bg-blue-600 text-white`}
    >

        <BarChart3 size={18} />

        Leave Analytics

    </Link>

)}

                    {!isAdmin && (

                        <button
                            onClick={() => setShowForm(!showForm)}
                            className={`${buttonClass} bg-blue-600 text-white`}
                        >

                            <Plus size={18} />
                            Apply Leave

                        </button>

                    )}

                    <button
                        onClick={() => query.refetch()}
                        disabled={query.isFetching}
                        className={`${buttonClass} border border-slate-300 bg-white`}
                    >

                        <RefreshCw
                            size={16}
                            className={query.isFetching ? "animate-spin" : ""}
                        />

                        Refresh

                    </button>

                </div>

            </PageHeader>


            <div className="grid grid-cols-2 gap-4 md:grid-cols-3 xl:grid-cols-5">

                {cards.map((card) => (

                    <div
                        key={card.label}
                        className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm"
                    >

                        <div className={`mb-3 inline-flex rounded-lg p-2 ${card.color}`}>

                            <card.icon size={22} />

                        </div>

                        <p className="text-sm text-slate-500">
                            {card.label}
                        </p>

                        <p className="mt-1 text-2xl font-bold text-slate-900">
                            {card.value}
                        </p>

                    </div>

                ))}

            </div>


            {!isAdmin && showForm && (

                <LeaveApplicationForm
                    today={data.today}
                    leaveTypes={data.leave_types}
                    onClose={() => setShowForm(false)}
                />

            )}


            <div className="rounded-xl border border-slate-200 bg-white p-4">

                <div className="grid gap-3 md:grid-cols-4">

                    {isAdmin ? (

                        <input
                            type="search"
                            value={search}
                            placeholder="Search student..."
                            className={inputClass}
                            onChange={(event) => {
                                setSearch(event.target.value);
                                setPage(1);
                            }}
                        />

                    ) : (

                        <select
                            value={year}
                            className={inputClass}
                            onChange={(event) => {
                                setYear(event.target.value);
                                setPage(1);
                            }}
                        >

                            <option value="">All Years</option>

                            {data.available_years.map((item) => (

                                <option key={item} value={item}>
                                    {item}
                                </option>

                            ))}

                        </select>

                    )}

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

                    <select
                        value={leaveType}
                        className={inputClass}
                        onChange={(event) => {
                            setLeaveType(event.target.value);
                            setPage(1);
                        }}
                    >

                        <option value="">All Leave Types</option>

                        {data.leave_types.map((item) => (

                            <option key={item.value} value={item.value}>
                                {item.label}
                            </option>

                        ))}

                    </select>

                    <button
                        onClick={resetFilters}
                        className={`${buttonClass} bg-slate-100 text-slate-700`}
                    >
                        Reset Filters
                    </button>

                </div>

            </div>


            <div className="overflow-hidden rounded-xl border border-slate-200 bg-white">

                <div className="overflow-x-auto">

                    <table className="w-full whitespace-nowrap text-left text-sm">

                        <thead className="bg-slate-50 text-slate-600">

                            <tr>

                                <th className="p-4">Application</th>

                                {isAdmin && <th className="p-4">Student</th>}

                                <th className="p-4">Leave Type</th>
                                <th className="p-4">Start Date</th>
                                <th className="p-4">End Date</th>
                                <th className="p-4">Days</th>
                                <th className="p-4">Status</th>
                                <th className="p-4">Actions</th>

                            </tr>

                        </thead>

                        <tbody className="divide-y divide-slate-100">

                            {data.results.map((leave) => (

                                <tr key={leave.id} className="hover:bg-slate-50">

                                    <td className="p-4 font-medium">
                                        {leave.application_number}
                                    </td>

                                    {isAdmin && (

                                        <td className="p-4">

                                            <p className="font-medium">
                                                {leave.student_name}
                                            </p>

                                            <p className="text-xs text-slate-500">
                                                {leave.student_code}
                                            </p>

                                        </td>

                                    )}

                                    <td className="p-4">
                                        {leave.leave_type_display}
                                    </td>

                                    <td className="p-4">
                                        {leave.start_date}
                                    </td>

                                    <td className="p-4">
                                        {leave.end_date}
                                    </td>

                                    <td className="p-4">
                                        {leave.total_days}
                                    </td>

                                    <td className="p-4">

                                        <span className={`rounded-full px-3 py-1 text-xs font-medium ${statusColors[leave.status] || ""}`}>

                                            {leave.status_display}

                                        </span>

                                    </td>

                                    <td className="p-4">

                                        <Link
                                            to={`${basePath}/${leave.id}`}
                                            className="inline-flex items-center gap-1 font-medium text-blue-600"
                                        >

                                            <Eye size={16} />

                                            {isAdmin && leave.can_review
                                                ? "Review"
                                                : "View Details"}

                                        </Link>

                                    </td>

                                </tr>

                            ))}

                            {!data.results.length && (

                                <tr>

                                    <td
                                        colSpan={isAdmin ? 8 : 7}
                                        className="p-12 text-center text-slate-500"
                                    >

                                        No leave applications found.

                                    </td>

                                </tr>

                            )}

                        </tbody>

                    </table>

                </div>

                <div className="flex flex-wrap items-center justify-between gap-3 border-t p-4">

                    <p className="text-sm text-slate-500">

                        Total records: {data.count}

                    </p>

                    <div className="flex items-center gap-3">

                        <button
                            disabled={!data.previous}
                            onClick={() => setPage(page - 1)}
                            className={`${buttonClass} border disabled:opacity-40`}
                        >
                            Previous
                        </button>

                        <span className="text-sm">
                            Page {page}
                        </span>

                        <button
                            disabled={!data.next}
                            onClick={() => setPage(page + 1)}
                            className={`${buttonClass} border disabled:opacity-40`}
                        >
                            Next
                        </button>

                    </div>

                </div>

            </div>

        </div>

    );

}