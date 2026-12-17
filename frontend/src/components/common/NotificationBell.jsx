import { useEffect, useRef, useState } from "react";
import { Link, useNavigate } from "react-router-dom";

import {
    useQuery,
    useMutation,
    useQueryClient,
} from "@tanstack/react-query";

import {
    Bell,
    CheckCheck,
    X,
} from "lucide-react";

import { toast } from "sonner";

import { useAuth } from "../../hooks/useAuth";

import {
    getNotificationPreview,
    markNotificationRead,
    markAllNotificationsRead,
} from "../../api/notifications";


export default function NotificationBell() {

    const { user } = useAuth();

    const navigate = useNavigate();

    const queryClient = useQueryClient();

    const [open, setOpen] = useState(false);

    const seenIds = useRef(new Set());

    const initialized = useRef(false);

    const containerRef = useRef(null);


    const query = useQuery({

        queryKey: [
            "notifications",
            "preview",
            user?.id,
        ],

        queryFn: getNotificationPreview,

        enabled: !!user?.id,

        refetchInterval: 10000,

        staleTime: 0,

    });


    useEffect(() => {

        seenIds.current = new Set();

        initialized.current = false;

    }, [user?.id]);


    useEffect(() => {

        if (!query.data) return;

        const notifications =
            query.data.latest_notifications || [];

        if (!initialized.current) {

            notifications.forEach((item) => {

                seenIds.current.add(item.id);

            });

            initialized.current = true;

            return;

        }

        notifications.forEach((item) => {

            if (!seenIds.current.has(item.id)) {

                seenIds.current.add(item.id);

                if (!item.is_read) {

                    toast.info(item.title, {

                        description: item.message,

                        duration: 5000,

                    });

                }

            }

        });

    }, [query.data]);


    useEffect(() => {

        function handleOutsideClick(event) {

            if (
                containerRef.current &&
                !containerRef.current.contains(event.target)
            ) {

                setOpen(false);

            }

        }

        document.addEventListener(
            "mousedown",
            handleOutsideClick
        );

        return () => {

            document.removeEventListener(
                "mousedown",
                handleOutsideClick
            );

        };

    }, []);


    const refreshNotifications = () => {

        queryClient.invalidateQueries({

            queryKey: ["notifications"],

        });

    };


    const readMutation = useMutation({

        mutationFn: markNotificationRead,

        onSuccess: refreshNotifications,

        onError: () => {

            toast.error("Unable to update notification.");

        },

    });


    const readAllMutation = useMutation({

        mutationFn: markAllNotificationsRead,

        onSuccess: refreshNotifications,

        onError: () => {

            toast.error("Unable to update notifications.");

        },

    });


    const handleNotificationClick = async (item) => {

        try {

            if (!item.is_read) {

                await readMutation.mutateAsync(item.id);

            }

            setOpen(false);

            const target = item.target_url || "";

            if (
                target.startsWith(`/${user.role}/`) &&
                !target.includes("\\")
            ) {

                navigate(target);

            } else {

                navigate(`/${user.role}/notifications`);

            }

        } catch {

            // Error is displayed by the mutation.

        }

    };


    const unreadCount =
        query.data?.unread_count || 0;

    const notifications =
        query.data?.latest_notifications || [];


    return (

        <div
            ref={containerRef}
            className="relative"
        >

            <button
                type="button"
                aria-label={`Notifications, ${unreadCount} unread`}
                aria-expanded={open}
                onClick={() => setOpen(!open)}
                className="relative rounded-lg p-2 text-slate-600 hover:bg-slate-100"
            >

                <Bell size={23} />

                {unreadCount > 0 && (

                    <span className="absolute -right-1 -top-1 flex min-w-5 items-center justify-center rounded-full bg-red-600 px-1 text-xs font-bold text-white">

                        {unreadCount > 99
                            ? "99+"
                            : unreadCount}

                    </span>

                )}

            </button>


            {open && (

                <div className="fixed inset-x-3 top-16 z-50 overflow-hidden rounded-xl border bg-white shadow-xl sm:absolute sm:inset-x-auto sm:right-0 sm:top-12 sm:w-96">

                    <div className="flex items-center justify-between border-b p-4">

                        <div>

                            <h2 className="font-semibold">
                                Notifications
                            </h2>

                            <p className="text-xs text-slate-500">
                                {unreadCount} unread notifications
                            </p>

                        </div>

                        <button
                            aria-label="Close notifications"
                            onClick={() => setOpen(false)}
                        >

                            <X size={19} />

                        </button>

                    </div>


                    {unreadCount > 0 && (

                        <button
                            disabled={readAllMutation.isPending}
                            onClick={() => readAllMutation.mutate()}
                            className="flex w-full items-center gap-2 border-b px-4 py-3 text-sm text-blue-600"
                        >

                            <CheckCheck size={17} />

                            Mark all as read

                        </button>

                    )}


                    <div className="max-h-96 overflow-y-auto">

                        {query.isPending && (

                            <p className="p-6 text-center text-sm text-slate-500">
                                Loading notifications...
                            </p>

                        )}

                        {query.isError && (

                            <p className="p-6 text-center text-sm text-red-600">
                                Unable to load notifications.
                            </p>

                        )}

                        {notifications.map((item) => (

                            <button
                                key={item.id}
                                disabled={readMutation.isPending}
                                onClick={() =>
                                    handleNotificationClick(item)
                                }
                                className={`block w-full border-b p-4 text-left hover:bg-slate-50 ${
                                    !item.is_read
                                        ? "bg-blue-50"
                                        : "bg-white"
                                }`}
                            >

                                <div className="flex items-center gap-2">

                                    {!item.is_read && (

                                        <span className="h-2 w-2 shrink-0 rounded-full bg-blue-600" />

                                    )}

                                    <p className="text-sm font-semibold">

                                        {item.title}

                                    </p>

                                </div>

                                <p className="mt-1 line-clamp-2 text-sm text-slate-600">

                                    {item.message}

                                </p>

                                <p className="mt-2 text-xs text-slate-400">

                                    {new Date(
                                        item.created_at
                                    ).toLocaleString("en-IN")}

                                </p>

                            </button>

                        ))}


                        {!query.isPending &&
                            !query.isError &&
                            !notifications.length && (

                            <p className="p-8 text-center text-sm text-slate-500">

                                No notifications yet.

                            </p>

                        )}

                    </div>


                    <Link
                        to={`/${user.role}/notifications`}
                        onClick={() => setOpen(false)}
                        className="block p-4 text-center text-sm font-medium text-blue-600"
                    >

                        View All Notifications

                    </Link>

                </div>

            )}

        </div>

    );

}