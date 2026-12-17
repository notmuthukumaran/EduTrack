import { Link, useParams } from "react-router-dom";

import {
    useQuery,
    useMutation,
    useQueryClient,
} from "@tanstack/react-query";

import { toast } from "sonner";

import { useAuth } from "../../hooks/useAuth";

import {
    getAnnouncementDetail,
    announcementAction,
    getMyAnnouncementDetail,
    markAnnouncementRead,
} from "../../api/announcements";

import PageHeader from "../../components/common/PageHeader";
import LoadingState from "../../components/common/LoadingState";
import ErrorState from "../../components/common/ErrorState";

import { getApiError } from "../../utils/apiError";


function formatDate(value) {

    return value

        ? new Date(value).toLocaleString("en-IN", {
            timeZone: "Asia/Kolkata",
        })

        : "Not set";

}


export default function AnnouncementDetail({
    inbox = false,
}) {

    const { id } = useParams();

    const { user } = useAuth();

    const queryClient = useQueryClient();

    const isAdmin = user.role === "admin" && !inbox;

    const basePath = `/${user.role}/announcements`;

    const query = useQuery({

        queryKey: [
            "announcement-detail",
            id,
            user.id,
            isAdmin,
        ],

        queryFn: () => isAdmin

            ? getAnnouncementDetail(id)

            : getMyAnnouncementDetail(id),

    });


    function refresh() {

        [
            "announcements",
            "announcement-detail",
            "notifications",
            "dashboard",
        ].forEach((key) => {

            queryClient.invalidateQueries({
                queryKey: [key],
            });

        });

    }


    const actionMutation = useMutation({

        mutationFn: (action) => announcementAction(id, action),

        onSuccess: (data) => {

            toast.success(data.message);

            refresh();

        },

        onError: (error) => {

            toast.error(getApiError(error));

        },

    });


    const readMutation = useMutation({

        mutationFn: () => markAnnouncementRead(id),

        onSuccess: (data) => {

            toast.success(data.message);

            refresh();

        },

        onError: (error) => {

            toast.error(getApiError(error));

        },

    });


    function handleAction(action, message) {

        if (window.confirm(message)) {

            actionMutation.mutate(action);

        }

    }


    if (query.isPending) {

        return <LoadingState message="Loading announcement..." />;

    }


    if (query.isError) {

        return (

            <ErrorState
                title="Announcement unavailable"
                message={getApiError(query.error)}
                onRetry={() => query.refetch()}
            />

        );

    }


    const data = query.data;

    const item = isAdmin

        ? data.announcement

        : data.record.announcement;


    const buttonClass =
        "rounded-lg px-4 py-2 text-sm font-medium text-white disabled:opacity-50";


    return (

        <div className="space-y-6">

            <PageHeader
                title="Announcement Details"
                description="View announcement information and delivery status."
            >

                <Link
                    to={
                        isAdmin
                            ? basePath
                            : `${basePath}/inbox`
                    }
                    className="rounded-lg border bg-white px-4 py-2"
                >

                    Back to Announcements

                </Link>

            </PageHeader>


            <div className="space-y-5 rounded-xl border bg-white p-6">

                <div className="flex flex-wrap items-center gap-3">

                    <h2 className="text-xl font-bold">
                        {item.title}
                    </h2>

                    <span className="rounded-full bg-blue-100 px-3 py-1 text-sm text-blue-700">

                        {item.priority_display}

                    </span>

                </div>


                <p className="whitespace-pre-wrap break-words leading-relaxed text-slate-700">

                    {item.message}

                </p>


                <div className="grid gap-4 border-t pt-5 sm:grid-cols-2 lg:grid-cols-3">

                    {[

                        ["Audience", item.audience_display],

                        ["Course", item.course_name || "Not applicable"],

                        ["Status", item.status === "published" && item.is_expired
                            ? "Expired"
                            : item.status_display],

                        ["Created By", item.created_by_name],

                        ["Publishing Time", formatDate(item.publish_at)],

                        ["Published At", formatDate(item.published_at)],

                        ["Expires At", formatDate(item.expires_at)],

                        ["Created At", formatDate(item.created_at)],

                    ].map(([label, value]) => (

                        <div key={label}>

                            <p className="text-sm text-slate-500">
                                {label}
                            </p>

                            <p className="mt-1 font-medium">
                                {value}
                            </p>

                        </div>

                    ))}

                </div>


                {isAdmin ? (

                    <div className="flex flex-wrap gap-3 border-t pt-5">

                        {item.status === "draft" && (

                            <>

                                <Link
                                    to={`${basePath}/${id}/edit`}
                                    className={`${buttonClass} bg-blue-600`}
                                >

                                    Edit Draft

                                </Link>


                                <button
                                    disabled={actionMutation.isPending}
                                    onClick={() => handleAction(
                                        "schedule",
                                        "Schedule this announcement?"
                                    )}
                                    className={`${buttonClass} bg-indigo-600`}
                                >

                                    Schedule

                                </button>

                            </>

                        )}


                        {["draft", "scheduled"].includes(item.status) && (

                            <button
                                disabled={actionMutation.isPending}
                                onClick={() => handleAction(
                                    "publish",
                                    "Publish this announcement immediately?"
                                )}
                                className={`${buttonClass} bg-green-600`}
                            >

                                Publish Now

                            </button>

                        )}


                        {item.status === "scheduled" && (

                            <button
                                disabled={actionMutation.isPending}
                                onClick={() => handleAction(
                                    "cancel_schedule",
                                    "Cancel the schedule and move to drafts?"
                                )}
                                className={`${buttonClass} bg-amber-600`}
                            >

                                Cancel Schedule

                            </button>

                        )}


                        {item.status !== "archived" && (

                            <button
                                disabled={actionMutation.isPending}
                                onClick={() => handleAction(
                                    "archive",
                                    "Archive this announcement?"
                                )}
                                className={`${buttonClass} bg-red-600`}
                            >

                                Archive

                            </button>

                        )}

                    </div>

                ) : (

                    <div className="border-t pt-5">

                        {data.record.is_read ? (

                            <p className="text-sm font-medium text-green-600">

                                Read on {formatDate(data.record.read_at)}

                            </p>

                        ) : (

                            <button
                                disabled={readMutation.isPending}
                                onClick={() => readMutation.mutate()}
                                className={`${buttonClass} bg-blue-600`}
                            >

                                Mark as Read

                            </button>

                        )}

                    </div>

                )}

            </div>


            {isAdmin && (

                <>

                    <div className="grid grid-cols-2 gap-3 lg:grid-cols-4">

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

                                        {label === "read_percentage" ? "%" : ""}

                                    </p>

                                </div>

                            )
                        )}

                    </div>


                    <div className="overflow-hidden rounded-xl border bg-white">

                        <h2 className="border-b p-4 font-semibold">

                            Recipient Tracking

                        </h2>

                        <div className="overflow-x-auto">

                            <table className="w-full text-left text-sm">

                                <thead className="bg-slate-50">

                                    <tr>

                                        {["Recipient", "Role", "Status", "Delivered At", "Read At"].map(
                                            (heading) => (

                                                <th
                                                    key={heading}
                                                    className="whitespace-nowrap p-4"
                                                >

                                                    {heading}

                                                </th>

                                            )
                                        )}

                                    </tr>

                                </thead>

                                <tbody>

                                    {data.recipients.map((record) => (

                                        <tr
                                            key={record.id}
                                            className="border-t"
                                        >

                                            <td className="p-4">
                                                {record.recipient_name}
                                            </td>

                                            <td className="p-4 capitalize">
                                                {record.recipient_role}
                                            </td>

                                            <td className="p-4">

                                                <span className={
                                                    record.is_read
                                                        ? "text-green-600"
                                                        : "text-amber-600"
                                                }>

                                                    {record.is_read
                                                        ? "Read"
                                                        : "Unread"}

                                                </span>

                                            </td>

                                            <td className="whitespace-nowrap p-4">
                                                {formatDate(record.delivered_at)}
                                            </td>

                                            <td className="whitespace-nowrap p-4">
                                                {formatDate(record.read_at)}
                                            </td>

                                        </tr>

                                    ))}

                                </tbody>

                            </table>

                        </div>

                        {!data.recipients.length && (

                            <p className="p-8 text-center text-slate-500">

                                No recipients yet. Publish the announcement first.

                            </p>

                        )}

                    </div>

                </>

            )}

        </div>

    );

}