import { useState } from "react";
import { useNavigate } from "react-router-dom";

import {
    useQuery,
    useMutation,
    useQueryClient,
} from "@tanstack/react-query";

import {
    Bell,
    Check,
    CheckCheck,
} from "lucide-react";

import { toast } from "sonner";

import { useAuth } from "../../hooks/useAuth";
import useDebounce from "../../hooks/useDebounce";

import {
    getNotifications,
    markNotificationRead,
    markAllNotificationsRead,
} from "../../api/notifications";

import PageHeader from "../../components/common/PageHeader";
import LoadingState from "../../components/common/LoadingState";
import ErrorState from "../../components/common/ErrorState";
import Pagination from "../../components/common/Pagination";


const inputClass =
    "w-full rounded-lg border border-slate-300 px-3 py-2";


export default function NotificationList() {

    const { user } = useAuth();

    const navigate = useNavigate();

    const queryClient = useQueryClient();

    const [search, setSearch] = useState("");
    const [status, setStatus] = useState("");
    const [category, setCategory] = useState("");
    const [page, setPage] = useState(1);

    const debouncedSearch = useDebounce(search, 400);


    const query = useQuery({

        queryKey: [

            "notifications",
            "list",
            user.id,
            debouncedSearch,
            status,
            category,
            page,

        ],

        queryFn: () => getNotifications({

            search: debouncedSearch,
            status,
            category,
            page,

        }),

        placeholderData: (previous) => previous,

        refetchInterval: 10000,

    });


    const refresh = () => {

        setPage(1);

        queryClient.invalidateQueries({

            queryKey: ["notifications"],

        });

    };


    const readMutation = useMutation({

        mutationFn: markNotificationRead,

        onSuccess: refresh,

        onError: () => {

            toast.error("Unable to update notification.");

        },

    });


    const readAllMutation = useMutation({

        mutationFn: markAllNotificationsRead,

        onSuccess: (data) => {

            toast.success(data.message);

            refresh();

        },

        onError: () => {

            toast.error("Unable to update notifications.");

        },

    });


    const openNotification = async (item) => {

        try {

            if (!item.is_read) {

                await readMutation.mutateAsync(item.id);

            }

            const target = item.target_url || "";

            if (
                target.startsWith(`/${user.role}/`) &&
                !target.includes("\\")
            ) {

                navigate(target);

            }

        } catch {

            // Error is displayed by the mutation.

        }

    };


    if (query.isPending) {

        return <LoadingState message="Loading notifications..." />;

    }


    if (query.isError) {

        return (

            <ErrorState
                title="Unable to load notifications"
                onRetry={() => query.refetch()}
            />

        );

    }


    const data = query.data;


    return (

        <div className="space-y-6">

            <PageHeader
                title="Notifications"
                description="View your latest updates and activity history."
            >

                <button
                    disabled={
                        readAllMutation.isPending ||
                        data.summary.unread === 0
                    }
                    onClick={() => readAllMutation.mutate()}
                    className="inline-flex items-center gap-2 rounded-lg bg-blue-600 px-4 py-2 text-white disabled:opacity-50"
                >

                    <CheckCheck size={18} />

                    Mark All as Read

                </button>

            </PageHeader>


            <div className="grid grid-cols-3 gap-3">

                {[

                    ["Total", data.summary.total],
                    ["Unread", data.summary.unread],
                    ["Read", data.summary.read],

                ].map(([label, value]) => (

                    <div
                        key={label}
                        className="rounded-xl border bg-white p-4"
                    >

                        <p className="text-sm text-slate-500">

                            {label}

                        </p>

                        <p className="mt-2 text-2xl font-bold text-blue-600">

                            {value}

                        </p>

                    </div>

                ))}

            </div>


            <div className="grid gap-3 rounded-xl border bg-white p-4 md:grid-cols-4">

                <input
                    type="search"
                    value={search}
                    placeholder="Search notifications..."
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

                    <option value="unread">Unread</option>

                    <option value="read">Read</option>

                </select>


                <select
                    value={category}
                    className={inputClass}
                    onChange={(event) => {

                        setCategory(event.target.value);
                        setPage(1);

                    }}
                >

                    <option value="">All Categories</option>

                    {data.categories.map((item) => (

                        <option key={item.value} value={item.value}>

                            {item.label}

                        </option>

                    ))}

                </select>


                <button
                    onClick={() => {

                        setSearch("");
                        setStatus("");
                        setCategory("");
                        setPage(1);

                    }}
                    className="rounded-lg bg-slate-100 px-4 py-2"
                >

                    Reset Filters

                </button>

            </div>


            <div className="space-y-3">

                {data.results.map((item) => (

                    <div
                        key={item.id}
                        className={`rounded-xl border p-5 ${
                            item.is_read
                                ? "bg-white"
                                : "border-blue-200 bg-blue-50"
                        }`}
                    >

                        <div className="flex items-start gap-3">

                            <div className="rounded-lg bg-blue-100 p-3 text-blue-600">

                                <Bell size={20} />

                            </div>


                            <div className="min-w-0 flex-1">

                                <div className="flex flex-wrap items-center gap-2">

                                    <h2 className="font-semibold">

                                        {item.title}

                                    </h2>

                                    {!item.is_read && (

                                        <span className="rounded-full bg-blue-600 px-2 py-1 text-xs text-white">

                                            New

                                        </span>

                                    )}

                                </div>


                                <p className="mt-2 whitespace-pre-wrap break-words text-sm text-slate-600">

                                    {item.message}

                                </p>


                                <p className="mt-3 text-xs text-slate-500">

                                    From: {item.sender_name}

                                </p>


                                <p className="mt-1 text-xs text-slate-500">

                                    {new Date(
                                        item.created_at
                                    ).toLocaleString("en-IN")}

                                </p>


                                <div className="mt-4 flex flex-wrap gap-3">

                                    {item.target_url && (

                                        <button
                                            disabled={readMutation.isPending}
                                            onClick={() =>
                                                openNotification(item)
                                            }
                                            className="text-sm font-medium text-blue-600"
                                        >

                                            Open Details

                                        </button>

                                    )}


                                    {!item.is_read && (

                                        <button
                                            disabled={readMutation.isPending}
                                            onClick={() =>
                                                readMutation.mutate(item.id)
                                            }
                                            className="inline-flex items-center gap-1 text-sm text-green-600"
                                        >

                                            <Check size={16} />

                                            Mark as Read

                                        </button>

                                    )}

                                </div>

                            </div>

                        </div>

                    </div>

                ))}


                {!data.results.length && (

                    <div className="rounded-xl border bg-white p-10 text-center text-slate-500">

                        No notifications found.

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