import { useState } from "react";
import { Link, useParams } from "react-router-dom";
import { useQuery } from "@tanstack/react-query";
import { Download } from "lucide-react";
import { toast } from "sonner";

import { exportReport } from "../../../api/reports";
import useDebounce from "../../../hooks/useDebounce";

import PageHeader from "../../../components/common/PageHeader";
import LoadingState from "../../../components/common/LoadingState";
import ErrorState from "../../../components/common/ErrorState";
import Pagination from "../../../components/common/Pagination";

import { reportConfig } from "./reportConfig";

import {
    ReportSummary,
    ReportTable,
    ReportChart,
} from "./ReportComponents";

import {
    downloadFile,
    formatLabel,
} from "./reportUtils";


const inputClass =
    "w-full rounded-lg border border-slate-300 px-3 py-2";


export default function ReportPage() {

    const { type } = useParams();

    const config = reportConfig[type];

    if (!config) {
        return <ErrorState title="Report not found" />;
    }

    return (
        <ReportContent
            key={type}
            type={type}
            config={config}
        />
    );

}


function ReportContent({ type, config }) {

    const [search, setSearch] = useState("");
    const [filters, setFilters] = useState({});
    const [page, setPage] = useState(1);
    const [exporting, setExporting] = useState("");

    const debouncedSearch = useDebounce(search, 400);

    const params = {
        ...filters,
        search: debouncedSearch,
        page,
    };

    const query = useQuery({
        queryKey: ["report", type, params],
        queryFn: () => config.fetch(params),
    });


    async function handleExport(format) {

        setExporting(format);

        try {

            const blob = await exportReport(type, format, {
                ...filters,
                search,
            });

            downloadFile(blob, `${type}.${format}`);

            toast.success("Report downloaded successfully.");

        } catch {

            toast.error("Unable to export report.");

        } finally {

            setExporting("");

        }

    }


    function changeFilter(key, value) {

        setFilters((previous) => ({
            ...previous,
            [key]: value,
        }));

        setPage(1);

    }


    if (query.isPending) {
        return <LoadingState message="Loading report..." />;
    }

    if (query.isError) {
        return (
            <ErrorState
                title="Unable to load report"
                onRetry={() => query.refetch()}
            />
        );
    }

    const data = query.data;


    const choices = {

        course: data.courses.map((course) => ({
            value: course.id,
            label: course.course_name,
        })),

        status: (config.statuses || []).map((status) => ({
            value: status,
            label: formatLabel(status),
        })),

        year: data.years.map((year) => ({
            value: year,
            label: year,
        })),

        month: [
            ...(type === "financial"
                ? [{ value: 0, label: "Full Year" }]
                : []),
            ...data.months,
        ],

        progress_level: [
            "Excellent",
            "Good",
            "Average",
            "Needs Improvement",
            "No Activity",
        ].map((value) => ({
            value,
            label: value,
        })),

        payment_status: [
            "Fully Paid",
            "Partially Paid",
            "Unpaid",
        ].map((value) => ({
            value,
            label: value,
        })),

    };


    return (

        <div className="space-y-6">

            <PageHeader
                title={config.title}
                description="View, filter and export institute reports."
            >

                <Link
                    to="/admin/reports"
                    className="rounded-lg border bg-white px-4 py-2"
                >
                    Back to Reports
                </Link>

            </PageHeader>


            <ReportSummary summary={data.summary} />


            <div className="grid gap-3 rounded-xl border bg-white p-4 md:grid-cols-3 xl:grid-cols-5">

                <input
                    type="search"
                    value={search}
                    placeholder="Search records..."
                    className={inputClass}
                    onChange={(event) => {
                        setSearch(event.target.value);
                        setPage(1);
                    }}
                />

                {config.filters.map((key) => (

                    <select
                        key={key}
                        className={inputClass}
                        aria-label={formatLabel(key)}
                        value={
                            filters[key] ??
                            (["year", "month"].includes(key)
                                ? data.filters[key]
                                : "")
                        }
                        onChange={(event) =>
                            changeFilter(key, event.target.value)
                        }
                    >

                        {!["year", "month"].includes(key) && (
                            <option value="">
                                All {formatLabel(key)}
                            </option>
                        )}

                        {choices[key].map((option) => (

                            <option
                                key={option.value}
                                value={option.value}
                            >
                                {option.label}
                            </option>

                        ))}

                    </select>

                ))}

                <button
                    onClick={() => {
                        setSearch("");
                        setFilters({});
                        setPage(1);
                    }}
                    className="rounded-lg bg-slate-100 px-4 py-2"
                >
                    Reset Filters
                </button>

            </div>


            {type === "financial" && (

                <p className="text-sm text-slate-500">
                    Account balances are all-time totals.
                    Year and month affect collection statistics.
                    Payment status filters table records only.
                </p>

            )}


            {type === "course-performance" && (

                <ReportChart
                    title="Course Learning Performance"
                    data={data.summary.chart_data}
                    series={["topics", "tasks", "presentations"]}
                />

            )}


            {type === "trainer-performance" && (

                <ReportChart
                    title="Trainer Activity"
                    data={data.summary.chart_data}
                    series={["tasks", "reviews", "evaluations"]}
                />

            )}


            {type === "financial" && (

                <>

                    <ReportChart
                        title="Monthly Fee Collections"
                        data={data.summary.monthly_collections.map(
                            (value, index) => ({
                                name: data.months[index].label.slice(0, 3),
                                collection: Number(value),
                            })
                        )}
                        series={["collection"]}
                    />

                    <ReportChart
                        title="Payment Methods"
                        data={data.summary.payment_methods.map(
                            (item) => ({
                                name: item.label,
                                collection: Number(item.total),
                            })
                        )}
                        series={["collection"]}
                    />

                </>

            )}


            {type === "attendance-leave" && (

                <ReportChart
                    title="Attendance Overview"
                    data={[
                        {
                            name: "Present",
                            days: data.summary.total_present,
                        },
                        {
                            name: "Absent",
                            days: data.summary.total_absent,
                        },
                        {
                            name: "Recorded Leave",
                            days: data.summary.total_recorded_leave,
                        },
                    ]}
                    series={["days"]}
                />

            )}


            {type === "student-performance" && (

                <ReportChart
                    title="Student Performance Distribution"
                    data={[
                        {
                            name: "Excellent",
                            students: data.summary.excellent_count,
                        },
                        {
                            name: "Good",
                            students: data.summary.good_count,
                        },
                        {
                            name: "Average",
                            students: data.summary.average_count,
                        },
                        {
                            name: "Needs Improvement",
                            students: data.summary.improvement_count,
                        },
                        {
                            name: "No Activity",
                            students: data.summary.no_activity_count,
                        },
                    ]}
                    series={["students"]}
                />

            )}


            {type !== "students" && (

                <div className="flex flex-wrap justify-end gap-3">

                    {["csv", "pdf"].map((format) => (

                        <button
                            key={format}
                            disabled={!!exporting}
                            onClick={() => handleExport(format)}
                            className="inline-flex items-center gap-2 rounded-lg bg-blue-600 px-4 py-2 text-white disabled:opacity-50"
                        >

                            <Download size={17} />

                            {exporting === format
                                ? "Downloading..."
                                : `Export ${format.toUpperCase()}`}

                        </button>

                    ))}

                </div>

            )}


            <ReportTable
                columns={config.columns}
                rows={data.results}
                actions={
                    type === "students"
                        ? (row) => (
                            <Link
                                to={`/admin/reports/students/${row.student.id}`}
                                className="whitespace-nowrap font-medium text-blue-600"
                            >
                                View Report
                            </Link>
                        )
                        : undefined
                }
            />


            <Pagination
                page={data.page}
                count={data.count}
                pageSize={10}
                onPageChange={setPage}
                disabled={query.isFetching}
            />

        </div>

    );

}