import { useState } from "react";
import { Link } from "react-router-dom";
import { useQuery } from "@tanstack/react-query";
import { Megaphone, Plus, Inbox } from "lucide-react";

import { useAuth } from "../../hooks/useAuth";
import useDebounce from "../../hooks/useDebounce";

import {
    getAnnouncements,
    getMyAnnouncements,
} from "../../api/announcements";

import PageHeader from "../../components/common/PageHeader";
import LoadingState from "../../components/common/LoadingState";
import ErrorState from "../../components/common/ErrorState";
import Pagination from "../../components/common/Pagination";


const inputClass =
    "w-full rounded-lg border border-slate-300 px-3 py-2";


export default function AnnouncementList({
    inbox = false,
}) {

    const { user } = useAuth();

    const isAdmin = user.role === "admin" && !inbox;

    const basePath = `/${user.role}/announcements`;

    const [search, setSearch] = useState("");
    const [status, setStatus] = useState("");
    const [priority, setPriority] = useState("");
    const [audience, setAudience] = useState("");
    const [page, setPage] = useState(1);

    const debouncedSearch = useDebounce(search, 400);

    const query = useQuery({

        queryKey: [
            "announcements",
            isAdmin ? "admin" : "inbox",
            user.id,
            debouncedSearch,
            status,
            priority,
            audience,
            page,
        ],

        queryFn: () => {

            const params = {
                search: debouncedSearch,
                status,
                priority,
                audience,
                page,
            };

            return isAdmin
                ? getAnnouncements(params)
                : getMyAnnouncements(params);

        },

        refetchInterval: 30000,

    });

    if (query.isPending) {

        return <LoadingState message="Loading announcements..." />;

    }

    if (query.isError) {

        return (
            <ErrorState
                title="Unable to load announcements"
                onRetry={() => query.refetch()}
            />
        );

    }

    const data = query.data;

    const statusChoices = isAdmin

        ? data.status_choices

        : [
            { value: "unread", label: "Unread" },
            { value: "read", label: "Read" },
        ];

    return (

        <div className="space-y-6">

            <PageHeader
                title={isAdmin ? "Announcement Management" : "Announcements"}
                description="Institute announcements and important updates."
            >

                {isAdmin && (

                    <div className="flex flex-wrap gap-2">

                        <Link
                            to={`${basePath}/inbox`}
                            className="inline-flex items-center gap-2 rounded-lg border bg-white px-4 py-2"
                        >

                            <Inbox size={18} />
                            My Announcements

                        </Link>

                        <Link
                            to={`${basePath}/create`}
                            className="inline-flex items-center gap-2 rounded-lg bg-blue-600 px-4 py-2 text-white"
                        >

                            <Plus size={18} />
                            Create Announcement

                        </Link>

                    </div>

                )}

            </PageHeader>


            <div className="grid grid-cols-2 gap-3 md:grid-cols-3 xl:grid-cols-6">

                {Object.entries(data.summary).map(
                    ([label, value]) => (

                        <div
                            key={label}
                            className="rounded-xl border bg-white p-4"
                        >

                            <p className="text-sm capitalize text-slate-500">
                                {label.replaceAll("_", " ")}
                            </p>

                            <p className="mt-2 text-2xl font-bold text-blue-600">
                                {value}
                            </p>

                        </div>

                    )
                )}

            </div>


            <div className="grid gap-3 rounded-xl border bg-white p-4 md:grid-cols-3 xl:grid-cols-5">

                <input
                    type="search"
                    placeholder="Search announcements..."
                    value={search}
                    className={inputClass}
                    onChange={(event) => {
                        setSearch(event.target.value);
                        setPage(1);
                    }}
                />

                <select
                    value={status}
                    className={inputClass}
                    onChange={(event) => {
                        setStatus(event.target.value);
                        setPage(1);
                    }}
                >

                    <option value="">All Statuses</option>

                    {statusChoices.map((item) => (
                        <option key={item.value} value={item.value}>
                            {item.label}
                        </option>
                    ))}

                </select>


                <select
                    value={priority}
                    className={inputClass}
                    onChange={(event) => {
                        setPriority(event.target.value);
                        setPage(1);
                    }}
                >

                    <option value="">All Priorities</option>

                    {data.priority_choices.map((item) => (
                        <option key={item.value} value={item.value}>
                            {item.label}
                        </option>
                    ))}

                </select>


                {isAdmin && (

                    <select
                        value={audience}
                        className={inputClass}
                        onChange={(event) => {
                            setAudience(event.target.value);
                            setPage(1);
                        }}
                    >

                        <option value="">All Audiences</option>

                        {data.audience_choices.map((item) => (
                            <option key={item.value} value={item.value}>
                                {item.label}
                            </option>
                        ))}

                    </select>

                )}


                <button
                    onClick={() => {
                        setSearch("");
                        setStatus("");
                        setPriority("");
                        setAudience("");
                        setPage(1);
                    }}
                    className="rounded-lg bg-slate-100 px-4 py-2"
                >

                    Reset Filters

                </button>

            </div>


            <div className="space-y-3">

                {data.results.map((record) => {

                    const item = isAdmin
                        ? record
                        : record.announcement;

                    return (

                        <div
                            key={record.id}
                            className={`rounded-xl border p-5 ${
                                !isAdmin && !record.is_read
                                    ? "border-blue-200 bg-blue-50"
                                    : "bg-white"
                            }`}
                        >

                            <div className="flex items-start gap-4">

                                <div className="rounded-lg bg-blue-100 p-3 text-blue-600">

                                    <Megaphone size={22} />

                                </div>

                                <div className="min-w-0 flex-1">

                                    <div className="flex flex-wrap items-center gap-2">

                                        <h2 className="font-semibold">
                                            {item.title}
                                        </h2>

                                        <span className={`rounded-full px-2 py-1 text-xs ${
                                            item.priority === "urgent"
                                                ? "bg-red-100 text-red-700"
                                                : item.priority === "important"
                                                ? "bg-amber-100 text-amber-700"
                                                : "bg-slate-100 text-slate-600"
                                        }`}>

                                            {item.priority_display}

                                        </span>

                                        {!isAdmin && !record.is_read && (

                                            <span className="rounded-full bg-blue-600 px-2 py-1 text-xs text-white">
                                                New
                                            </span>

                                        )}

                                    </div>

                                    <p className="mt-2 line-clamp-2 break-words text-sm text-slate-600">
                                        {item.message}
                                    </p>

                                    <div className="mt-3 flex flex-wrap gap-3 text-xs text-slate-500">

                                        <span>{item.audience_display}</span>

                                        {isAdmin && (

                                            <span>
                                                {item.status === "published" && item.is_expired
                                                    ? "Expired"
                                                    : item.status_display}
                                            </span>

                                        )}

                                        <span>
                                            {new Date(
                                                item.published_at || item.created_at
                                            ).toLocaleString("en-IN")}
                                        </span>

                                    </div>

                                    <Link
                                        to={
                                            isAdmin
                                                ? `${basePath}/${item.id}`
                                                : `${basePath}/inbox/${item.id}`
                                        }
                                        className="mt-4 inline-block text-sm font-medium text-blue-600"
                                    >

                                        View Details

                                    </Link>

                                </div>

                            </div>

                        </div>

                    );

                })}


                {!data.results.length && (

                    <div className="rounded-xl border bg-white p-10 text-center text-slate-500">

                        No announcements found.

                    </div>

                )}

            </div>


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