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
    assignPracticalTask,
} from "../../../api/learning";

import PageHeader from "../../../components/common/PageHeader";
import LoadingState from "../../../components/common/LoadingState";
import ErrorState from "../../../components/common/ErrorState";


const inputClass =
    "w-full rounded-lg border border-slate-300 px-3 py-2 outline-none focus:border-blue-500";


export default function PracticalTaskForm() {

    const { user } = useAuth();

    const navigate = useNavigate();

    const queryClient = useQueryClient();

    const basePath = `/${user.role}/learning`;

    const [enrollmentId, setEnrollmentId] = useState("");

    const [form, setForm] = useState({
        topic: "",
        title: "",
        instructions: "",
        reference_url: "",
        due_date: "",
    });

    const [errors, setErrors] = useState({});


    const query = useQuery({

        queryKey: ["practical-task-options", user.id],

        queryFn: getPracticalTaskOptions,

        enabled: user.role === "trainer",

    });


    const mutation = useMutation({

        mutationFn: (payload) =>
            assignPracticalTask(enrollmentId, payload),

        onSuccess: (data) => {

            toast.success(data.message);

            [
                "practical-tasks",
                "learning-dashboard",
                "learning-analytics",
                "learning-audit",
                "dashboard",
                "notifications",
            ].forEach((key) => {

                queryClient.invalidateQueries({
                    queryKey: [key],
                });

            });

            navigate(`${basePath}/tasks/${data.task.id}`);

        },

        onError: (error) => {

            setErrors(error.response?.data?.errors || {});

            toast.error(
                error.response?.data?.message ||
                "Unable to assign practical task."
            );

        },

    });


    const handleChange = (event) => {

        const { name, value } = event.target;

        setForm((previous) => ({
            ...previous,
            [name]: value,
        }));

        setErrors((previous) => ({
            ...previous,
            [name]: [],
        }));

    };


    const handleSubmit = (event) => {

        event.preventDefault();

        setErrors({});

        mutation.mutate({
            ...form,
            topic: Number(form.topic),
        });

    };


    const fieldError = (name) => (

        errors[name]?.map((error, index) => (

            <p key={index} className="mt-1 text-sm text-red-600">
                {error.message || error}
            </p>

        ))

    );


    if (user.role !== "trainer") {
        return <ErrorState title="Access denied" />;
    }

    if (query.isPending) {
        return <LoadingState message="Loading assignment options..." />;
    }

    if (query.isError) {
        return (
            <ErrorState
                title="Unable to load assignment options"
                onRetry={() => query.refetch()}
            />
        );
    }


    const data = query.data;

    const enrollment = data.enrollments.find(
        (item) => String(item.id) === String(enrollmentId)
    );

    const topics = data.topics.filter(
        (topic) =>
            String(topic.course) === String(enrollment?.course)
    );


    return (

        <div className="space-y-6">

            <Link
                to={`${basePath}/tasks`}
                className="inline-flex items-center gap-2 text-sm text-blue-600"
            >
                <ArrowLeft size={18} />
                Back to Practical Tasks
            </Link>


            <PageHeader
                title="Assign Practical Task"
                description="Create a practical assignment for an enrolled student."
            />


            <form
                onSubmit={handleSubmit}
                className="max-w-3xl space-y-5 rounded-xl border bg-white p-6"
            >

                {fieldError("__all__")}


                <div>

                    <label className="mb-1 block text-sm font-medium">
                        Student and Course *
                    </label>

                    <select
                        value={enrollmentId}
                        required
                        disabled={mutation.isPending}
                        className={inputClass}
                        onChange={(event) => {

                            setEnrollmentId(event.target.value);

                            setForm((previous) => ({
                                ...previous,
                                topic: "",
                            }));

                            setErrors({});

                        }}
                    >

                        <option value="">Select Student Enrollment</option>

                        {data.enrollments.map((item) => (

                            <option key={item.id} value={item.id}>

                                {item.student_name} ({item.student_code})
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
                        disabled={!enrollmentId || mutation.isPending}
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
                        Task Title *
                    </label>

                    <input
                        name="title"
                        value={form.title}
                        onChange={handleChange}
                        maxLength={200}
                        required
                        className={inputClass}
                        placeholder="Example: Create a Django CRUD application"
                    />

                    {fieldError("title")}

                </div>


                <div>

                    <label className="mb-1 block text-sm font-medium">
                        Task Instructions *
                    </label>

                    <textarea
                        name="instructions"
                        value={form.instructions}
                        onChange={handleChange}
                        rows={6}
                        maxLength={5000}
                        required
                        className={inputClass}
                        placeholder="Explain what the student must complete..."
                    />

                    {fieldError("instructions")}

                </div>


                <div>

                    <label className="mb-1 block text-sm font-medium">
                        Reference URL
                    </label>

                    <input
                        type="url"
                        name="reference_url"
                        value={form.reference_url}
                        onChange={handleChange}
                        maxLength={1000}
                        className={inputClass}
                        placeholder="https://example.com"
                    />

                    {fieldError("reference_url")}

                </div>


                <div>

                    <label className="mb-1 block text-sm font-medium">
                        Submission Deadline *
                    </label>

                    <input
                        type="date"
                        name="due_date"
                        value={form.due_date}
                        onChange={handleChange}
                        min={data.today}
                        required
                        className={inputClass}
                    />

                    {fieldError("due_date")}

                </div>


                <div className="flex gap-3">

                    <button
                        type="submit"
                        disabled={mutation.isPending}
                        className="inline-flex items-center gap-2 rounded-lg bg-blue-600 px-5 py-2 text-white disabled:opacity-50"
                    >
                        <Save size={18} />

                        {mutation.isPending
                            ? "Assigning..."
                            : "Assign Task"}

                    </button>


                    <Link
                        to={`${basePath}/tasks`}
                        className="rounded-lg border px-5 py-2"
                    >
                        Cancel
                    </Link>

                </div>

            </form>

        </div>

    );

}