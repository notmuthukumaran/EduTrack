import { useState } from "react";
import { Link } from "react-router-dom";
import { useQuery } from "@tanstack/react-query";
import { toast } from "sonner";

import {
    ArrowLeft,
    CalendarDays,
    Clock,
    CircleCheck,
    CircleX,
    Ban,
    Download,
    RefreshCw,
    Users,
    Percent,
} from "lucide-react";

import {
    ResponsiveContainer,
    BarChart,
    Bar,
    XAxis,
    YAxis,
    CartesianGrid,
    Tooltip,
    Legend,
    PieChart,
    Pie,
    Cell,
} from "recharts";

import {
    getLeaveAnalytics,
    exportLeaveAnalytics,
} from "../../api/leaves";

import useDebounce from "../../hooks/useDebounce";

import PageHeader from "../../components/common/PageHeader";
import LoadingState from "../../components/common/LoadingState";
import ErrorState from "../../components/common/ErrorState";


const COLORS = [
    "#2563eb",
    "#16a34a",
    "#f59e0b",
    "#8b5cf6",
];


const inputClass =
    "w-full rounded-lg border border-slate-300 px-3 py-2 outline-none focus:border-blue-500";


const buttonClass =
    "inline-flex items-center justify-center gap-2 rounded-lg px-4 py-2 text-sm font-medium disabled:opacity-50";


export default function LeaveAnalytics() {

    const [year, setYear] = useState(
        String(new Date().getFullYear())
    );

    const [month, setMonth] = useState("0");

    const [search, setSearch] = useState("");

    const [isExporting, setIsExporting] = useState(false);

    const debouncedSearch = useDebounce(search, 400);


    const query = useQuery({

        queryKey: [
            "leave-analytics",
            year,
            month,
            debouncedSearch,
        ],

        queryFn: () => getLeaveAnalytics({

            year,

            month,

            search: debouncedSearch,

        }),

        staleTime: 0,

        placeholderData: (previous) => previous,

    });


    const handleExport = async () => {

        if (
            isExporting ||
            query.isFetching ||
            !query.data
        ) return;

        setIsExporting(true);

        try {

            const filters = query.data.filters;

            const blob = await exportLeaveAnalytics(
                filters
            );

            const url = URL.createObjectURL(blob);

            const link = document.createElement("a");

            link.href = url;

            link.download =
                `EduTrack_Leave_Report_${filters.year}_${filters.month}.csv`;

            document.body.appendChild(link);

            link.click();

            link.remove();

            setTimeout(
                () => URL.revokeObjectURL(url),
                1000
            );

            toast.success(
                "Leave report downloaded successfully."
            );

        } catch {

            toast.error(
                "Unable to export leave report."
            );

        } finally {

            setIsExporting(false);

        }

    };


    const resetFilters = () => {

        setYear(
            String(new Date().getFullYear())
        );

        setMonth("0");

        setSearch("");

    };


    if (query.isPending) {

        return (
            <LoadingState message="Loading leave analytics..." />
        );

    }


    if (query.isError) {

        return (

            <ErrorState
                title="Unable to load leave analytics"
                message={
                    query.error?.response?.data?.message ||
                    "Please try again."
                }
                onRetry={() => query.refetch()}
            />

        );

    }


    const data = query.data;

    const analytics = data.analytics;

    const summary = analytics.summary;


    const cards = [

        {
            label: "Total Applications",
            value: summary.total,
            icon: CalendarDays,
            color: "bg-blue-50 text-blue-600",
        },

        {
            label: "Pending",
            value: summary.pending,
            icon: Clock,
            color: "bg-amber-50 text-amber-600",
        },

        {
            label: "Approved",
            value: summary.approved,
            icon: CircleCheck,
            color: "bg-green-50 text-green-600",
        },

        {
            label: "Rejected",
            value: summary.rejected,
            icon: CircleX,
            color: "bg-red-50 text-red-600",
        },

        {
            label: "Cancelled",
            value: summary.cancelled,
            icon: Ban,
            color: "bg-slate-100 text-slate-600",
        },

        {
            label: "Approved Calendar Days",
            value: analytics.approved_days,
            icon: CalendarDays,
            color: "bg-purple-50 text-purple-600",
        },

        {
            label: "Approval Percentage",
            value: `${analytics.approval_percentage}%`,
            icon: Percent,
            color: "bg-emerald-50 text-emerald-600",
        },

        {
            label: "Total Students",
            value: analytics.total_students,
            icon: Users,
            color: "bg-indigo-50 text-indigo-600",
        },

    ];


    const hasLeaveTypes =
        analytics.leave_type_report.some(
            (item) => item.count > 0
        );


    return (

        <div className="space-y-6">

            <Link
                to="/admin/leaves"
                className="inline-flex items-center gap-2 text-sm font-medium text-blue-600"
            >

                <ArrowLeft size={18} />

                Back to Leave Management

            </Link>


            <PageHeader
                title="Leave Analytics"
                description="Monitor student leave applications and absence trends."
            >

                <div className="flex flex-wrap gap-2">

                    <button
                        onClick={() => query.refetch()}
                        disabled={query.isFetching}
                        className={`${buttonClass} border bg-white`}
                    >

                        <RefreshCw
                            size={17}
                            className={
                                query.isFetching
                                    ? "animate-spin"
                                    : ""
                            }
                        />

                        Refresh

                    </button>

                    <button
                        onClick={handleExport}
                        disabled={
                            isExporting ||
                            query.isFetching ||
                            search !== debouncedSearch
                        }
                        className={`${buttonClass} bg-green-600 text-white`}
                    >

                        <Download size={17} />

                        {isExporting
                            ? "Exporting..."
                            : "Export CSV"}

                    </button>

                </div>

            </PageHeader>


            {/* Filters */}

            <div className="rounded-xl border border-slate-200 bg-white p-4">

                <div className="grid gap-4 md:grid-cols-4">

                    <div>

                        <label className="mb-1 block text-sm font-medium">
                            Year
                        </label>

                        <select
                            value={year}
                            onChange={(event) =>
                                setYear(event.target.value)
                            }
                            className={inputClass}
                        >

                            {data.available_years.map((item) => (

                                <option key={item} value={item}>
                                    {item}
                                </option>

                            ))}

                        </select>

                    </div>

                    <div>

                        <label className="mb-1 block text-sm font-medium">
                            Month
                        </label>

                        <select
                            value={month}
                            onChange={(event) =>
                                setMonth(event.target.value)
                            }
                            className={inputClass}
                        >

                            <option value="0">
                                All Months
                            </option>

                            {data.available_months.map((item) => (

                                <option
                                    key={item.value}
                                    value={item.value}
                                >

                                    {item.label}

                                </option>

                            ))}

                        </select>

                    </div>

                    <div>

                        <label className="mb-1 block text-sm font-medium">
                            Search Student
                        </label>

                        <input
                            type="search"
                            value={search}
                            onChange={(event) =>
                                setSearch(event.target.value)
                            }
                            placeholder="Student name or ID"
                            className={inputClass}
                        />

                    </div>

                    <div className="flex items-end">

                        <button
                            onClick={resetFilters}
                            className={`${buttonClass} w-full bg-slate-100`}
                        >

                            Reset Filters

                        </button>

                    </div>

                </div>

                <p className="mt-4 text-sm text-slate-500">

                    Reporting Period: {analytics.period_start}
                    {" to "}
                    {analytics.period_end}

                </p>

            </div>


            {/* Summary Cards */}

            <div className="grid grid-cols-2 gap-4 lg:grid-cols-4">

                {cards.map((card) => (

                    <div
                        key={card.label}
                        className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm"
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


            {/* Charts */}

            <div className="grid gap-6 xl:grid-cols-2">

                <div className="min-w-0 rounded-xl border border-slate-200 bg-white p-5">

                    <h2 className="text-lg font-semibold">

                        Monthly Leave Applications

                    </h2>

                    <p className="mb-5 text-sm text-slate-500">

                        Full selected year: {data.filters.year}

                    </p>

                    <ResponsiveContainer width="100%" height={320}>

                        <BarChart data={analytics.monthly_report}>

                            <CartesianGrid strokeDasharray="3 3" />

                            <XAxis dataKey="month" />

                            <YAxis allowDecimals={false} />

                            <Tooltip />

                            <Legend />

                            <Bar
                                dataKey="total"
                                name="Total"
                                fill="#2563eb"
                                radius={[4, 4, 0, 0]}
                            />

                            <Bar
                                dataKey="approved"
                                name="Approved"
                                fill="#16a34a"
                                radius={[4, 4, 0, 0]}
                            />

                            <Bar
                                dataKey="rejected"
                                name="Rejected"
                                fill="#dc2626"
                                radius={[4, 4, 0, 0]}
                            />

                        </BarChart>

                    </ResponsiveContainer>

                </div>


                <div className="min-w-0 rounded-xl border border-slate-200 bg-white p-5">

                    <h2 className="text-lg font-semibold">

                        Leave Type Distribution

                    </h2>

                    <p className="mb-5 text-sm text-slate-500">

                        Applications within the selected period

                    </p>

                    {hasLeaveTypes ? (

                        <ResponsiveContainer width="100%" height={320}>

                            <PieChart>

                                <Pie
                                    data={analytics.leave_type_report}
                                    dataKey="count"
                                    nameKey="type"
                                    innerRadius={65}
                                    outerRadius={105}
                                    paddingAngle={3}
                                >

                                    {analytics.leave_type_report.map(
                                        (item, index) => (

                                            <Cell
                                                key={item.type}
                                                fill={
                                                    COLORS[
                                                        index % COLORS.length
                                                    ]
                                                }
                                            />

                                        )
                                    )}

                                </Pie>

                                <Tooltip />

                                <Legend />

                            </PieChart>

                        </ResponsiveContainer>

                    ) : (

                        <div className="flex h-80 items-center justify-center text-slate-500">

                            No leave applications available.

                        </div>

                    )}

                </div>

            </div>


            {/* Student-wise Report */}

            <div className="overflow-hidden rounded-xl border border-slate-200 bg-white">

                <div className="border-b border-slate-200 p-5">

                    <h2 className="text-lg font-semibold">

                        Student-wise Leave Report

                    </h2>

                    <p className="text-sm text-slate-500">

                        Individual student leave statistics

                    </p>

                </div>

                <div className="overflow-x-auto">

                    <table className="w-full whitespace-nowrap text-left text-sm">

                        <thead className="bg-slate-50 text-slate-600">

                            <tr>

                                <th className="p-4">Student ID</th>

                                <th className="p-4">Student Name</th>

                                <th className="p-4">Total</th>

                                <th className="p-4">Pending</th>

                                <th className="p-4">Approved</th>

                                <th className="p-4">Rejected</th>

                                <th className="p-4">Cancelled</th>

                                <th className="p-4">Approved Days</th>

                            </tr>

                        </thead>

                        <tbody className="divide-y divide-slate-100">

                            {analytics.student_report.map((student) => (

                                <tr
                                    key={student.student_id}
                                    className="hover:bg-slate-50"
                                >

                                    <td className="p-4 font-medium">
                                        {student.student_id}
                                    </td>

                                    <td className="p-4">
                                        {student.student_name}
                                    </td>

                                    <td className="p-4">
                                        {student.total}
                                    </td>

                                    <td className="p-4 text-amber-600">
                                        {student.pending}
                                    </td>

                                    <td className="p-4 text-green-600">
                                        {student.approved}
                                    </td>

                                    <td className="p-4 text-red-600">
                                        {student.rejected}
                                    </td>

                                    <td className="p-4 text-slate-600">
                                        {student.cancelled}
                                    </td>

                                    <td className="p-4 font-semibold text-blue-600">
                                        {student.approved_days}
                                    </td>

                                </tr>

                            ))}

                            {!analytics.student_report.length && (

                                <tr>

                                    <td
                                        colSpan={8}
                                        className="p-10 text-center text-slate-500"
                                    >

                                        No students found.

                                    </td>

                                </tr>

                            )}

                        </tbody>

                    </table>

                </div>

            </div>


            {/* Report Notes */}

            <div className="rounded-xl border border-blue-100 bg-blue-50 p-4 text-sm text-blue-700">

                <h3 className="mb-2 font-semibold">

                    Report Information

                </h3>

                <ul className="list-disc space-y-1 pl-5">

                    <li>
                        Approved days represent calendar leave days
                        within the selected period.
                    </li>

                    <li>
                        Approval percentage is calculated using
                        approved and rejected applications.
                    </li>

                    <li>
                        Monthly charts use application submission
                        dates for the full selected year.
                    </li>

                    <li>
                        Other reports use leave dates overlapping
                        the selected reporting period.
                    </li>

                </ul>

            </div>

        </div>

    );

}