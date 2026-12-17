import { useState } from "react";
import { useNavigate, useParams } from "react-router-dom";

import {
    useQuery,
    useMutation,
    useQueryClient,
} from "@tanstack/react-query";

import { toast } from "sonner";

import {
    getAnnouncementOptions,
    getAnnouncementDetail,
    createAnnouncement,
    updateAnnouncement,
} from "../../api/announcements";

import PageHeader from "../../components/common/PageHeader";
import LoadingState from "../../components/common/LoadingState";
import ErrorState from "../../components/common/ErrorState";

import { getApiError } from "../../utils/apiError";


const inputClass =
    "mt-2 w-full rounded-lg border border-slate-300 px-3 py-2";


function localDateTime(value) {

    if (!value) return "";

    const parts = new Intl.DateTimeFormat("en-GB", {
        timeZone: "Asia/Kolkata",
        year: "numeric",
        month: "2-digit",
        day: "2-digit",
        hour: "2-digit",
        minute: "2-digit",
        hourCycle: "h23",
    }).formatToParts(new Date(value));

    const result = Object.fromEntries(
        parts.map((part) => [part.type, part.value])
    );

    return `${result.year}-${result.month}-${result.day}T${result.hour}:${result.minute}`;

}


export default function AnnouncementForm() {

    const { id } = useParams();

    const optionsQuery = useQuery({

        queryKey: ["announcement-options"],

        queryFn: getAnnouncementOptions,

    });

    const detailQuery = useQuery({

        queryKey: ["announcement-detail", id],

        queryFn: () => getAnnouncementDetail(id),

        enabled: !!id,

    });

    if (
        optionsQuery.isPending ||
        (id && detailQuery.isPending)
    ) {

        return <LoadingState message="Loading announcement form..." />;

    }

    if (
        optionsQuery.isError ||
        (id && detailQuery.isError)
    ) {

        return (
            <ErrorState
                title="Unable to load announcement form"
                onRetry={() => {
                    optionsQuery.refetch();
                    if (id) detailQuery.refetch();
                }}
            />
        );

    }

    const announcement = detailQuery.data?.announcement;

    if (id && announcement.status !== "draft") {

        return <ErrorState title="Only draft announcements can be edited." />;

    }

    return (

        <AnnouncementEditor
            key={id || "create"}
            id={id}
            announcement={announcement}
            options={optionsQuery.data}
        />

    );

}


function AnnouncementEditor({
    id,
    announcement,
    options,
}) {

    const navigate = useNavigate();

    const queryClient = useQueryClient();

    const [errors, setErrors] = useState({});

    const [form, setForm] = useState({

        title: announcement?.title || "",

        message: announcement?.message || "",

        audience: announcement?.audience || "all",

        course: announcement?.course || "",

        selected_users: announcement?.selected_users || [],

        priority: announcement?.priority || "normal",

        publish_at: localDateTime(announcement?.publish_at),

        expires_at: localDateTime(announcement?.expires_at),

    });


    const mutation = useMutation({

        mutationFn: (payload) => id

            ? updateAnnouncement(id, payload)

            : createAnnouncement(payload),

        onSuccess: (data) => {

            toast.success(data.message);

            queryClient.invalidateQueries({
                queryKey: ["announcements"],
            });

            queryClient.invalidateQueries({
                queryKey: ["announcement-detail"],
            });

            navigate(
                `/admin/announcements/${data.announcement.id}`
            );

        },

        onError: (error) => {

            setErrors(error.response?.data?.errors || {});

            toast.error(getApiError(error));

        },

    });


    function changeField(event) {

        const { name, value } = event.target;

        setForm((previous) => ({

            ...previous,

            [name]: value,

        }));

    }


    function fieldError(name) {

        return errors[name]?.map((error, index) => (

            <p
                key={index}
                className="mt-1 text-sm text-red-600"
            >

                {error.message}

            </p>

        ));

    }


    function handleSubmit(event) {

        event.preventDefault();

        setErrors({});

        mutation.mutate({

            ...form,

            course: form.audience === "course"
                ? form.course
                : null,

            selected_users: form.audience === "individual"
                ? form.selected_users
                : [],

            publish_at: form.publish_at || null,

            expires_at: form.expires_at || null,

        });

    }


    return (

        <div className="space-y-6">

            <PageHeader
                title={id ? "Edit Announcement" : "Create Announcement"}
                description="Create an announcement draft and select its recipients."
            />


            <form
                onSubmit={handleSubmit}
                className="space-y-5 rounded-xl border bg-white p-6"
            >

                {fieldError("__all__")}

                <label className="block text-sm font-medium">

                    Announcement Title

                    <input
                        name="title"
                        value={form.title}
                        onChange={changeField}
                        maxLength={200}
                        required
                        className={inputClass}
                    />

                    {fieldError("title")}

                </label>


                <label className="block text-sm font-medium">

                    Message

                    <textarea
                        name="message"
                        value={form.message}
                        onChange={changeField}
                        rows={6}
                        maxLength={5000}
                        required
                        className={inputClass}
                    />

                    {fieldError("message")}

                </label>


                <div className="grid gap-4 md:grid-cols-2">

                    <label className="block text-sm font-medium">

                        Target Audience

                        <select
                            name="audience"
                            value={form.audience}
                            onChange={changeField}
                            className={inputClass}
                        >

                            {options.audience_choices.map((item) => (

                                <option key={item.value} value={item.value}>
                                    {item.label}
                                </option>

                            ))}

                        </select>

                        {fieldError("audience")}

                    </label>


                    <label className="block text-sm font-medium">

                        Priority

                        <select
                            name="priority"
                            value={form.priority}
                            onChange={changeField}
                            className={inputClass}
                        >

                            {options.priority_choices.map((item) => (

                                <option key={item.value} value={item.value}>
                                    {item.label}
                                </option>

                            ))}

                        </select>

                        {fieldError("priority")}

                    </label>

                </div>


                {form.audience === "course" && (

                    <label className="block text-sm font-medium">

                        Select Course

                        <select
                            name="course"
                            value={form.course}
                            onChange={changeField}
                            required
                            className={inputClass}
                        >

                            <option value="">Select a course</option>

                            {options.courses.map((course) => (

                                <option key={course.id} value={course.id}>
                                    {course.course_code} - {course.course_name}
                                </option>

                            ))}

                        </select>

                        {fieldError("course")}

                    </label>

                )}


                {form.audience === "individual" && (

                    <div>

                        <p className="mb-3 text-sm font-medium">
                            Select Users
                        </p>

                        <div className="max-h-60 space-y-2 overflow-y-auto rounded-lg border p-4">

                            {options.users.map((user) => (

                                <label
                                    key={user.id}
                                    className="flex items-center gap-3 text-sm"
                                >

                                    <input
                                        type="checkbox"
                                        checked={form.selected_users.includes(user.id)}
                                        onChange={(event) => {

                                            setForm((previous) => ({

                                                ...previous,

                                                selected_users: event.target.checked

                                                    ? [...previous.selected_users, user.id]

                                                    : previous.selected_users.filter(
                                                        (value) => value !== user.id
                                                    ),

                                            }));

                                        }}
                                    />

                                    {user.name} ({user.role})

                                </label>

                            ))}

                        </div>

                        {fieldError("selected_users")}

                    </div>

                )}


                <div className="grid gap-4 md:grid-cols-2">

                    <label className="block text-sm font-medium">

                        Scheduled Publishing Time

                        <input
                            type="datetime-local"
                            name="publish_at"
                            value={form.publish_at}
                            onChange={changeField}
                            className={inputClass}
                        />

                        {fieldError("publish_at")}

                    </label>


                    <label className="block text-sm font-medium">

                        Expiry Time

                        <input
                            type="datetime-local"
                            name="expires_at"
                            value={form.expires_at}
                            onChange={changeField}
                            className={inputClass}
                        />

                        {fieldError("expires_at")}

                    </label>

                </div>


                <p className="text-sm text-slate-500">

                    Dates and times use Indian Standard Time.
                    Leave publishing time empty to publish manually.

                </p>


                <div className="flex flex-wrap gap-3">

                    <button
                        type="submit"
                        disabled={mutation.isPending}
                        className="rounded-lg bg-blue-600 px-5 py-2 text-white disabled:opacity-50"
                    >

                        {mutation.isPending
                            ? "Saving..."
                            : id
                            ? "Save Changes"
                            : "Save Draft"}

                    </button>


                    <button
                        type="button"
                        onClick={() => navigate("/admin/announcements")}
                        className="rounded-lg border px-5 py-2"
                    >

                        Cancel

                    </button>

                </div>

            </form>

        </div>

    );

}