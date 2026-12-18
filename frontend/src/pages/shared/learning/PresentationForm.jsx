import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";

import {
    useQuery,
    useMutation,
    useQueryClient,
} from "@tanstack/react-query";

import { toast } from "sonner";
import { ArrowLeft, Save } from "lucide-react";

import { useAuth } from "../../../hooks/useAuth";

import {
    getPracticalTaskOptions,
    schedulePresentation,
} from "../../../api/learning";

import PageHeader from "../../../components/common/PageHeader";
import LoadingState from "../../../components/common/LoadingState";
import ErrorState from "../../../components/common/ErrorState";

const inputClass =
    "w-full rounded-lg border border-slate-300 px-3 py-2";

export default function PresentationForm() {

    const { user } = useAuth();
    const navigate = useNavigate();
    const queryClient = useQueryClient();

    const [enrollmentId, setEnrollmentId] = useState("");

    const [form, setForm] = useState({
        topic: "",
        title: "",
        instructions: "",
        scheduled_date: "",
        expected_duration: null,
    });

    const [errors, setErrors] = useState({});

    const query = useQuery({

        queryKey: ["presentation-options", user.id],

        queryFn: getPracticalTaskOptions,

        enabled: user.role === "trainer",
        staleTime: 0,

    });

    const mutation = useMutation({

        mutationFn: (payload) =>
            schedulePresentation(enrollmentId, payload),

        onSuccess: (data) => {

            toast.success(data.message);

            [
                "presentations",
                "learning-dashboard",
                "learning-analytics",
                "learning-audit",
                "notifications",
                "dashboard",
            ].forEach((key) => {

                queryClient.invalidateQueries({
                    queryKey: [key],
                });

            });

            navigate(
                `/trainer/presentations/${data.presentation.id}`
            );

        },

        onError: (error) => {

            setErrors(error.response?.data?.errors || {});

            toast.error(
                error.response?.data?.message ||
                "Unable to schedule presentation."
            );

        },

    });

    const handleChange = (event) => {

        const { name, value } = event.target;

        setForm((previous) => ({
            ...previous,
            [name]: value,
        }));

    };

    const fieldError = (name) => (

        errors[name]?.map((error, index) => (

            <p key={index} className="mt-1 text-sm text-red-600">
                {error.message || error}
            </p>

        ))

    );

    const handleSubmit = (event) => {

        event.preventDefault();

        setErrors({});

        mutation.mutate({
            ...form,
            topic: Number(form.topic),
            expected_duration: Number(form.expected_duration ?? query.data.default_presentation_duration),
        });

    };

    if (user.role !== "trainer") {
        return <ErrorState title="Access denied" />;
    }

    if (query.isPending) {
        return <LoadingState message="Loading presentation options..." />;
    }

    if (query.isError) {
        return (
            <ErrorState
                title="Unable to load presentation options"
                onRetry={() => query.refetch()}
            />
        );
    }

    const data = query.data;

    const enrollment = data.enrollments.find(
        (item) => String(item.id) === String(enrollmentId)
    );

    const topics = data.topics.filter(
        (topic) => String(topic.course) === String(enrollment?.course)
    );

    return (

        <div className="space-y-6">

            <Link
                to="/trainer/presentations"
                className="inline-flex items-center gap-2 text-sm text-blue-600"
            >
                <ArrowLeft size={18} />
                Back to Presentations
            </Link>

            <PageHeader
                title="Schedule Presentation"
                description="Assign a topic and presentation date to a student."
            />

            <form
                onSubmit={handleSubmit}
                className="max-w-3xl space-y-5 rounded-xl border bg-white p-6"
            >

                {fieldError("__all__")}

                <fieldset
                    disabled={mutation.isPending}
                    className="space-y-5"
                >

                    <div>

                        <label className="mb-1 block text-sm font-medium">
                            Student and Course *
                        </label>

                        <select
                            value={enrollmentId}
                            required
                            className={inputClass}
                            onChange={(event) => {

                                setEnrollmentId(event.target.value);

                                setForm((previous) => ({
                                    ...previous,
                                    topic: "",
                                }));

                            }}
                        >

                            <option value="">Select Enrollment</option>

                            {data.enrollments.map((item) => (

                                <option key={item.id} value={item.id}>
                                    {item.student_name}
                                    {" — "}
                                    {item.course_name}
                                </option>

                            ))}

                        </select>

                    </div>

                    <div>

                        <label className="mb-1 block text-sm font-medium">
                            Course Topic *
                        </label>

                        <select
                            name="topic"
                            value={form.topic}
                            onChange={handleChange}
                            disabled={!enrollmentId}
                            required
                            className={inputClass}
                        >

                            <option value="">Select Topic</option>

                            {topics.map((topic) => (

                                <option key={topic.id} value={topic.id}>
                                    {topic.topic_name}
                                </option>

                            ))}

                        </select>

                        {fieldError("topic")}

                    </div>

                    <div>

                        <label className="mb-1 block text-sm font-medium">
                            Presentation Title *
                        </label>

                        <input
                            name="title"
                            value={form.title}
                            onChange={handleChange}
                            required
                            maxLength={200}
                            className={inputClass}
                            placeholder="Example: Django ORM"
                        />

                        {fieldError("title")}

                    </div>

                    <div>

                        <label className="mb-1 block text-sm font-medium">
                            Instructions
                        </label>

                        <textarea
                            name="instructions"
                            value={form.instructions}
                            onChange={handleChange}
                            rows={5}
                            maxLength={3000}
                            className={inputClass}
                        />

                        {fieldError("instructions")}

                    </div>

                    <div className="grid gap-4 sm:grid-cols-2">

                        <div>

                            <label className="mb-1 block text-sm font-medium">
                                Scheduled Date *
                            </label>

                            <input
                                type="date"
                                name="scheduled_date"
                                value={form.scheduled_date}
                                onChange={handleChange}
                                min={data.today}
                                required
                                className={inputClass}
                            />

                            {fieldError("scheduled_date")}

                        </div>

                        <div>

                            <label className="mb-1 block text-sm font-medium">
                                Expected Duration (Minutes) *
                            </label>

                            <input
                                type="number"
                                name="expected_duration"
                                value={form.expected_duration ?? data.default_presentation_duration ?? ""}
                                onChange={handleChange}
                                min={1}
                                max={120}
                                required
                                className={inputClass}
                            />

                            {fieldError("expected_duration")}

                        </div>

                    </div>

                    <button
                        type="submit"
                        className="inline-flex items-center gap-2 rounded-lg bg-blue-600 px-5 py-2 text-white"
                    >

                        <Save size={18} />

                        {mutation.isPending
                            ? "Scheduling..."
                            : "Schedule Presentation"}

                    </button>

                </fieldset>

            </form>

        </div>

    );

}