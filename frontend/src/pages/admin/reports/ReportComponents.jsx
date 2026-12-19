import {
    ResponsiveContainer,
    BarChart,
    Bar,
    XAxis,
    YAxis,
    CartesianGrid,
    Tooltip,
    Legend,
} from "recharts";

import {
    formatMoney,
    formatLabel,
    getValue,
} from "./reportUtils";


// Currency Fields

const moneyFields = new Set([
    "total_original_fee",
    "total_discount",
    "total_payable",
    "total_collected",
    "total_outstanding",
    "period_collection",
    "cancelled_amount",
]);


// Percentage Fields

const percentageFields = new Set([
    "average_progress",
    "overall_attendance",
    "attendance_percentage",
    "collection_percentage",
]);


// Report Summary Cards

export function ReportSummary({ summary }) {

    const entries = Object.entries(summary).filter(
        ([, value]) =>
            typeof value === "number" ||
            typeof value === "string" ||
            value === null
    );

    return (

        <div className="grid grid-cols-2 gap-3 lg:grid-cols-4">

            {entries.map(([key, value]) => (

                <div
                    key={key}
                    className="min-w-0 rounded-xl border bg-white p-4"
                >

                    <p className="text-sm text-slate-500">

                        {formatLabel(key)}

                    </p>

                    <p className="mt-2 break-words text-xl font-bold text-blue-600">

                        {value === null
                            ? "—"
                            : moneyFields.has(key)
                            ? formatMoney(value)
                            : percentageFields.has(key)
                            ? `${value}%`
                            : value}

                    </p>

                </div>

            ))}

        </div>

    );

}


// Report Data Table

export function ReportTable({ columns, rows, actions }) {

    return (

        <div className="overflow-hidden rounded-xl border bg-white">

            <div className="overflow-x-auto">

                <table className="w-full text-left text-sm">

                    <thead className="bg-slate-100">

                        <tr>

                            {columns.map(([key, label]) => (

                                <th
                                    key={key}
                                    className="whitespace-nowrap p-4"
                                >

                                    {label}

                                </th>

                            ))}

                            {actions && (

                                <th className="p-4">

                                    Actions

                                </th>

                            )}

                        </tr>

                    </thead>


                    <tbody>

                        {rows.map((row, index) => (

                            <tr
                                key={row.id || index}
                                className="border-t hover:bg-slate-50"
                            >

                                {columns.map(([key, , type]) => {

                                    const value = getValue(row, key);

                                    return (

                                        <td
                                            key={key}
                                            className="whitespace-nowrap p-4"
                                        >

                                            {value === null || value === undefined
                                                ? "—"
                                                : type === "money"
                                                ? formatMoney(value)
                                                : typeof value === "boolean"
                                                ? value ? "Yes" : "No"
                                                : String(value)}

                                        </td>

                                    );

                                })}

                                {actions && (

                                    <td className="p-4">

                                        {actions(row)}

                                    </td>

                                )}

                            </tr>

                        ))}

                    </tbody>

                </table>

            </div>


            {!rows.length && (

                <p className="p-10 text-center text-slate-500">

                    No records found.

                </p>

            )}

        </div>

    );

}


// Report Bar Chart

export function ReportChart({ title, data, series }) {

    if (!data?.length) return null;

    const colors = [
        "#2563eb",
        "#16a34a",
        "#f59e0b",
    ];

    return (

        <div className="min-w-0 rounded-xl border bg-white p-4">

            <h3 className="mb-5 font-semibold">

                {title}

            </h3>


            <ResponsiveContainer width="100%" height={300}>

                <BarChart data={data}>

                    <CartesianGrid strokeDasharray="3 3" />

                    <XAxis dataKey="name" />

                    <YAxis />

                    <Tooltip />

                    <Legend />


                    {series.map((key, index) => (

                        <Bar
                            key={key}
                            dataKey={key}
                            name={formatLabel(key)}
                            fill={colors[index % colors.length]}
                            radius={[4, 4, 0, 0]}
                        />

                    ))}

                </BarChart>

            </ResponsiveContainer>

        </div>

    );

}